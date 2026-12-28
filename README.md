# carousel-maker

Turns a topic into a carousel: 1080×1350 PNGs for Instagram/X plus a PDF you can upload straight to LinkedIn as a document post. Any coding agent that can read files and run Python can use it via `SKILL.md`, or you can run the script yourself.

## Install

1. Install Python dependencies and Chromium:
   ```bash
   pip install playwright pillow
   playwright install chromium
   ```
2. Put the `carousel-maker` folder in your agent's skills folder (for example `~/.claude/skills/` or `~/.agents/skills/`), or keep it anywhere and tell your agent: "Read `carousel-maker/SKILL.md` and follow it."

## Try it

```bash
python3 scripts/render.py examples/start-backend-with-java.json --out out
```

Each run produces `slug-1.png`, `slug-2.png`, …, `slug-linkedin.pdf` and `slug-preview.png` (a contact sheet for checking your slides — don't post the preview).

## Make it yours

All branding lives in **`assets/brand.json`** — no Python editing needed.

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

Keep the eight key names (`ink`, `mid`, `lime`, `cream`, `coral`, `yellow`, `violet`, `sky`) because slides reference them by name — think of them as roles: `ink` is your darkest colour and main code-box background, `cream` is your light neutral, and the rest are accent colours. The renderer works out black-vs-white text contrast from each hex value automatically. `"background_order"` sets which colours slide backgrounds rotate through.

### 2. Handle

Change `"handle"` to your own, or pass `"handle": "@me"` in any post's JSON to override it once. Optionally list words the renderer should refuse in `"banned_words"`.

### 3. Your photos

1. Export transparent-background cutout PNGs of yourself and drop them into `assets/photos/` (replacing the placeholder silhouettes, or adding new filenames).
2. In `assets/brand.json` → `"poses"`, point `"file"` at your PNG and adjust `"left"`, `"top"` and `"width"` (the slide is 1080×1350 px; the photo area sits roughly from y=96 to y=850 above the headline block).
3. Each pose has up to three `"tags"` slots (`left`/`right`, `top`, `turn` rotation, optional `size`). Cover tags sit around your head — render once and nudge the numbers until nothing covers your face.
4. Don't want a photo on a slide? Set `"pose": "none"` on the cover or CTA slide (or set `"poses": {}` in `brand.json` to go photo-free everywhere). It works fine with zero photos.

The fonts bundled in `assets/fonts/` (Space Grotesk and JetBrains Mono) are open source; their licences are alongside them.
