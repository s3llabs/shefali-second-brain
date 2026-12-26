# Shefali's Second Brain

Your thinking companion. Holds your memory. Speaks your language.

---

## Before You Start — the one thing you must understand

This brain runs on **Claude Code** — not the regular Claude chat you may already use.

| App | What it is | Does the brain work here? |
|-----|-----------|--------------------------|
| **Claude.ai** (browser or desktop) | Regular Claude chat | ❌ No. Can't read your vault or run scripts. |
| **Claude Code** (desktop app) | Claude with access to your Mac's files | ✅ Yes. This is the one. |

Install Claude Code from [claude.ai/code](https://claude.ai/code). It looks similar to the regular Claude app but it can read and write files on your Mac, which is how the brain works.

**What powers everything — CLAUDE.md**

Inside this folder there is a file called `CLAUDE.md`. It is the brain's brain. It tells Claude:

- Who you are (your full background, voice, role, working style)
- How to route what you say (coaching notes → private; LinkedIn draft → writing folder; etc.)
- To search your vault before answering any question about your work
- To log every conversation silently, so you never lose context between sessions
- How to handle everything privately and without asking you questions

**None of this works unless CLAUDE.md is loaded.** CLAUDE.md loads automatically when you open Claude Code with this folder set as the project. That is the only setup step that matters.

**All your second brain conversations must happen inside this project.** A new chat outside this project is just regular Claude — it knows nothing about your vault, your notes, or you.

---

## Set Up (one command, 5 minutes)

**Step 1 — Run the installer.** Open **Terminal**. Paste:

```bash
cd ~/shefali-second-brain && ./setup.sh
```

This installs the nightly recording import (runs at 2am), the morning brief (runs at 6:30am Mon–Fri), and imports your last 90 days of recordings.

**Step 2 — Open Claude Code and add this folder as your project.**

1. Open Claude Code (desktop app)
2. Click **New Project** → **Open Folder** → select `shefali-second-brain`
3. That's it. The brain is live. Every chat you start inside this project has the full brain loaded.

**Step 3 — Pin the project.** Keep it at the top. Every second brain conversation starts here, not in a new chat.

You now have **two things** to do each day. Everything else happens on its own.

---

## Your Tools

Three apps do the work. All installed by `setup.sh`.

| Tool | What it is | What you use it for |
|------|------------|---------------------|
| 🟣 **Claude Duet** | A messaging app from Anthropic. Chat thread, always open on your phone + Mac. | Reading briefs. Asking questions. Getting pre-meeting reminders. |
| 🎙️ **Wispr Flow** | A dictation tool. Press a hotkey, speak, it types for you. | Quick thoughts throughout the day. Evening voice dump. |
| 🎙️ **FluidVoice** | A meeting transcription tool. Runs quietly during calls. | Meetings, coaching calls, workshops. Captured automatically. |

**You never open a folder. You never touch a file.** The three tools above are the only things you interact with.

---

## How You Use It

```mermaid
flowchart TB
    SHE([👤 Shefali<br/>on iPhone or Mac]):::human

    MORN[/🟣 Claude Duet<br/>sends you a brief<br/>”3 things worth knowing today”/]:::duet
    ACK([👤 You reply in Duet:<br/>yes · not today · change this]):::human

    DAY([👤 Your workday begins<br/>coaching · meetings · workshops · writing]):::human

    FV[🎙️ FluidVoice<br/>captures your meetings<br/>in the background]:::mic
    WF[🎙️ Wispr Flow<br/>captures your quick thoughts<br/>when you press the hotkey]:::mic

    PRE[/🟣 Claude Duet<br/>pops a pre-meeting brief<br/>10 min before any call/]:::duet

    ASK([👤 Need something?<br/>Open Claude Duet.<br/>Type or speak.]):::human
    ANS[/🟣 Claude Duet answers<br/>from YOUR own notes,<br/>not from the internet/]:::duet

    OTHER([👤 Working in another<br/>Claude project<br/>e.g. Yaadein, Mānava]):::human
    BPULL[/🧠 type “brain: topic”<br/>vault context loads<br/>into that chat/]:::duet
    BPUSH[🧠 type “save to brain: ...”<br/>files to vault instantly<br/>no waiting/]:::bg

    EVE([👤 Evening ritual<br/>Press Wispr Flow hotkey.<br/>Speak for 5 minutes.]):::human
    WF2[🎙️ Wispr Flow<br/>captures your evening dump]:::mic

    NIGHT[🛏️ 2 AM — your Mac runs a quiet job.<br/>Wispr dictations + FluidVoice meetings + Claude chats → filed into the brain.<br/>Patterns surface. Notes connect.<br/>You never see this happen.]:::bg

    TOM[/🟣 Tomorrow's brief is ready<br/>when you wake up/]:::duet

    SHE --> MORN
    MORN --> ACK
    ACK --> DAY
    DAY -.ambient.-> FV
    DAY -.when you hit hotkey.-> WF
    DAY --> PRE
    PRE --> DAY
    DAY --> ASK
    ASK --> ANS
    ANS --> DAY
    DAY -.in another project.-> OTHER
    OTHER --> BPULL
    BPULL --> OTHER
    OTHER --> BPUSH
    BPUSH --> NIGHT
    DAY --> EVE
    EVE --> WF2
    WF2 --> NIGHT
    NIGHT --> TOM
    TOM --> SHE

    classDef human fill:#50c878,stroke:#1e5631,color:#fff,stroke-width:2px
    classDef duet fill:#9b59b6,stroke:#4a2d5c,color:#fff,stroke-width:2px
    classDef mic fill:#e74c3c,stroke:#8a2a3a,color:#fff,stroke-width:2px
    classDef bg fill:#f1c40f,stroke:#7d6608,color:#000,stroke-width:2px
```

### The two things you do every day

| When | What you do | Where | How long |
|------|-------------|-------|----------|
| ☀️ **Morning** | Read the brief. Reply once. | 🟣 Claude Duet | ~5 seconds |
| 🌙 **Evening** | Press Wispr hotkey. Speak about your day. | 🎙️ Wispr Flow | 5 minutes |

That's it.

### Ways to use the second brain

**1. Morning brief — 5 seconds.**
Your brief arrives in Claude Duet at 6:30 AM Mon–Fri. Read it. Reply once (yes / not today / change this). Done.

**2. Evening voice dump — 5 minutes.**
Press the Wispr Flow hotkey. Speak about your day. Everything you say gets filed into the vault tonight at 2 AM — no action needed.

**3. Ask anything from your Duet project.**
Open the second brain project in Claude Code. Type or speak:

- *"Who is Priya again?"* — pulls her profile.
- *"Where was I on the Mānava proposal?"* — surfaces your last thought on it.
- *"Help me write a LinkedIn post about yesterday's coaching session."* — drafts in your voice.
- *"Argue the other side of my HUMAN framework."* — challenges you from your own notes.
- *"What was I saying about identity threat six months ago?"* — time-travels through your vault.

**4. Work in another Claude project, with your brain.**
You are in the Yaadein project. You remember your second brain has notes on the Yaad framework. Without leaving Yaadein:

- Type `brain: Yaad framework` → vault context loads into this chat.
- Think, work, refine with the full context of your Yaadein project already in the conversation.
- Type `save to brain: [your updated thinking]` → files to the vault immediately. No waiting for 2 AM.

This works in any Claude Code project — Yaadein, Mānava, trust-app, anything.

**5. Passive capture — nothing to do.**
Every day at 2 AM, your Mac automatically files:
- All Wispr Flow dictations from the day → filed by topic
- All FluidVoice meeting recordings → filed as meeting notes
- All Claude Duet conversations → filed by what was discussed

You can also trigger this yourself anytime — open Terminal, run:
```bash
python3 ~/shefali-second-brain/.claude/skills/transcript-ingest/scripts/ingest.py --vault ~/shefali-second-brain
```

### What stays private

- 🔒 **Coaching sessions stay private.** Nothing from a coaching call ever becomes a public note.
- 🔒 **Client work stays private.** Your Mānava client folders are yours alone.
- 🤫 **No noise.** Three gentle nudges per day at most. No pings during meetings.
- 🙂 **No lectures.** Claude is a companion, not a coach-of-you.

---

## How things get into the vault

There are exactly two ways to put something in on an ongoing basis. But first — on first setup, something important happens automatically.

**On first setup (one time only):** `setup.sh` imports your entire existing Claude conversation history — every conversation you have ever had across all your Claude Code projects. All of it is classified and filed into the vault before you have your first second brain session. The brain starts knowing you, not learning you from scratch.

There are then exactly two ways to add things on an ongoing basis. You never open a folder or touch a file directly.

**Method 1 — Ask Duet.** Type or speak what's on your mind. Duet files it automatically.

> *"Note that I'm thinking about reframing the HUMAN onboarding section."*
> *"Log today's coaching session with Priya — here's what happened…"*
> *"Remember that the Mānava proposal deadline moved to January 10."*

**Method 2 — Run `/harvest`.** Once a week (or whenever you feel like it), type `/harvest` in your Duet thread. The brain surfaces patterns from the last 7 days and writes them into your knowledge base. That's it.

The 2 AM cron job handles everything else: Wispr Flow dictations, FluidVoice meeting transcripts, and all your Claude Duet conversations from the day — all filed silently while you sleep.

---

## What goes inside the vault (and what doesn't)

The brain uses a simple 8-step filter, applied in order. First match wins.

| Step | Rule | What gets dropped / where it goes |
|------|------|------------------------------------|
| 1 | Too short or looks like a password | **Dropped.** Under 3 seconds or 10 characters, or matches a login pattern. |
| 2 | Mentions a coachee by name | **Private coaching folder.** Never surfaces in public notes. |
| 3 | Mentions Mānava / client name | **Private Mānava folder.** |
| 4 | Long meeting or FluidVoice recording | **Meetings folder** (`03-professional/meetings/`). |
| 5 | Mentions a known project by keyword | **That project's braindumps folder** (see table below). |
| 6 | Long monologue, low reflection | **Writing drafts** (`02-personal/writing/`). |
| 7 | Reflective — feelings, gratitude, "today I…" | **Journal** (`01-daily/journal/`). |
| 8 | Anything else | **Triage inbox** (`00-inbox/transcripts-to-triage/`) for you to sort later. |

**Examples of what phrase triggers which route:**

| You say | Goes to |
|---------|---------|
| *"I've been thinking about skill-relevance anxiety again…"* | Writing drafts |
| *"Today's session with [coachee name] was about trust…"* | Private coaching folder |
| *"Quick note on Yaadein — the voice capture flow needs work"* | `04-projects/yaadein/braindumps/` |
| *"Mahfil planning — we need to confirm the venue by Friday"* | `04-projects/mahfil/braindumps/` |
| *"I felt really proud of what happened in the workshop today"* | Journal |
| *"CCA-F cohort — this week's prep topic is tool use"* | `04-projects/cca-f-cohort/braindumps/` |
| *"The Mānava proposal draft is at 80%"* | Private Mānava folder |
| Short one-liner with no keywords | Triage inbox |

---

## What's in each folder

The vault has seven top-level folders. Here is what lives in each and why.

| Folder | What it holds | Why it exists |
|--------|--------------|---------------|
| `00-inbox/` | Unclassified captures + config files | Landing zone before routing. Gets processed by `/harvest`. |
| `01-daily/` | Morning briefs, ingest logs, journal entries | Daily rhythm. The brain's heartbeat. |
| `02-personal/` | Writing drafts, reflections, health notes | Your private thinking space. Never surfaced publicly. |
| `03-professional/` | Coaching session notes, meeting notes, strategy docs | Work memory. Coaching lane is fully private. |
| `04-projects/` | Per-project braindumps and planning | One folder per active project. See below. |
| `05-knowledge/` | People profiles, frameworks, named patterns, case library | Long-term memory. The brain's reference layer. |
| `06-templates/` | Note templates | Used by ingest scripts. You never open this. |

**Active projects and their trigger keywords:**

| Folder | Project | What routes here |
|--------|---------|-----------------|
| `04-projects/yaadein/` | Yaadein memory app | "yaadein", "memory app", "memories app" |
| `04-projects/mahfil/` | Mahfil gatherings | "mahfil" |
| `04-projects/trust-app/` | Psychological safety app | "trust app", "team trust" |
| `04-projects/cca-f-cohort/` | Claude certification cohort | "cca-f", "claude certification", "claude certified" |
| `04-projects/manava/` | Mānava client work | "manava", "talent partners" (private) |
| `04-projects/human-field-guide/` | HUMAN framework | "human framework", "identity threat" |

**Why people profiles matter.** The file `05-knowledge/people/` contains a profile for every coachee and key contact. The routing engine reads these files at ingest time. If a transcript mentions a coachee's name, it is automatically filed in the private coaching folder — never in a shared space. If a profile is missing, the name won't be recognised and that privacy gate won't fire. Keep profiles current.

---

## How to add or update something in the brain

**Add a new coachee (so their transcripts stay private).**
In your Duet thread: *"Create a people profile for [Name] — they are a coachee."*
The brain writes `05-knowledge/people/[name].md` with `#coachee` tagged. Done.

**Add a new project.**
In your Duet thread: *"Create a project folder for [Project Name]. Keywords: [word1], [word2]."*
The brain creates `04-projects/[project-name]/PROJECT-OVERVIEW.md` and updates the routing keywords. Any future transcript mentioning those keywords will file there automatically.

**Update a person's profile.**
Just mention new context in conversation: *"Remember that Priya is now at a new company — she moved to Kaiser last month."*
Duet updates the profile file silently.

**Add a Mānava client (so their transcripts stay private).**
In your Duet thread: *"Add [Company] as a Mānava client."*
The brain adds `04-projects/manava/engagements/[company]/CLIENT.md`. Their name will then trigger the private routing gate.

---

*Built on [Claude Code](https://claude.ai/code) + [Wispr Flow](https://wisprflow.ai) + [FluidVoice](https://fluidvoice.com). Architecture in [`DEVELOPERS-GUIDE.md`](DEVELOPERS-GUIDE.md).*

> **Reminder:** All conversations with your brain happen inside the `shefali-second-brain` project in Claude Code. Never in a new chat. Never in the regular Claude app. Always here.
