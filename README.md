# carousel-maker

Turns a topic into a carousel: 1080×1350 PNGs for Instagram/X plus a PDF you can upload straight to LinkedIn as a document post. Installable as a plugin in **Claude Code** and **Kimi Code CLI**, or as a plain skill folder.

## 1. Install the Python rendering dependencies

Needed once per machine (both plugin and manual installs):

```bash
pip install playwright pillow
playwright install chromium
```

## 2. Install the skill into Claude Code or Kimi Code

### Claude Code — plugin (recommended, easy updates)

Inside a Claude Code session, run:

```text
/plugin marketplace add Dancan254/carousel-maker
/plugin install carousel-maker@carousel-maker
```

Or from your terminal:

```bash
claude plugin marketplace add Dancan254/carousel-maker
claude plugin install carousel-maker@carousel-maker
```

Start a new Claude Code session so the plugin loads. Then ask naturally ("Make a carousel about database indexes") or invoke it directly with `/carousel-maker:carousel-maker`.

To update later: `claude plugin marketplace update carousel-maker` and update the plugin from `/plugin`.

### Kimi Code CLI — plugin (one command)

Inside a Kimi Code session, run:

```text
/plugins install https://github.com/Dancan254/carousel-maker
/reload
```

Then ask for a carousel, or invoke it with `/skill:carousel-maker:carousel-maker`. You can also open `/plugins` → **Custom** tab and install from the GitHub URL there. To remove it: `/plugins remove carousel-maker`.

### Manual skill folder (works in either tool, no plugin manager)

Because `SKILL.md` sits at the repo root, cloning straight into your agent's skills folder works:

```bash
# Claude Code (all projects)
git clone https://github.com/Dancan254/carousel-maker.git ~/.claude/skills/carousel-maker

# Kimi Code (all projects)
git clone https://github.com/Dancan254/carousel-maker.git ~/.kimi-code/skills/carousel-maker

# Or shared across tools that scan ~/.agents/skills (Kimi Code reads this too)
git clone https://github.com/Dancan254/carousel-maker.git ~/.agents/skills/carousel-maker
```

In Kimi Code, a plain-folder skill is invoked with `/skill:carousel-maker`.

## Try it by hand

```bash
python3 scripts/render.py examples/start-backend-with-java.json --out out
```

Produces `slug-1.png` … `slug-N.png`, `slug-linkedin.pdf` and `slug-preview.png` (a contact sheet for checking — don't post the preview).

## Make it yours

Branding lives in `brand.json` — no Python editing needed.

### Where to put your `brand.json`

If you installed as a **plugin**, keep your customized file **outside** the managed plugin folder so updates never overwrite it: copy `assets/brand.json` somewhere permanent (e.g. `~/carousel-brand/brand.json`), edit it, and tell your agent (or pass on the command line):

```bash
python3 scripts/render.py post.json --out out --brand ~/carousel-brand/brand.json
```

You can also just edit `assets/brand.json` inside the skill/plugin folder directly if you prefer — for plugins, the managed copy lives under `~/.claude/plugins/` (Claude) or `~/.kimi-code/plugins/managed/carousel-maker/` (Kimi).

### 1. Colours

Edit the hex values under `"colors"`:

```json
"colors": {
  "ink": "#10231A",
  "mid": "#315F46",
  "lime": "#C5F277",
  "cream": "#F3F7EE",
  "coral": "#FF6B4A",
  "yellow": "#FFC93C",
  "violet": "#B9A5FF",
  "sky": "#8FD8FF"
}
```

Keep the eight key names (`ink`, `mid`, `lime`, `cream`, `coral`, `yellow`, `violet`, `sky`) because slides reference them by name — think of them as roles: `ink` is your darkest colour and main code-box background, `cream` is your light neutral, and the rest are accents. Text contrast adjusts automatically from each hex value. `"background_order"` sets which colours slide backgrounds rotate through.

### 2. Handle and banned words

Change `"handle"` to your own (or pass `"handle": "@me"` in a post's JSON once). Optionally add words the renderer must refuse to `"banned_words"`.

### 3. Your photos

1. Export transparent-background cutout PNGs of yourself. Put them in `assets/photos/`, or put them in your own folder and add `"photos_dir": "~/my-photos"` to your `brand.json`.
2. In `"poses"`, point `"file"` at each PNG filename and adjust `"left"`, `"top"` and `"width"` (slide is 1080×1350 px; photo area is roughly y=96 to y=850 above the headline block).
3. Each pose has `"tags"` slots (`left`/`right`, `top`, `turn`, optional `size`). Render a cover and nudge the numbers until no tag covers your face.
4. Don't want a photo on a slide? Set `"pose": "none"` on the cover or CTA slide (or `"poses": {}` in `brand.json` to go photo-free everywhere).

The bundled fonts (Space Grotesk and JetBrains Mono) are open source; licences are in `assets/fonts/`.
