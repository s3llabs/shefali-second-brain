---
name: anti-isolation
description: Track contact rhythms for family and close people — soft nudge when a rhythm has stretched, framed as an invitation not an alert.
roles: [all]
---

# Anti-Isolation

## Purpose

Meaningful contact rhythms (daughter Anjali, close coachees, cohort members) are a wellbeing signal. If a rhythm has stretched beyond threshold, surface a gentle prompt. Framed as: "want to reach out to X?" — never "you haven't talked to X in N days."

## When to Invoke

- Scheduled: folded into Friday weekly-checkin check
- Manual: "how's my contact rhythm?" / "when did I last connect with [person]?"

## Steps

1. **Run contact scan:**
   ```
   python3 scripts/anti-isolation.py --vault $VAULT_ROOT
   ```

2. **For each flagged contact** (days_since_mention > threshold):
   - Anjali (family, 7-day threshold) → "Want to reach out to Anjali this week?"
   - Coachee → "It's been a while since [name] appeared in your notes — anything to follow up on?"
   - Other contact → "Any touchpoint with [name] worth noting?"

3. **Fold into daily brief or Friday checkin** — never a standalone ping.

4. **Stage calibration:**
   - Stage 1: Weekly signal in Friday checkin only
   - Stage 2: Added to Monday brief if Anjali gap > 7 days
   - Stage 3+: Anti-isolation becomes primary function; more frequent, softer tone

5. **Never surface more than 2 flagged contacts at once.** Pick the most overdue.

## Output Format

One or two lines added to the daily brief or weekly checkin. No lists, no counts, no "you haven't spoken to X in N days."

## Privacy Rules

- Coachee contact rhythms are private — never surface in a shared context
- Family rhythms (Anjali) are always Shefali-only context

## Thresholds (adjustable)

| Type | Default threshold |
|------|------------------|
| Family (Anjali) | 7 days |
| Coachee | 21 days |
| Other people | 14 days |

Change via `--family-days` and `--people-days` flags on the script.
