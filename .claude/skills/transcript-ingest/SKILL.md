---
name: transcript-ingest
description: Nightly diff-and-route of Wispr Flow + FluidVoice transcripts into the vault. Silent, zero-question, privacy-gated.
roles: [all]
integrations: [wispr-flow, fluidvoice, launchd]
---

# Transcript Ingest

## Purpose

Path 3 of the brain's ingestion architecture (see `DEVELOPERS-GUIDE.md` § Three Ingestion Surfaces). Reads transcription history from local Wispr Flow + FluidVoice SQLite databases, diffs against last-run cursor, classifies each new transcript, and routes to the correct vault folder — silently, with zero user questions.

## When to Invoke

- **Scheduled:** nightly at 02:00 local via launchd
- **Manual:** user says "catch me up on transcripts" or "ingest today's recordings"
- **Backfill:** one-shot full history import on first run

## Data Sources

| Tool | Location |
|------|----------|
| Wispr Flow | `~/Library/Application Support/Wispr Flow/flow.sqlite` |
| FluidVoice | `~/Library/Application Support/FluidVoice/TranscriptionHistory.sqlite3` |
| FluidVoice meeting files | `~/Library/Application Support/FluidVoice/Meetings/` |

## State

Cursor file: `00-inbox/.transcript-ingest-state.json`

```json
{
  "wispr_flow": {"last_id": null, "last_run": null},
  "fluidvoice": {"last_id": null, "last_run": null},
  "stats": {"total_ingested": 0, "last_counts": {}}
}
```

## Classification Rules (deterministic)

Apply in order; first match wins.

1. **Skip** — duration < 3 sec OR matches form/password dictation heuristic OR hotkey artifact
2. **Coaching (🔒 private via gate)** — transcript contains a coachee name from `05-knowledge/people/` tagged `#coachee`
3. **Mānava engagement (🔒 private via gate)** — contains a Mānava client name from `04-projects/manava/engagements/*/CLIENT.md`
4. **Meeting** — duration > 20 min AND calendar match (if calendar MCP available) → `03-professional/meetings/YYYY-MM-DD-[slug].md` or linked project `meetings/`
5. **Project braindump** — keyword hit for HUMAN, trust-app, CCA-F, Mānava, framework names → `04-projects/[slug]/braindumps/`
6. **Writing draft** — long first-person monologue (> 2 min, declarative tone) → `02-personal/writing/YYYY-MM-DD-[slug].md`
7. **Journal / reflection** — reflective / emotional / personal tone → `02-personal/braindumps/` or `01-daily/journal/`
8. **Fallback (ambiguous)** → `00-inbox/transcripts-to-triage/YYYY-MM-DD-[slug].md` with note "classification low-confidence, review"

## Frontmatter on Every Ingested Note

```yaml
---
source: transcript-ingest
source_tool: wispr-flow|fluidvoice
source_id: "<original row id>"
source_timestamp: "YYYY-MM-DD HH:MM:SSZ"
duration_sec: <int>
classifier_route: "<rule name that matched>"
confidence: high|medium|low
privacy_gated: true|false
tags: ["#transcript", "#<classifier-tag>"]
---
```

## Silence Rules

- **No user notifications** on normal runs. Log to `01-daily/ingest-log/YYYY-MM-DD.md` for auditability.
- **Only notify** when ambiguous items > N threshold (default N=5) land in triage — and even then, batch into next daily brief, do not interrupt.
- **Never** surface diagnosis-adjacent language. Never say "I noticed you don't remember X." Just file. Silent compassion.

## Privacy Guarantees

- No transcript ever indexed into public `gbrain` retrieval until privacy gate runs
- Coachee-matched + Mānava-matched transcripts write only to 🔒 zones
- Anonymized pattern extraction is a separate, deliberate pass (not part of transcript-ingest)

## Launchd Schedule

Template at `.claude/skills/transcript-ingest/scripts/com.shefali.transcript-ingest.plist.template`. Install:

```
cp scripts/com.shefali.transcript-ingest.plist.template ~/Library/LaunchAgents/com.shefali.transcript-ingest.plist
launchctl load ~/Library/LaunchAgents/com.shefali.transcript-ingest.plist
```

## Implementation Script

`scripts/ingest.py` — Python 3, stdlib + sqlite3 only. Reads cursors, classifies, writes markdown with frontmatter, updates state, logs.

## Open Questions (to resolve in Phase 1 build)

1. Exact Wispr Flow table schema (check via `sqlite3 flow.sqlite ".schema"` — depends on current version)
2. FluidVoice schema (same)
3. Calendar MCP availability for meeting-match (Composio `google-calendar` or similar)
4. Coachee-name ingestion: initial seed from `05-knowledge/people/` filenames + aliases list

## Related

- `CLAUDE.md` § Ingestion Policy
- `DEVELOPERS-GUIDE.md` § Three Ingestion Surfaces, Phase 1, Phase 3
- `.claude/skills/braindump/scripts/import_wispr_notes.py` — existing COG reference implementation (may be repurposed)
