---
name: forge-implement
description: Implement an approved plan or a well-defined change. Use when the user asks to build, fix, or refactor code. Covers todo tracking, standards lookup, test-first for important behavior, plan updates, and verification before claiming done.
---

# Implement a change

## Before writing code

1. Confirm the design is approved, either as a plan under `.forge/plans/` or explicitly in chat. If not, use `forge-plan` or ask.
2. If on the default branch, create a feature branch first (`forge-guardrails`).
3. Break the work into todos. Keep exactly one in progress.
4. Route the files you will touch through `standards_route` and read every returned standard.

## While writing code

- Choose the simplest solution that meets the requirement: stdlib first, no speculative abstractions.
- For important behavior (business rules, contracts, data integrity, failure handling), write the failing test first, then the code, then refactor.
- Document new code in the same change (see the `python-docstrings` standard).
- New ambiguity mid-task: stop and resolve it with `forge-grill`. Do not guess.
- Before any risky or outward-facing operation, check its level in `forge-guardrails`.
- After each task, mark it done in the plan file before starting the next.

## Before claiming done

1. Run `forge-verify`.
2. Update docs and `AGENTS.md` to match what changed (`forge-docs`).
3. Delete temporary files you created.
4. Do not commit, push, or open a PR unless the user asked.
