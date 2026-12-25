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

## How You Use It

```mermaid
flowchart TB
    MORN([☀️ Morning<br/>A short brief is waiting.<br/>Three things worth knowing today.]):::human
    ACK([You reply:<br/>yes · not today · change this]):::human

    DAY([💬 During your day<br/>You talk, meet, coach, write, think out loud.<br/>Nothing extra to do.]):::human
    LISTEN[🤫 The brain listens quietly in the background.<br/>Nothing escapes. Nothing leaks.]:::bg

    ASK([❓ Need something?<br/>Ask Claude, in words.<br/>“Who is this?” · “Where was I?” ·<br/>“Help me write about yesterday.”]):::human
    ANS[/💡 Claude answers from your own notes,<br/>not from a stranger's brain./]:::brain

    PRE[/📞 Before a meeting<br/>A short brief appears.<br/>Who they are · what you last discussed ·<br/>what matters to them./]:::brain

    EVE([🌙 Evening<br/>Five minutes of voice.<br/>One observation from today./]):::human

    NIGHT[🛏️ Overnight<br/>The brain organises itself.<br/>Patterns surface. Notes connect.]:::bg

    TOM([☀️ Tomorrow<br/>Starts with a sharper brain,<br/>not an empty one.]):::human

    MORN --> ACK
    ACK --> DAY
    DAY -.ambient.-> LISTEN
    DAY --> ASK
    ASK --> ANS
    ANS --> DAY
    DAY --> PRE
    PRE --> DAY
    DAY --> EVE
    EVE --> NIGHT
    NIGHT --> TOM
    TOM --> MORN

    classDef human fill:#50c878,stroke:#1e5631,color:#fff,stroke-width:2px
    classDef brain fill:#9b59b6,stroke:#4a2d5c,color:#fff,stroke-width:2px
    classDef bg fill:#f1c40f,stroke:#7d6608,color:#000,stroke-width:2px
```

### The two things you do

| When | What you do | How long |
|------|-------------|----------|
| ☀️ **Morning** | Read the brief. Reply once. | ~5 seconds |
| 🌙 **Evening** | Speak for 5 minutes about your day. | 5 minutes |

That's it. Everything else is optional or happens on its own.

### What you can ask anytime

- *"Who is this person?"* — Claude reminds you.
- *"Where was I?"* — Claude brings back your last thought on it.
- *"Help me write a post about yesterday."* — Claude drafts it in your voice.
- *"Argue the other side."* — Claude challenges you, from your own notes.
- *"What was I saying about X six months ago?"* — Claude time-travels.

Just ask. In words.

### What the brain never does

- 🔒 **Coaching sessions stay private.** Nothing from a coaching call ever becomes a public note.
- 🔒 **Client work stays private.** Your Mānava client folders are yours alone.
- 🤫 **No noise.** Three gentle nudges per day at most. No pings during meetings.
- 🙂 **No lectures.** Claude is a companion, not a coach-of-you.

---

*Built on [Claude Code](https://claude.ai/code) + [Claude Duet](https://claude.com/product/claude-duet). For the architecture behind the scenes, see [`DEVELOPERS-GUIDE.md`](DEVELOPERS-GUIDE.md).*
