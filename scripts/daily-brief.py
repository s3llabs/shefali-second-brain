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


def _parse_frontmatter_brief(text):
    fm = {}
    if not text.startswith("---"):
        return fm, text
    end = text.find("\n---", 3)
    if end == -1:
        return fm, text
    block = text[3:end].strip()
    body = text[end + 4:].lstrip("\n")
    for line in block.splitlines():
        m = re.match(r"^(\w[\w_-]*):\s*(.+)$", line)
        if m:
            fm[m.group(1)] = m.group(2).strip().strip('"')
    return fm, body


def _extract_title_brief(fm, body, fname):
    if "title" in fm:
        return fm["title"]
    m = re.search(r"^#\s+(.+)$", body, re.MULTILINE)
    if m:
        return m.group(1).strip()
    # use first non-empty, non-frontmatter line
    for line in body.splitlines():
        line = line.strip()
        if line and not line.startswith("#") and len(line) > 15:
            return line[:80]
    return os.path.splitext(fname)[0].replace("-", " ")


def recent_files(vault, days=1, folders=None):
    """Return files captured within the last N days (uses source_timestamp when available)."""
    cutoff = datetime.datetime.now() - datetime.timedelta(days=days)
    seen_source_ids = set()
    source_id_re = re.compile(r"^source_id:\s*(.+)$", re.MULTILINE)
    found = []
    for root, dirs, files in os.walk(vault):
        rel_root = os.path.relpath(root, vault)
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
        if folders and not any(rel_root.startswith(f) for f in folders):
            continue
        for fname in sorted(files, key=lambda f: (len(f), f)):
            if not fname.endswith(".md"):
                continue
            path = os.path.join(root, fname)
            try:
                with open(path, encoding="utf-8", errors="ignore") as f:
                    raw = f.read(2000)
                sid_m = source_id_re.search(raw[:300])
                if sid_m:
                    sid = sid_m.group(1).strip()
                    if sid in seen_source_ids:
                        continue
                    seen_source_ids.add(sid)
                fm, body = _parse_frontmatter_brief(raw)
                # prefer source_timestamp over mtime
                ts_str = fm.get("source_timestamp", "")
                if ts_str:
                    try:
                        ts = datetime.datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
                        ts = ts.replace(tzinfo=None)  # strip tz for comparison
                    except ValueError:
                        ts = datetime.datetime.fromtimestamp(os.path.getmtime(path))
                else:
                    ts = datetime.datetime.fromtimestamp(os.path.getmtime(path))
                if ts >= cutoff and fm.get("source") == "transcript-ingest":
                    title = _extract_title_brief(fm, body, fname)
                    found.append({
                        "path": os.path.relpath(path, vault),
                        "ts": ts,
                        "display_date": ts.strftime("%b %-d"),
                        "title": title,
                    })
            except OSError:
                pass
    found.sort(key=lambda x: x["ts"], reverse=True)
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
    """Find non-triage notes with open work markers."""
    open_threads = []
    patterns = [r"\bTODO\b", r"\bOPEN\b", r"\bfollow.?up\b", r"\bnext step\b", r"\bpending\b"]
    combined = "|".join(patterns)
    for folder in ["04-projects", "03-professional"]:
        folder_path = os.path.join(vault, folder)
        if not os.path.isdir(folder_path):
            continue
        for root, dirs, files in os.walk(folder_path):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            for fname in files:
                if not fname.endswith(".md"):
                    continue
                path = os.path.join(root, fname)
                rel = os.path.relpath(path, vault)
                if "transcripts-to-triage" in rel:
                    continue
                try:
                    with open(path, encoding="utf-8", errors="ignore") as f:
                        content = f.read(3000)
                    if re.search(combined, content, re.IGNORECASE):
                        fm, body = _parse_frontmatter_brief(content)
                        m = re.search(r"^#\s+(.+)$", body, re.MULTILINE)
                        title = m.group(1).strip() if m else _extract_title_brief(fm, body, fname)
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

    # ── recent captures (last 3 days; expand to 7 if nothing found) ───────────
    for window in (3, 7):
        recent = recent_files(vault, days=window, folders=[
            "01-daily/journal",
            "02-personal/writing",
            "03-professional/meetings",
            "04-projects",
        ])
        if recent:
            break
    if recent:
        label = "From yesterday" if window <= 3 else "Recent captures"
        sections.append(f"## {label}")
        for f in recent[:6]:
            sections.append(f"- **{f['title'][:70]}** _{f['display_date']}_ `{f['path']}`")
        sections.append("")

    # ── open threads ────────────────────────────────────────────────────────
    threads = find_open_threads(vault)
    if threads:
        sections.append("## Open threads")
        for t in threads:
            sections.append(f"- **{t['title']}** `{t['path']}`")
        sections.append("")

    # ── inbox ────────────────────────────────────────────────────────────────
    triage = count_triage(vault)
    inbox = count_inbox(vault)
    inbox_lines = []
    if 0 < triage <= 20:
        inbox_lines.append(f"- {triage} transcript(s) to triage `00-inbox/transcripts-to-triage/`")
    elif triage > 20:
        inbox_lines.append(f"- {triage} transcripts in triage — run `/harvest` to route")
    if inbox > 0:
        inbox_lines.append(f"- {inbox} item(s) in `00-inbox/`")
    if inbox_lines:
        sections.append("## Inbox")
        sections.extend(inbox_lines)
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
