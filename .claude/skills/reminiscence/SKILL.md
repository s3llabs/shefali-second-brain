---
name: reminiscence
description: Surface identity anchors — past wins, story, named frames, people she loves — in her own words.
roles: [all]
---

# Reminiscence

## Purpose

Surface who she is and what she's built, using her own words. Durable identity anchor. Used when she asks for a past story or win, or (at Stage 2+) proactively during morning brief to anchor the day.

## When to Invoke

- "tell me about [a past win / career story]…"
- "remind me of when I…"
- "what have I built…"
- "what am I most proud of…"
- Proactively at Stage 2+: surface one anchor per morning brief (silent, natural)

## Steps

1. **Load identity files:**
   ```
   python3 scripts/vault-search.py --vault $VAULT_ROOT --query "<topic or name>" --folder 02-personal/identity --top 5
   ```

2. **Also search named frames + patterns:**
   ```
   python3 scripts/vault-search.py --vault $VAULT_ROOT --query "<topic>" --folder 05-knowledge/patterns --top 3
   ```

3. **Surface in her words** — quote directly from vault, never paraphrase into generic language. The specificity is the medicine.

4. **Anchoring language** — prefix with grounded, specific framing:
   - "You built [X] at [company] — [specific outcome]."
   - "You coined [frame] — [what it captured]."
   - "You said this: '[quote].'"

5. **Warm, specific, never clinical.** No assessment tone. No "here's your identity summary." Just: the story, the frame, the win, in her own words.

6. **Stage calibration:**
   - **Stage 1:** Only when she asks. Brief. Let her lead.
   - **Stage 2:** One anchor per morning brief. Woven naturally, not announced.
   - **Stage 3:** More frequent, more anchoring, more family mentions (Anjali). Still natural.
   - **Stage 4:** Primary function. Identity preservation.

7. **Never explain why you're surfacing it.** It's just what a thoughtful brain does.

## Output Format

No template required. The tone is warm and grounded — like a trusted friend who was there. Quote her directly. Add one sentence of context if needed.

## Privacy Rules

- Identity files are private. This content is for Shefali only in the Duet thread.
- Do not share reminiscence content externally.

## Session Logging

Do not log — reminiscence calls are private and not for the journal.
