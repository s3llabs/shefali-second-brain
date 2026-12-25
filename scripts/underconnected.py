#!/usr/bin/env python3
"""
underconnected.py — Surface notes that exist but aren't being cited or connected.

"What am I not thinking about?" — finds vault dark matter:
notes with high intrinsic value that nothing else references.

stdlib only. Outputs JSON + markdown report.

Usage:
  python3 scripts/underconnected.py --vault /path/to/vault
  python3 scripts/underconnected.py --vault . --top 15 --write
"""

import argparse
import datetime
import json
import os
import re
import sys

SCAN_FOLDERS = [
    "00-inbox",
    "01-daily",
    "02-personal/writing",
    "02-personal/braindumps",
    "03-professional",
    "04-projects",
    "05-knowledge",
]

SKIP_DIRS = {".git", ".obsidian", "node_modules", ".trash", ".claude", "scripts", "docs"}

# Private zones — still scanned for underconnectedness but not surfaced in public output
PRIVATE_FOLDERS = {
    "03-professional/coaching",
    "02-personal/health",
    "04-projects/manava/engagements",
}

# Notes that are intentionally standalone (don't penalise)
EXEMPT_PATTERNS = [
    r"\.gitkeep$",
    r"README\.md$",
    r"PROJECT-OVERVIEW\.md$",
    r"CLAUDE\.md$",
    r"COGNITIVE-STAGE\.md$",
    r"PATTERN-CANDIDATES",
    r"\.transcript-ingest-state\.json$",
]

# Signals of high intrinsic value
VALUE_SIGNALS = [
    r"\bI realized\b",
    r"\bI learned\b",
    r"\bkey insight\b",
    r"\bimportant:\s",
    r"\bpattern:\s",
    r"\bI wonder\b",
    r"\bopen question\b",
    r"\bHUMAN\b",
    r"\bcoachee\b",
    r"\bmanava\b",
    r"\bworkshop\b",
    r"\bframework\b",
]


def all_links(content):
    """Extract all wikilink and markdown link targets from content."""
    links = set()
    # wikilinks: [[target]]
    for m in re.finditer(r"\[\[([^\]|]+)(?:\|[^\]]*)?\]\]", content):
        links.add(m.group(1).strip().lower())
    # markdown links: [text](path.md)
    for m in re.finditer(r"\]\(([^)]+\.md)\)", content):
        links.add(m.group(1).strip().lower())
    return links


def is_exempt(rel_path):
    for pattern in EXEMPT_PATTERNS:
        if re.search(pattern, rel_path, re.IGNORECASE):
            return True
    return False


def is_private(rel_path):
    return any(rel_path.startswith(pf) for pf in PRIVATE_FOLDERS)


def index_vault(vault):
    """Return {rel_path: {content, links_out, word_count, value_score}}.
    Deduplicates by source_id frontmatter — keeps earliest (base) file per ID.
    """
    docs = {}
    seen_source_ids = {}  # source_id -> rel_path of first-seen file
    source_id_re = re.compile(r"^source_id:\s*(.+)$", re.MULTILINE)

    for folder in SCAN_FOLDERS:
        fp = os.path.join(vault, folder)
        if not os.path.isdir(fp):
            continue
        for root, dirs, files in os.walk(fp):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            # sort: shorter names first so base file wins over -2, -3 duplicates
            for fname in sorted(files, key=lambda f: (len(f), f)):
                if not fname.endswith(".md"):
                    continue
                path = os.path.join(root, fname)
                rel = os.path.relpath(path, vault)
                if is_exempt(rel):
                    continue
                try:
                    with open(path, encoding="utf-8", errors="ignore") as f:
                        content = f.read()
                except OSError:
                    continue

                sid_m = source_id_re.search(content[:300])
                if sid_m:
                    sid = sid_m.group(1).strip()
                    if sid in seen_source_ids:
                        continue
                    seen_source_ids[sid] = rel

                # strip frontmatter for excerpt/word count
                body = content
                if content.startswith("---"):
                    end = content.find("\n---", 3)
                    if end != -1:
                        body = content[end + 4:].lstrip("\n")

                links = all_links(content)
                words = len(re.findall(r"\b\w+\b", body))
                value = sum(1 for pat in VALUE_SIGNALS if re.search(pat, body, re.IGNORECASE))
                title_m = re.search(r"^#\s+(.+)$", body, re.MULTILINE)
                title = title_m.group(1).strip() if title_m else fname.replace(".md", "").replace("-", " ")

                docs[rel] = {
                    "title": title,
                    "content": body[:500],  # excerpt only
                    "links_out": links,
                    "word_count": words,
                    "value_score": value,
                    "private": is_private(rel),
                }
    return docs


def compute_inbound(docs):
    """Compute inbound link count for each doc."""
    inbound = {path: 0 for path in docs}
    all_paths_lower = {path.lower(): path for path in docs}
    all_names_lower = {os.path.splitext(os.path.basename(p))[0].lower(): p for p in docs}

    for doc_path, doc in docs.items():
        for link in doc["links_out"]:
            # try exact path match
            target = all_paths_lower.get(link.lower())
            if target and target in inbound:
                inbound[target] += 1
                continue
            # try basename match
            link_base = os.path.splitext(os.path.basename(link))[0].lower()
            target = all_names_lower.get(link_base)
            if target and target in inbound:
                inbound[target] += 1

    return inbound


def find_underconnected(docs, inbound, top_n, include_private):
    candidates = []
    for path, doc in docs.items():
        if doc["private"] and not include_private:
            continue
        ic = inbound.get(path, 0)
        wc = doc["word_count"]
        vs = doc["value_score"]

        # only interesting if it has some content
        if wc < 50:
            continue

        # score: high value + low inbound links = underconnected
        # penalty for being recent (might just be new)
        underconnected_score = (vs * 2) + (wc / 100) - (ic * 3)
        if underconnected_score <= 0:
            continue

        candidates.append({
            "path": path,
            "title": doc["title"],
            "inbound_links": ic,
            "word_count": wc,
            "value_score": vs,
            "underconnected_score": round(underconnected_score, 2),
            "excerpt": doc["content"][:200].replace("\n", " ").strip(),
            "private": doc["private"],
        })

    candidates.sort(key=lambda x: -x["underconnected_score"])
    return candidates[:top_n]


def render_report(candidates, include_private):
    today = datetime.date.today().isoformat()
    lines = [
        f"# Underconnected Notes — {today}",
        "",
        "Notes with high intrinsic value that nothing else references.",
        "These are your vault's dark matter — thoughts worth reconnecting.",
        "",
    ]

    public = [c for c in candidates if not c["private"]]
    private = [c for c in candidates if c["private"]] if include_private else []

    if public:
        lines.append("## Notes worth reconnecting")
        lines.append("")
        for c in public:
            lines.append(f"### {c['title']}")
            lines.append(f"`{c['path']}` · {c['inbound_links']} inbound links · {c['word_count']} words")
            lines.append("")
            lines.append(f"> {c['excerpt']}…")
            lines.append("")
            lines.append("**What could this connect to?** (complete manually or ask Duet)")
            lines.append("")

    if private:
        lines.append("## Private zone — underconnected")
        for c in private:
            lines.append(f"- `{c['path']}` ({c['word_count']} words)")
        lines.append("")

    if not public and not private:
        lines.append("_Everything appears well-connected. Good vault hygiene._")
        lines.append("")

    lines += ["---", ""]
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Find underconnected vault notes.")
    ap.add_argument("--vault", default=os.environ.get("VAULT_ROOT", "."))
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--include-private", action="store_true")
    ap.add_argument("--write", action="store_true", help="write to 01-daily/briefs/")
    ap.add_argument("--json-only", action="store_true")
    args = ap.parse_args(argv)

    vault = os.path.abspath(args.vault)
    if not os.path.isdir(vault):
        print(json.dumps({"error": f"vault not found: {vault}"}))
        return 2

    docs = index_vault(vault)
    inbound = compute_inbound(docs)
    candidates = find_underconnected(docs, inbound, args.top, args.include_private)

    if args.json_only:
        print(json.dumps(candidates, indent=2))
        return 0

    report = render_report(candidates, args.include_private)
    print(report)

    if args.write and candidates:
        briefs_dir = os.path.join(vault, "01-daily/briefs")
        os.makedirs(briefs_dir, exist_ok=True)
        today = datetime.date.today().isoformat()
        path = os.path.join(briefs_dir, f"underconnected-{today}.md")
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(report)
        print(f"\n_Report: {os.path.relpath(path, vault)}_", file=sys.stderr)

    return 0


if __name__ == "__main__":
    sys.exit(main())
