---
type: project
project: trust-app
status: in-development
created: 2026
owner: Shefali
tags: ["#build", "#claude-code", "#psychological-safety"]
---

# Trust App

## Purpose

Team-trust / psychological-safety app. Puts the leader in the role of ongoing coach for their team, not just the two days of a workshop.

## The Problem It Solves

> "Workshops are one-and-done. People leave energized, spend two weeks sliding back into their default patterns, and the insight evaporates because nothing kept it front and center. My app changes that."

Every team member's personality style, communication preference, shadow side, cognitive preference, feedback style, and energy style stays visible and alive. The team keeps developing each other.

**Psychological safety isn't an event. It becomes a practice.**

## Strategic Framing

This is the proof of concept for her larger thesis: **domain expertise is the blueprint for the next tool**. She didn't learn to code to build this — she built it because she understood the problem.

She writes about this positioning publicly: non-technical experts should be building tools, not consuming them.

## Stack

- **Claude Code** (primary dev interface)
- **VS Code** (editor)
- **Node.js** (runtime)
- **Supabase** (backend / auth / db)
- **GitHub** (version control)
- **Vercel** (deployment)

## Learning Context

Built as part of her **0to100Xengineer** GenAI program (6-month). First real app. Shipped as a non-developer.

## Design Principles

- Leader-as-coach model, not HR-dashboard model
- Visible all year, not just at workshop time
- Rooted in assessment data (MBTI, DISC equivalents) but not another assessment tool
- Low friction, high recurrence
- No jargon

## Status

- v1 in Claude Code, pre-public
- Required reading applied: *The Mom Test* by Rob Fitzpatrick (question quality for PRD)

## Features (as inferred from her writing)

- Team member profile visibility (personality, communication, shadow side, cognitive, feedback, energy)
- Leader prompts ("ways to coach [name] this week")
- Recurrence (weekly check-ins, not one-off)
- Evolves with the team, not static

## Next Actions

- Capture ongoing build decisions as braindumps here
- Track PRD iterations
- Log user research conversations (Mom-Test questions)

## Related

- [[../manava/PROJECT-OVERVIEW|Mānava]] — could be offered to Mānava clients once GA
- [[../../05-knowledge/frameworks/|Psychological safety framework material]]
- [[../../05-knowledge/patterns/|Named frames (skill-relevance anxiety, etc.)]]
