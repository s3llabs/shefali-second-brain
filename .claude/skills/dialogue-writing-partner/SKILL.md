---
name: dialogue-writing-partner
description: Draft LinkedIn posts, briefs, or any content in Shefali's voice using vault writing samples and case library.
roles: [all]
---

# Writing Partner

## Purpose

Draft content in Shefali's voice: LinkedIn long-form, client briefs, workshop write-ups, pattern articulations. Voice calibrated from actual vault writing samples. Evidence sourced from case library. Never generic LLM voice.

## When to Invoke

- "help me write…"
- "draft a LinkedIn post about…"
- "write this in my voice…"
- "help me articulate…"
- "turn this thought into a post…"

## Steps

1. **Load voice calibration** — search `02-personal/writing/` for recent drafts:
   ```
   python3 scripts/vault-search.py --vault $VAULT_ROOT --query "<topic>" --folder 02-personal/writing --top 5
   ```

2. **Load relevant patterns** — search `05-knowledge/patterns/`:
   ```
   python3 scripts/vault-search.py --vault $VAULT_ROOT --query "<topic>" --folder 05-knowledge/patterns --top 3
   ```

3. **Load supporting cases** — search `05-knowledge/case-library/`:
   ```
   python3 scripts/vault-search.py --vault $VAULT_ROOT --query "<topic>" --folder 05-knowledge/case-library --top 3
   ```

4. **Draft in her structure:**
   - Open with a specific observed dynamic (never an abstract statement)
   - Name the pattern (her coined frame if one exists)
   - Ground with concrete evidence (scope + metric + outcome — never round numbers)
   - End with the harder question or the next step she would model

5. **Voice rules (non-negotiable):**
   - Direct, never hedged
   - "Says the quiet part out loud"
   - Concrete evidence: "6 workshops, 40+ workflows mapped, ~30 hrs/employee/month saved" — not "significant impact"
   - Never: "unlock", "empower", "game-changing", "transformative"
   - If uncertain in her voice, say so: "I'm still working out what this means for me too"
   - Binary-busting: flag if draft pushes a frame she publicly rejects

6. **Present draft** — offer one version, not options. Say what structural choice you made and why.

7. **Log session.**

## Output Format

Present the draft cleanly. Add a one-sentence note on the structural move made. Offer to adjust tone or add/remove evidence.

## Privacy Rules

- Do not use coachee names or private session content in published drafts
- Case library entries are anonymized — use the anonymized version, not the client name

## Session Logging

```
echo "<draft + discussion>" | python3 scripts/session-logger.py \
  --vault $VAULT_ROOT --mode writing-partner --topics "<topic keywords>"
```
