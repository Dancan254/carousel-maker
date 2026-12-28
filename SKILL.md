---
name: carousel-maker
description: Makes ready-to-post carousels (1080x1350 PNGs plus a LinkedIn PDF) from JSON, with customizable brand colours, handle and cutout photos defined in assets/brand.json. Use it whenever someone wants a carousel, slide deck images or a LinkedIn document post, or gives you a topic, article, repo or video to turn into a carousel.
---

# Carousel maker

One topic becomes a clean carousel that teaches one useful idea. Works with any coding agent that can run Python.

## Customize first (once per brand)

By default brand settings live in `assets/brand.json` next to this `SKILL.md`:

- `handle`: the handle printed at the top of each slide. A post JSON can also pass `"handle"` to override it once.
- `colors`: eight colour slots (`ink`, `mid`, `lime`, `cream`, `coral`, `yellow`, `violet`, `sky`). Change the hex values to match any palette. Text contrast adjusts automatically, and slide code uses these slot names.
- `background_order`: the slots slides rotate through unless a slide sets `"background"`.
- `poses`: photo cutouts for the `cover` and `cta` slides, with position (`left`, `top`, `width`) and tag slots. Put transparent PNGs in `assets/photos/` (or point optional `"photos_dir"` at another folder). Set `"pose": "none"` on a slide (or `"poses": {}` in `brand.json`) for photo-free carousels.

If the skill was installed as a plugin, prefer a copy of `brand.json` outside the plugin folder and pass it with `--brand` when rendering, so plugin updates don't overwrite the user's customizations.

## Workflow

1. **Find the idea.** Take it from what the user gave you: a repo, an article, a video, a question. Write it as one question or claim a reader would say out loud. If they gave no topic, offer three and let them pick.
2. **Write the slides as JSON.** Read `references/slides.md` (in the `references/` folder next to this `SKILL.md`) for the fields, and start from the closest file in `examples/`. A carousel is 2–10 slides: `cover`, body slides (`answer`, `step`), and a `cta`.
3. **Render.** Resolve `<skill-dir>` below to the absolute path of the folder containing this `SKILL.md`:
   ```bash
   python3 <skill-dir>/scripts/render.py post.json --out out/my-post
   ```
   Add `--brand /path/to/brand.json` if the user keeps their custom brand file outside the skill folder. It needs `pip install playwright pillow && playwright install chromium`. If it lists layout problems, cut words and render again. Don't shrink the minimum type sizes, because people read these on phones.
4. **Look at `*-preview.png`** before you show it. Check for text over the face, a nearly empty slide, and two slides that look the same.
5. **Write the caption** for Instagram and LinkedIn from `references/strategy.md`.
6. **Hand over** the PNGs, the `*-linkedin.pdf` (for LinkedIn's document-post upload), the preview, and the captions. Don't post anything yourself unless the user has seen that exact carousel and said yes.

If you can't run Python, still deliver the slide text and captions, and say the images weren't made.

## What makes a slide good

- **Cover:** a short hook (`big` is one or two big words, `small` above it), at most one small sticker, and tags that don't cover the face.
- **Slide 2 answers the cover** straight away. Making people wait costs swipes.
- **One idea per slide, with something to look at:** code, a flow, a comparison. Text alone is a caption.
- **The dark footer bar** holds a "Try it" task or the line worth remembering.
- **The last slide (`cta`)** gives one clear next step. Never ask people to comment a keyword to get something.

## Truth rules

- Run code before it goes on a slide. If you can't, say which snippets are untested.
- Never invent the user's experiences, results, numbers or quotes.
- Look up versions, prices and release dates on the day.
- Don't copy another creator's titles, artwork or wording.

## Voice

Warm, direct and plain. Short sentences. No "excited to share", no hype, no claim that something is easy.

## New photos

Add a transparent PNG to `assets/photos/` and an entry under `poses` in `assets/brand.json` with its position and where tags can sit. Render a cover to check it, and adjust `left`, `top` and `width` until nothing covers the face.
