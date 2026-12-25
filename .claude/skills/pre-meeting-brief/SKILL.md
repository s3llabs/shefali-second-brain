---
name: pre-meeting-brief
description: 10-minute-before-the-meeting person brief — who, relationship, last time, 3 cares, open threads.
roles: [all]
---

# Pre-Meeting Brief

## Purpose

Quiet brief appearing in the Duet thread 10 minutes before any known-contact meeting. Who they are, how she knows them, what mattered last time, what they care about. No announcement — it just appears.

## When to Invoke

- **Triggered:** 10 min before any calendar event (Phase 3 wires calendar MCP)
- **Manual:** `dialogue-engagement-prep` skill (same content, on-demand)

## Steps

1. **Identify the meeting person** from calendar title or event attendees.

2. **Search people profiles:**
   ```
   python3 scripts/vault-search.py --vault $VAULT_ROOT --query "<name>" --folder 05-knowledge/people --top 3 --include-private
   ```

3. **Search recent mentions:**
   ```
   python3 scripts/vault-search.py --vault $VAULT_ROOT --query "<name>" --top 5
   ```

4. **Search engagement context** (for Mānava clients):
   ```
   python3 scripts/vault-search.py --vault $VAULT_ROOT --query "<name or company>" --folder 04-projects/manava --top 3 --include-private
   ```

5. **Compile brief (this exact structure, always):**

```
📋 **[Name]** · [role / relationship]
Pronunciation: [phonetic if non-obvious]

Last interaction: [date + 1 sentence]
3 things they care about:
1. [specific]
2. [specific]
3. [specific]
Open thread: [any unresolved item or pending next step]
Suggested opening: [one sentence]
```

6. **Send silently** to Duet thread. Do not announce "Here is your brief."

## Output Rules

- 60-second read maximum
- Never include raw coaching notes — use the people profile summary only
- If no profile exists: say so + offer to create one mid-meeting ("want me to build a profile as you go?")

## Privacy Rules

- Brief content is private (Duet thread, Shefali only)
- Don't surface private zone content in a shared context

## Calendar Integration (Phase 3)

Composio Google Calendar `google-calendar/list-events` → check next 15 min → extract attendee names → trigger this skill.
