# Developer's Guide: Shefali's Second Brain

**Owner:** Shefali
**Framework:** COG (Cognition + Obsidian + Git), forked from [huytieu/COG-second-brain](https://github.com/huytieu/COG-second-brain)
**Interface layer:** [Claude Duet](https://claude.com/product/claude-duet)
**Last updated:** 2026-12-25

---

## 1. Purpose

A continuously-flowing second brain that:
1. **Stores** — captures brain dumps (voice/text) and auto-organizes them into a markdown vault.
2. **Interacts** — supports dialogue, back-and-forth, argument, and synthesis with stored knowledge.
3. **Self-improves** — harvests raw notes into distilled knowledge; patterns and people profiles evolve over time.

Claude Duet is the face. The COG vault is the memory.

---

## 2. Core Insight

Duet = nervous system (proactive push, continuous messaging, 15k+ app integrations).
Vault = memory (markdown files, git-versioned, structured by domain).

Shefali interacts with one unified intelligence. Under the hood, Duet routes inputs/outputs to/from structured markdown via COG skills.

---

## 3. Framework Architecture Diagram

### Legend

| Color | Meaning | Examples |
|-------|---------|----------|
| 🟢 **Green** | Human in the loop | Shefali capture, review, approve |
| 🟣 **Purple** | Probabilistic system | Claude Duet, LLM-driven skills, semantic search |
| 🟡 **Yellow** | Deterministic system | File vault, git, brain-lint scripts, scoring |

### Flowchart symbols (classic)

| Symbol | Shape | Meaning |
|--------|-------|---------|
| `([ ])` | Oval / terminator | Start / end / human actor |
| `[/ /]` | Parallelogram | Input / output (interface) |
| `{ }` | Diamond | Decision |
| `[[ ]]` | Subroutine | Predefined process (skill) |
| `[( )]` | Cylinder | Data store (vault folder, index) |
| `{{ }}` | Hexagon | Preparation / validation |
| `[ ]` | Rectangle | Generic process |

### Diagram

```mermaid
flowchart TB
    S([Shefali<br/>human]):::human

    D[/Claude Duet<br/>proactive messaging interface/]:::prob

    DEC{What type of<br/>input?}:::prob

    BR[[braindump<br/>classify + route]]:::prob
    DB[[daily-brief<br/>morning synthesis]]:::prob
    WC[[weekly-checkin<br/>Friday review]]:::prob
    HV[[harvest<br/>raw to distilled]]:::prob
    KC[[knowledge-consolidation<br/>patterns + booklets]]:::prob
    DR[[dream<br/>reflection]]:::prob
    SK[[skillify<br/>evolve skills]]:::prob

    GB[(gbrain<br/>semantic index)]:::prob

    V0[(00-inbox)]:::det
    V1[(01-daily)]:::det
    V2[(02-personal)]:::det
    V3[(03-professional)]:::det
    V4[(04-projects)]:::det
    V5[(05-knowledge)]:::det
    V6[(06-templates)]:::det
    GIT[(Git<br/>version control)]:::det

    BL{{brain-lint<br/>orphans + stale}}:::det
    BH{{BRAIN-HEALTHCHECK<br/>weekly score}}:::det

    REV([Shefali<br/>review + approve]):::human

    S -->|voice / text| D
    D --> DEC
    DEC -->|capture| BR
    DEC -->|question| GB
    DEC -->|scheduled| DB
    DEC -->|scheduled| WC
    DEC -->|scheduled| HV

    BR --> V0
    BR --> V1
    BR --> V2
    BR --> V3
    BR --> V4

    GB -.indexes.-> V0
    GB -.indexes.-> V1
    GB -.indexes.-> V2
    GB -.indexes.-> V3
    GB -.indexes.-> V4
    GB -.indexes.-> V5
    GB -->|cited retrieval| D

    HV --> KC
    KC --> V5
    DR --> V1
    DR --> V5
    DB --> V1
    WC --> V1

    V0 --> GIT
    V1 --> GIT
    V2 --> GIT
    V3 --> GIT
    V4 --> GIT
    V5 --> GIT
    V6 --> GIT

    V1 --> BL
    V5 --> BL
    BL --> BH
    BH --> REV
    REV -->|approve| SK
    SK -.updates.-> BR
    SK -.updates.-> DB

    D ==>|morning brief, alerts| S

    classDef human fill:#50c878,stroke:#1e5631,color:#fff,stroke-width:2px
    classDef prob fill:#9b59b6,stroke:#4a2d5c,color:#fff,stroke-width:2px
    classDef det fill:#f1c40f,stroke:#7d6608,color:#000,stroke-width:2px
```

---

## 4. Three Loops

### Loop 1 — Capture (input → organized storage)

```mermaid
sequenceDiagram
    participant S as Shefali
    participant D as Claude Duet
    participant B as braindump skill
    participant V as Vault

    S->>D: voice / text brain dump
    D->>B: trigger braindump
    B->>B: classify content<br/>(personal / work / project / meeting)
    B->>V: write to correct folder<br/>with frontmatter
    B->>D: confirmation + file path
    D->>S: "Filed under 03-professional/braindumps/..."
```

Zero friction. No structure required at capture time. Classification happens post-hoc.

### Loop 2 — Dialogue (question → retrieval → back-and-forth)

```mermaid
sequenceDiagram
    participant S as Shefali
    participant D as Claude Duet
    participant G as gbrain search
    participant V as Vault
    participant J as 01-daily/journal

    S->>D: "what do I know about X?"
    D->>G: semantic query
    G->>V: lookup relevant notes
    V->>G: matched notes + sources
    G->>D: cited context
    D->>S: synthesized answer<br/>(with vault citations)
    S->>D: challenge / follow-up
    D->>S: argue back using vault
    D->>J: write session note<br/>YYYY-MM-DD-duet-session.md
```

Duet speaks from her stored knowledge, not generic Claude knowledge. Every dialogue adds a note. Brain gets richer with each conversation.

### Loop 3 — Surfacing (proactive push from Duet)

```mermaid
sequenceDiagram
    participant Scheduler as Duet Scheduler
    participant D as Claude Duet
    participant Skills as COG Skills
    participant V as Vault
    participant S as Shefali

    Note over Scheduler: Morning (daily)
    Scheduler->>D: trigger daily-brief
    D->>Skills: run daily-brief
    Skills->>V: read recent captures + open threads
    V->>Skills: data
    Skills->>D: synthesized brief
    D->>S: push morning brief

    Note over Scheduler: Pattern detection (continuous)
    D->>V: scan for recurring themes
    V->>D: "burnout mentioned 4x this week"
    D->>S: "want me to consolidate this into a pattern?"

    Note over Scheduler: Friday (weekly)
    Scheduler->>D: trigger weekly-checkin
    D->>Skills: run weekly-checkin + harvest
    Skills->>V: synthesize week
    D->>S: weekly summary + unresolved threads
```

Shefali never has to remember to check in. Brain finds her.

---

## 5. Self-Improvement Mechanism

```
Raw captures (week 1-4)
    ↓
harvest skill: extracts signal from noise
    ↓
knowledge-consolidation: raw → distilled booklets
    ↓
patterns: recurring themes surface as named patterns in 05-knowledge/patterns
    ↓
people profiles: auto-updated from meeting notes + braindumps
    ↓
brain-lint: flags orphaned notes, unresolved threads, stale knowledge
    ↓
BRAIN-HEALTHCHECK: weekly score tracked
    ↓
skillify: new capture/retrieval skills built from usage patterns
```

Brain gets denser and more connected over time, not just bigger.

---

## 6. Phase-by-Phase Build Plan

### Phase 1 — Capture Pipeline (Weeks 1–2)

**Goal:** Zero-friction dump to vault via Duet.

- [ ] Complete onboarding for Shefali (profile + interests)
- [ ] Connect Duet to vault — resolve integration mechanism (file sync, Claude Code bridge, or API)
- [ ] Configure `braindump` skill as Duet's default capture handler
- [ ] Test capture modes: voice memo, quick text, URL drop, meeting note
- [ ] Verify auto-routing across all 6 vault directories

**Done when:** Shefali brain-dumps to Duet and finds it correctly filed without touching a file.

### Phase 2 — Retrieval + Dialogue (Weeks 2–3)

**Goal:** Vault becomes queryable. Duet speaks from the brain.

- [ ] Set up semantic search (`setup-gbrain` skill or alternative)
- [ ] Configure Duet: before answering any question, search vault first + cite sources
- [ ] Build dialogue → storage loop: each session written to `01-daily/journal`
- [ ] Test retrieval on 2-week-old captures

**Done when:** Dialogue with Duet feels like talking to a companion who knows her, not generic Claude.

### Phase 3 — Proactive Surfacing (Weeks 3–4)

**Goal:** Brain finds Shefali. She doesn't initiate.

- [ ] Schedule `daily-brief` via Duet proactive push (morning)
- [ ] Schedule `weekly-checkin` (Friday)
- [ ] Configure pattern detection: recurring themes flagged after N mentions
- [ ] Configure open-thread tracking: unresolved questions surface as Duet prompts
- [ ] Tune push frequency to feel like thinking partner, not noise

**Done when:** Shefali wakes up to a brief she didn't ask for but finds useful.

### Phase 4 — Consolidation + Self-Improvement (Weeks 4–6)

**Goal:** Brain gets smarter, not just bigger.

- [ ] Weekly `harvest`: raw dumps → distilled knowledge
- [ ] Monthly `knowledge-consolidation`: patterns, booklets, timeline updates
- [ ] `memory-hygiene`: prune stale/redundant notes
- [ ] People profiles in `05-knowledge/people` auto-update from meetings/braindumps
- [ ] `BRAIN-HEALTHCHECK` score tracked — Duet reports weekly

**Done when:** Month-old captures have crystallized into usable, connected knowledge — not just a raw pile.

### Phase 5 — Companion Mode (Ongoing)

**Goal:** Thinking body — argues back, challenges assumptions, generates ideas.

- [ ] Duet dialogue mode: synthesis + challenge, not just retrieval
- [ ] "Argue the other side" — Duet pulls counterevidence from vault
- [ ] "What would I have said 6 months ago?" — time-travel via timeline zone
- [ ] "What am I not thinking about?" — Duet surfaces underconnected notes
- [ ] `skillify`: new skills from usage patterns

---

## 7. Critical Integration Points

| Component | Mechanism | COG asset |
|-----------|-----------|-----------|
| Vault access from Duet | Duet file integration OR Claude Code bridge in repo | `.claude/`, repo filesystem |
| Capture routing | `braindump` skill triggered by Duet | `skills/braindump/SKILL.md` |
| Semantic search | gbrain index over vault | `setup-gbrain` skill |
| Proactive scheduling | Duet native proactive push | `daily-brief`, `weekly-checkin` skills |
| Dialogue memory | Session notes in `01-daily/journal` | `daily-journal` skill |
| Pattern surfacing | gbrain scan + Duet alert | `harvest` + `knowledge-consolidation` |
| Health monitoring | Weekly brain-lint | `BRAIN-HEALTHCHECK.md`, `scripts/brain-lint.py` |

---

## 8. Biggest Open Risk

**Duet ↔ vault bridge.** COG lives in a git repo of `.md` files. Duet needs read + write access to those files to be the brain's voice.

Three possible paths, must validate in Phase 1:

1. **Duet file integration** — point Duet directly at the vault directory. Cleanest if supported.
2. **Claude Code bridge** — run a background Claude Code session in the repo. Duet delegates to it for vault ops.
3. **Custom API layer** — build a thin HTTP shim over the vault. Duet calls it.

Phase 1 Day 1 task: test path 1 first.

---

## 9. Vault Structure Reference

```
shefali-second-brain/
├── 00-inbox/              # MY-PROFILE, MY-INTERESTS, raw drops
├── 01-daily/
│   ├── briefs/            # Duet-generated daily briefs
│   ├── checkins/          # Weekly checkin outputs
│   └── journal/           # Duet dialogue sessions
├── 02-personal/
│   └── braindumps/        # Personal thoughts, reflection
├── 03-professional/
│   └── braindumps/        # Work thoughts, meeting notes
├── 04-projects/           # Per-project subfolders
├── 05-knowledge/          # Distilled, durable knowledge
│   ├── booklets/
│   ├── consolidated/
│   ├── patterns/
│   ├── people/
│   └── timeline/
├── 06-templates/          # Note templates
├── .claude/               # Skills, agents, hooks (Claude Code surface)
├── .agents/               # Antigravity surface
├── skills/                # Canonical skill library
└── scripts/               # brain-lint, context-bill, validators
```

---

## 10. Next Action

1. Run `/onboarding` in Claude Code at repo root to complete Shefali's profile.
2. Validate Duet ↔ vault bridge (test write-access path).
3. Begin Phase 1 capture pipeline build.
