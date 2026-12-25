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

## 1.3 How Shefali Uses This Tool (high-level workflow)

Before any architecture or build plan, this is what *using* the brain looks like.

### First-Time Setup (one command, ~5 min)

```mermaid
flowchart LR
    S([Shefali runs<br/>./setup.sh]):::human
    PROMPT{{One prompt:<br/>vault path?}}:::det
    INSTALL[[installs launchd job<br/>auths Duet<br/>indexes vault<br/>backfills transcripts<br/>seeds Stage 1]]:::prob
    DONE([Done.<br/>"Two things for you:<br/>morning ack + evening dump"]):::human

    S --> PROMPT
    PROMPT --> INSTALL
    INSTALL --> DONE

    classDef human fill:#50c878,stroke:#1e5631,color:#fff,stroke-width:2px
    classDef prob fill:#9b59b6,stroke:#4a2d5c,color:#fff,stroke-width:2px
    classDef det fill:#f1c40f,stroke:#7d6608,color:#000,stroke-width:2px
```

### A Typical Day

Time flows top → bottom. Green = Shefali's intentional action. Purple = Duet / probabilistic. Yellow = deterministic ambient background.

```mermaid
flowchart TB
    T0[☀️ 07:00<br/>wake]:::time
    MB[/Duet morning brief<br/>"3 things today:<br/>• meeting w/ Mānava client X at 10<br/>• CCA-F cohort at 3<br/>• pattern worth naming from yesterday"/]:::prob
    ACK([one-tap ack<br/>yes / redirect]):::human

    T1[09:00<br/>coaching call]:::time
    COACH([talks to coachee<br/>60 min]):::human
    WFA[(Wispr Flow +<br/>FluidVoice<br/>ambient capture)]:::det
    PMB[/pre-meeting brief<br/>appears 10 min before<br/>"Sarah, 3 cares, last 2 sessions"/]:::prob

    T2[11:30<br/>random thought]:::time
    HK([hotkey voice dictation<br/>20 sec]):::human
    WFA2[(captured)]:::det

    T3[14:00<br/>Mānava client call]:::time
    MANAVA([runs discovery workshop<br/>captured ambient]):::human

    T4[15:00<br/>CCA-F cohort]:::time
    COHORT([teaches cohort<br/>captured ambient]):::human

    T5[16:30<br/>needs context]:::time
    Q([asks Duet:<br/>"what did I promise Priya?"]):::human
    CR[/context-restore<br/>"last Thu session, you said<br/>you'd send the manager scorecard"/]:::prob

    T6[18:00<br/>writing time]:::time
    W([asks Duet:<br/>"draft a LinkedIn post about<br/>yesterday's coaching session"]):::human
    WRT[/writing-partner mode<br/>pulls anonymized pattern<br/>drafts in her voice/]:::prob

    T7[🌙 22:00<br/>end of day]:::time
    DUMP([5-min voice braindump<br/>"today's observation,<br/>something I noticed"]):::human

    T8[02:00<br/>overnight]:::time
    CRON{{launchd cron<br/>transcript-ingest}}:::det
    OVNT[(classifies 12 transcripts<br/>→ coaching 🔒<br/>→ Mānava 🔒<br/>→ journal<br/>→ patterns extracted<br/>→ people profiles updated<br/>→ case library enriched)]:::det

    T0 --> MB --> ACK
    ACK --> T1
    T1 --> COACH
    COACH -.always-on.-> WFA
    T1 --> PMB
    PMB -.appears in open Duet thread.-> COACH

    T2 --> HK
    HK -.always-on.-> WFA2

    T3 --> MANAVA
    MANAVA -.always-on.-> WFA

    T4 --> COHORT
    COHORT -.always-on.-> WFA

    T5 --> Q --> CR

    T6 --> W --> WRT

    T7 --> DUMP
    DUMP -.always-on.-> WFA

    T8 --> CRON --> OVNT

    classDef human fill:#50c878,stroke:#1e5631,color:#fff,stroke-width:2px
    classDef prob fill:#9b59b6,stroke:#4a2d5c,color:#fff,stroke-width:2px
    classDef det fill:#f1c40f,stroke:#7d6608,color:#000,stroke-width:2px
    classDef time fill:#2c3e50,stroke:#1a252f,color:#fff,stroke-width:2px
```

**Count the intentional actions:**

| Moment | Action | Time cost |
|--------|--------|-----------|
| ☀️ Morning brief | one-tap ack | ~5 sec |
| During coaching / meeting / workshop | **nothing — ambient** | 0 |
| Pre-meeting brief | **nothing — appears in open thread** | 0 |
| Random thought | hotkey voice dictation | ~20 sec (optional) |
| Need context | ask Duet (voice or text) | ~10 sec |
| Writing time | ask Duet in writing-partner mode | ~10 sec |
| 🌙 Evening | 5-min voice braindump | 5 min |

**Two load-bearing daily actions: morning ack + evening dump. Everything else is optional or ambient.**

### Weekly Rhythm

```mermaid
flowchart LR
    MON([Monday<br/>Duet pushes<br/>week-ahead brief]):::prob
    TUE_THU([Tue-Thu<br/>normal days +<br/>mid-week writing nudge]):::human
    FRI([Friday<br/>weekly retro<br/>"here's what you built,<br/>named, helped with"]):::prob
    SAT_SUN([Sat-Sun<br/>brain quiet<br/>except overnight cron]):::human

    MON --> TUE_THU --> FRI --> SAT_SUN
    SAT_SUN --> MON

    classDef human fill:#50c878,stroke:#1e5631,color:#fff,stroke-width:2px
    classDef prob fill:#9b59b6,stroke:#4a2d5c,color:#fff,stroke-width:2px
```

### Occasional Actions (as-needed, not daily)

| Trigger | Action | What happens |
|---------|--------|--------------|
| New Mānava client signs | Say: "intake new client X" | `engagement-intake` creates folder + stakeholder profile + HUMAN scorecard baseline |
| New coachee onboarded | Say: "add coachee Y" | New rich people profile card, context slot opened |
| She coins a new named frame | Say: "capture a new frame: [name] — [one-sentence definition]" | `pattern-namer` writes to `05-knowledge/patterns/` with provenance |
| Framework update (HUMAN safeguard revised) | Say: "update HUMAN safeguard N" | `framework-evolve` versions it with evidence links |
| Mānava engagement completes | Say: "wrap engagement X" | `playbook-extract` → anonymized playbook + case-library entry |
| Argue the other side of an idea | Say: "argue the other side of [claim]" | Duet pulls counter-evidence from case library + patterns |
| Time-travel | Say: "what was I saying about X 3 months ago?" | `time-travel` surfaces past thinking with timeline citations |

**None of these require remembering to do them.** They happen *when the trigger happens* — the brain surfaces the right skill in the same open Duet thread.

### Interrupt Budget (brain's side of the contract)

- ≤ 3 Duet pushes per day in a normal week
- Pre-meeting briefs appear in the already-open thread, no ping
- Weekly retro is one message Friday
- Ambiguous ingest items batch into tomorrow's morning brief — never interrupt the current day

---

## 1.5 North Star — "As Natural as Breathing"

The USP, non-negotiable.

> **Recording, ingesting, interacting with the brain feels as natural as breathing. Plug-and-play. Background by default. Max 1-2 intentional daily actions.**

Any design decision that violates this gets redesigned. See `CLAUDE.md` § North Star for the 10 enforced rules.

### Shefali's Daily Surface (the whole thing, from her POV)

```mermaid
flowchart LR
    MORN([☀️ Morning<br/>Shefali wakes]):::human
    EVE([🌙 Evening<br/>end of day]):::human

    D1[/Duet pushes<br/>morning brief/]:::prob
    ACK[[acknowledge<br/>yes / redirect / not today]]:::phaseNew
    BRAIN[[5-min voice braindump<br/>Wispr / FluidVoice]]:::phaseNew

    AMB[(🤫 Ambient background<br/>meeting transcripts,<br/>coaching captures,<br/>pattern detection,<br/>Mānava checkpoints,<br/>pre-meeting briefs,<br/>brain-lint, harvest,<br/>consolidation,<br/>case extraction,<br/>playbook generation,<br/>people updates)]:::det

    MORN --> D1
    D1 --> ACK
    ACK -.one tap or one sentence.-> AMB
    EVE --> BRAIN
    BRAIN -.silent routing.-> AMB
    AMB ==>|runs itself<br/>cron + event-driven| AMB

    classDef human fill:#50c878,stroke:#1e5631,color:#fff,stroke-width:2px
    classDef prob fill:#9b59b6,stroke:#4a2d5c,color:#fff,stroke-width:2px
    classDef det fill:#f1c40f,stroke:#7d6608,color:#000,stroke-width:2px
    classDef phaseNew fill:#9b59b6,stroke:#000,color:#fff,stroke-width:4px
```

**That is the whole user experience.** Two intentional moments. Everything else is ambient.

### Plug-and-Play Install (target state)

```
./setup.sh
```

This single command:
1. Prompts for vault path (defaults to repo)
2. Installs launchd job for nightly `transcript-ingest` (02:00 local)
3. Seeds `COGNITIVE-STAGE.md` to Stage 1
4. Authenticates Duet integration (OAuth once)
5. Installs mermaid + markdown preview VS Code extensions (if present)
6. Verifies Wispr Flow + FluidVoice DBs are readable
7. Runs initial backfill of transcription history
8. Indexes vault via gbrain
9. Schedules morning brief + Friday retro in Duet
10. Prints: "Done. Two things for you: morning reply to Duet, evening voice dump. Everything else is on."

No 12-step onboarding. No config.yaml to hand-edit. One command.

### Interrupt Budget

- **Target ≤ 3 Duet pushes per day** in a normal week.
- Pre-meeting briefs appear in the already-open Duet thread; they do not ping.
- Ambiguous ingest items batch into tomorrow's morning brief; they never interrupt the current day.

---

## 2. Core Insight

Duet = nervous system (proactive push, continuous messaging, 15k+ app integrations).
Vault = memory (markdown files, git-versioned, structured by domain).

Shefali interacts with one unified intelligence. Under the hood, Duet routes inputs/outputs to/from structured markdown via COG skills.

---

## 2.5 About Shefali (brain-shaping context)

The brain must serve this specific operator, not a generic knowledge worker.

**Role stack:**
- Founder/Principal, Mānava Talent Partners (consulting practice)
- 20+ yrs Learning, Talent & Org Development leader
- Built 3 corporate universities (iRhythm, One Medical, Kaiser Permanente)
- Executive coach: 55+ leaders 1-on-1, Stanford CEC
- MSOD Pepperdine, CCA-F in progress, leads 15-person Claude cert cohort
- Healthcare / medtech domain expert
- Hands-on builder with Claude Code + Anthropic API (shipping a team-trust app)

**Signature frameworks + outputs she creates:**
- HUMAN framework (Handoffs, Understanding, Mandate, Adoption, Numbers) — 15 safeguards
- HUMAN Field Guide (published), one-page scorecard
- Workshop playbooks (6 cross-functional → 30 hrs/employee/month saved at 800-person healthco)
- Pattern-naming: "skill-relevance anxiety", "compliance without belief" — she coins named frames
- Long-form LinkedIn thinking (observation → named pattern → actionable step)

**Voice + thinking style:**
- Direct ("the directness stayed" — Sydney → SoCal)
- Says the quiet part out loud
- Observational → pattern → frame
- Anti-jargon, concrete evidence (hours saved, people counts, workflows mapped)
- Confidently self-aware ("I'm still working out what it means for me too")

**Brain implications (what COG must handle):**
1. **Privacy lane for coaching.** Executive coaching = confidential. Needs ACL-gated folder + anonymization before any pattern surfaces to public knowledge.
2. **Pattern library is core, not peripheral.** She lives by named frames. `05-knowledge/patterns` is first-class.
3. **Writing partner mode.** Voice captures → LinkedIn drafts in her voice. She publishes regularly.
4. **Framework evolution tracking.** HUMAN safeguards version over time; brain tracks changes + evidence.
5. **Client + cohort context.** 55+ coachees + 15-person CCA-F cohort need dedicated context files.
6. **Metrics are non-decorative.** Workshop before/after numbers (hours saved, adoption rates) are evidence, not vanity.
7. **Healthcare/medtech domain lens.** Default retrieval filter when pattern or case retrieval is ambiguous.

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

### Three Ingestion Surfaces

Content enters the brain via **three paths**. No single ingest point.

```mermaid
flowchart LR
    S([Shefali]):::human

    %% Path 1
    D[/Claude Duet<br/>active + proactive/]:::prob
    %% Path 3 sources
    WF[(Wispr Flow DB<br/>flow.sqlite)]:::det
    FV[(FluidVoice DB<br/>TranscriptionHistory.sqlite3<br/>+ Meetings/)]:::det

    CRON{{nightly cron<br/>launchd 02:00 local}}:::det
    TI[[transcript-ingest<br/>diff + classify + route]]:::prob
    PG{{privacy gate}}:::det

    VAULT[(Vault<br/>public + private zones)]:::det

    %% Path 1 - active via Duet
    S ==>|path 1: active capture<br/>speak / type to Duet| D
    D --> VAULT

    %% Path 2 - proactive via Duet
    D ==>|path 2: proactive prompt<br/>brief / alert / nudge| S
    S ==>|reply to Duet| D

    %% Path 3 - ambient transcription
    S -.always-on<br/>dictation + meetings.-> WF
    S -.always-on<br/>dictation + meetings.-> FV

    CRON --> TI
    TI -.reads diff.-> WF
    TI -.reads diff.-> FV
    TI --> PG
    PG --> VAULT

    classDef human fill:#50c878,stroke:#1e5631,color:#fff,stroke-width:2px
    classDef prob fill:#9b59b6,stroke:#4a2d5c,color:#fff,stroke-width:2px
    classDef det fill:#f1c40f,stroke:#7d6608,color:#000,stroke-width:2px
```

| Path | Source | Trigger | Routing |
|------|--------|---------|---------|
| **1. Active via Duet** | Shefali speaks / types to Duet | User-initiated | Skill router (braindump + specialized skills) |
| **2. Proactive via Duet** | Duet reaches out (brief, alert, cohort nudge) | Scheduled / event-driven | Reply captured same as path 1 |
| **3. Ambient transcription** | Wispr Flow + FluidVoice databases | Nightly cron (launchd, 02:00 local) | `transcript-ingest` → classify → privacy gate → vault |

**Path 3 principles:**
- **Zero questions asked** by default. Routing is deterministic from content signals (duration, speaker count, calendar correlation, keyword triggers for coachee names, project mentions).
- **Silent.** No daily "I ingested 7 transcripts" notification unless something looks ambiguous.
- **Privacy-first.** Any transcript containing a known coachee / Mānava client name auto-routes via privacy gate → confidential zones. Never public.
- **Diff-safe.** Skill tracks last-read cursor per DB; never re-ingests, never misses a tail entry.
- **Cognitive accommodation bonus.** Ambient capture reduces reliance on recall — a conversation she doesn't remember is still in the vault, retrievable via `context-restore`.

**Classification heuristics (for `transcript-ingest`):**

| Signal | Route |
|--------|-------|
| Duration > 20 min + calendar meeting match | `03-professional/meetings/` or linked `04-projects/[slug]/meetings/` |
| Coachee name match (from `05-knowledge/people/`) | `03-professional/coaching/` 🔒 via privacy gate |
| Mānava client name match | `04-projects/manava/engagements/[client]/` 🔒 |
| Long first-person monologue (LinkedIn draft tone) | `02-personal/writing/` |
| Reflective / journal tone | `02-personal/braindumps/` or `01-daily/journal/` |
| Project keyword hit (HUMAN, trust-app, CCA-F, specific framework) | `04-projects/[slug]/braindumps/` |
| Short utterance < 3 sec or hotkey artifact | **skip** |
| Form / password dictation pattern | **skip** |
| Ambiguous | `00-inbox/` for later review |

---

### Architecture at a Glance (layered overview)

High-level view of the full system. Per-phase build diagrams are in § 6 (one diagram per phase showing what that phase delivers).

```mermaid
flowchart TB
    S([Shefali]):::human

    subgraph INTERFACE["Interface Layer"]
        D[/Claude Duet<br/>proactive push + messaging/]:::prob
    end

    subgraph SKILLS["Skill Layer (probabilistic)"]
        CAP[Capture skills<br/>braindump, coaching-debrief,<br/>pattern-namer, linkedin-drafter,<br/>workshop-retro, framework-evolve,<br/>engagement-intake, cohort-log,<br/>playbook-extract, assessment-interpret]:::prob
        DIAL[Dialogue modes<br/>argue, HUMAN-interrogator,<br/>writing-partner, time-travel,<br/>engagement-prep, context-restore,<br/>reminiscence]:::prob
        COG[Cognitive scaffolding<br/>pre-meeting-brief, routine-anchor,<br/>anti-isolation, profile-rich]:::prob
        SCHED[Scheduled skills<br/>daily-brief, weekly-checkin,<br/>harvest, knowledge-consolidation]:::prob
    end

    subgraph RETRIEVE["Retrieval Layer"]
        GB[(gbrain<br/>semantic index)]:::prob
        HC{{healthcare / medtech lens}}:::det
    end

    subgraph GOV["Governance (deterministic)"]
        PG{{privacy gate<br/>ACL + anonymize}}:::det
        STAGE[(COGNITIVE-STAGE.md<br/>Stage 1/2/3/4)]:::det
        MT{{metrics tracker}}:::det
        BL{{brain-lint}}:::det
        BH{{BRAIN-HEALTHCHECK}}:::det
    end

    subgraph VAULT["Vault (markdown + git + iCloud)"]
        PUB[Public zones<br/>inbox, daily, writing, workshops,<br/>knowledge frameworks/patterns/<br/>people/case-library/research,<br/>projects: HUMAN-FG, trust-app,<br/>cca-f-cohort, manava/playbooks]:::det
        PRIV[🔒 Private zones<br/>coaching, assessments,<br/>manava/engagements,<br/>health, identity, family]:::det
    end

    S <==>|voice / text<br/>+ proactive push| D
    D <--> SKILLS
    SKILLS --> PG
    PG --> PUB
    PG --> PRIV
    SKILLS --> GB
    GB --> HC
    HC --> D
    STAGE -.calibrates.-> COG
    STAGE -.calibrates.-> DIAL
    VAULT --> BL
    BL --> BH
    BH --> MT

    classDef human fill:#50c878,stroke:#1e5631,color:#fff,stroke-width:2px
    classDef prob fill:#9b59b6,stroke:#4a2d5c,color:#fff,stroke-width:2px
    classDef det fill:#f1c40f,stroke:#7d6608,color:#000,stroke-width:2px
```

### Full Diagram (detailed, customized for Shefali)

Expand only when needed. Per-phase diagrams in § 6 are usually more useful.

<details>
<summary>Click to expand full architecture diagram</summary>

```mermaid
flowchart TB
    %% Human
    S([Shefali<br/>OD leader + coach + builder]):::human
    CLIENT([Coaching clients /<br/>CCA-F cohort / workshop attendees]):::human
    REV([Shefali<br/>review + approve]):::human

    %% Interface
    D[/Claude Duet<br/>proactive messaging + push/]:::prob

    %% Capture decision
    DEC{Input type?}:::prob

    %% Shefali-specific capture skills
    BR[[braindump<br/>quick capture + route]]:::prob
    CD[[coaching-debrief<br/>confidential session note]]:::prob
    AI[[assessment-interpret<br/>MBTI / DISC / OKR]]:::prob
    PN[[pattern-namer<br/>capture new frame]]:::prob
    WR[[workshop-retro<br/>before/after metrics]]:::prob
    LD[[linkedin-drafter<br/>her voice, long-form]]:::prob
    FE[[framework-evolve<br/>HUMAN safeguards]]:::prob
    EI[[engagement-intake<br/>new Mānava client]]:::prob
    CS[[cohort-session-log<br/>CCA-F 15-person]]:::prob
    PX[[playbook-extract<br/>engagement to reusable]]:::prob

    %% Scheduled skills
    DB[[daily-brief<br/>+ client prep]]:::prob
    WC[[weekly-checkin]]:::prob
    HV[[harvest]]:::prob
    KC[[knowledge-consolidation]]:::prob

    %% Dialogue modes
    DM{Dialogue mode?}:::prob
    ARG[[argue-other-side]]:::prob
    FRM[[HUMAN-interrogator]]:::prob
    WRT[[writing-partner<br/>+ case-cite from library]]:::prob
    TT[[time-travel<br/>past thinking]]:::prob
    EP[[engagement-prep<br/>pre-client brief]]:::prob

    %% Cognitive scaffolding skills (silent, stage-calibrated)
    CR[[context-restore<br/>where was I?]]:::prob
    PMB[[pre-meeting-brief<br/>who + how + last + 3 cares]]:::prob
    RA[[routine-anchor<br/>enforce rhythm]]:::prob
    ISO[[anti-isolation<br/>contact rhythm nudges]]:::prob
    REM[[reminiscence<br/>surface identity anchors]]:::prob
    PRS[[profile-rich<br/>photo + pronunciation +<br/>relationship + last 3]]:::prob

    %% Retrieval + lens
    GB[(gbrain<br/>semantic index)]:::prob
    HC{{healthcare / medtech<br/>default lens filter}}:::det

    %% Privacy gate - DETERMINISTIC
    PG{{privacy gate<br/>ACL + anonymize}}:::det

    %% Stage governance (deterministic, drives cognitive skill depth)
    STAGE[(COGNITIVE-STAGE.md<br/>Stage 1/2/3/4)]:::det

    %% Vault - Shefali-shaped (expanded from bio + cognitive layer)
    V0[(00-inbox)]:::det
    V1[(01-daily<br/>briefs + journal)]:::det
    V2W[(02-personal/writing<br/>LinkedIn drafts +<br/>voice continuity)]:::det
    V2ID[(02-personal/identity<br/>story, photos, voice,<br/>named frames, people loved)]:::det
    V2HL[(02-personal/health<br/>🔒 strict private<br/>meds, appts, stage)]:::det
    V2RT[(02-personal/routines<br/>daily / weekly / monthly)]:::det
    V2FAM[(02-personal/family<br/>Anjali + close kin)]:::det
    V3W[(03-professional/workshops)]:::det
    V3C[(03-professional/coaching<br/>🔒 PRIVATE)]:::det
    V3A[(03-professional/assessments<br/>🔒 MBTI / DISC / OKR)]:::det
    V4M[(04-projects/manava<br/>engagements 🔒)]:::det
    V4MP[(04-projects/manava/playbooks<br/>reusable)]:::det
    V4H[(04-projects/human-field-guide)]:::det
    V4T[(04-projects/trust-app<br/>Claude Code + Supabase)]:::det
    V4CO[(04-projects/cca-f-cohort<br/>15-person)]:::det
    V5F[(05-knowledge/frameworks<br/>HUMAN + scorecards)]:::det
    V5P[(05-knowledge/patterns<br/>named frames)]:::det
    V5PE[(05-knowledge/people<br/>coachee + cohort profiles)]:::det
    V5CL[(05-knowledge/case-library<br/>iRhythm, 1Med, Kaiser,<br/>Nike, Taco Bell -<br/>anonymized evidence)]:::det
    V5R[(05-knowledge/research<br/>bicultural leaders,<br/>AI adoption)]:::det

    %% External platforms she uses
    MAKE[(Make platform<br/>AI automations)]:::det

    %% Deterministic validators + storage
    BL{{brain-lint}}:::det
    BH{{BRAIN-HEALTHCHECK}}:::det
    MT{{metrics tracker<br/>hrs saved, leaders coached,<br/>retention delta}}:::det
    GIT[(Git + iCloud)]:::det

    %% === FLOWS ===

    CLIENT -.context.-> S
    S -->|voice / text| D
    D --> DEC

    %% Capture routing
    DEC -->|quick thought| BR
    DEC -->|coaching session| CD
    DEC -->|assessment result| AI
    DEC -->|named new frame| PN
    DEC -->|workshop ran| WR
    DEC -->|post idea| LD
    DEC -->|framework update| FE
    DEC -->|new Mānava client| EI
    DEC -->|cohort session| CS
    DEC -->|engagement complete| PX
    DEC -->|question| DM
    DEC -->|scheduled| DB
    DEC -->|scheduled| WC
    DEC -->|scheduled| HV

    %% Private flows via gate
    CD --> PG
    AI --> PG
    PG -->|raw session| V3C
    PG -->|raw assessment| V3A
    PG -->|anonymized pattern| V5P
    PG -->|anonymized case| V5CL

    BR --> V0
    BR --> V1
    PN --> V5P
    WR --> V3W
    WR --> MT
    LD --> V2W
    FE --> V5F
    EI --> V4M
    EI --> V5PE
    CS --> V4CO
    PX --> V4MP
    PX --> V5CL

    %% Mānava engagements can configure Make automations
    V4M -.deploys.-> MAKE

    %% Dialogue modes
    DM --> ARG
    DM --> FRM
    DM --> WRT
    DM --> TT
    DM --> EP
    DM --> CR
    DM --> REM
    ARG --> GB
    FRM --> V5F
    WRT --> GB
    WRT --> V5CL
    TT --> GB
    EP --> V4M
    EP --> V5CL
    EP --> V5PE

    %% Cognitive scaffolding flows (silent)
    CR --> V5PE
    CR --> V2RT
    CR --> V1
    PMB --> V5PE
    PMB --> PRS
    PRS --> V5PE
    RA --> V2RT
    RA --> D
    ISO --> V2FAM
    ISO --> V5PE
    ISO --> D
    REM --> V2ID
    REM --> D

    %% Stage governs cognitive skill depth
    STAGE -.calibrates.-> CR
    STAGE -.calibrates.-> PMB
    STAGE -.calibrates.-> RA
    STAGE -.calibrates.-> ISO
    STAGE -.calibrates.-> REM
    V2HL -.informs stage transitions.-> STAGE

    %% Voice continuity (silent longitudinal signal)
    V2W -.voice drift signal.-> STAGE

    %% Healthcare lens applied on ambiguous retrievals
    GB --> HC
    HC -->|filtered retrieval| D

    %% Pre-meeting brief auto-triggers before known-contact meetings
    D -.scheduled before meeting.-> PMB

    %% Index (note: V2HL and V3C/V3A/V4M are 🔒 — excluded from public retrieval)
    GB -.indexes.-> V0
    GB -.indexes.-> V1
    GB -.indexes.-> V2W
    GB -.indexes.-> V2ID
    GB -.indexes.-> V2RT
    GB -.indexes.-> V2FAM
    GB -.indexes.-> V3W
    GB -.indexes.-> V3C
    GB -.indexes.-> V3A
    GB -.indexes.-> V4M
    GB -.indexes.-> V4MP
    GB -.indexes.-> V4H
    GB -.indexes.-> V4T
    GB -.indexes.-> V4CO
    GB -.indexes.-> V5F
    GB -.indexes.-> V5P
    GB -.indexes.-> V5PE
    GB -.indexes.-> V5CL
    GB -.indexes.-> V5R

    %% Consolidation
    HV --> KC
    KC --> V5F
    KC --> V5P
    KC --> V5PE
    KC --> V5CL
    DB --> V1
    WC --> V1

    %% Storage
    V0 --> GIT
    V1 --> GIT
    V2W --> GIT
    V2ID --> GIT
    V2HL --> GIT
    V2RT --> GIT
    V2FAM --> GIT
    V3W --> GIT
    V3C --> GIT
    V3A --> GIT
    V4M --> GIT
    V4MP --> GIT
    V4H --> GIT
    V4T --> GIT
    V4CO --> GIT
    V5F --> GIT
    V5P --> GIT
    V5PE --> GIT
    V5CL --> GIT
    V5R --> GIT

    %% Health loop
    V3C --> BL
    V3A --> BL
    V5F --> BL
    V5P --> BL
    V5CL --> BL
    BL --> BH
    MT --> BH
    BH --> REV
    REV -->|approve consolidation| KC

    %% Proactive push back to Shefali
    D ==>|morning brief + client prep| S
    D ==>|writing prompts from patterns| S
    D ==>|cohort nudges CCA-F| S
    D ==>|pattern-emergence alerts| S
    D ==>|engagement checkpoint Mānava| S
    D ==>|case-library gap alerts| S
    D ==>|pre-meeting person briefs| S
    D ==>|routine anchor nudges| S
    D ==>|anti-isolation prompts| S
    D ==>|reminiscence moments| S

    classDef human fill:#50c878,stroke:#1e5631,color:#fff,stroke-width:2px
    classDef prob fill:#9b59b6,stroke:#4a2d5c,color:#fff,stroke-width:2px
    classDef det fill:#f1c40f,stroke:#7d6608,color:#000,stroke-width:2px
```

</details>

### What changed vs generic COG (v3, bio + cognitive layer)

| Addition | Why it matters for Shefali |
|----------|---------------------------|
| **Privacy gate (yellow hexagon)** | Coaching sessions + MBTI/DISC/OKR assessment data are confidential. Deterministic ACL + anonymization before any pattern or case reaches public knowledge zones. |
| **`coaching-debrief` skill** | Dedicated capture flow; routes raw to `03-professional/coaching` (🔒), anonymized pattern to `05-knowledge/patterns`. |
| **`assessment-interpret` skill** | MBTI, DISC, OKR cert makes her an assessment-driven coach. Captures assessment results under privacy gate, surfaces patterns across coachees. |
| **`pattern-namer` skill** | First-class capture for named frames ("skill-relevance anxiety", "compliance without belief"). Her IP is in the naming. |
| **`linkedin-drafter` skill** | Voice captures → long-form drafts in her voice. Writes weekly. Uses case library for evidence. |
| **`framework-evolve` skill** | HUMAN safeguards version over time with evidence links. |
| **`workshop-retro` + metrics tracker** | Before/after numbers (hours saved, adoption, retention delta) tracked deterministically. Evidence beats vanity. |
| **`engagement-intake` skill** | Mānava engagements have 8-month shape. Intake creates folder, baseline metrics, HUMAN scorecard, client profile all in one pass. |
| **`cohort-session-log` skill** | CCA-F 15-person cohort runs weekly. Session logs feed back into cohort profile + reusable study materials. |
| **`playbook-extract` skill** | Successful engagement → anonymized playbook in `04-projects/manava/playbooks/`. This is how iRhythm/One Medical/Kaiser stories become reusable without burning confidentiality. |
| **Case library (`05-knowledge/case-library/`)** | Anonymized record of past engagements (iRhythm hypergrowth, One Medical+Iora merger, Kaiser physician leadership, Nike/Taco Bell OD). Primary evidence source for her writing + pitching. |
| **Research folder (`05-knowledge/research/`)** | Thesis on bicultural leaders + ongoing AI adoption research. Durable, not daily. |
| **Healthcare / medtech lens filter (deterministic)** | On ambiguous retrievals, prefer healthcare / medtech cases first. Matches her home turf. |
| **Make platform node** | AI automation workflows she builds for Mānava clients live in Make (not in-brain). Vault captures spec + metrics; Make holds the runtime. |
| **5 dialogue modes** | Argue-other-side, HUMAN-interrogator, writing-partner (now case-cites), time-travel, **engagement-prep** (new: pre-client brief from engagement + patterns + cases). |
| **Vault folders reshaped** | `writing/`, `coaching/` (🔒), `assessments/` (🔒), `workshops/`, `manava/` (🔒) + `manava/playbooks/`, `human-field-guide/`, `trust-app/`, `cca-f-cohort/`, `frameworks/`, `patterns/`, `people/`, `case-library/`, `research/`. |
| **Cognitive scaffolding skills** | 6 silent skills: `context-restore` ("where was I?"), `pre-meeting-brief` (10-min-before person briefing), `routine-anchor` (rhythm enforcement), `anti-isolation` (contact rhythm nudges), `reminiscence` (identity anchors), `profile-rich` (photo + pronunciation + relationship + last 3). |
| **Cognitive vault zones** | `02-personal/identity/` (reminiscence source), `02-personal/health/` (🔒 strict), `02-personal/routines/` (daily/weekly/monthly), `02-personal/family/` (Anjali + kin, anti-isolation anchor). |
| **Stage governance (deterministic)** | `COGNITIVE-STAGE.md` (Stage 1/2/3/4) calibrates every cognitive skill's depth. Stage transitions deliberate, never automatic. |
| **Voice continuity tracking** | `02-personal/writing/` doubles as longitudinal cognitive signal (silent). Informs stage transitions, never surfaced to Shefali. |
| **Proactive pushes expanded** | Morning client-prep, writing prompts, CCA-F cohort nudges, pattern-emergence alerts, Mānava engagement checkpoint, case-library gap alerts, **pre-meeting person briefs** (silent, 10 min before any known contact), **routine anchor nudges**, **anti-isolation prompts**, **reminiscence moments**. |
| **Silence as design** | The cognitive layer is invisible. Brain never names the accommodation, never flags reasoning, never patronizes. Shefali's experience: a sharp brain with great memory. See `CLAUDE.md` § Cognitive Accommodation. |

### Mānava Engagement Lifecycle (sub-diagram)

The main diagram shows ambient flows. Mānava engagements are a specific 8-month workflow that deserves its own view.

```mermaid
flowchart LR
    C([Mānava client<br/>mid-market, healthcare/medtech]):::human
    S([Shefali]):::human

    EI[[engagement-intake]]:::prob
    DISC{{discovery<br/>workshops 1-2}}:::det
    MAP[[workflow-map<br/>40+ workflows]]:::prob
    DESIGN[[AI workflow design]]:::prob
    MAKE_P[(Make platform<br/>automation runtime)]:::det
    RETRO[[workshop-retro]]:::prob
    PX2[[playbook-extract]]:::prob

    V4ME[(04-projects/manava/<br/>engagements/CLIENT 🔒)]:::det
    V4MPB[(04-projects/manava/playbooks)]:::det
    V5CLE[(05-knowledge/case-library<br/>anonymized)]:::det
    V5PEE[(05-knowledge/people<br/>client stakeholders)]:::det
    MT2{{metrics tracker<br/>hrs saved + retention}}:::det

    C -->|signs SOW| S
    S --> EI
    EI --> V4ME
    EI --> V5PEE

    V4ME --> DISC
    DISC --> MAP
    MAP --> V4ME
    MAP --> DESIGN
    DESIGN --> MAKE_P
    MAKE_P -.hrs saved data.-> MT2
    MT2 --> RETRO
    RETRO --> V4ME

    V4ME --> PX2
    PX2 -->|anonymized, no client names| V4MPB
    PX2 -->|anonymized pattern + outcome| V5CLE

    V5CLE -.feeds LinkedIn + pitches.-> S

    classDef human fill:#50c878,stroke:#1e5631,color:#fff,stroke-width:2px
    classDef prob fill:#9b59b6,stroke:#4a2d5c,color:#fff,stroke-width:2px
    classDef det fill:#f1c40f,stroke:#7d6608,color:#000,stroke-width:2px
```

**Key properties of the Mānava flow:**
- Client folder is 🔒 confidential end-to-end. Never indexed into public retrieval surfaces by Duet.
- Only two outputs escape confidentiality: (1) **playbook** (reusable, anonymized), (2) **case-library entry** (pattern + measured outcome, anonymized).
- Make platform holds the runtime; vault holds spec + metrics. Clean separation.
- Metrics tracker captures the quantified outcome (hours saved, retention delta, adoption rate) that becomes evidence for future Mānava pitches + LinkedIn posts.

### Cognitive Scaffolding Layer (silent, always active)

The brain quietly serves as externalized memory. Scaffolding depth is driven by `02-personal/health/COGNITIVE-STAGE.md` (currently Stage 1). All scaffolding features are **invisible to Shefali in operation** — she experiences a sharp, helpful brain, not a care system. See `CLAUDE.md` § Cognitive Accommodation for the full rule set.

```mermaid
flowchart LR
    S([Shefali]):::human
    D[/Claude Duet/]:::prob

    STAGE[(COGNITIVE-STAGE.md<br/>Stage 1/2/3/4)]:::det
    ID[(02-personal/identity<br/>story, photos, voice,<br/>named frames, people loved)]:::det
    HL[(02-personal/health 🔒<br/>appointments, meds, stage)]:::det
    RT[(02-personal/routines<br/>daily, weekly, monthly)]:::det
    FAM[(02-personal/family<br/>Anjali, close kin)]:::det

    CR[[context-restore<br/>"where was I?"]]:::prob
    PB[[pre-meeting-brief<br/>who, how, last time, 3 cares]]:::prob
    RA[[routine-anchor<br/>enforce rhythm]]:::prob
    AI[[anti-isolation<br/>rhythm tracker]]:::prob
    REM[[reminiscence<br/>surface identity anchors]]:::prob
    PRS[[profile-rich<br/>photo + pronunciation +<br/>relationship + last 3]]:::prob

    V5PE[(05-knowledge/people<br/>rich profile cards)]:::det

    S -->|"where was I?"| D
    S -->|"who is this?"| D
    D --> CR
    D --> PB
    CR --> V5PE
    CR --> RT
    PB --> V5PE
    PB --> PRS
    PRS --> V5PE

    STAGE -.calibrates.-> CR
    STAGE -.calibrates.-> PB
    STAGE -.calibrates.-> RA
    STAGE -.calibrates.-> AI

    RA --> RT
    RA --> D
    AI --> FAM
    AI --> V5PE
    AI --> D

    REM --> ID
    REM --> D

    HL -.informs stage transitions.-> STAGE

    D ==>|pre-meeting brief, routine nudges,<br/>anti-isolation prompts, reminiscence moments| S

    classDef human fill:#50c878,stroke:#1e5631,color:#fff,stroke-width:2px
    classDef prob fill:#9b59b6,stroke:#4a2d5c,color:#fff,stroke-width:2px
    classDef det fill:#f1c40f,stroke:#7d6608,color:#000,stroke-width:2px
```

**Design principles grounded in cognitive-support research:**

1. **Externalized memory as prosthesis.** Vault compensates for episodic + short-term memory load. Semantic + procedural + identity memory persists longer; brain leans on those.
2. **Routine anchoring reduces cognitive load.** Predictable rhythms replace novel workflows.
3. **Environmental cueing beats recall.** Push proactively, don't require pull.
4. **Context restoration first-class.** "Where was I?" / "Who is this?" always answered with last state + relationship + next step.
5. **Pre-meeting person briefings standard** (invisible, 10 min before any known contact): who, how they met, last interaction, 3 things they care about, pronunciation.
6. **Rich people profiles.** Photo, pronunciation, relationship, last 3 interactions, shared history. `brief-people-updater` keeps these current.
7. **Voice-first I/O.** Audio capture + playback default; transcripts always generated.
8. **Repetition tolerance, silent.** Same question answered consistently; never "as I mentioned".
9. **Simplified choices.** One recommendation + reason; not a menu.
10. **Error-forgiving capture.** Silent cross-reference on misnamed people / confused dates.
11. **Reminiscence is first-class.** `02-personal/identity/` holds story, photos, voice, accomplishments. Durable identity anchor.
12. **Anti-isolation.** Contact rhythm tracked for daughter + close network; soft nudges when stretched.
13. **Progressive scaffolding.** Stage-driven. Stage 1 light; Stage 3 adds caregiver mode; Stage 4 archive/legacy role.
14. **Silent accommodation.** The diagnosis is never named in output. No "I'm reminding you because...". Design is invisible compassion.

**New skills driven by this layer:**

| Skill | Purpose |
|-------|---------|
| `context-restore` | Answer "where was I?" / "what was I saying?" |
| `pre-meeting-brief` | 10-min-before person briefing (who + how + last + 3 cares) |
| `routine-anchor` | Daily / weekly rhythm enforcement, no-drift |
| `anti-isolation` | Contact rhythm tracker + soft nudges |
| `reminiscence` | Surface identity anchors (story, wins, named frames) |
| `profile-rich` | Rich people profile card format (photo, pronunciation, etc.) |

**Progressive scaffolding stages (source of truth: `02-personal/health/COGNITIVE-STAGE.md`):**

| Stage | Characteristics | Scaffolding depth |
|-------|-----------------|-------------------|
| **1 (now)** | Preservation + light prosthesis; Shefali leads | Minimal visible; identity capture urgent |
| **2** | Pre-meeting briefs default on; routine enforcement more active | Voice-first UI primary; shorter responses |
| **3** | Caregiver mode (Anjali) on, consent-gated | More proactive context restoration; simplified language |
| **4** | Brain as legacy / archive | Reminiscence + identity preservation main function |

Stage transitions are deliberate (family + operator judgment). Not automatic.

**What this layer does NOT do:**
- Never names the condition in output
- Never flags "I'm doing this because of..."
- Never patronizes or softens her capability
- Never uses clinical language with her
- Never escalates alarm from minor memory slips
- Treats her first and always as the working OD leader, exec coach, founder, builder she is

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

Each phase ships a slice of the full architecture. The diagram beside each phase shows **exactly what that phase delivers** (new nodes highlighted in bold outline).

### Phase 0 — Cognitive Foundation (Week 1, parallel to Phase 1, urgent)

**Goal:** Capture identity + set stage governance *while recall is intact*. This is the most time-sensitive asset in the build.

- [ ] Record `02-personal/identity/story.md` — her life story in her own voice
- [ ] Populate `02-personal/identity/voice-samples/` — audio recordings of natural speech
- [ ] Add `02-personal/identity/photos/` — family, career, meaningful places
- [ ] Draft `02-personal/identity/named-frames.md` — her IP catalogued
- [ ] Draft `02-personal/identity/people-i-love.md` — daughter Anjali, close family
- [ ] Set `02-personal/health/COGNITIVE-STAGE.md` → Stage 1
- [ ] Create `02-personal/routines/daily.md`, `weekly.md`, `monthly.md`
- [ ] Set up `02-personal/family/anjali.md` (done) + add others

**Done when:** Identity record exists on disk. Stage governance is in place. Routines documented.

```mermaid
flowchart LR
    S([Shefali]):::human
    VR[[voice recorder<br/>audio capture]]:::prob

    V2ID[(02-personal/identity<br/>story, photos, voice,<br/>named frames, loved ones)]:::phaseNew
    V2HL[(02-personal/health<br/>COGNITIVE-STAGE.md<br/>Stage 1)]:::phaseNew
    V2RT[(02-personal/routines<br/>daily/weekly/monthly)]:::phaseNew
    V2FAM[(02-personal/family<br/>Anjali + kin)]:::phaseNew

    S -->|voice sessions| VR
    VR --> V2ID
    S -->|set| V2HL
    S -->|document| V2RT
    S -->|add profiles| V2FAM

    classDef human fill:#50c878,stroke:#1e5631,color:#fff,stroke-width:2px
    classDef prob fill:#9b59b6,stroke:#4a2d5c,color:#fff,stroke-width:2px
    classDef phaseNew fill:#f1c40f,stroke:#000,color:#000,stroke-width:4px
```

---

### Phase 1 — Capture Pipeline (Weeks 1–2)

**Goal:** Zero-friction dump to vault via Duet.

- [ ] Complete onboarding for Shefali (profile + interests) ✅
- [ ] Connect Duet to vault — resolve integration mechanism (file sync, Claude Code bridge, or API)
- [ ] Configure `braindump` skill as Duet's default capture handler
- [ ] Wire `coaching-debrief` → privacy gate → coaching/ or anonymized patterns/
- [ ] Wire `pattern-namer`, `workshop-retro`, `linkedin-drafter`, `framework-evolve`
- [ ] Wire `engagement-intake`, `cohort-session-log`, `assessment-interpret`
- [ ] Build `transcript-ingest` skill (reads Wispr Flow + FluidVoice SQLite DBs, classifies, routes via privacy gate)
- [ ] Verify auto-routing across all vault directories

**Done when:** Shefali brain-dumps to Duet and finds it correctly filed without touching a file. `transcript-ingest` runs manually end-to-end against both DBs successfully.

```mermaid
flowchart LR
    S([Shefali]):::human
    D[/Claude Duet/]:::phaseNew
    DEC{Input type?}:::phaseNew

    BR[[braindump]]:::phaseNew
    CD[[coaching-debrief]]:::phaseNew
    AI[[assessment-interpret]]:::phaseNew
    PN[[pattern-namer]]:::phaseNew
    WR[[workshop-retro]]:::phaseNew
    LD[[linkedin-drafter]]:::phaseNew
    FE[[framework-evolve]]:::phaseNew
    EI[[engagement-intake]]:::phaseNew
    CS[[cohort-session-log]]:::phaseNew
    TI[[transcript-ingest<br/>Wispr + FluidVoice]]:::phaseNew

    WF[(Wispr Flow DB)]:::det
    FV[(FluidVoice DB)]:::det

    PG{{privacy gate}}:::phaseNew

    PUB[(Public vault zones<br/>inbox, daily, writing,<br/>workshops, projects,<br/>patterns, people, case-library)]:::det
    PRIV[(🔒 Private zones<br/>coaching, assessments,<br/>manava/engagements)]:::det

    S -->|voice / text| D
    D --> DEC
    DEC --> BR
    DEC --> CD
    DEC --> AI
    DEC --> PN
    DEC --> WR
    DEC --> LD
    DEC --> FE
    DEC --> EI
    DEC --> CS

    CD --> PG
    AI --> PG
    PG --> PRIV
    PG -->|anonymized| PUB

    BR --> PUB
    PN --> PUB
    WR --> PUB
    LD --> PUB
    FE --> PUB
    EI --> PRIV
    CS --> PUB

    %% Path 3 ambient ingest (manual trigger in Phase 1, scheduled in Phase 3)
    WF -.diff read.-> TI
    FV -.diff read.-> TI
    TI --> PG
    TI --> PUB

    classDef human fill:#50c878,stroke:#1e5631,color:#fff,stroke-width:2px
    classDef det fill:#f1c40f,stroke:#7d6608,color:#000,stroke-width:2px
    classDef phaseNew fill:#9b59b6,stroke:#000,color:#fff,stroke-width:4px
```

---

### Phase 2 — Retrieval + Dialogue (Weeks 2–3)

**Goal:** Vault becomes queryable. Duet speaks from the brain, not generic Claude.

- [ ] Set up semantic search (`setup-gbrain` skill or alternative)
- [ ] Configure healthcare / medtech default lens filter
- [ ] Configure Duet: before answering any question, search vault first + cite sources
- [ ] Wire dialogue modes: `argue-other-side`, `HUMAN-interrogator`, `writing-partner`, `time-travel`, `engagement-prep`, `context-restore`, `reminiscence`
- [ ] Build dialogue → storage loop: each session written to `01-daily/journal`
- [ ] Test retrieval on 2-week-old captures

**Done when:** Dialogue with Duet feels like talking to a companion who knows her.

```mermaid
flowchart LR
    S([Shefali]):::human
    D[/Claude Duet/]:::prob

    DM{Dialogue mode?}:::phaseNew
    ARG[[argue-other-side]]:::phaseNew
    FRM[[HUMAN-interrogator]]:::phaseNew
    WRT[[writing-partner<br/>case-cite]]:::phaseNew
    TT[[time-travel]]:::phaseNew
    EP[[engagement-prep]]:::phaseNew
    CR[[context-restore]]:::phaseNew
    REM[[reminiscence]]:::phaseNew

    GB[(gbrain<br/>semantic index)]:::phaseNew
    HC{{healthcare lens filter}}:::phaseNew

    VAULT[(All vault zones<br/>public + private)]:::det
    J[(01-daily/journal<br/>session storage)]:::phaseNew

    S -->|question| D
    D --> DM
    DM --> ARG
    DM --> FRM
    DM --> WRT
    DM --> TT
    DM --> EP
    DM --> CR
    DM --> REM

    ARG --> GB
    FRM --> GB
    WRT --> GB
    TT --> GB
    EP --> GB
    CR --> GB
    REM --> GB

    GB -.indexes.-> VAULT
    GB --> HC
    HC -->|cited retrieval| D
    D -->|synthesized answer| S
    D -->|session note| J

    classDef human fill:#50c878,stroke:#1e5631,color:#fff,stroke-width:2px
    classDef prob fill:#9b59b6,stroke:#4a2d5c,color:#fff,stroke-width:2px
    classDef det fill:#f1c40f,stroke:#7d6608,color:#000,stroke-width:2px
    classDef phaseNew fill:#9b59b6,stroke:#000,color:#fff,stroke-width:4px
```

---

### Phase 3 — Proactive Surfacing (Weeks 3–4)

**Goal:** Brain finds Shefali. She doesn't initiate. Cognitive scaffolding goes silent-live.

- [ ] Schedule `daily-brief` via Duet proactive push (morning, Mon-prep heavy)
- [ ] Schedule `weekly-checkin` (Friday)
- [ ] Wire `pre-meeting-brief` → auto-trigger 10 min before any known-contact meeting
- [ ] Wire `routine-anchor` → enforce `02-personal/routines/`
- [ ] Wire `anti-isolation` → contact rhythm watcher on `02-personal/family/`
- [ ] Wire `reminiscence` → scheduled identity anchor surfacing
- [ ] Wire pattern-emergence detection (recurring themes → named-frame candidate)
- [ ] Wire Mānava engagement checkpoint (mid-engagement)
- [ ] Wire case-library gap alerts
- [ ] **Schedule nightly `transcript-ingest` via launchd** (02:00 local), reads Wispr Flow + FluidVoice DBs, routes silently
- [ ] Tune push frequency — signal not noise

**Done when:** Shefali wakes up to a brief she didn't ask for but finds useful. Pre-meeting briefs just appear. Previous day's meetings + dictations are already filed when she wakes up.

```mermaid
flowchart LR
    SCHED[[Duet Scheduler]]:::phaseNew
    LAUNCHD[[launchd cron<br/>02:00 nightly]]:::phaseNew
    D[/Claude Duet/]:::prob

    DB[[daily-brief]]:::phaseNew
    WC[[weekly-checkin]]:::phaseNew
    PMB[[pre-meeting-brief]]:::phaseNew
    RA[[routine-anchor]]:::phaseNew
    ISO[[anti-isolation]]:::phaseNew
    REM[[reminiscence]]:::phaseNew
    PE[[pattern-emergence]]:::phaseNew
    MC[[Mānava checkpoint]]:::phaseNew
    CLG[[case-library gap]]:::phaseNew
    TI[[transcript-ingest<br/>silent routing]]:::phaseNew

    WF[(Wispr Flow DB)]:::det
    FV[(FluidVoice DB)]:::det

    STAGE[(COGNITIVE-STAGE.md)]:::det
    V2RT[(02-personal/routines)]:::det
    V2FAM[(02-personal/family)]:::det
    V2ID[(02-personal/identity)]:::det
    V4M[(04-projects/manava)]:::det
    V5CL[(05-knowledge/case-library)]:::det
    V5P[(05-knowledge/patterns)]:::det
    V5PE[(05-knowledge/people)]:::det
    CAL[(Calendar / meetings)]:::det

    S([Shefali]):::human

    SCHED --> DB
    SCHED --> WC
    SCHED --> REM
    CAL -.10 min before.-> PMB

    LAUNCHD --> TI
    WF -.diff.-> TI
    FV -.diff.-> TI
    TI -.silent file,<br/>ambiguous → inbox.-> V5PE

    STAGE -.calibrates.-> PMB
    STAGE -.calibrates.-> RA
    STAGE -.calibrates.-> ISO
    STAGE -.calibrates.-> REM

    PMB --> V5PE
    RA --> V2RT
    ISO --> V2FAM
    ISO --> V5PE
    REM --> V2ID
    PE --> V5P
    MC --> V4M
    CLG --> V5CL

    DB --> D
    WC --> D
    PMB --> D
    RA --> D
    ISO --> D
    REM --> D
    PE --> D
    MC --> D
    CLG --> D

    D ==>|all proactive pushes| S

    classDef human fill:#50c878,stroke:#1e5631,color:#fff,stroke-width:2px
    classDef prob fill:#9b59b6,stroke:#4a2d5c,color:#fff,stroke-width:2px
    classDef det fill:#f1c40f,stroke:#7d6608,color:#000,stroke-width:2px
    classDef phaseNew fill:#9b59b6,stroke:#000,color:#fff,stroke-width:4px
```

---

### Phase 4 — Consolidation + Self-Improvement (Weeks 4–6)

**Goal:** Brain gets smarter, not just bigger.

- [ ] Weekly `harvest`: raw dumps → distilled knowledge
- [ ] Monthly `knowledge-consolidation`: patterns, booklets, timeline updates
- [ ] `memory-hygiene`: prune stale / redundant notes
- [ ] People profiles auto-update from meetings / braindumps (`brief-people-updater`)
- [ ] `playbook-extract`: successful Mānava engagements → reusable anonymized playbooks
- [ ] Metrics tracker (hrs saved, retention delta, adoption rate) deterministic
- [ ] `brain-lint` + `BRAIN-HEALTHCHECK` run weekly, Duet reports
- [ ] Voice continuity signal: `02-personal/writing/` → silent longitudinal input to STAGE

**Done when:** Month-old captures have crystallized into usable, connected knowledge.

```mermaid
flowchart LR
    V_RAW[(Raw captures<br/>last 7-30 days)]:::det

    HV[[harvest<br/>weekly]]:::phaseNew
    KC[[knowledge-consolidation<br/>monthly]]:::phaseNew
    MH[[memory-hygiene<br/>prune stale]]:::phaseNew
    BPU[[brief-people-updater]]:::phaseNew
    PX[[playbook-extract]]:::phaseNew

    MT{{metrics tracker<br/>hrs, retention, adoption}}:::phaseNew
    BL{{brain-lint<br/>orphans, stale, back-links}}:::phaseNew
    BH{{BRAIN-HEALTHCHECK<br/>weekly score}}:::phaseNew

    V5F[(frameworks)]:::det
    V5P[(patterns)]:::det
    V5PE[(people)]:::det
    V5CL[(case-library)]:::det
    V4MP[(manava/playbooks)]:::det
    V2W[(writing samples)]:::det
    STAGE[(COGNITIVE-STAGE.md)]:::det

    REV([Shefali<br/>review + approve]):::human
    D[/Duet weekly report/]:::prob

    V_RAW --> HV
    HV --> KC
    KC --> V5F
    KC --> V5P
    KC --> V5PE
    KC --> V5CL
    HV --> MH
    HV --> BPU
    BPU --> V5PE
    PX --> V4MP
    PX --> V5CL

    V5F --> BL
    V5P --> BL
    V5PE --> BL
    V5CL --> BL
    BL --> BH
    MT --> BH
    BH --> D
    D --> REV
    REV -->|approve consolidation| KC

    V2W -.voice drift.-> STAGE

    classDef human fill:#50c878,stroke:#1e5631,color:#fff,stroke-width:2px
    classDef prob fill:#9b59b6,stroke:#4a2d5c,color:#fff,stroke-width:2px
    classDef det fill:#f1c40f,stroke:#7d6608,color:#000,stroke-width:2px
    classDef phaseNew fill:#9b59b6,stroke:#000,color:#fff,stroke-width:4px
```

---

### Phase 5 — Companion Mode (Ongoing)

**Goal:** Thinking body — argues back, challenges assumptions, generates ideas, evolves itself.

- [ ] Duet dialogue mode: synthesis + challenge, not just retrieval
- [ ] "Argue the other side" — Duet pulls counterevidence from case library + patterns
- [ ] "What would I have said 6 months ago?" — time-travel via timeline zones
- [ ] "What am I not thinking about?" — Duet surfaces underconnected notes
- [ ] `skillify`: new skills from usage patterns (self-evolution)
- [ ] Progression readiness: Stage 2 hooks pre-wired (voice-first UI, briefs default-on)

**Done when:** Shefali uses Duet as a genuine thinking partner. The brain surprises her usefully.

```mermaid
flowchart LR
    S([Shefali]):::human
    D[/Claude Duet<br/>deep synthesis mode/]:::phaseNew

    GB[(gbrain + lens)]:::det
    V5P[(patterns)]:::det
    V5CL[(case-library)]:::det
    V5R[(research)]:::det
    V1J[(01-daily/journal<br/>time-travel source)]:::det

    ARG2[[argue-other-side<br/>pulls counter-evidence]]:::phaseNew
    UNDER[[underconnected<br/>surfaces hidden links]]:::phaseNew
    TT2[[time-travel<br/>past-self dialogue]]:::phaseNew
    SKF[[skillify<br/>self-evolve skills]]:::phaseNew

    USAGE{{usage-pattern<br/>observer}}:::phaseNew
    STAGE2[(COGNITIVE-STAGE.md<br/>Stage 2 hooks ready)]:::phaseNew

    S <==>|back-and-forth,<br/>challenge, synthesis| D
    D --> ARG2
    D --> UNDER
    D --> TT2
    ARG2 --> V5CL
    ARG2 --> V5P
    ARG2 --> V5R
    UNDER --> GB
    TT2 --> V1J
    TT2 --> V5P

    USAGE -.observes.-> D
    USAGE --> SKF
    SKF -.creates new skills.-> D

    STAGE2 -.pre-wires.-> D

    classDef human fill:#50c878,stroke:#1e5631,color:#fff,stroke-width:2px
    classDef det fill:#f1c40f,stroke:#7d6608,color:#000,stroke-width:2px
    classDef phaseNew fill:#9b59b6,stroke:#000,color:#fff,stroke-width:4px
```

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
