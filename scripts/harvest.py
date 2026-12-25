#!/usr/bin/env python3
"""
harvest.py — Weekly signal extraction from raw captures.

stdlib only. Scans recent captures, extracts key insights/decisions/questions,
groups by theme, proposes consolidation moves. Writes harvest report.

Usage:
  python3 scripts/harvest.py --vault /path/to/vault --days 7
  python3 scripts/harvest.py --vault . --write
"""

import argparse
import datetime
import json
import os
import re
import subprocess
import sys

PATTERN_SCRIPT = os.path.join(os.path.dirname(__file__), "pattern-emergence.py")

SCAN_FOLDERS = [
    "00-inbox",
    "01-daily/journal",
    "02-personal/braindumps",
    "02-personal/writing",
    "03-professional/braindumps",
    "03-professional/meetings",
    "04-projects",
]

SKIP_DIRS = {".git", ".obsidian", "node_modules", ".trash", ".claude", "scripts"}

# Phrases that signal actionable content
DECISION_PATTERNS = [
    r"\b(decided?|decision|chose|choice)\b",
    r"\bcommit(ted|ment)?\b",
    r"\baction:?\s",
    r"\bnext step:?\b",
    r"\bfollow.?up:?\b",
    r"\bdeadline\b",
    r"\bby\s+(monday|tuesday|wednesday|thursday|friday|next week|end of week)\b",
]

INSIGHT_PATTERNS = [
    r"\brealized?\b",
    r"\blearned?\b",
    r"\bkey insight\b",
    r"\bimportant:\s",
    r"\bthe thing is\b",
    r"\bwhat I('m)? (thinking|seeing|noticing)\b",
    r"\bpattern:\s",
    r"\bI('ve)? been thinking\b",
]

QUESTION_PATTERNS = [
    r"\bI wonder\b",
    r"\bopen question\b",
    r"\bstill figuring out\b",
    r"\bunresolved\b",
    r"\bhow do I\b",
    r"\bwhat should I\b",
]

# Project routing map
PROJECT_ROUTES = {
    "manava": "04-projects/manava/braindumps",
    "mānava": "04-projects/manava/braindumps",
    "human framework": "05-knowledge/frameworks/human",
    "trust app": "04-projects/trust-app/braindumps",
    "cca-f": "04-projects/cca-f-cohort/braindumps",
    "linkedin": "02-personal/writing",
    "pattern": "05-knowledge/patterns",
}


def recent_files(vault, days, folders=None):
    cutoff = datetime.datetime.now() - datetime.timedelta(days=days)
    seen_source_ids = set()
    source_id_re = re.compile(r"^source_id:\s*(.+)$", re.MULTILINE)
    found = []
    for folder in (folders or SCAN_FOLDERS):
        fp = os.path.join(vault, folder)
        if not os.path.isdir(fp):
            continue
        for root, dirs, files in os.walk(fp):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            # shorter names first so base file wins over -2/-3 duplicates
            for fname in sorted(files, key=lambda f: (len(f), f)):
                if not fname.endswith(".md"):
                    continue
                path = os.path.join(root, fname)
                try:
                    mtime = datetime.datetime.fromtimestamp(os.path.getmtime(path))
                    if mtime >= cutoff:
                        with open(path, encoding="utf-8", errors="ignore") as f:
                            content = f.read()
                        sid_m = source_id_re.search(content[:300])
                        if sid_m:
                            sid = sid_m.group(1).strip()
                            if sid in seen_source_ids:
                                continue
                            seen_source_ids.add(sid)
                        found.append({
                            "path": os.path.relpath(path, vault),
                            "mtime": mtime,
                            "content": content,
                        })
                except OSError:
                    pass
    found.sort(key=lambda x: x["mtime"], reverse=True)
    return found


def extract_bullets(content, patterns, label, max_per_file=3):
    """Extract lines matching any of the patterns."""
    text = re.sub(r"---.*?---", "", content, flags=re.DOTALL)  # strip frontmatter
    hits = []
    for line in text.splitlines():
        line = line.strip()
        if len(line) < 10 or line.startswith("#") or line.startswith("```"):
            continue
        for pat in patterns:
            if re.search(pat, line, re.IGNORECASE):
                clean = re.sub(r"^[-*•]\s*", "", line).strip()
                if clean:
                    hits.append(clean[:200])
                break
    return hits[:max_per_file]


def suggest_route(content):
    """Suggest vault destination based on content keywords."""
    cl = content.lower()
    for keyword, path in PROJECT_ROUTES.items():
        if keyword in cl:
            return path
    return None


def run_patterns(vault, days):
    try:
        result = subprocess.run(
            [sys.executable, PATTERN_SCRIPT, "--vault", vault, "--days", str(days), "--top", "10"],
            capture_output=True, text=True, timeout=30,
        )
        if result.returncode == 0:
            return json.loads(result.stdout).get("candidates", [])
    except (subprocess.TimeoutExpired, json.JSONDecodeError, FileNotFoundError):
        pass
    return []


def build_harvest(vault, days):
    files = recent_files(vault, days)
    if not files:
        return {"files": 0, "decisions": [], "insights": [], "questions": [], "routing": [], "patterns": []}

    decisions = []
    insights = []
    questions = []
    routing_suggestions = []

    # files in triage are prime harvest targets
    triage_files = [f for f in files if "transcripts-to-triage" in f["path"]]
    non_triage = [f for f in files if "transcripts-to-triage" not in f["path"]]

    for f in non_triage[:30]:  # cap processing
        d = extract_bullets(f["content"], DECISION_PATTERNS, "decision")
        i = extract_bullets(f["content"], INSIGHT_PATTERNS, "insight")
        q = extract_bullets(f["content"], QUESTION_PATTERNS, "question")
        for item in d:
            decisions.append({"text": item, "source": f["path"]})
        for item in i:
            insights.append({"text": item, "source": f["path"]})
        for item in q:
            questions.append({"text": item, "source": f["path"]})

        route = suggest_route(f["content"])
        if route and "braindumps" in route:
            routing_suggestions.append({
                "source": f["path"],
                "suggested_route": route,
            })

    # triage items get routing suggestions
    for f in triage_files[:20]:
        route = suggest_route(f["content"])
        routing_suggestions.append({
            "source": f["path"],
            "suggested_route": route or "00-inbox",  # leave in inbox if no match
        })

    patterns = run_patterns(vault, days)

    return {
        "files_scanned": len(files),
        "triage_count": len(triage_files),
        "decisions": decisions[:10],
        "insights": insights[:10],
        "questions": questions[:8],
        "routing_suggestions": routing_suggestions[:15],
        "pattern_candidates": patterns[:8],
        "scan_date": datetime.date.today().isoformat(),
        "scan_days": days,
    }


def render_report(harvest):
    today = harvest["scan_date"]
    lines = [
        f"# Harvest Report — {today}",
        "",
        f"**{harvest['files_scanned']} files scanned** · {harvest['triage_count']} in triage · {harvest['scan_days']}-day window",
        "",
    ]

    if harvest["decisions"]:
        lines.append("## Decisions + commitments")
        for d in harvest["decisions"]:
            lines.append(f"- {d['text']}")
            lines.append(f"  _source: `{d['source']}`_")
        lines.append("")

    if harvest["insights"]:
        lines.append("## Key insights")
        for i in harvest["insights"]:
            lines.append(f"- {i['text']}")
            lines.append(f"  _source: `{i['source']}`_")
        lines.append("")

    if harvest["questions"]:
        lines.append("## Open questions")
        for q in harvest["questions"]:
            lines.append(f"- {q['text']}")
            lines.append(f"  _source: `{q['source']}`_")
        lines.append("")

    if harvest["routing_suggestions"]:
        lines.append("## Routing suggestions")
        lines.append("_Review and move manually, or confirm:_")
        for r in harvest["routing_suggestions"]:
            lines.append(f"- `{r['source']}` → `{r['suggested_route']}`")
        lines.append("")

    if harvest["pattern_candidates"]:
        lines.append("## Emerging patterns")
        lines.append("_Terms appearing 3+ times — may be new named frames:_")
        for p in harvest["pattern_candidates"]:
            lines.append(f"- `{p['term']}` (×{p['count']})")
        lines.append("")

    lines += [
        "---",
        "_To consolidate: move routed files, promote patterns, file insights into 05-knowledge/._",
        "",
    ]
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Weekly harvest — extract signal from raw captures.")
    ap.add_argument("--vault", default=os.environ.get("VAULT_ROOT", "."))
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--write", action="store_true", help="write report to 01-daily/briefs/")
    args = ap.parse_args(argv)

    vault = os.path.abspath(args.vault)
    if not os.path.isdir(vault):
        print(json.dumps({"error": f"vault not found: {vault}"}))
        return 2

    harvest = build_harvest(vault, args.days)
    report = render_report(harvest)
    print(report)

    if args.write:
        briefs_dir = os.path.join(vault, "01-daily/briefs")
        os.makedirs(briefs_dir, exist_ok=True)
        path = os.path.join(briefs_dir, f"harvest-{harvest['scan_date']}.md")
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(report)
        print(f"\n_Harvest report: {os.path.relpath(path, vault)}_", file=sys.stderr)

    return 0


if __name__ == "__main__":
    sys.exit(main())
