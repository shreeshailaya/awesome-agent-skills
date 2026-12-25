#!/usr/bin/env python3
"""Discover candidate agent skills published or updated since a date.

This script only proposes candidates for human (or agent) review. It never edits skills.json.

Usage:
  python3 scripts/discover.py --since 2026-12-18
  python3 scripts/discover.py --since 2026-12-18 --out candidates.md --min-stars 50

Requires the GitHub CLI (gh) to be authenticated. Uses repository search
(created or pushed since the date) and then checks each repository tree for SKILL.md files.
"""
import argparse
import base64
import datetime as dt
import json
import os
import re
import subprocess
import sys
import threading
import time
import urllib.parse
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

REPO_QUERIES = [
    "topic:agent-skills",
    "topic:claude-skills",
    "topic:claude-code-skills",
    "topic:codex-skills",
    "agent skills",
    "claude skills",
    "SKILL.md",
]

JUNK_PATH = re.compile(r"(^|/)(tests?|testdata|fixtures?|__tests__|examples?|golden|node_modules|legacy)(/|$)", re.I)
SKIP_NAME = re.compile(r"(awesome|registry|marketplace)", re.I)


def gh_json(args):
    p = subprocess.run(["gh", "api"] + args, capture_output=True, text=True)
    if p.returncode != 0:
        sys.stderr.write(p.stderr)
        return None
    return json.loads(p.stdout) if p.stdout.strip() else None


def search_repos(query, since, field, limit_pages=3):
    found = {}
    for page in range(1, limit_pages + 1):
        q = f"{query} {field}:>={since} fork:false"
        data = gh_json(["-X", "GET", "search/repositories", "-f", f"q={q}", "-f", "sort=stars",
                        "-f", "order=desc", "-f", "per_page=100", "-f", f"page={page}"])
        time.sleep(2.2)  # search API: 30 requests/minute
        if not data:
            break
        items = data.get("items", [])
        for it in items:
            found[it["full_name"]] = it
        if len(items) < 100:
            break
    return found


def frontmatter(text):
    m = re.match(r"^\ufeff?---\s*\n(.*?)\n---", text, re.S)
    if not m:
        return {}
    fm = {}
    lines = m.group(1).split("\n")
    i = 0
    while i < len(lines):
        mm = re.match(r"^([A-Za-z_-]+):\s*(.*)$", lines[i])
        if mm:
            k, v = mm.group(1), mm.group(2).strip()
            if v in ("|", ">", "|-", ">-", ""):
                block = []
                j = i + 1
                while j < len(lines) and (lines[j].startswith((" ", "\t")) or not lines[j].strip()):
                    block.append(lines[j].strip())
                    j += 1
                v = " ".join(b for b in block if b)
                i = j - 1
            if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
                v = v[1:-1]
            fm[k] = v
        i += 1
    return fm


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    default_since = (dt.date.today() - dt.timedelta(days=7)).isoformat()
    ap.add_argument("--since", default=default_since, help="YYYY-MM-DD (default: 7 days ago)")
    ap.add_argument("--min-stars", type=int, default=20, help="minimum repository stars (default: 20)")
    ap.add_argument("--max-repos", type=int, default=150, help="maximum repositories to inspect (default: 150)")
    ap.add_argument("--max-skills-per-repo", type=int, default=15, help="cap candidates per repository (default: 15)")
    ap.add_argument("--workers", type=int, default=6, help="parallel GitHub requests (default: 6)")
    ap.add_argument("--out", default="candidates.md", help="markdown report path (a .json file with the same name is written too)")
    args = ap.parse_args()
    dt.date.fromisoformat(args.since)

    with open(os.path.join(ROOT, "skills.json"), encoding="utf-8") as f:
        index = json.load(f)
    known_paths = {(s["repo"].lower(), s["path"]) for s in index["skills"]}
    known_repos = {s["repo"].lower() for s in index["skills"]}

    repos = {}
    for q in REPO_QUERIES:
        for field in ("created", "pushed"):
            for name, it in search_repos(q, args.since, field).items():
                repos[name] = it
    ranked = sorted(repos.values(), key=lambda r: -r["stargazers_count"])
    ranked = [r for r in ranked if r["stargazers_count"] >= args.min_stars and not r.get("archived")]
    ranked = ranked[: args.max_repos]
    print(f"Inspecting {len(ranked)} repositories created or pushed since {args.since}", file=sys.stderr)

    known_names = {(s["repo"].lower(), s["name"].lower()) for s in index["skills"]}
    lock = threading.Lock()
    done = [0]

    def inspect(r):
        full = r["full_name"]
        branch = r.get("default_branch") or "main"
        out = []
        tree = gh_json([f"repos/{full}/git/trees/{branch}?recursive=1"])
        if tree:
            paths = [t["path"] for t in tree.get("tree", [])
                     if t["type"] == "blob" and (t["path"] == "SKILL.md" or t["path"].endswith("/SKILL.md"))]
            paths = [p for p in paths if not JUNK_PATH.search(p) and (full.lower(), p) not in known_paths]
            if paths and (len(paths) > 300 or SKIP_NAME.search(full.split("/")[1])):
                out.append({
                    "repo": full, "path": None, "name": None, "stars": r["stargazers_count"],
                    "repo_created": r["created_at"][:10], "skill_count_in_repo": len(paths),
                    "description": f"Large collection or list with {len(paths)} uncataloged SKILL.md files; review manually.",
                    "url": r["html_url"], "known_repo": full.lower() in known_repos, "note": "collection",
                })
            elif paths:
                seen_names = set()
                kept = 0
                for p in sorted(paths, key=lambda p: (p.count("/"), len(p))):
                    if kept >= args.max_skills_per_repo:
                        break
                    blob = gh_json([f"repos/{full}/contents/{urllib.parse.quote(p)}?ref={branch}"])
                    if not blob or "content" not in blob:
                        continue
                    try:
                        text = base64.b64decode(blob["content"]).decode("utf-8", "replace")
                    except Exception:
                        continue
                    fm = frontmatter(text)
                    name, desc = fm.get("name", ""), fm.get("description", "")
                    if not name or not desc or name.lower() in seen_names:
                        continue
                    seen_names.add(name.lower())
                    # Same skill bundled again for another agent (e.g. .pi/, .dsh/, cli/assets/).
                    if (full.lower(), name.lower()) in known_names:
                        continue
                    kept += 1
                    folder = p[: -len("SKILL.md")].rstrip("/")
                    out.append({
                        "repo": full, "path": p, "name": name, "stars": r["stargazers_count"],
                        "repo_created": r["created_at"][:10],
                        "description": " ".join(desc.split())[:300],
                        "url": f"https://github.com/{full}/tree/{branch}/{folder}" if folder else f"https://github.com/{full}/blob/{branch}/SKILL.md",
                        "known_repo": full.lower() in known_repos,
                        "note": "new skill in listed repo" if full.lower() in known_repos else "",
                    })
        with lock:
            done[0] += 1
            print(f"  [{done[0]}/{len(ranked)}] {full}: {len(out)} candidate(s)", file=sys.stderr)
        return out

    candidates = []
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        for out in pool.map(inspect, ranked):
            candidates.extend(out)

    candidates.sort(key=lambda c: -c["stars"])
    out = args.out
    base = out[:-3] if out.endswith(".md") else out
    with open(base + ".json", "w", encoding="utf-8") as f:
        json.dump({"since": args.since, "generated": dt.date.today().isoformat(), "candidates": candidates}, f,
                  ensure_ascii=False, indent=2)
    lines = [
        f"# Candidate agent skills since {args.since}",
        "",
        f"{len(candidates)} candidates. Review each one, then add accepted entries to skills.json and run the README generator.",
        "",
        "| Skill | Description | Source | Stars | Repo created | New repo | Note |",
        "| --- | --- | --- | ---: | --- | :---: | --- |",
    ]
    for c in candidates:
        label = c["name"] or "(collection)"
        desc = c["description"].replace("|", "\\|")
        lines.append(f"| [{label}]({c['url']}) | {desc} | {c['repo']} | {c['stars']} | {c['repo_created']} | {'no' if c['known_repo'] else 'yes'} | {c.get('note', '')} |")
    with open(base + ".md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"Wrote {base}.md and {base}.json with {len(candidates)} candidates")


if __name__ == "__main__":
    main()
