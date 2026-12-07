---
name: forge-grill
description: Interview the user about a design until no decision is left open. Use before planning a feature with open choices, when a request is ambiguous, or when a new fork appears mid-task.
---

# Grill the design

## Steps

1. Read the code and docs the change touches. Answer from them whatever you can; ask only what they cannot settle.
2. Map the problem: the solution you would recommend, the edge cases, the risks, and every decision it depends on.
3. Order the decisions so each answer can unblock the next.
4. Ask one focused question at a time. Each question gives:
   - your recommended answer,
   - its trade-off against the main alternative.
5. Record each answer before asking the next question.
6. Stop when nothing is open. Summarize the decisions in a table (topic, decision, why) for `forge-plan`.

## Rules

- Never guess a default the user has not confirmed.
- Do not ask about things with an obvious conventional answer; state the choice instead.
- If a new fork appears while implementing, stop and run this skill again for that fork only.
