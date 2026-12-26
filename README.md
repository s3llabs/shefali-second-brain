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

    MORN[/🟣 Claude Duet<br/>sends you a brief<br/>“3 things worth knowing today”/]:::duet
    ACK([👤 You reply in Duet:<br/>yes · not today · change this]):::human

    DAY([👤 Your workday begins<br/>coaching · meetings · workshops · writing]):::human

    FV[🎙️ FluidVoice<br/>captures your meetings<br/>in the background]:::mic
    WF[🎙️ Wispr Flow<br/>captures your quick thoughts<br/>when you press the hotkey]:::mic

    PRE[/🟣 Claude Duet<br/>pops a pre-meeting brief<br/>10 min before any call/]:::duet

    ASK([👤 Need something?<br/>Open Claude Duet.<br/>Type or speak.]):::human
    ANS[/🟣 Claude Duet answers<br/>from YOUR own notes,<br/>not from the internet/]:::duet

    EVE([👤 Evening ritual<br/>Press Wispr Flow hotkey.<br/>Speak for 5 minutes.]):::human
    WF2[🎙️ Wispr Flow<br/>captures your evening dump]:::mic

    NIGHT[🛏️ 2 AM — your Mac runs a quiet job.<br/>Yesterday's recordings → filed into the brain.<br/>Patterns surface. Notes connect.<br/>You never see this happen.]:::bg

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

### What you can ask Claude Duet, anytime

Just open the Duet thread. Type or speak:

- *"Who is Priya again?"* — Duet reminds you.
- *"Where was I on the Mānava proposal?"* — Duet brings back your last thought.
- *"Help me write a LinkedIn post about yesterday's coaching session."* — Duet drafts it in your voice.
- *"Argue the other side of my HUMAN framework."* — Duet challenges you from your own notes.
- *"What was I saying about identity threat six months ago?"* — Duet time-travels.

### What stays private

- 🔒 **Coaching sessions stay private.** Nothing from a coaching call ever becomes a public note.
- 🔒 **Client work stays private.** Your Mānava client folders are yours alone.
- 🤫 **No noise.** Three gentle nudges per day at most. No pings during meetings.
- 🙂 **No lectures.** Claude is a companion, not a coach-of-you.

---

*Built on [Claude Code](https://claude.ai/code) + [Wispr Flow](https://wisprflow.ai) + [FluidVoice](https://fluidvoice.com). Architecture in [`DEVELOPERS-GUIDE.md`](DEVELOPERS-GUIDE.md).*

> **Reminder:** All conversations with your brain happen inside the `shefali-second-brain` project in Claude Code. Never in a new chat. Never in the regular Claude app. Always here.
