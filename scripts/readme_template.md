# Awesome Agent Skills

[![Skills](https://img.shields.io/badge/skills-{{TOTAL}}-blue)](skills.json)
[![Last updated](https://img.shields.io/badge/last%20updated-{{UPDATED}}-green)](skills.json)
[![License: MIT](https://img.shields.io/badge/license-MIT-lightgrey)](LICENSE)
[![Validate](https://github.com/shreeshailaya/awesome-agent-skills/actions/workflows/validate.yml/badge.svg)](https://github.com/shreeshailaya/awesome-agent-skills/actions/workflows/validate.yml)

> A curated directory of the best **AI agent skills** — the `SKILL.md` format — for **Claude Code**, **OpenAI Codex**, **Cursor**, **Gemini CLI**, **GitHub Copilot**, OpenCode and other coding agents. {{TOTAL}} skills from {{REPOS}} repositories, sorted into {{CATCOUNT}} categories, with a machine-readable index ([skills.json](skills.json)) and a built-in skill ([SKILL.md](SKILL.md)) that lets an AI find the right skill for a task.

**{{TOTAL}} skills** · **{{REPOS}} source repositories** · **{{OFFICIAL}} official** / **{{COMMUNITY}} community** · Last updated **{{UPDATED}}**

## What are agent skills?

An **agent skill** is a folder with a `SKILL.md` file: YAML frontmatter with a `name` and a `description`, followed by Markdown instructions, optionally alongside `scripts/`, `references/` and `assets/`. Agents read only the name and description up front, then load the full instructions when a task matches. This keeps context small while giving the agent deep, reusable know-how: how to build a PDF, review a pull request, design a UI, or render a video.

The format is an open standard ([Agent Skills specification](https://agentskills.io/specification)) supported by Claude Code, ChatGPT/Codex, Cursor, Gemini CLI, GitHub Copilot, OpenCode and many other agents. This list is for people browsing for Claude skills, Codex skills or Cursor skills, and for AI agents that need to discover a capability they don't have yet.

## How to install a skill

Copy or clone the skill folder (the directory that contains `SKILL.md`) into the skills directory your agent reads:

| Agent | Project skills | Personal skills |
| --- | --- | --- |
| Claude Code | `.claude/skills/<skill-name>/SKILL.md` | `~/.claude/skills/<skill-name>/SKILL.md` |
| OpenAI Codex | `.agents/skills/<skill-name>/SKILL.md` | `~/.agents/skills/<skill-name>/SKILL.md` |
| Cursor | `.agents/skills/` or `.cursor/skills/` | `~/.agents/skills/` or `~/.cursor/skills/` |

Example for Claude Code, taking the `pdf` skill from Anthropic's repository:

```bash
git clone --depth 1 https://github.com/anthropics/skills.git /tmp/anthropic-skills
mkdir -p ~/.claude/skills
cp -r /tmp/anthropic-skills/skills/pdf ~/.claude/skills/pdf
```

You can also install skills with the open `skills` CLI: `npx skills add <owner>/<repo>`. Always read a skill's `SKILL.md` and scripts before installing it. Sources: [Claude Code skills docs](https://code.claude.com/docs/en/skills), [Codex skills docs](https://developers.openai.com/codex/skills), [Cursor skills docs](https://cursor.com/docs/context/skills).

## Use this directory from an AI agent

This repository is itself an agent skill. Install the root [SKILL.md](SKILL.md) (also at [skills/find-skill/SKILL.md](skills/find-skill/SKILL.md)) and ask your agent something like "find a skill for editing PDFs". It searches [skills.json](skills.json), compares candidates, and tells you how to install the best match.

```bash
mkdir -p ~/.claude/skills/find-agent-skill
curl -fsSL https://raw.githubusercontent.com/shreeshailaya/awesome-agent-skills/main/SKILL.md -o ~/.claude/skills/find-agent-skill/SKILL.md
```

## Contents

- [Recently added](#recently-added)
{{TOC}}
- [How to contribute](#how-to-contribute)
- [License](#license)

Legend: ✅ **Official** means the skill is published by the organization or vendor that maintains the product or platform it covers (for example Anthropic, OpenAI, Vercel, Google, Microsoft, Cloudflare, Stripe). ⭐ is the star count of the source repository.

## Recently added

{{RECENT}}

{{SECTIONS}}

## How to contribute

Contributions are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) for the quality bar and how to add a skill. In short: add an entry to [skills.json](skills.json), then run `python3 scripts/generate_readme.py` to rebuild this README. To look for newly published skills:

```bash
python3 scripts/discover.py --since 2026-12-01
```

## License

The list, index and scripts in this repository are released under the [MIT License](LICENSE). Each listed skill belongs to its own authors and keeps its own license; check the source repository before reusing a skill.
