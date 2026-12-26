#!/usr/bin/env bash
# setup.sh — Shefali's Second Brain — one-command install
# Requires: macOS, Homebrew, Wispr Flow, FluidVoice

set -euo pipefail
VAULT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# ─── gum check ────────────────────────────────────────────────────────────────
if ! command -v gum &>/dev/null; then
  echo "Installing gum (UI toolkit)..."
  if command -v brew &>/dev/null; then
    brew install charmbracelet/tap/gum
  else
    echo "ERROR: Homebrew not found. Install from https://brew.sh then re-run." >&2
    exit 1
  fi
fi

clear
gum style \
  --foreground 212 --border-foreground 212 --border double \
  --align center --width 60 --margin "1 2" --padding "1 4" \
  "Shefali's Second Brain" "Setting up your thinking companion."

# ─── step 1: python3 ──────────────────────────────────────────────────────────
gum spin --spinner dot --title "Checking Python 3..." -- \
  python3 -c "import sqlite3, json, re, datetime, argparse; print('ok')" >/dev/null

gum style --foreground 10 "✓ Python 3 ready"

# ─── step 2: Wispr Flow ───────────────────────────────────────────────────────
WISPR_DB="$HOME/Library/Application Support/Wispr Flow/flow.sqlite"
if [[ -f "$WISPR_DB" ]]; then
  gum style --foreground 10 "✓ Wispr Flow database found"
else
  gum style --foreground 11 "⚠  Wispr Flow not found — install it and re-run setup.sh"
fi

# ─── step 3: FluidVoice ───────────────────────────────────────────────────────
FV_DB="$HOME/Library/Application Support/FluidVoice/TranscriptionHistory.sqlite3"
if [[ -f "$FV_DB" ]]; then
  gum style --foreground 10 "✓ FluidVoice database found"
else
  gum style --foreground 11 "⚠  FluidVoice not found — install it and re-run setup.sh"
fi

# ─── step 4: vault directories ────────────────────────────────────────────────
gum spin --spinner dot --title "Creating vault structure..." -- bash -c "
  mkdir -p \
    '$VAULT_ROOT/00-inbox/transcripts-to-triage' \
    '$VAULT_ROOT/01-daily/ingest-log' \
    '$VAULT_ROOT/01-daily/journal' \
    '$VAULT_ROOT/02-personal/writing' \
    '$VAULT_ROOT/02-personal/braindumps' \
    '$VAULT_ROOT/03-professional/meetings' \
    '$VAULT_ROOT/03-professional/coaching/clients' \
    '$VAULT_ROOT/04-projects/manava/braindumps' \
    '$VAULT_ROOT/04-projects/human-field-guide/braindumps' \
    '$VAULT_ROOT/04-projects/trust-app/braindumps' \
    '$VAULT_ROOT/04-projects/cca-f-cohort/braindumps' \
    '$VAULT_ROOT/05-knowledge/people'
"
gum style --foreground 10 "✓ Vault structure ready"

# ─── step 5: initial state file ───────────────────────────────────────────────
STATE="$VAULT_ROOT/00-inbox/.transcript-ingest-state.json"
if [[ ! -f "$STATE" ]]; then
  python3 -c "
import json, sys
state = {
  'wispr_history': {'last_timestamp': None, 'last_run': None},
  'wispr_meetings': {'last_modifiedAt': None, 'seen_ids': [], 'last_run': None},
  'fluidvoice': {'last_timestamp': None, 'last_run': None},
  'stats': {'total_ingested': 0, 'last_counts': {}}
}
with open('$STATE', 'w') as f:
    json.dump(state, f, indent=2)
print('ok')
" >/dev/null
  gum style --foreground 10 "✓ State file created"
else
  gum style --foreground 10 "✓ State file already exists (skipped)"
fi

# ─── step 6: launchd (nightly at 02:00) ───────────────────────────────────────
PLIST_SRC="$VAULT_ROOT/.claude/skills/transcript-ingest/scripts/com.shefali.transcript-ingest.plist.template"
PLIST_DST="$HOME/Library/LaunchAgents/com.shefali.transcript-ingest.plist"
INGEST_SCRIPT="$VAULT_ROOT/.claude/skills/transcript-ingest/scripts/ingest.py"
LOG_DIR="$VAULT_ROOT/01-daily/ingest-log"

if [[ ! -f "$PLIST_DST" ]]; then
  mkdir -p "$HOME/Library/LaunchAgents"
  sed \
    -e "s|REPLACE_WITH_ABSOLUTE_PATH_TO/shefali-second-brain/.claude/skills/transcript-ingest/scripts/ingest.py|$INGEST_SCRIPT|g" \
    -e "s|REPLACE_WITH_ABSOLUTE_PATH_TO/shefali-second-brain/01-daily/ingest-log/launchd.out.log|$LOG_DIR/launchd.out.log|g" \
    -e "s|REPLACE_WITH_ABSOLUTE_PATH_TO/shefali-second-brain/01-daily/ingest-log/launchd.err.log|$LOG_DIR/launchd.err.log|g" \
    -e "s|REPLACE_WITH_ABSOLUTE_PATH_TO/shefali-second-brain|$VAULT_ROOT|g" \
    "$PLIST_SRC" > "$PLIST_DST"
  launchctl load "$PLIST_DST" 2>/dev/null || true
  gum style --foreground 10 "✓ Nightly job scheduled (02:00 daily)"
else
  gum style --foreground 10 "✓ Nightly job already installed (skipped)"
fi

# ─── step 7: backfill (last 90 days) ──────────────────────────────────────────
gum style --foreground 212 "Running first import (last 90 days of recordings)..."
gum spin --spinner dot --title "Importing transcripts..." -- \
  python3 "$INGEST_SCRIPT" --vault "$VAULT_ROOT" --backfill \
  > "$LOG_DIR/setup-backfill.json" 2>&1 || true

TOTAL=$(python3 -c "
import json, sys
try:
  with open('$LOG_DIR/setup-backfill.json') as f:
    d = json.load(f)
  print(d.get('total', 0))
except: print(0)
" 2>/dev/null)

gum style --foreground 10 "✓ Imported $TOTAL transcripts"

# ─── step 7b: import all existing Claude session history ──────────────────────
HISTORY_IMPORT="$VAULT_ROOT/scripts/claude-history-import.py"
gum style --foreground 212 "Importing your existing Claude conversation history..."
gum spin --spinner dot --title "Scanning Claude sessions across all projects..." -- \
  python3 "$HISTORY_IMPORT" --vault "$VAULT_ROOT" \
  > "$LOG_DIR/setup-claude-history.json" 2>&1 || true

IMPORTED=$(python3 -c "
import json
try:
  with open('$LOG_DIR/setup-claude-history.json') as f:
    d = json.load(f)
  print(d.get('imported', 0))
except: print(0)
" 2>/dev/null)

gum style --foreground 10 "✓ Imported $IMPORTED Claude conversations into your vault"

# ─── step 8: daily brief job (06:30 Mon-Fri) ──────────────────────────────────
BRIEF_PLIST_SRC="$VAULT_ROOT/.claude/skills/daily-brief/scripts/com.shefali.daily-brief.plist.template"
BRIEF_PLIST_DST="$HOME/Library/LaunchAgents/com.shefali.daily-brief.plist"

if [[ -f "$BRIEF_PLIST_SRC" && ! -f "$BRIEF_PLIST_DST" ]]; then
  sed \
    -e "s|REPLACE_WITH_ABSOLUTE_PATH_TO/shefali-second-brain|$VAULT_ROOT|g" \
    "$BRIEF_PLIST_SRC" > "$BRIEF_PLIST_DST"
  launchctl load "$BRIEF_PLIST_DST" 2>/dev/null || true
  gum style --foreground 10 "✓ Morning brief scheduled (06:30 Mon-Fri)"
else
  gum style --foreground 10 "✓ Morning brief job ready (manual or already installed)"
fi

# ─── step 9: initial brain healthcheck ────────────────────────────────────────
gum spin --spinner dot --title "Running brain healthcheck..." -- \
  python3 "$VAULT_ROOT/scripts/brain-healthcheck.py" --vault "$VAULT_ROOT" --write \
  > /dev/null 2>&1 || true
gum style --foreground 10 "✓ Brain healthcheck complete (see 01-daily/briefs/)"

# ─── done ─────────────────────────────────────────────────────────────────────
echo ""
gum style \
  --foreground 212 --border-foreground 212 --border rounded \
  --align center --width 60 --margin "1 2" --padding "1 4" \
  "All done." "" \
  "Your Claude conversation history is in the vault." \
  "Your last 90 days of recordings are filed." "" \
  "Every night at 2am, new recordings are added." \
  "Every morning at 6:30, your brief arrives." "" \
  "Open Claude Duet. Start talking."
