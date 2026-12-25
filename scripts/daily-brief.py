#!/usr/bin/env python3
"""
daily-brief.py — Generate Shefali's morning brief from vault state.

stdlib only. Outputs a markdown brief to stdout.
Called by Duet at morning push time.

Usage:
  python3 scripts/daily-brief.py --vault /path/to/vault
  python3 scripts/daily-brief.py --vault . --date 2026-12-25
"""

import argparse
import datetime
import json
import os
import re
import subprocess
import sys

VAULT_SEARCH = os.path.join(os.path.dirname(__file__), "vault-search.py")

SKIP_DIRS = {".git", ".obsidian", "node_modules", ".trash", ".claude", "scripts", "docs"}


def run_search(vault, query, folder=None, top=5):
    cmd = [sys.executable, VAULT_SEARCH, "--vault", vault, "--query", query, "--top", str(top)]
    if folder:
        cmd += ["--folder", folder]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
        if result.returncode == 0:
            return json.loads(result.stdout)
    except (subprocess.TimeoutExpired, json.JSONDecodeError, FileNotFoundError):
        pass
    return []


def recent_files(vault, days=1, folders=None):
    """Return files modified within the last N days."""
    cutoff = datetime.datetime.now() - datetime.timedelta(days=days)
    found = []
    for root, dirs, files in os.walk(vault):
        rel_root = os.path.relpath(root, vault)
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
        if folders and not any(rel_root.startswith(f) for f in folders):
            continue
        for fname in files:
            if not fname.endswith(".md"):
                continue
            path = os.path.join(root, fname)
            try:
                mtime = datetime.datetime.fromtimestamp(os.path.getmtime(path))
                if mtime >= cutoff:
                    found.append({
                        "path": os.path.relpath(path, vault),
                        "mtime": mtime.strftime("%Y-%m-%d %H:%M"),
                    })
            except OSError:
                pass
    found.sort(key=lambda x: x["mtime"], reverse=True)
    return found


def count_triage(vault):
    triage_dir = os.path.join(vault, "00-inbox/transcripts-to-triage")
    if not os.path.isdir(triage_dir):
        return 0
    return sum(1 for f in os.listdir(triage_dir) if f.endswith(".md"))


def count_inbox(vault):
    inbox_dir = os.path.join(vault, "00-inbox")
    if not os.path.isdir(inbox_dir):
        return 0
    return sum(1 for f in os.listdir(inbox_dir) if f.endswith(".md") and not f.startswith("."))


def load_routine(vault):
    """Load today's expected routine touchpoints."""
    today = datetime.date.today()
    weekday = today.strftime("%A")  # Monday, Tuesday, ...
    routine_file = os.path.join(vault, "02-personal/routines/daily.md")
    if not os.path.isfile(routine_file):
        return []
    with open(routine_file, encoding="utf-8", errors="ignore") as f:
        content = f.read()
    # Find items tagged for today's weekday
    items = []
    for line in content.splitlines():
        if weekday.lower() in line.lower() or "daily" in line.lower():
            line = line.strip("- •*").strip()
            if line and not line.startswith("#"):
                items.append(line)
    return items[:3]


def find_open_threads(vault):
    """Find notes with markers indicating open work."""
    open_threads = []
    patterns = [r"\bTODO\b", r"\bOPEN\b", r"\bfollow.?up\b", r"\bnext step\b", r"\bpending\b"]
    combined = "|".join(patterns)
    for folder in ["04-projects", "03-professional", "00-inbox"]:
        folder_path = os.path.join(vault, folder)
        if not os.path.isdir(folder_path):
            continue
        for root, dirs, files in os.walk(folder_path):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            for fname in files:
                if not fname.endswith(".md"):
                    continue
                path = os.path.join(root, fname)
                try:
                    with open(path, encoding="utf-8", errors="ignore") as f:
                        content = f.read(3000)
                    if re.search(combined, content, re.IGNORECASE):
                        rel = os.path.relpath(path, vault)
                        m = re.search(r"^#\s+(.+)$", content, re.MULTILINE)
                        title = m.group(1) if m else fname.replace(".md", "")
                        open_threads.append({"path": rel, "title": title})
                except OSError:
                    pass
    return open_threads[:5]


def build_brief(vault, brief_date):
    today_str = brief_date.strftime("%A, %B %-d")
    day_of_week = brief_date.strftime("%A")

    sections = []

    # ── header ──────────────────────────────────────────────────────────────
    sections.append(f"# Morning Brief — {today_str}")
    sections.append("")

    # ── yesterday's captures ────────────────────────────────────────────────
    yesterday_files = recent_files(vault, days=1, folders=[
        "00-inbox/transcripts-to-triage",
        "01-daily/journal",
        "02-personal/writing",
        "03-professional",
        "04-projects",
    ])
    if yesterday_files:
        sections.append("## From yesterday")
        for f in yesterday_files[:6]:
            name = os.path.splitext(os.path.basename(f["path"]))[0].replace("-", " ")
            sections.append(f"- `{f['path']}`  _{f['mtime']}_")
        sections.append("")

    # ── open threads ────────────────────────────────────────────────────────
    threads = find_open_threads(vault)
    if threads:
        sections.append("## Open threads")
        for t in threads:
            sections.append(f"- **{t['title']}** `{t['path']}`")
        sections.append("")

    # ── triage count ────────────────────────────────────────────────────────
    triage = count_triage(vault)
    inbox = count_inbox(vault)
    if triage > 0 or inbox > 0:
        sections.append("## Inbox")
        if triage > 0:
            sections.append(f"- {triage} transcript(s) waiting in `00-inbox/transcripts-to-triage/`")
        if inbox > 0:
            sections.append(f"- {inbox} item(s) in `00-inbox/`")
        sections.append("")

    # ── weekly context (Monday / Friday) ─────────────────────────────────────
    if day_of_week == "Monday":
        sections.append("## Week ahead")
        weekly_res = run_search(vault, "this week meeting workshop cohort", top=3)
        if weekly_res:
            for r in weekly_res:
                sections.append(f"- {r['title']} `{r['path']}`")
        else:
            sections.append("- No upcoming items found in vault. Add to `02-personal/routines/weekly.md`.")
        sections.append("")

    if day_of_week == "Friday":
        sections.append("## Week retro prompt")
        sections.append("- What moved forward this week?")
        sections.append("- What didn't ship and why?")
        sections.append("- One thing to carry into next week.")
        sections.append("")

    # ── routine touchpoints ──────────────────────────────────────────────────
    routine = load_routine(vault)
    if routine:
        sections.append("## Today's rhythm")
        for item in routine:
            sections.append(f"- {item}")
        sections.append("")

    # ── footer ──────────────────────────────────────────────────────────────
    sections.append("---")
    sections.append("_Reply: **yes** to acknowledge · **not today** to skip · or redirect with a note._")
    sections.append("")

    return "\n".join(sections)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Generate Shefali's morning brief.")
    ap.add_argument("--vault", default=os.environ.get("VAULT_ROOT", "."))
    ap.add_argument("--date", default=None, help="YYYY-MM-DD (default: today)")
    ap.add_argument("--write", action="store_true", help="write to 01-daily/briefs/ and stdout")
    args = ap.parse_args(argv)

    vault = os.path.abspath(args.vault)
    if not os.path.isdir(vault):
        print(json.dumps({"error": f"vault not found: {vault}"}), file=sys.stderr)
        return 2

    brief_date = (
        datetime.date.fromisoformat(args.date)
        if args.date else datetime.date.today()
    )

    brief = build_brief(vault, brief_date)
    print(brief)

    if args.write:
        briefs_dir = os.path.join(vault, "01-daily/briefs")
        os.makedirs(briefs_dir, exist_ok=True)
        path = os.path.join(briefs_dir, f"{brief_date.isoformat()}.md")
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(brief)
        print(f"\n_Brief written to {os.path.relpath(path, vault)}_", file=sys.stderr)

    return 0


if __name__ == "__main__":
    sys.exit(main())
