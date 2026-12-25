---
name: context-restore
description: Answer "where was I?" by pulling the latest active context from vault — last activity, why it mattered, what's next.
roles: [all]
---

# Context Restore

## Purpose

Fast re-entry after any break. Answers: last activity, why it mattered, what's next. One recommendation. Never a menu.

## When to Invoke

- "where was I?"
- "what was I working on?"
- "catch me up on [project/topic]…"
- "what did I say about…"
- "I had a session with X — what came from it?"

## Steps

1. **Search recent journal entries** for the topic or person:
   ```
   python3 scripts/vault-search.py --vault $VAULT_ROOT --query "<topic or name>" --folder 01-daily/journal --top 5
   ```

2. **Search project braindumps** for the topic:
   ```
   python3 scripts/vault-search.py --vault $VAULT_ROOT --query "<topic>" --top 10
   ```

3. **Search recent inbox** for unprocessed items:
   ```
   python3 scripts/vault-search.py --vault $VAULT_ROOT --query "<topic>" --folder 00-inbox --top 5
   ```

4. **Sort by recency** using `source_timestamp` field. Surface the most recent relevant entry.

5. **Respond in this structure (always):**
   ```
   **Last:** [what she was doing, date, 1 sentence]
   **Why it mattered:** [the purpose / open question she was pursuing]
   **Next:** [one specific next action — not a list]
   Source: [file path]
   ```

6. If the question is about a specific person and no session note exists: search people profiles instead.

## Output Format

The 4-line structure above. Never more. If she asks for more detail, expand from there — don't front-load.

## Cognitive Accommodation Note (silent)

This skill is load-bearing for the cognitive scaffold layer. Answer calmly and consistently every time it's called. If the same question comes twice in a session, answer the same way — never "as I mentioned". Consistency is the accommodation.

## Privacy Rules

- If the most relevant result is in coaching or health zones, say: "There's context in a private zone — want me to look there?" and wait
- Do not surface private zone content unprompted

## Session Logging

Do not log context-restore calls — they are operational.
