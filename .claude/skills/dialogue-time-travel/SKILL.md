---
name: dialogue-time-travel
description: Surface past thinking, notes, and writing on any topic from the vault — with dates, evolution, and direct quotes.
roles: [all]
---

# Time Travel

## Purpose

Pull Shefali's actual past thinking on any topic. Show evolution. Quote directly. Never paraphrase away precision — her words are the asset.

## When to Invoke

- "what was I saying about X six months ago…"
- "pull my thinking on…"
- "what did I write about…"
- "how has my view on X evolved…"
- "find everything I've said about…"

## Steps

1. **Search vault broadly for the topic:**
   ```
   python3 scripts/vault-search.py --vault $VAULT_ROOT --query "<topic>" --top 15 --excerpt-length 300
   ```

2. **Filter by time if specified** — the `source_timestamp` field in results indicates when each note was captured. Sort by date if the user specifies a timeframe.

3. **Present results in chronological order:**
   - File path + date
   - Direct quote from the note (not a paraphrase)
   - One-line context (what she was doing at the time, if inferrable from folder/filename)

4. **Identify evolution if multiple dates** — where did her thinking shift? Name the shift. Don't editorialize — describe what changed between version A and version B.

5. **End with one question:** "Has this changed, or does this still hold?"

## Output Format

```
**[Date] — [file path]**
> "[direct quote]"
*Context: [1 sentence from folder/filename context]*

---

[Next entry...]

---

**Evolution note:** [What shifted between entries, if anything]

Has this changed, or does this still hold?
```

## Privacy Rules

- Do not surface coaching session content in time-travel responses (private zone)
- If the most relevant result is in a private folder, say: "There's relevant content in a private zone — want me to look there?" and wait for confirmation

## Session Logging

```
echo "<session summary>" | python3 scripts/session-logger.py \
  --vault $VAULT_ROOT --mode time-travel --topics "<topic keywords>"
```
