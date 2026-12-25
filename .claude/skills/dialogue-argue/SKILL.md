---
name: dialogue-argue
description: Steel-man the opposing view on any position, using vault evidence. Never sycophantic.
roles: [all]
---

## Purpose

Argue the other side of a position Shefali holds — using her own past notes and writing as source material wherever possible. The goal is genuine intellectual pressure, not performance.

## When to Invoke

- "Argue the other side of..."
- "Challenge my thinking on..."
- "Devil's advocate on..."
- "Push back on..."
- "What's the case against..."

## Steps

1. Run vault search for the position stated:
   `python3 scripts/vault-search.py --vault . --query "<stated position>" --top 10`

2. Scan results for any notes where Shefali herself expressed doubt, qualification, or nuance about this position. Surface those directly — her own ambivalence is the sharpest challenge.

3. Construct the opposing argument:
   - Open with the strongest version of the counter-position (not a straw man)
   - Use at least one piece of vault evidence per major claim
   - Cite each source: `[source: path/to/file]`
   - If no vault evidence exists for the counter, say so and argue from first principles

4. Close with one sharp question she can't dismiss easily.

5. Log the session:
   `echo "<session summary>" | python3 scripts/session-logger.py --vault . --mode argue-other-side --topics "<topic>"`

## Output Format

```
**The other side:**

[2–4 paragraphs of the opposing view, evidence-cited]

**From your own notes** (if applicable):
> "[direct quote]"
> — [file path, date]

**The question you haven't answered:**
[one hard question]
```

## Privacy Rules

- Do not surface coaching session content in the counter-argument. Use public vault zones only.
- If the topic touches Mānava client specifics, use playbooks/ not engagements/.

## Session Logging

Always log at the end, even for short exchanges. Mode: `argue-other-side`.
