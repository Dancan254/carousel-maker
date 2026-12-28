[← Back to the README](../README.md)

# All the ways to install

You need the Python tools from the [README](../README.md#install) first, whichever way you choose.

## Claude Code — plugin (recommended, easy updates)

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

## Kimi Code CLI — plugin (one command)

Inside a Kimi Code session, run:

```text
/plugins install https://github.com/Dancan254/carousel-maker
/reload
```

Then ask for a carousel, or invoke it with `/skill:carousel-maker:carousel-maker`. You can also open `/plugins` → **Custom** tab and install from the GitHub URL there. To remove it: `/plugins remove carousel-maker`.

## Manual skill folder (works in either tool, no plugin manager)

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
