#!/usr/bin/env python3
"""
brain-healthcheck.py — Weekly vault health score + Duet-ready report.

Wraps brain-lint.py summary + adds Phase 3/4-specific metrics:
- ingest cursor freshness
- triage item count
- pattern candidates
- people profile staleness

Outputs markdown report suitable for Duet push.

Usage:
  python3 scripts/brain-healthcheck.py --vault /path/to/vault
  python3 scripts/brain-healthcheck.py --vault . --write
"""

import argparse
import datetime
import json
import os
import subprocess
import sys

BRAIN_LINT = os.path.join(os.path.dirname(__file__), "brain-lint.py")
PATTERN_SCRIPT = os.path.join(os.path.dirname(__file__), "pattern-emergence.py")


def run_brain_lint(vault):
    try:
        result = subprocess.run(
            [sys.executable, BRAIN_LINT, "--vault", vault, "summary", "--json"],
            capture_output=True, text=True, timeout=30,
        )
        if result.returncode in (0, 1):
            return json.loads(result.stdout)
    except (subprocess.TimeoutExpired, json.JSONDecodeError, FileNotFoundError):
        pass
    return {}


def ingest_cursor_age(vault):
    state_file = os.path.join(vault, "00-inbox/.transcript-ingest-state.json")
    if not os.path.isfile(state_file):
        return None
    try:
        with open(state_file) as f:
            state = json.load(f)
        last_runs = [
            state.get("wispr_history", {}).get("last_run"),
            state.get("fluidvoice", {}).get("last_run"),
        ]
        last_runs = [r for r in last_runs if r]
        if not last_runs:
            return None
        latest = max(datetime.datetime.fromisoformat(r.replace("Z", "+00:00")) for r in last_runs)
        now = datetime.datetime.now(datetime.timezone.utc)
        return (now - latest).days
    except (json.JSONDecodeError, ValueError, KeyError):
        return None


def triage_count(vault):
    triage_dir = os.path.join(vault, "00-inbox/transcripts-to-triage")
    if not os.path.isdir(triage_dir):
        return 0
    return sum(1 for f in os.listdir(triage_dir) if f.endswith(".md"))


def pattern_candidate_count(vault):
    try:
        result = subprocess.run(
            [sys.executable, PATTERN_SCRIPT, "--vault", vault, "--days", "14", "--top", "5"],
            capture_output=True, text=True, timeout=20,
        )
        if result.returncode == 0:
            return len(json.loads(result.stdout).get("candidates", []))
    except (subprocess.TimeoutExpired, json.JSONDecodeError, FileNotFoundError):
        pass
    return 0


def score_health(lint, ingest_age, triage, patterns):
    """
    0-100 health score. Simple weighted sum.
    """
    score = 100

    # ingest freshness
    if ingest_age is None:
        score -= 20
    elif ingest_age > 7:
        score -= 15
    elif ingest_age > 2:
        score -= 5

    # triage backlog
    if triage > 20:
        score -= 15
    elif triage > 10:
        score -= 7
    elif triage > 5:
        score -= 3

    # orphaned notes
    orphans = lint.get("orphans", {}).get("count", 0)
    if orphans > 10:
        score -= 10
    elif orphans > 5:
        score -= 5

    # inbox age
    inbox_old = lint.get("inbox_age", {}).get("count", 0)
    if inbox_old > 5:
        score -= 10
    elif inbox_old > 2:
        score -= 5

    # pattern candidates are a good signal (not a penalty)
    if patterns >= 3:
        score += 5

    return max(0, min(100, score))


def build_report(vault):
    lint = run_brain_lint(vault)
    ingest_age = ingest_cursor_age(vault)
    triage = triage_count(vault)
    patterns = pattern_candidate_count(vault)
    today = datetime.date.today().isoformat()

    score = score_health(lint, ingest_age, triage, patterns)
    grade = "🟢 Healthy" if score >= 80 else ("🟡 Needs attention" if score >= 60 else "🔴 Action required")

    lines = [
        f"# Brain Healthcheck — {today}",
        "",
        f"**Score: {score}/100 — {grade}**",
        "",
        "## Metrics",
        "",
    ]

    # ingest
    if ingest_age is None:
        lines.append("- **Transcript ingest:** ⚠️ never run — run `./setup.sh`")
    elif ingest_age == 0:
        lines.append("- **Transcript ingest:** ✅ ran today")
    elif ingest_age == 1:
        lines.append("- **Transcript ingest:** ✅ ran yesterday")
    elif ingest_age <= 7:
        lines.append(f"- **Transcript ingest:** 🟡 last ran {ingest_age} days ago")
    else:
        lines.append(f"- **Transcript ingest:** 🔴 last ran {ingest_age} days ago — check launchd")

    # triage
    if triage == 0:
        lines.append("- **Triage inbox:** ✅ clear")
    elif triage <= 5:
        lines.append(f"- **Triage inbox:** 🟡 {triage} items waiting")
    else:
        lines.append(f"- **Triage inbox:** 🔴 {triage} items — harvest or manually route")

    # orphans
    orphans = lint.get("orphans", {}).get("count", 0)
    if orphans <= 2:
        lines.append(f"- **Orphaned notes:** ✅ {orphans}")
    else:
        lines.append(f"- **Orphaned notes:** 🟡 {orphans} — run brain-lint orphans")

    # inbox age
    inbox_old = lint.get("inbox_age", {}).get("count", 0)
    if inbox_old == 0:
        lines.append("- **Inbox age:** ✅ no items > 7 days")
    else:
        lines.append(f"- **Inbox age:** 🟡 {inbox_old} items older than 7 days")

    # pattern candidates
    if patterns > 0:
        lines.append(f"- **Pattern candidates:** 💡 {patterns} emerging terms — run `/harvest` to review")
    else:
        lines.append("- **Pattern candidates:** ✅ none flagged")

    lines += [
        "",
        "## Actions",
        "",
    ]

    if ingest_age and ingest_age > 2:
        lines.append("- Run `python3 scripts/ingest.py --vault $VAULT_ROOT` manually to catch up")
    if triage > 5:
        lines.append("- Run `python3 scripts/harvest.py --vault $VAULT_ROOT --write` to route triage items")
    if patterns > 0:
        lines.append("- Review `05-knowledge/patterns/PATTERN-CANDIDATES-*.md` for new named frames")
    if orphans > 5:
        lines.append("- Run `python3 scripts/brain-lint.py --vault . orphans` for the list")
    if score >= 80:
        lines.append("- Nothing urgent. Brain is healthy.")

    lines += ["", "---", ""]
    return "\n".join(lines), score


def main(argv=None):
    ap = argparse.ArgumentParser(description="Weekly vault health score.")
    ap.add_argument("--vault", default=os.environ.get("VAULT_ROOT", "."))
    ap.add_argument("--write", action="store_true", help="write report to 01-daily/briefs/")
    args = ap.parse_args(argv)

    vault = os.path.abspath(args.vault)
    if not os.path.isdir(vault):
        print(json.dumps({"error": f"vault not found: {vault}"}))
        return 2

    report, score = build_report(vault)
    print(report)

    if args.write:
        briefs_dir = os.path.join(vault, "01-daily/briefs")
        os.makedirs(briefs_dir, exist_ok=True)
        today = datetime.date.today().isoformat()
        path = os.path.join(briefs_dir, f"brain-healthcheck-{today}.md")
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(report)

    return 0 if score >= 60 else 1


if __name__ == "__main__":
    sys.exit(main())
