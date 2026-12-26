#!/usr/bin/env python3
"""
brain-capture.py — write a text note directly into the vault.

Usage:
  python3 brain-capture.py --vault /path --text "note text"
  echo "note text" | python3 brain-capture.py --vault /path
  python3 brain-capture.py --text "note text"   # uses VAULT_ROOT or repo default
"""

import argparse
import datetime
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.abspath(os.path.join(_HERE, ".."))
sys.path.insert(0, os.path.join(_REPO, ".claude/skills/transcript-ingest/scripts"))

from ingest import (
    classify, route_path, render_note, slugify, unique_path,
    load_coachee_names, load_manava_clients, should_skip,
)


def _resolve_vault():
    env = os.environ.get("VAULT_ROOT", "").strip()
    if env:
        return os.path.abspath(env)
    return _REPO


def main():
    ap = argparse.ArgumentParser(description="Capture a text note into the second brain vault.")
    ap.add_argument("--vault", default=_resolve_vault(), help="vault root")
    ap.add_argument("--text", help="text to capture (or pipe via stdin)")
    ap.add_argument("--dry-run", action="store_true", help="classify but write nothing")
    args = ap.parse_args()

    vault = os.path.abspath(args.vault)
    if not os.path.isdir(vault):
        print(f"error: vault not found: {vault}", file=sys.stderr)
        return 2

    text = (args.text or "").strip()
    if not text:
        text = sys.stdin.read().strip()
    if not text:
        print("error: no text provided (use --text or pipe via stdin)", file=sys.stderr)
        return 2

    if should_skip(text, duration_sec=None):
        print("skipped: text too short or matches a skip pattern")
        return 0

    coachees = load_coachee_names(vault)
    manava_clients = load_manava_clients(vault)

    # Treat direct captures as deliberate — give them enough duration to avoid drop rules
    duration_sec = max(len(text.split()) * 0.5, 30)

    route, tag, confidence, gated = classify(text, duration_sec, coachees, manava_clients)
    ts = datetime.datetime.now(datetime.timezone.utc)
    slug = slugify(text)
    path = unique_path(route_path(vault, route, ts, slug))

    source_id = f"manual-{ts.strftime('%Y%m%dT%H%M%S')}"
    note = render_note(
        "brain-capture", source_id, ts, duration_sec,
        text, route, tag, confidence, gated
    )

    if not args.dry_run:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(note)

    rel = os.path.relpath(path, vault).replace(os.sep, "/")
    print(f"saved: {rel}  [{tag}]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
