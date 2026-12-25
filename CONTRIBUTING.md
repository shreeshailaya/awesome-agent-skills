# Contributing

Thanks for helping keep **Awesome Agent Skills** useful. The source of truth is [`skills.json`](skills.json). `README.md` and `categories.json` are generated from it.

## Quality bar

- The entry must be a real agent skill: a folder with a `SKILL.md` that has `name` and `description` frontmatter.
- Prefer official or vendor skills, and community skills with real use (stars, recent commits, clear instructions).
- Skip empty skills, spam, unchanged forks, translations or copies of a skill already listed, test fixtures, and templates.
- Link to the skill folder, not just the repository, when the repository holds several skills.
- Write the description from the skill's own frontmatter. Keep it to one line and do not add claims the skill does not make.

## Add a skill

1. Add an object to the `skills` array in `skills.json`:

```json
{
  "name": "pdf",
  "description": "Read, extract, merge, split and fill PDF files.",
  "category": "Documents & Office",
  "repo": "anthropics/skills",
  "path": "skills/pdf/SKILL.md",
  "url": "https://github.com/anthropics/skills/tree/main/skills/pdf",
  "raw_url": "https://raw.githubusercontent.com/anthropics/skills/main/skills/pdf/SKILL.md",
  "stars": 212007,
  "official": true,
  "agents": [],
  "last_updated": "2026-12-01",
  "repo_created": "2025-09-22",
  "added": "2026-12-25"
}
```

2. Use an existing category when one fits. Current categories are listed in [`categories.json`](categories.json).
3. Set `official` to `true` only when the skill is published by the organization behind the product it covers.
4. Update `count` and the `categories` list in `skills.json`, or let validation tell you what is off. `count` must equal the number of entries.
5. Regenerate and validate:

```bash
python3 scripts/generate_readme.py
python3 scripts/validate.py
```

6. Open a pull request. CI runs the same validation.

`stars` is the star count of the source repository. `last_updated` is the date of the last commit that touched that `SKILL.md`.

## Find newly launched skills

`scripts/discover.py` searches GitHub for repositories created or pushed since a date, looks for `SKILL.md` files, skips skills already in `skills.json`, and writes candidates for review. It never edits the index.

```bash
# Requires the GitHub CLI (gh), authenticated
python3 scripts/discover.py --since 2026-12-18
python3 scripts/discover.py --since 2026-12-18 --min-stars 50 --out candidates.md
```

If `--since` is omitted, it looks back 7 days. The report marks skills found in repositories that are already listed (`new skill in listed repo`) and large collections that need a manual look. Copies of an already listed skill that a repository bundles again for another agent are skipped. A full run inspects up to 150 repositories and can take 20–30 minutes.

Review `candidates.md`, add the good ones to `skills.json` with today's date in `added`, then regenerate the README.

## Regenerate the README

```bash
python3 scripts/generate_readme.py          # writes README.md and categories.json
python3 scripts/generate_readme.py --check  # fails if they are out of date
```

The README text around the tables lives in [`scripts/readme_template.md`](scripts/readme_template.md).
