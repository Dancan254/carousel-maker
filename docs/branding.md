[← Back to the README](../README.md)

# Make it yours

Branding lives in `brand.json` — no Python editing needed.

## Where to put your `brand.json`

If you installed as a **plugin**, keep your customized file **outside** the managed plugin folder so updates never overwrite it: copy `assets/brand.json` somewhere permanent (e.g. `~/carousel-brand/brand.json`), edit it, and tell your agent (or pass on the command line):

```bash
python3 scripts/render.py post.json --out out --brand ~/carousel-brand/brand.json
```

You can also just edit `assets/brand.json` inside the skill/plugin folder directly if you prefer — for plugins, the managed copy lives under `~/.claude/plugins/` (Claude) or `~/.kimi-code/plugins/managed/carousel-maker/` (Kimi).

## 1. Colours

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

## 2. Handle and banned words

Change `"handle"` to your own (or pass `"handle": "@me"` in a post's JSON once). Optionally add words the renderer must refuse to `"banned_words"`.

## 3. Your photos

1. Export transparent-background cutout PNGs of yourself. Put them in `assets/photos/`, or put them in your own folder and add `"photos_dir": "~/my-photos"` to your `brand.json`.
2. In `"poses"`, point `"file"` at each PNG filename and adjust `"left"`, `"top"` and `"width"` (slide is 1080×1350 px; photo area is roughly y=96 to y=850 above the headline block).
3. Each pose has `"tags"` slots (`left`/`right`, `top`, `turn`, optional `size`). Render a cover and nudge the numbers until no tag covers your face.
4. Don't want a photo on a slide? Set `"pose": "none"` on the cover or CTA slide (or `"poses": {}` in `brand.json` to go photo-free everywhere).

The bundled fonts (Space Grotesk and JetBrains Mono) are open source; licences are in `assets/fonts/`.
