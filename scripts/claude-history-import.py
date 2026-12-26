#!/usr/bin/env python3
"""
claude-history-import.py — one-time onboarding import of all existing Claude session history.

Reads ALL ~/.claude/projects/ directories and files user conversations into the vault.
Run once during setup.sh. Idempotent — re-running skips already-imported sessions.
The nightly cron (ingest.py) handles ongoing second brain sessions going forward.

Usage:
  python3 claude-history-import.py --vault /path/to/vault
  python3 claude-history-import.py --dry-run
"""

import argparse
import datetime
import json
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.abspath(os.path.join(_HERE, ".."))
sys.path.insert(0, os.path.join(_REPO, ".claude/skills/transcript-ingest/scripts"))

from ingest import (
    classify, route_path, render_note, slugify, unique_path,
    load_coachee_names, load_manava_clients, build_ingested_ids,
    load_state, save_state,
)

CLAUDE_PROJECTS_DIR = os.path.expanduser("~/.claude/projects")
STATE_KEY = "claude_history_import"


def extract_user_turns(fpath):
    user_turns = []
    first_ts = None
    try:
        with open(fpath, encoding="utf-8", errors="ignore") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    entry = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if entry.get("type") != "user":
                    continue
                msg = entry.get("message", {})
                content = msg.get("content", "")
                if isinstance(content, str):
                    text = content.strip()
                elif isinstance(content, list):
                    parts = []
                    for block in content:
                        if isinstance(block, dict) and block.get("type") == "text":
                            parts.append(block.get("text", "").strip())
                    text = " ".join(parts).strip()
                else:
                    continue
                if not text or text.startswith("<"):
                    continue
                if first_ts is None:
                    ts_raw = entry.get("timestamp")
                    if ts_raw:
                        try:
                            first_ts = datetime.datetime.fromisoformat(
                                ts_raw.replace("Z", "+00:00")
                            )
                        except ValueError:
                            pass
                user_turns.append(text)
    except OSError:
        pass
    return user_turns, first_ts


def main():
    ap = argparse.ArgumentParser(
        description="One-time import of all existing Claude session history into the vault."
    )
    ap.add_argument("--vault", default=os.environ.get("VAULT_ROOT", _REPO))
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--min-turns", type=int, default=3,
                    help="Min user turns to import a session (default: 3)")
    args = ap.parse_args()

    vault = os.path.abspath(args.vault)
    if not os.path.isdir(vault):
        print(json.dumps({"error": f"vault not found: {vault}"}))
        return 2

    if not os.path.isdir(CLAUDE_PROJECTS_DIR):
        print(json.dumps({"imported": 0, "note": "no ~/.claude/projects directory found"}))
        return 0

    state = load_state(vault)
    import_state = state.setdefault(STATE_KEY, {"processed_ids": [], "last_run": None})
    already_processed = set(import_state.get("processed_ids", []))

    # Also skip anything already filed in the vault
    vault_ids = build_ingested_ids(vault)
    skip_ids = already_processed | vault_ids

    coachees = load_coachee_names(vault)
    manava_clients = load_manava_clients(vault)

    now_ts = datetime.datetime.now(datetime.timezone.utc).timestamp()
    two_hours_ago = now_ts - 7200

    written = []
    skipped = 0
    new_processed = []

    for project_hash in sorted(os.listdir(CLAUDE_PROJECTS_DIR)):
        project_dir = os.path.join(CLAUDE_PROJECTS_DIR, project_hash)
        if not os.path.isdir(project_dir):
            continue

        for fname in sorted(os.listdir(project_dir)):
            if not fname.endswith(".jsonl"):
                continue
            session_id = fname[:-len(".jsonl")]

            if session_id in skip_ids:
                skipped += 1
                continue

            fpath = os.path.join(project_dir, fname)
            try:
                mtime = os.path.getmtime(fpath)
            except OSError:
                continue

            # Skip sessions active in last 2 hours
            if mtime > two_hours_ago:
                skipped += 1
                continue

            user_turns, first_ts = extract_user_turns(fpath)

            if len(user_turns) < args.min_turns:
                new_processed.append(session_id)
                skipped += 1
                continue

            if first_ts is None:
                first_ts = datetime.datetime.fromtimestamp(mtime, tz=datetime.timezone.utc)

            combined_text = "\n\n".join(user_turns)
            duration_sec = len(user_turns) * 30

            route, tag, confidence, gated = classify(
                combined_text, duration_sec, coachees, manava_clients
            )
            slug = slugify(user_turns[0])
            path = unique_path(route_path(vault, route, first_ts, slug))

            note = render_note(
                "claude-history", session_id, first_ts, duration_sec,
                combined_text, route, tag, confidence, gated,
                extra={"turn_count": len(user_turns), "source_project": project_hash}
            )

            if not args.dry_run:
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w", encoding="utf-8", newline="\n") as f:
                    f.write(note)

            rel = os.path.relpath(path, vault).replace(os.sep, "/")
            written.append(rel)
            new_processed.append(session_id)

    all_processed = list((already_processed | set(new_processed)))[-5000:]
    import_state["processed_ids"] = all_processed
    import_state["last_run"] = datetime.datetime.now(datetime.timezone.utc).isoformat()

    if not args.dry_run:
        save_state(vault, state)

    print(json.dumps({
        "imported": len(written),
        "skipped": skipped,
        "dry_run": args.dry_run,
        "sample": written[:5],
    }, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
