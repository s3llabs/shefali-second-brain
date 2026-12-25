---
name: dialogue-underconnected
description: Surface vault dark matter — notes with high value that nothing references. Answer "what am I not thinking about?"
roles: [all]
---

# Underconnected — Vault Dark Matter

## Purpose

Find the thoughts Shefali has that the brain isn't actively connecting to anything. The vault's high-value orphans. Answer: "what am I not thinking about?"

## When to Invoke

- "what am I not thinking about?"
- "what's in my vault that I've forgotten?"
- "surface something I haven't looked at in a while"
- "what's disconnected?"
- Monthly as part of knowledge-consolidation

## Steps

1. **Run underconnected scan:**
   ```
   python3 scripts/underconnected.py --vault $VAULT_ROOT --top 8
   ```

2. **Present top 3** (not all 8 — keep it digestible):
   - Title + file path
   - One-sentence excerpt
   - One question: "What else in your vault does this connect to?"

3. **If she wants to explore one:**
   - Search for connection points:
     ```
     python3 scripts/vault-search.py --vault $VAULT_ROOT --query "<title terms>" --top 8
     ```
   - Surface the connected notes
   - Say: "These notes might belong in conversation with that one."

4. **End with one synthesis offer:** "Want me to draft a connection — a note that links these two?"

## Output Format

Conversational. Not a report. Pick 3, present them like a thoughtful friend who's been reading your journals. No headers. No lists of lists.

## Privacy Rules

- Do not surface private zone notes unless she explicitly asks for private zone scan
- Coaching notes stay private unless she says "include coaching"

## Session Logging

```
echo "<what was surfaced + any synthesis>" | python3 scripts/session-logger.py \
  --vault $VAULT_ROOT --mode general --topics "underconnected, vault exploration"
```
