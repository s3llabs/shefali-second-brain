#!/usr/bin/env python3
"""
session-logger.py — Write a Duet dialogue session note to 01-daily/journal/.

stdin:   session content (plain text or markdown)
stdout:  JSON {path, written}

Usage:
  echo "Session content..." | python3 session-logger.py --vault /path/to/vault --mode writing-partner
  python3 session-logger.py --vault . --mode time-travel --topics "identity threat, HUMAN"
"""

import argparse
import datetime
import json
import os
import re
import sys

DIALOGUE_MODES = {
    "argue-other-side",
    "HUMAN-interrogator",
    "writing-partner",
    "time-travel",
    "engagement-prep",
    "context-restore",
    "reminiscence",
    "general",
}


def slugify(text, words=5):
    slug = re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")
    return "-".join(slug.split("-")[:words])[:50].strip("-") or "session"


def yaml_safe(text):
    s = str(text) if text is not None else ""
    if any(c in s for c in ':#{}[]|>&!\n"'):
        return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'
    return s or '""'


def unique_path(path):
    if not os.path.exists(path):
        return path
    base, ext = os.path.splitext(path)
    n = 2
    while os.path.exists(f"{base}-{n}{ext}"):
        n += 1
    return f"{base}-{n}{ext}"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Log a Duet dialogue session to journal.")
    ap.add_argument("--vault", default=os.environ.get("VAULT_ROOT", "."))
    ap.add_argument(
        "--mode", default="general",
        choices=sorted(DIALOGUE_MODES),
        help="dialogue mode label",
    )
    ap.add_argument("--topics", default="", help="comma-separated topics (optional)")
    ap.add_argument("--title", default="", help="short session title (optional)")
    args = ap.parse_args(argv)

    vault = os.path.abspath(args.vault)
    if not os.path.isdir(vault):
        print(json.dumps({"error": f"vault not found: {vault}"}))
        return 2

    content = sys.stdin.read().strip()
    if not content:
        print(json.dumps({"error": "no content on stdin"}))
        return 1

    now = datetime.datetime.now(datetime.timezone.utc)
    date_str = now.strftime("%Y-%m-%d")
    ts_str = now.strftime("%Y-%m-%dT%H:%M:%SZ")

    topics = [t.strip() for t in args.topics.split(",") if t.strip()]
    title = args.title or args.mode.replace("-", " ")
    slug = slugify(title)

    fname = f"{date_str}-{slug}-{args.mode}.md"
    journal_dir = os.path.join(vault, "01-daily/journal")
    os.makedirs(journal_dir, exist_ok=True)
    path = unique_path(os.path.join(journal_dir, fname))

    tags = ["#duet-session", f"#{args.mode}"]
    tags_str = "[" + ", ".join(f'"{t}"' for t in tags) + "]"

    lines = [
        "---",
        f"source: duet-session",
        f"dialogue_mode: {args.mode}",
        f"session_timestamp: {ts_str}",
        f"title: {yaml_safe(title)}",
    ]
    if topics:
        lines.append(f"topics: [{', '.join(yaml_safe(t) for t in topics)}]")
    lines += [
        f"tags: {tags_str}",
        "---",
        "",
        f"# {title}",
        "",
        content,
        "",
    ]

    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))

    rel_path = os.path.relpath(path, vault).replace(os.sep, "/")
    print(json.dumps({"path": rel_path, "written": True}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
