---
name: hewg-implement
description: Implement an approved plan or a well-defined change. Use when the user asks to build, fix, or refactor code. Covers todo tracking, standards lookup, test-first for important behavior, plan updates, and verification before claiming done.
---

# Implement a change

## Before writing code

1. Confirm the design is approved, either as a plan under `.hewg/plans/` or explicitly in chat. If not, use `hewg-plan` or ask.
2. If on the default branch, create a feature branch first (`hewg-guardrails`).
3. Break the work into todos. Keep exactly one in progress.
4. Route the files you will touch through `standards_route` and read every returned standard.

## While writing code

- Choose the simplest solution that meets the requirement: stdlib first, no speculative abstractions.
- For important behavior, follow `hewg-tdd`. For bugs, follow `hewg-debug`.
- Document new code in the same change (see the `python-docstrings` standard).
- New ambiguity mid-task: stop and resolve it with `hewg-grill`. Do not guess.
- Before any risky or outward-facing operation, check its level in `hewg-guardrails`.
- After each task, mark it done in the plan file before starting the next.

## Before claiming done

1. Run `hewg-verify`.
2. Update docs and `AGENTS.md` to match what changed (`hewg-docs`).
3. Delete temporary files you created.
4. Do not commit, push, or open a PR unless the user asked.
