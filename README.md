# Shefali's Second Brain

Your thinking companion. Holds your memory. Speaks your language.

---

## Set Up (one command, 5 minutes)

Open **Terminal**. Paste:

```
./setup.sh
```

Press **Enter**. Approve the one sign-in window that opens. Done.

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

*Built on [Claude Code](https://claude.ai/code) + [Claude Duet](https://claude.com/product/claude-duet) + [Wispr Flow](https://wisprflow.ai) + [FluidVoice](https://fluidvoice.com). Architecture in [`DEVELOPERS-GUIDE.md`](DEVELOPERS-GUIDE.md).*
