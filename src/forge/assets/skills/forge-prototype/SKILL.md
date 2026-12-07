---
name: forge-prototype
description: Answer one design question with a throwaway spike in a git worktree. Use when a plan depends on an unknown that only running code can settle, such as whether a library supports something or how fast an approach is.
---

# Prototype to answer a question

## Steps

1. Write the question and what answer would change the plan, in one or two lines.
2. Create an isolated worktree: `git worktree add ../<repo>-spike-<topic> -b spike/<topic>`.
3. Write the least code that answers the question. No tests, docs, or polish.
4. Run it and capture the evidence: output, timings, errors.
5. Record the answer, with the evidence, in the plan's Decisions table or a new ADR.
6. Remove the spike: `git worktree remove ../<repo>-spike-<topic>` and `git branch -D spike/<topic>` (deleting a branch is "ask first" in `forge-guardrails`).

## Rules

- Prototype code is never merged. If the approach works, implement it properly through `forge-implement`.
- One question per spike. Stop as soon as it is answered.
