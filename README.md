[![Carousel Maker. Name a topic, get a carousel you can post.](docs/images/banner.png)](#install)

<div align="center">

**A skill that turns a topic into a finished carousel.**<br>
You get slides for Instagram and X, and a PDF for LinkedIn. Works in Claude Code and Kimi Code.

### [Install it →](#install)

[Example](#what-you-get) · [Use it](#use-it) · [Make it yours](#make-it-yours) · [All install options](docs/install.md)

</div>

## What you get

![Five slides from the example carousel: a one-word answer, numbered steps with Java and SQL code, a request flow, and coloured cards.](docs/images/example.png)

Real slides from [the example in this repo](examples/start-backend-with-java.json). Each run gives you:

- **PNG slides**, 1080×1350, for Instagram and X
- **A PDF** to upload to LinkedIn as a document post
- **A preview sheet** to check everything at a glance (don't post this one)

## Install

**1. Get the drawing tools** (once per computer):

```bash
pip install playwright pillow
playwright install chromium
```

**2. Add the skill.** In Claude Code:

```text
/plugin marketplace add Dancan254/carousel-maker
/plugin install carousel-maker@carousel-maker
```

In Kimi Code:

```text
/plugins install https://github.com/Dancan254/carousel-maker
/reload
```

Start a new Claude Code session so the plugin loads. Prefer a plain folder, or need to update? See [all the ways to install](docs/install.md).

## Use it

Ask in your own words:

> Make a carousel about database indexes

Or draw one yourself from a JSON file. Run this from a clone of the repo:

```bash
python3 scripts/render.py examples/start-backend-with-java.json --out out
```

The slides, the PDF and the preview land in `out/`.

## Make it yours

Your colours, handle, photos and banned words all live in one file, `brand.json`. There's no Python to edit. Text switches between dark and light by itself, so it stays readable on your colours.

[How to set up your brand](docs/branding.md)

## License

[MIT](LICENSE). The bundled fonts, Space Grotesk and JetBrains Mono, are open source too. Their licences are in [`assets/fonts`](assets/fonts).
