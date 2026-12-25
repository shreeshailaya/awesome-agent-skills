#!/usr/bin/env python3
"""Generate README.md (and categories.json) from skills.json.

Usage:
  python3 scripts/generate_readme.py          # write README.md and categories.json
  python3 scripts/generate_readme.py --check  # exit 1 if they are out of sync
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = os.path.join(ROOT, "skills.json")
README = os.path.join(ROOT, "README.md")
CATEGORIES = os.path.join(ROOT, "categories.json")
TEMPLATE = os.path.join(ROOT, "scripts", "readme_template.md")

RECENT_DAYS = 90


def slug(text):
    s = text.lower()
    s = re.sub(r"[^\w\- ]", "", s)
    return s.replace(" ", "-")


def cell(text):
    return " ".join(str(text).split()).replace("|", "\\|")


def fmt_stars(n):
    if n >= 1000:
        v = n / 1000
        return (f"{v:.1f}".rstrip("0").rstrip(".")) + "k"
    return str(n)


def category_order(data):
    counts = {}
    for s in data["skills"]:
        counts[s["category"]] = counts.get(s["category"], 0) + 1
    return sorted(counts, key=lambda k: (-counts[k], k)), counts


def build(data):
    skills = data["skills"]
    order, counts = category_order(data)
    total = len(skills)
    repos = len({s["repo"] for s in skills})
    official = sum(1 for s in skills if s["official"])
    updated = data["generated"]

    toc = "\n".join(
        f"- [{c}](#{slug(c)}) ({counts[c]})" for c in order
    )

    # Recently added: entries added in the latest batch, newest source repos first.
    latest_added = max(s["added"] for s in skills)
    recent = [s for s in skills if s["added"] == latest_added]
    launched = sorted(
        [s for s in recent if s.get("repo_created") and _days(latest_added, s["repo_created"]) <= RECENT_DAYS],
        key=lambda s: (s["repo_created"], s["repo"], s["name"]),
        reverse=True,
    )
    if launched:
        recent_lines = [
            f"Skills from repositories created in the {RECENT_DAYS} days before {latest_added}:",
            "",
            "| Skill | Description | Source | Repo created |",
            "| --- | --- | --- | --- |",
        ]
        for s in launched:
            recent_lines.append(
                f"| [{cell(s['name'])}]({s['url']}) | {cell(s['description'])} | [{s['repo']}](https://github.com/{s['repo']}) | {s['repo_created']} |"
            )
    else:
        recent_lines = ["_No newly launched skills in the latest update._"]

    sections = []
    for c in order:
        rows = sorted([s for s in skills if s["category"] == c], key=lambda s: (s["name"].lower(), s["repo"].lower()))
        lines = [
            f"## {c}",
            "",
            "| Skill | Description | Source | Official |",
            "| --- | --- | --- | :---: |",
        ]
        for s in rows:
            badge = "✅" if s["official"] else ""
            lines.append(
                f"| [{cell(s['name'])}]({s['url']}) | {cell(s['description'])} | [{s['repo']}](https://github.com/{s['repo']}) ⭐ {fmt_stars(s['stars'])} | {badge} |"
            )
        lines += ["", "[Back to contents](#contents)"]
        sections.append("\n".join(lines))

    with open(TEMPLATE, encoding="utf-8") as f:
        tpl = f.read()
    out = (
        tpl.replace("{{TOTAL}}", str(total))
        .replace("{{REPOS}}", str(repos))
        .replace("{{OFFICIAL}}", str(official))
        .replace("{{COMMUNITY}}", str(total - official))
        .replace("{{UPDATED}}", updated)
        .replace("{{CATCOUNT}}", str(len(order)))
        .replace("{{TOC}}", toc)
        .replace("{{RECENT}}", "\n".join(recent_lines))
        .replace("{{SECTIONS}}", "\n\n".join(sections))
    )
    cats = {"categories": [{"name": c, "count": counts[c]} for c in order]}
    return out, json.dumps(cats, ensure_ascii=False, indent=2) + "\n"


def _days(a, b):
    from datetime import date
    ya, ma, da = map(int, a.split("-"))
    yb, mb, db = map(int, b.split("-"))
    return (date(ya, ma, da) - date(yb, mb, db)).days


def main():
    check = "--check" in sys.argv
    with open(SKILLS, encoding="utf-8") as f:
        data = json.load(f)
    readme, cats = build(data)
    if check:
        ok = True
        for path, want in ((README, readme), (CATEGORIES, cats)):
            have = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
            if have != want:
                print(f"OUT OF SYNC: {os.path.relpath(path, ROOT)} (run python3 scripts/generate_readme.py)")
                ok = False
        if ok:
            print("README.md and categories.json are in sync with skills.json")
        sys.exit(0 if ok else 1)
    with open(README, "w", encoding="utf-8") as f:
        f.write(readme)
    with open(CATEGORIES, "w", encoding="utf-8") as f:
        f.write(cats)
    print(f"Wrote README.md with {len(data['skills'])} skills")


if __name__ == "__main__":
    main()
