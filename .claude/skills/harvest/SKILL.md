---
name: harvest
description: >
  Weekly signal extraction from raw vault captures — decisions, insights, open questions,
  routing suggestions, pattern candidates. Proposes consolidation, never auto-writes.
roles: [all]
integrations: []
---

# /harvest — weekly consolidation

For Shefali's brain: runs weekly (Friday, folded into weekly-checkin) or on demand.
Scans last 7 days of captures, extracts signal, proposes moves. Human approves.

Adapted from dwarves-kit `harvest` hook + vault lizard pipeline. Prevents tacit knowledge dying in the transcript.

## Triggers

- `/harvest` — manual or end of Friday weekly-checkin
- `/harvest --days 14` — two-week scan
- Scheduled: Friday 17:00 via launchd (Phase 3+)

## Phase 1 — Generate harvest report

Run the harvest script:
```
python3 scripts/harvest.py --vault $VAULT_ROOT --days 7 --write
```

This outputs a harvest report to `01-daily/briefs/harvest-YYYY-MM-DD.md` covering:
- Decisions + commitments extracted from captures
- Key insights worth preserving
- Open questions still unresolved
- Routing suggestions (triage items → target vault folders)
- Emerging pattern candidates (terms appearing 3+ times)

## Phase 2 — Curate (human approval required)

Scan the current session for:

1. **Corrections you made** ("no, actually X", rejected deliverables)
2. **New stable facts** (IDs, URLs, decisions) not yet in 05-knowledge
3. **Process lessons** (what worked, what failed, friction)
4. **Skill gaps** (something that should be a Verify step or CLAUDE.md rule)

Append to `04-projects/harness/harvest/staging-<YYYY-MM-DD>.md`:

```markdown
## <HH:MM> — <trigger>
- type: correction|fact|process|skill-gap
- source: <file or "session">
- text: <one paragraph max>
- proposed_home: <path or "new lizard note">
```

Dedup: skip if same fact already in staging today or in 05-knowledge.

## Phase 2 — Curate (`/harvest promote`)

Spawn `harvest-curator` (Sonnet). It writes `/tmp/harvest-curate-<date>.md`.

Lead (Opus) presents to the user:

- **Promote** list → approve which become `05-knowledge/lizard/YYYY-MM-DD-<slug>.md`
- **Fold** list → approve inline edits to existing notes
- **Skill patches** → approve CLAUDE.md / SKILL.md diffs

Only after approval: write durable files. Update `05-knowledge/lizard/index.md`.

## Phase 3 — Retro line

One line to `01-daily/journal/<today>.md`:

```
Harvest: <n> staged, <m> promoted, <k> folded
```

## Rules

- Harvest is **advisory**. It never auto-writes 05-knowledge.
- Contradictions with existing knowledge → flag both, ask the user.
- Pair with `/memory-hygiene` monthly for environment-dependent facts in `~/.claude/.../memory/`.

## Nightly enhance (optional)

If you want harvest to run unattended, schedule a job that invokes the skills in
this order. There is nothing to install first. The optional safety hooks in `docs/hooks.md` are separate and not needed here.

```
/memory-hygiene
/harvest promote     # only if the staging file is non-empty
/content-factory     # only if scheduled
```
