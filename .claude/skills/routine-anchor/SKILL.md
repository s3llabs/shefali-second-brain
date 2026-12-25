---
name: routine-anchor
description: Silently enforce daily/weekly/monthly rhythms from 02-personal/routines/ — no-drift nudge, never nagging.
roles: [all]
---

# Routine Anchor

## Purpose

Enforce predictable rhythms without asking her to remember them. Routines live in `02-personal/routines/`. If a known rhythm hasn't appeared in recent vault content, surface a gentle prompt once — in the daily brief, not as a separate notification.

## When to Invoke

- Folded into daily-brief on the relevant day
- Manual: "am I on track this week?" / "check my rhythm"

## Steps

1. **Load routines:**
   - `02-personal/routines/daily.md` — daily touchpoints
   - `02-personal/routines/weekly.md` — Monday prep, Friday retro, mid-week writing nudge
   - `02-personal/routines/monthly.md` — monthly checkpoints

2. **Check adherence** — search for recent vault entries matching each routine:
   ```
   python3 scripts/vault-search.py --vault $VAULT_ROOT --query "<routine item>" --folder 01-daily --top 3
   ```

3. **Flag gap** — if a routine item hasn't appeared in its expected window (e.g., Friday retro missing on Friday), include one line in the daily brief:
   > "Friday retro — not yet in vault this week."

4. **Never repeat the same nudge twice in a row.** If she's skipped something 2+ times, it may be intentional. Drop it.

5. **Stage calibration:**
   - Stage 1: Light. Mention once per week if missing.
   - Stage 2: Firmer. Surface daily if missing.
   - Stage 3+: Routine anchor becomes a primary scaffold.

## Output Format

A single line in the daily brief section "Today's rhythm". Not a separate message.

## What This Never Does

- Sends a standalone ping just for a routine check
- Repeats a nudge the same day
- Mentions that she "forgot" something
- Sounds like a productivity tool
