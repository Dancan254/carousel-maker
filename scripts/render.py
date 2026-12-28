#!/usr/bin/env python3
"""Render a carousel from JSON into 1080x1350 PNGs, a LinkedIn PDF and a preview sheet.

  python3 render.py post.json --out out/my-post [--brand my-brand.json]

Colours, handle and photo poses come from assets/brand.json next to this script,
or from a custom file passed with --brand (which may also set "photos_dir").
Exits 1 and names the slide if text doesn't fit or a rule is broken.
Needs: pip install playwright pillow && playwright install chromium
"""
import argparse, html, json, pathlib, re, shutil, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
BRAND_PATH = (ROOT / "assets/brand.json").resolve()
BRAND = json.loads(BRAND_PATH.read_text(encoding="utf-8"))
C = BRAND["colors"]
MONO = "font-family:'JetBrains Mono',monospace"


class PostError(Exception):
    pass


def color(name):
    if name not in C:
        raise PostError(f"unknown colour '{name}'; use one of {', '.join(C)}")
    return C[name]


def luminance(hex_color):
    h = hex_color.lstrip("#")
    rgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def on(name):
    """Pick the light or dark theme colour for readable text on colour slot `name`."""
    return C["cream"] if luminance(color(name)) < 0.35 else C["ink"]


def t(s):
    return html.escape(str(s)).replace("\n", "<br>")


def need(d, *keys):
    for k in keys:
        if not d.get(k):
            raise PostError(f"'{d.get('type', d.get('kind', 'item'))}' needs '{k}'")


# ---- blocks used inside answer and step slides ----
def b_lead(b):
    return f'<div class="lead">{t(b["text"])}</div>'


def b_code(b):
    bg = b.get("color", "ink")
    label = on(bg)
    head = f'<div style="{MONO};font-size:30px;font-weight:700;color:{label};margin-bottom:12px">{t(b["label"])}</div>' if b.get("label") else ""
    return (f'<div class="box check" style="background:{color(bg)};color:{on(bg)};padding:28px 40px 30px">{head}'
            f'<div class="fit" data-min="28" style="{MONO};font-size:36px;line-height:1.42;font-weight:500;white-space:pre">{html.escape(b["code"])}</div></div>')


def b_chips(b):
    cs = [c for c in ["cream", "lime", "yellow", "sky", "violet", "coral"] if c in C and c != b.get("_bg")]
    return '<div style="display:flex;flex-wrap:wrap;gap:20px">' + "".join(
        f'<div style="padding:20px 32px;background:{color(cs[i % len(cs)])};color:{on(cs[i % len(cs)])};border-radius:18px;font-size:42px;font-weight:700;letter-spacing:-1px">{t(x)}</div>'
        for i, x in enumerate(b["items"])) + "</div>"


def b_flow(b):
    arr = f'<svg width="36" height="30" viewBox="0 0 36 30" style="flex:none"><path d="M0 15H31M20 4l11 11-11 11" fill="none" stroke="{C["ink"]}" stroke-width="5"/></svg>'
    n = len(b["items"])
    if n > 4:
        raise PostError("flow takes at most 4 boxes")
    out = []
    for i, x in enumerate(b["items"]):
        c = x.get("color") or ("ink" if i == n - 1 else "lime" if i == n - 2 and n > 2 else "cream")
        out.append(f'<div class="check" style="flex:1;min-width:0;background:{color(c)};color:{on(c)};border-radius:22px;height:170px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;overflow:hidden;white-space:nowrap">'
                   f'<div style="font-size:36px;font-weight:700;letter-spacing:-1px">{t(x["title"])}</div><div style="font-size:28px;font-weight:500">{t(x.get("text", ""))}</div></div>')
    return '<div style="display:flex;align-items:center;gap:10px">' + arr.join(out) + "</div>"


def b_checks(b):
    cs = [c for c in ["cream", "sky", "yellow", "violet", "coral"] if c in C and c != b.get("_bg")]
    return '<div style="display:flex;flex-direction:column;gap:18px">' + "".join(
        f'<div class="box" style="background:{color(cs[i % len(cs)])};color:{on(cs[i % len(cs)])};padding:26px 36px;display:flex;align-items:center;gap:30px"><svg width="64" height="64" viewBox="0 0 64 64" style="flex:none"><rect width="64" height="64" rx="16" fill="{C["ink"]}"/><path d="M16 33l11 11 21-23" fill="none" stroke="{C["lime"]}" stroke-width="7"/></svg>'
        f'<div><div style="font-size:46px;font-weight:700;letter-spacing:-1.5px;line-height:1.1">{t(x["title"])}</div><div style="font-size:36px;font-weight:500;line-height:1.25;margin-top:4px">{t(x.get("text", ""))}</div></div></div>'
        for i, x in enumerate(b["items"])) + "</div>"


def b_stairs(b):
    cs = [c for c in ["cream", "sky", "yellow", "coral", "lime"] if c in C and c != b.get("_bg")]
    n = len(b["items"])
    if not 3 <= n <= 4:
        raise PostError("stairs takes 3 or 4 steps")
    return '<div style="flex:1;min-height:440px;display:flex;align-items:flex-end;gap:14px;margin-bottom:-30px">' + "".join(
        f'<div class="check" style="flex:1;min-width:0;height:{45 + 55 * i / (n - 1):.0f}%;background:{color(cs[i])};color:{on(cs[i])};border-radius:22px 22px 0 0;box-sizing:border-box;padding:26px 24px"><div style="font-size:42px;font-weight:700;letter-spacing:-1.5px">{t(x["title"])}</div><div style="font-size:32px;font-weight:500;line-height:1.22;margin-top:8px">{t(x.get("text", ""))}</div></div>'
        for i, x in enumerate(b["items"])) + "</div>"


def b_compare(b):
    out = []
    for x, d in ((b["left"], "coral"), (b["right"], "lime")):
        c = x.get("color", d)
        out.append(f'<div class="box" style="flex:1;min-width:0;background:{color(c)};color:{on(c)};padding:30px 34px"><div style="font-size:42px;font-weight:700;letter-spacing:-1px;line-height:1.1">{t(x["title"])}</div><div style="font-size:36px;font-weight:500;line-height:1.28;margin-top:10px">{t(x.get("text", ""))}</div></div>')
    return '<div style="display:flex;gap:28px">' + "".join(out) + "</div>"


BLOCKS = {"lead": b_lead, "code": b_code, "chips": b_chips, "flow": b_flow, "checks": b_checks, "stairs": b_stairs, "compare": b_compare}


def blocks(s, bg):
    out = []
    for b in s.get("blocks", []):
        if b.get("kind") not in BLOCKS:
            raise PostError(f"unknown block '{b.get('kind')}'; use one of {', '.join(BLOCKS)}")
        out.append(BLOCKS[b["kind"]]({**b, "_bg": bg}))
    return "".join(out)


# ---- slides on a 1080x1350 stage ----
def head(handle, n, total, bg):
    return f'<div class="abs" style="left:72px;right:72px;top:60px;display:flex;justify-content:space-between;font-size:34px;font-weight:700;letter-spacing:-0.5px;color:{on(bg)}"><div>{t(handle)}</div><div>{n}/{total}</div></div>'


def foot(f, last):
    if not f:
        return ""
    note = f'<div style="font-size:34px;line-height:1.25;color:{C["lime"]};font-weight:500">{t(f["note"])}</div>' if f.get("note") else ""
    arr = "" if last else f'<svg width="84" height="48" viewBox="0 0 84 48" style="flex:none"><path d="M2 24H78M58 4l20 20-20 20" fill="none" stroke="{C["lime"]}" stroke-width="7"/></svg>'
    return (f'<div class="abs" style="left:0;top:1090px;width:1080px;height:260px;background:{C["ink"]};color:{on("ink")}"><div class="check" style="height:260px;box-sizing:border-box;padding:0 72px;display:flex;align-items:center;gap:48px">'
            f'<div style="flex:1;display:flex;flex-direction:column;gap:14px"><div style="font-size:44px;line-height:1.15;font-weight:700;letter-spacing:-1px">{t(f["text"])}</div>{note}</div>{arr}</div></div>')


def tag(x, p):
    side = f'left:{p["left"]}px' if "left" in p else f'right:{p["right"]}px'
    size = p.get("size", 48)
    if len(x["text"]) > 10:
        raise PostError(f"cover tag '{x['text']}' is over 10 characters and would cover the face")
    c = x.get("color", "yellow")
    return f'<div class="abs" style="{side};top:{p["top"]}px;padding:18px 28px;background:{color(c)};color:{on(c)};border-radius:20px;transform:rotate({p["turn"]}deg);{MONO};font-weight:700;font-size:{size}px;white-space:nowrap">{t(x["text"])}</div>'


def pose_of(s, default=None):
    name = s.get("pose", default)
    if name in (None, "none") or not BRAND.get("poses"):
        return None, None
    if name not in BRAND["poses"]:
        raise PostError(f"unknown pose '{name}'; use one of {', '.join(BRAND['poses'])} or 'none'")
    p = BRAND["poses"][name]
    pdir = pathlib.Path(BRAND["photos_dir"]).expanduser() if BRAND.get("photos_dir") else ROOT / "assets" / "photos"
    if not pdir.is_absolute():
        pdir = BRAND_PATH.parent / pdir
    path = pdir.resolve() / p["file"]
    if not path.is_file():
        raise PostError(f"photo not found: {path}")
    return p, path.as_uri()


def cover(s, ctx):
    need(s, "big")
    if len((s.get("small", "") + " " + s["big"]).split()) > 9:
        raise PostError("cover headline is over 9 words")
    if len(s.get("note", "")) > 52:
        raise PostError("cover note is over 52 characters")
    p, src = pose_of(s, default="think" if BRAND.get("poses") else "none")
    l, r = s.get("background", ["ink", "mid"])
    bc = s.get("block", "lime")
    tags = s.get("tags", [])
    photo_html = ""
    top_bg = f'<div class="abs" style="left:0;top:0;width:1080px;height:850px;background:{color(l)}"></div>'
    if p and src:
        if len(tags) > len(p["tags"]):
            raise PostError(f"this pose has room for {len(p['tags'])} tags")
        top_bg = f'<div class="abs" style="left:640px;top:0;width:440px;height:900px;background:{color(r)}"></div>'
        photo_html = (f'<img class="abs" src="{src}" alt="" style="left:{p["left"]}px;top:{p["top"]}px;width:{p["width"]}px">'
                      + "".join(tag(x, q) for x, q in zip(tags, p["tags"])))
    small = f'<div class="fit" data-min="50" style="font-size:80px;line-height:1.05;letter-spacing:-3.5px;white-space:nowrap">{t(s["small"])}</div>' if s.get("small") else ""
    note = f'<div style="font-size:38px;font-weight:500;letter-spacing:-0.5px;line-height:1.2">{t(s["note"])}</div>' if s.get("note") else ""
    st = f'<div class="abs" style="right:72px;top:812px;padding:14px 28px;background:{color(s.get("sticker_color", "coral"))};color:{on(s.get("sticker_color", "coral"))};border-radius:16px;transform:rotate(3deg);font-weight:700;font-size:38px;letter-spacing:-0.5px;white-space:nowrap">{t(s["sticker"])}</div>' if s.get("sticker") else ""
    return l, (top_bg
               + f'<div class="abs" style="left:72px;top:64px;font-size:34px;font-weight:700;letter-spacing:-0.5px;color:{on(l)}">{t(ctx["handle"])}</div>'
               + photo_html
               + f'<div class="abs" style="left:0;top:850px;width:1080px;height:500px;background:{color(bc)};color:{on(bc)}"><div style="height:500px;box-sizing:border-box;padding:46px 72px 40px;font-weight:700;display:flex;flex-direction:column;justify-content:space-between">{small}'
               f'<div class="fit big" data-min="110" data-grow="366" data-maxh="{290 if note else 318}" style="font-size:366px;line-height:0.92;letter-spacing:-0.052em;margin-left:-0.03em;white-space:nowrap">{t(s["big"])}</div>{note}</div></div>{st}')


def body(inner, top, bottom=1060):
    return f'<div class="abs body" style="left:72px;top:{top}px;width:936px;height:{bottom - top}px;display:flex;flex-direction:column;justify-content:center;gap:28px">{inner}</div>'


def answer(s, ctx):
    need(s, "big")
    bg = s["_bg"]
    return bg, head(ctx["handle"], ctx["n"], ctx["total"], bg) + (
        f'<div class="abs fit" data-min="200" style="left:58px;width:960px;top:120px;font-size:470px;line-height:0.9;letter-spacing:-0.055em;font-weight:700;white-space:nowrap">{t(s["big"])}</div>'
    ) + body(blocks(s, bg), 570) + foot(s.get("foot"), ctx["last"])


def step(s, ctx):
    need(s, "title")
    bg = s["_bg"]
    num = ""
    if s.get("number"):
        nc = s.get("number_color") or next(c for c in ("lime", "yellow", "coral", "cream") if c != bg)
        num = f'<div style="flex:none;width:168px;height:200px;background:{color(nc)};color:{on(nc)};border-radius:28px;display:flex;align-items:center;justify-content:center;font-size:170px;font-weight:700;letter-spacing:-6px;line-height:1;transform:rotate(-4deg)">{t(s["number"])}</div>'
    title = f'<div class="abs" style="left:72px;top:140px;width:936px;height:204px;display:flex;gap:36px;align-items:center">{num}<div class="fit" data-min="60" data-maxh="200" style="flex:1;min-width:0;font-size:92px;line-height:0.98;letter-spacing:-0.043em;font-weight:700">{t(s["title"])}</div></div>'
    return bg, head(ctx["handle"], ctx["n"], ctx["total"], bg) + title + body(blocks(s, bg), 385, 1060 if s.get("foot") else 1290) + foot(s.get("foot"), ctx["last"])


def cta(s, ctx):
    need(s, "title", "text")
    bg = s["_bg"]
    p, src = pose_of(s, default="smile" if BRAND.get("poses") else "none")
    recap = "".join(f"<div>{i}. {t(x)}</div>" for i, x in enumerate(s.get("recap", []), 1))
    parts = [head(ctx["handle"], ctx["n"], ctx["total"], bg),
             f'<div class="abs fit" data-min="90" data-maxh="290" style="left:72px;top:140px;width:936px;font-size:150px;line-height:0.95;letter-spacing:-0.053em;font-weight:700">{t(s["title"])}</div>',
             f'<div class="abs lead check" style="left:72px;top:445px;width:880px">{t(s["text"])}</div>']
    if p and src:
        parts.append(f'<div class="abs" style="left:0;top:930px;width:1080px;height:420px;background:{C["mid"]}"></div>')
        parts.append(f'<div class="abs" style="left:300px;top:586px;width:826px;height:764px;overflow:hidden"><img src="{src}" alt="" style="width:826px"></div>')
        parts.append(f'<div class="abs" style="left:72px;top:610px;width:400px;display:flex;flex-direction:column;gap:12px;font-size:36px;font-weight:700;letter-spacing:-1px">{recap}</div>')
    elif recap:
        parts.append(f'<div class="abs check" style="left:72px;top:600px;width:936px;display:flex;flex-wrap:wrap;gap:16px 32px;font-size:38px;font-weight:700;letter-spacing:-1px">{recap}</div>')
    parts.append(f'<div class="abs" style="left:72px;bottom:60px;padding:20px 34px;background:{C["coral"]};color:{on("coral")};border-radius:18px;transform:rotate(-3deg);font-size:44px;font-weight:700;letter-spacing:-1px">{t(s.get("save", "Save this for later"))}</div>')
    return bg, "".join(parts)


SLIDES = {"cover": cover, "answer": answer, "step": step, "card": step, "cta": cta}

FIT_JS = """() => {
  const bad = [];
  for (const e of document.querySelectorAll('.fit')) {
    const min = +e.dataset.min || 24, maxh = +e.dataset.maxh || 1e9;
    let s = parseFloat(getComputedStyle(e).fontSize);
    const box = () => { const r = document.createRange(); r.selectNodeContents(e); return r.getBoundingClientRect(); };
    const room = () => e.getBoundingClientRect().left + e.clientWidth + 1;
    while (s > min && (box().right > room() || e.offsetHeight > maxh)) { s -= 2; e.style.fontSize = s + 'px'; }
    if (box().right > room() || e.offsetHeight > maxh) bad.push(`"${e.textContent.trim().slice(0, 40)}" is too long even at its smallest size`);
  }
  for (const e of document.querySelectorAll('.check')) {
    if (e.scrollHeight > e.clientHeight + 6 || e.scrollWidth > e.clientWidth + 6)
      bad.push(`"${e.textContent.trim().slice(0, 40)}" runs over by ${Math.max(e.scrollHeight - e.clientHeight, e.scrollWidth - e.clientWidth)}px`);
  }
  const body = document.querySelector('.body');
  if (body && body.lastElementChild) {
    const over = body.lastElementChild.getBoundingClientRect().bottom - body.getBoundingClientRect().bottom;
    if (over > 34) bad.push(`blocks run ${Math.round(over)}px past the bottom of the slide`);
  }
  return bad;
}"""


def page(bg, inner):
    fonts = "".join(f"@font-face{{font-family:'{n}';font-weight:300 700;src:url('{(ROOT / 'assets/fonts' / f).as_uri()}')}}" for n, f in (("Space Grotesk", "space-grotesk.woff2"), ("JetBrains Mono", "jetbrains-mono.woff2")))
    return (f"<!doctype html><html lang='en'><meta charset='utf-8'><style>{fonts}body{{margin:0}}.abs{{position:absolute}}.box{{border-radius:28px;box-sizing:border-box}}"
            f".lead{{font-size:42px;line-height:1.28;font-weight:500;letter-spacing:-0.5px}}</style><div style=\"position:relative;width:1080px;height:1350px;overflow:hidden;background:{color(bg)};color:{on(bg)};font-family:'Space Grotesk',Arial,sans-serif\">"
            f'{inner}</div></html>')


def check_post(post):
    text = json.dumps(post, ensure_ascii=False).lower()
    for w in BRAND.get("banned_words", []):
        if w.lower() in text:
            raise PostError(f"'{w}' must not appear on any post")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", post.get("slug", "")):
        raise PostError("slug must be lower-case words joined by hyphens")
    s = post.get("slides") or []
    if len(s) < 2:
        raise PostError("a carousel needs at least 2 slides (cover + cta)")
    if s[0]["type"] != "cover" or s[-1]["type"] != "cta":
        raise PostError("a carousel starts with 'cover' and ends with 'cta'")
    if len(s) > 10:
        raise PostError("keep a carousel to 10 slides or fewer")


def main():
    global BRAND, C, BRAND_PATH
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("post", type=pathlib.Path)
    ap.add_argument("--out", type=pathlib.Path, default=pathlib.Path("out"))
    ap.add_argument("--brand", type=pathlib.Path, help="custom brand.json (overrides bundled assets/brand.json)")
    a = ap.parse_args()
    if a.brand:
        try:
            BRAND_PATH = a.brand.resolve()
            BRAND = json.loads(BRAND_PATH.read_text(encoding="utf-8"))
            C = BRAND["colors"]
        except (OSError, KeyError, ValueError) as e:
            sys.exit(f"Cannot load brand file {a.brand}: {e}")
    try:
        from PIL import Image
        from playwright.sync_api import sync_playwright
    except ImportError as e:
        sys.exit(f"Missing {e.name}. Run: pip install playwright pillow && playwright install chromium")
    problems = []
    try:
        post = json.loads(a.post.read_text(encoding="utf-8"))
        check_post(post)
        slides, slug, total = post["slides"], post["slug"], len(post["slides"])
        jobs, k = [], 0
        for i, s in enumerate(slides):
            if s.get("type") not in SLIDES:
                raise PostError(f"slide {i + 1}: unknown type '{s.get('type')}'")
            order = BRAND["background_order"]
            s["_bg"] = s.get("background")
            if s["type"] == "cta":
                s["_bg"] = s["_bg"] or "lime"
            elif s["type"] != "cover":
                s["_bg"] = s["_bg"] or order[k % len(order)]
                k += 1
            ctx = {"handle": post.get("handle", BRAND["handle"]), "n": i + 1, "total": total, "last": i == total - 1}
            try:
                bg, inner = SLIDES[s["type"]](s, ctx)
                jobs.append((i + 1, page(bg, inner)))
            except (PostError, KeyError) as e:
                raise PostError(f"slide {i + 1}: {e if isinstance(e, PostError) else 'missing ' + str(e)}")
    except PostError as e:
        sys.exit(f"Not rendered. {e}")
    a.out.mkdir(parents=True, exist_ok=True)
    feed = []
    with tempfile.TemporaryDirectory() as td, sync_playwright() as p:
        try:
            br = p.chromium.launch()
        except Exception:
            exe = next(filter(None, map(shutil.which, ("google-chrome", "chromium", "chromium-browser", "microsoft-edge"))), None)
            if not exe:
                sys.exit("No Chromium found. Run: playwright install chromium")
            br = p.chromium.launch(executable_path=exe)
        for n, h in jobs:
            pg = br.new_page(viewport={"width": 1080, "height": 1350})
            src = pathlib.Path(td) / f"slide{n}.html"
            src.write_text(h, encoding="utf-8")
            pg.goto(src.as_uri())
            pg.evaluate("Promise.all([...document.fonts].map(f => f.load()))")
            problems += [f"slide {n}: {x}" for x in pg.evaluate(FIT_JS)]
            name = f"{slug}-{n}.png"
            pg.screenshot(path=str(a.out / name))
            pg.close()
            feed.append(a.out / name)
        br.close()
    ims = [Image.open(x).convert("RGB") for x in feed]
    ims[0].save(a.out / f"{slug}-linkedin.pdf", save_all=True, append_images=ims[1:], resolution=144, quality=95)
    cols = min(4, len(ims))
    sheet = Image.new("RGB", (cols * 550 + 10, -(-len(ims) // cols) * 685 + 10), "#888888")
    for i, im in enumerate(ims):
        sheet.paste(im.resize((540, 675)), (10 + i % cols * 550, 10 + i // cols * 685))
    sheet.save(a.out / f"{slug}-preview.png")
    print(f"Rendered {len(jobs)} slide(s) + LinkedIn PDF to {a.out}")
    if problems:
        print("FIX BEFORE POSTING:\n  " + "\n  ".join(problems))
        sys.exit(1)


if __name__ == "__main__":
    main()
