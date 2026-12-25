#!/usr/bin/env python3
"""
anti-isolation.py — Check contact rhythm gaps for key people.

stdlib only. Scans vault for recent mentions of people in family/ and
05-knowledge/people/. Flags contacts where last mention exceeds threshold.
Outputs JSON: {flagged: [...], ok: [...]}

Usage:
  python3 scripts/anti-isolation.py --vault /path/to/vault
"""

import argparse
import datetime
import json
import os
import re
import sys

DEFAULT_THRESHOLDS = {
    "family": 7,       # days — flag if no mention in last 7 days
    "coachee": 21,     # days — flag if no mention in last 3 weeks
    "people": 14,      # days — default for other people
}

SCAN_FOLDERS = [
    "00-inbox",
    "01-daily",
    "02-personal",
    "03-professional",
    "04-projects",
]

SKIP_DIRS = {".git", ".obsidian", "node_modules", ".trash", ".claude", "scripts"}


def load_people(vault):
    """
    Return list of {name, path, type, threshold} from family/ and people/.
    """
    people = []

    # family
    family_dir = os.path.join(vault, "02-personal/family")
    if os.path.isdir(family_dir):
        for fname in os.listdir(family_dir):
            if not fname.endswith(".md"):
                continue
            path = os.path.join(family_dir, fname)
            name = fname[:-3].replace("-", " ").strip()
            people.append({
                "name": name,
                "path": os.path.relpath(path, vault),
                "type": "family",
                "threshold_days": DEFAULT_THRESHOLDS["family"],
                "search_terms": [name, name.split()[0]],  # full name + first name
            })

    # 05-knowledge/people
    people_dir = os.path.join(vault, "05-knowledge/people")
    if os.path.isdir(people_dir):
        for fname in os.listdir(people_dir):
            if not fname.endswith(".md") or fname == "README.md":
                continue
            path = os.path.join(people_dir, fname)
            name = fname[:-3].replace("-", " ").strip()
            try:
                with open(path, encoding="utf-8", errors="ignore") as f:
                    content = f.read(2048)
            except OSError:
                content = ""
            is_coachee = "#coachee" in content
            threshold = DEFAULT_THRESHOLDS["coachee"] if is_coachee else DEFAULT_THRESHOLDS["people"]
            # extract aliases
            search_terms = [name, name.split()[0]]
            m = re.search(r"^aliases?:\s*(.+)$", content, re.MULTILINE | re.IGNORECASE)
            if m:
                for alias in re.split(r"[,;]+", m.group(1)):
                    a = alias.strip().strip('"').strip()
                    if a:
                        search_terms.append(a)
            people.append({
                "name": name,
                "path": os.path.relpath(path, vault),
                "type": "coachee" if is_coachee else "contact",
                "threshold_days": threshold,
                "search_terms": list(set(search_terms)),
            })

    return people


def find_last_mention(vault, search_terms, days_lookback=90):
    """
    Scan recent vault files for the most recent mention of any search term.
    Returns (date, path) of the most recent mention, or (None, None).
    """
    cutoff = datetime.datetime.now() - datetime.timedelta(days=days_lookback)
    best_date = None
    best_path = None

    patterns = [re.compile(r"\b" + re.escape(t) + r"\b", re.IGNORECASE) for t in search_terms if t]

    for folder in SCAN_FOLDERS:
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
                    mtime = datetime.datetime.fromtimestamp(os.path.getmtime(path))
                    if mtime < cutoff:
                        continue
                    with open(path, encoding="utf-8", errors="ignore") as f:
                        content = f.read()
                    if any(p.search(content) for p in patterns):
                        if best_date is None or mtime > best_date:
                            best_date = mtime
                            best_path = os.path.relpath(path, vault)
                except OSError:
                    pass

    return best_date, best_path


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check contact rhythm gaps.")
    ap.add_argument("--vault", default=os.environ.get("VAULT_ROOT", "."))
    ap.add_argument("--family-days", type=int, default=DEFAULT_THRESHOLDS["family"])
    ap.add_argument("--people-days", type=int, default=DEFAULT_THRESHOLDS["people"])
    args = ap.parse_args(argv)

    vault = os.path.abspath(args.vault)
    if not os.path.isdir(vault):
        print(json.dumps({"error": f"vault not found: {vault}"}))
        return 2

    people = load_people(vault)
    now = datetime.datetime.now()

    flagged = []
    ok = []

    for person in people:
        threshold = (
            args.family_days if person["type"] == "family"
            else args.people_days
        )
        last_date, last_path = find_last_mention(vault, person["search_terms"])
        if last_date is None:
            days_since = threshold + 1  # flag if never mentioned
        else:
            days_since = (now - last_date).days

        entry = {
            "name": person["name"],
            "type": person["type"],
            "days_since_mention": days_since,
            "last_path": last_path,
            "last_date": last_date.strftime("%Y-%m-%d") if last_date else None,
            "threshold_days": threshold,
        }

        if days_since > threshold:
            flagged.append(entry)
        else:
            ok.append(entry)

    flagged.sort(key=lambda x: -x["days_since_mention"])
    ok.sort(key=lambda x: -x["days_since_mention"])

    result = {
        "flagged": flagged,
        "ok": ok,
        "run_date": datetime.date.today().isoformat(),
    }
    print(json.dumps(result, indent=2))

    return 0 if not flagged else 1  # exit 1 if any flagged = signal for cron


if __name__ == "__main__":
    sys.exit(main())
