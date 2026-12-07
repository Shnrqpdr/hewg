---
name: forge-learn
description: Capture what the next session should know after finishing a task, such as a command that works, a trap, or a convention, into AGENTS.md, a standard, or an ADR. Use at the end of a task that taught something non-obvious, or when the user says "remember this".
---

# Keep a lesson

## Steps

1. Name the lesson in one line. Skip it if the code, git history, or existing docs already make it obvious.
2. Pick where it belongs:
   - **`AGENTS.md`**: commands, traps, and conventions for this repository.
   - **A standard**: a rule that applies to many repositories (`src/forge/assets/standards/` in forge, or the project's own).
   - **An ADR** (`docs/adr/`): a design decision with its context and alternatives.
3. Show the user the exact text and where it goes, and wait for agreement.
4. Write it, keeping the target's existing structure and tone.

## Rules

- One line beats a paragraph. Lessons are rules, not stories.
- Update or delete an existing entry instead of adding a contradicting one.
- `forge-retro` diagnoses one bad session; this skill keeps routine lessons.
