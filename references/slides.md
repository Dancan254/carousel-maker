# Slide JSON

```json
{"slug": "charged-twice", "handle": "@optional-override", "slides": [ ... ]}
```

`slug` is lowercase words joined by hyphens and names the output files. A carousel is 2–10 slides: it starts with `cover`, ends with `cta`, and usually runs 6–8 slides.

## Slides

| type | Fields |
| --- | --- |
| `cover` | `big` (required, one or two short words), `small` (line above it), `pose` (`think`, `smile`, `shock`, or `none`), `sticker`, `note` (52 characters max), `tags` (`[{"text","color"}]`, 10 characters each, max set by the pose), `background` (`["left","right"]`), `block` (colour behind the headline), `sticker_color` |
| `answer` | `big` (required, such as `"Yes."`), `blocks`, `foot` |
| `step` | `title` (required, `\n` breaks the line), `number`, `number_color`, `blocks`, `foot`, `background` |

`foot` is `{"text": "...", "note": "..."}`. The optional `note` is a smaller accent-coloured line under the footer text. `card` works as an alias for `step`.

The `cta` slide takes:
- `title` (required, such as `"Start with\nstep 1."`)
- `text` (required — one clear next step or where the free resource lives)
- `recap` (optional list of 3–5 short items)
- `pose` (defaults to `smile` if that pose exists, otherwise photo-free; pass `"none"` to hide it)
- `save` (optional sticker text, default `"Save this for later"`)
- `background` (defaults to `lime`)

Backgrounds rotate through `background_order` in `assets/brand.json` by themselves. Set `background` only to break up a clash.

## Blocks

`answer` and `step` slides take 1–3 `blocks`:

| kind | Fields | Use it for |
| --- | --- | --- |
| `lead` | `text` | One or two sentences |
| `code` | `code`, `label`, `color` | Up to 8 lines of about 40 characters |
| `flow` | `items` (up to 4 of `title`, `text`) | A request moving through a system |
| `compare` | `left`, `right` (`title`, `text`, `color`) | Wrong and right, before and after |
| `checks` | `items` (up to 4 of `title`, `text`) | A checklist |
| `stairs` | `items` (3 or 4 of `title`, `text`) | Steps that build on each other; put it last |
| `chips` | `items` (list of short strings) | A group of names |

Vary the main block from slide to slide so slides don't all look the same.

Colour names anywhere in the JSON (`background`, `block`, `color`, tag colours) are the slot names from `assets/brand.json`: `ink`, `mid`, `lime`, `cream`, `coral`, `yellow`, `violet`, `sky`.

## Output

For `{"slug": "demo", ...}` and `--out out/demo` you get:
- `demo-1.png` … `demo-N.png` — 1080×1350 slides for Instagram (upload in order) or X
- `demo-linkedin.pdf` — upload as a LinkedIn document post, titled with the cover hook
- `demo-preview.png` — contact sheet for your own check before posting
