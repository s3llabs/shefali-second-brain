---
name: dialogue-engagement-prep
description: Pre-meeting brief — who the person is, relationship history, last interaction, 3 things they care about, suggested opening.
roles: [all]
---

# Engagement Prep

## Purpose

10-minute-before-the-meeting brief for any known contact: coachee, Mānava client, cohort member, stakeholder. Answers: who, how they met, last time, 3 cares, open threads, pronunciation.

## When to Invoke

- "prepare me for my call with…"
- "brief me on [person/company]…"
- "what do I know about [person]…"
- "pre-meeting brief for…"
- Triggered automatically 10 min before a known calendar event (Phase 3)

## Steps

1. **Search people profiles:**
   ```
   python3 scripts/vault-search.py --vault $VAULT_ROOT --query "<name>" --folder 05-knowledge/people --top 3 --include-private
   ```

2. **Search engagement/project context** (for Mānava clients):
   ```
   python3 scripts/vault-search.py --vault $VAULT_ROOT --query "<name or company>" --folder 04-projects/manava --top 5 --include-private
   ```

3. **Search recent interactions** — look for recent notes mentioning the person:
   ```
   python3 scripts/vault-search.py --vault $VAULT_ROOT --query "<name>" --top 5
   ```

4. **Compile brief in this format** (always this order, always this conciseness):

```
**[Name]** · [role / relationship]
Pronunciation: [phonetic if non-obvious, skip if obvious]

**Last interaction:** [date, what happened, any unresolved item]

**3 things they care about:**
1. [specific, evidence-based]
2. [specific, evidence-based]
3. [specific, evidence-based]

**Open threads:** [any unresolved asks, decisions pending, follow-ups promised]

**Suggested opening:** [one specific sentence to start with — not generic]
```

5. **Keep it short.** This is a 60-second read, not a report.

## Output Format

The brief above. No headers beyond the template. No explanations about how you found the information. Just the brief.

## Privacy Rules

- People profiles and coaching session content are private — this brief is for Shefali only
- Never include raw session details in a Duet thread that others might see
- If no profile exists for the person, say so and ask if she wants to create one now

## Session Logging

Do not log engagement prep briefs to the journal — they are operational, not reflective.

## Proactive Trigger (Phase 3)

When calendar MCP is wired, this skill auto-runs 10 min before any meeting with a known contact. The brief appears silently in the Duet thread. No announcement.
