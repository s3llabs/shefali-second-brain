---
name: daily-brief
description: Generate and push Shefali's morning brief — yesterday's captures, open threads, inbox count, weekly context.
roles: [all]
---

# Daily Brief

## Purpose

Morning push from Duet. Runs at 06:30 Mon-Fri. Gives Shefali one useful frame for the day — from her own vault, not generic news. Max 90 seconds to read.

## When to Invoke

- Scheduled: 06:30 Mon-Fri via Duet proactive push
- Manual: "give me my morning brief" / "what's on my plate today"

## Steps

1. **Generate brief from vault:**
   ```
   python3 scripts/daily-brief.py --vault $VAULT_ROOT --write
   ```

2. **Push to Duet thread** — paste the output directly. No commentary, no preamble.

3. **Wait for her reply:**
   - `yes` / no reply → acknowledged, done
   - `not today` → archive the brief, nothing further
   - Specific redirect (e.g., "actually focus on Mānava") → pivot the first query of the day to that topic and search vault

4. **Monday specifics** — include "week ahead" section (pull upcoming meetings/events from vault).

5. **Friday specifics** — include weekly retro prompt (what moved, what didn't, one carry-forward).

## Output Format

The script output is the message. Keep the character count under 1,200. If the brief is long, trim the "open threads" section to top 3.

## Interrupt Rules

- Never push more than once before she acknowledges
- If she's already in a Duet conversation, wait until after current thread closes
- Weekend pushes are off by default

## Privacy Rules

- Never include coaching session content in the brief
- Triage items are counted ("3 items in triage"), not listed with content

## Silence by Default

If there is nothing worth surfacing (no new captures, no open threads, no inbox items), send a one-line "quiet day" note — not a padded brief.
