---
name: forge-plan
description: Write an implementation plan before coding. Use when the user asks to plan a feature, change, or refactor, or when a task has more than a couple of steps or open design choices. Produces one file under .forge/plans/ with no open questions left.
---

# Plan a change

## Steps

1. Read the repository context: `AGENTS.md`, `README.md`, `docs/README.md`, and the code the change touches.
2. List what you do not know. For every open design choice, ask the user, offering a recommended option and the trade-off. Never guess a default.
3. Before adding a task, ask whether it needs to exist, and reuse existing patterns before inventing new ones.
4. Look up standards for the files you expect to touch with the `forge-standards` MCP (`standards_route`, then `standards_read`) or `forge standards route <paths>`.
5. Create the plan file with `forge plan new <slug>` (it writes `.forge/plans/YYYY-MM-DD-<slug>.md`), then fill in these sections:
   - **Goal**: one paragraph.
   - **Decisions**: table of topic, decision, and why.
   - **Tasks**: numbered; each with files touched, the test that proves it (or "no test: <reason>"), and acceptance criteria.
   - **Out of scope**.
   - **Risks**.
6. Show the plan to the user and wait for approval before any implementation.

## Rules

- A plan has no open questions. Resolve each one with the user before writing it.
- Keep it small enough to finish. Split very large work into separate plans.
