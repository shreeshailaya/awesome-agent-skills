#!/usr/bin/env python3
"""Validate skills.json, the root SKILL.md files, and that README.md is in sync.

Usage: python3 scripts/validate.py
"""
import datetime as dt
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
errors = []


def err(msg):
    errors.append(msg)


def is_date(s):
    try:
        dt.date.fromisoformat(s)
        return True
    except Exception:
        return False


def frontmatter(text):
    m = re.match(r"^\ufeff?---\s*\n(.*?)\n---", text, re.S)
    if not m:
        return {}
    fm = {}
    for line in m.group(1).split("\n"):
        mm = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if mm:
            fm[mm.group(1)] = mm.group(2).strip().strip("\"'")
    return fm


def main():
    with open(os.path.join(ROOT, "skills.json"), encoding="utf-8") as f:
        data = json.load(f)
    for key in ("name", "generated", "count", "categories", "skills"):
        if key not in data:
            err(f"skills.json missing top-level field {key}")
    skills = data.get("skills", [])
    if data.get("count") != len(skills):
        err(f"count {data.get('count')} != number of skills {len(skills)}")
    if not is_date(data.get("generated", "")):
        err("generated is not a YYYY-MM-DD date")

    required = {
        "name": str, "description": str, "category": str, "repo": str, "path": str,
        "url": str, "raw_url": str, "stars": int, "official": bool, "agents": list,
        "added": str,
    }
    seen = set()
    cats = {}
    for i, s in enumerate(skills):
        where = f"skills[{i}] ({s.get('repo')}:{s.get('path')})"
        for k, t in required.items():
            if k not in s:
                err(f"{where}: missing {k}")
            elif not isinstance(s[k], t) or (t is int and isinstance(s[k], bool)):
                err(f"{where}: {k} should be {t.__name__}")
        for k in ("name", "description", "category"):
            if isinstance(s.get(k), str) and not s[k].strip():
                err(f"{where}: {k} is empty")
        if not re.match(r"^[\w.-]+/[\w.-]+$", s.get("repo", "")):
            err(f"{where}: repo must be owner/name")
        if not str(s.get("path", "")).endswith("SKILL.md"):
            err(f"{where}: path must end with SKILL.md")
        if not str(s.get("url", "")).startswith("https://github.com/"):
            err(f"{where}: url must be a github.com link")
        if s.get("stars", 0) < 0:
            err(f"{where}: negative stars")
        for k in ("added", "last_updated", "repo_created"):
            if s.get(k) is not None and not is_date(s[k]):
                err(f"{where}: {k} is not a YYYY-MM-DD date")
        key = (s.get("repo", "").lower(), s.get("path"))
        if key in seen:
            err(f"{where}: duplicate entry")
        seen.add(key)
        cats[s.get("category")] = cats.get(s.get("category"), 0) + 1

    declared = {c["name"]: c["count"] for c in data.get("categories", [])}
    if declared != cats:
        err("categories in skills.json do not match the skills")
    cat_path = os.path.join(ROOT, "categories.json")
    if os.path.exists(cat_path):
        with open(cat_path, encoding="utf-8") as f:
            cj = {c["name"]: c["count"] for c in json.load(f).get("categories", [])}
        if cj != cats:
            err("categories.json does not match skills.json")

    # Root skill files
    root_skill = os.path.join(ROOT, "SKILL.md")
    copy_skill = os.path.join(ROOT, "skills", "find-skill", "SKILL.md")
    if not os.path.exists(root_skill):
        err("SKILL.md missing at repo root")
    else:
        a = open(root_skill, encoding="utf-8").read()
        fm = frontmatter(a)
        if not fm.get("name") or not fm.get("description"):
            err("SKILL.md needs name and description frontmatter")
        if not re.match(r"^[a-z0-9-]{1,64}$", fm.get("name", "")):
            err("SKILL.md name must be lowercase letters, digits and hyphens")
        if os.path.exists(copy_skill):
            if open(copy_skill, encoding="utf-8").read() != a:
                err("skills/find-skill/SKILL.md differs from root SKILL.md")
        else:
            err("skills/find-skill/SKILL.md missing")

    # README in sync
    p = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "generate_readme.py"), "--check"],
                       capture_output=True, text=True)
    if p.returncode != 0:
        err((p.stdout + p.stderr).strip() or "README check failed")

    if errors:
        print("Validation failed:")
        for e in errors:
            print(" -", e)
        sys.exit(1)
    print(f"OK: {len(skills)} skills in {len(cats)} categories; README in sync")


if __name__ == "__main__":
    main()
