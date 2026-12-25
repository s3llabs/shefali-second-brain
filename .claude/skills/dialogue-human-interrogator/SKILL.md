---
name: dialogue-human-interrogator
description: Stress-test the HUMAN framework against a scenario, one sharp question at a time.
roles: [all]
---

## Purpose

Systematically interrogate the HUMAN framework (Handoffs, Understanding, Mandate, Adoption, Numbers) against a specific scenario or organization. Surface where the safeguards hold, where they bend, and where they break.

## When to Invoke

- "Interrogate my HUMAN framework on..."
- "Test the HUMAN on..."
- "Where does HUMAN break down in..."
- "Run HUMAN against..."
- "Put [scenario] through the HUMAN lens"

## Steps

1. Load the HUMAN framework files:
   `python3 scripts/vault-search.py --vault . --query "HUMAN framework safeguards" --top 5 --folder 05-knowledge`

2. Identify which scenario or organization is named. If unclear, ask one clarifying question before proceeding.

3. Run through each of the 5 HUMAN dimensions in order (H → U → M → A → N). For each:
   - State the core question that dimension asks
   - Apply it to the named scenario
   - Identify the specific break or pressure point
   - Cite the relevant safeguard by number if framework files are available

4. Ask only **one question at a time**. Wait for her answer before moving to the next dimension.

5. After all 5 dimensions, synthesize: where is the scenario weakest? Which safeguard would have the highest leverage if applied now?

6. Log the session:
   `echo "<session summary>" | python3 scripts/session-logger.py --vault . --mode HUMAN-interrogator --topics "<scenario>"`

## Output Format

One dimension per exchange:

```
**H — Handoffs**
The core question: [what this dimension tests]
Applied to [scenario]: [assessment]
Pressure point: [where it breaks or bends]
Safeguard #[n]: [relevant safeguard if loaded]

[one sharp question for her]
```

After all 5:
```
**Where it breaks hardest:** [dimension + reason]
**Highest-leverage safeguard right now:** [specific action]
```

## Privacy Rules

- If the scenario involves a named Mānava client, use playbooks/ not engagements/. Never surface raw engagement data.
- Coaching client scenarios: use pattern language only, no identifying details.

## Session Logging

Log after the final synthesis. Mode: `HUMAN-interrogator`. Topics: the scenario named.
