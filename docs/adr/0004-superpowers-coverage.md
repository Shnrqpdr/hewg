# 0004 Cover superpowers natively

## Status

Accepted

## Context

`obra/superpowers` is a popular plugin of 15 workflow skills. Its planning, implementing, and verifying skills overlap `hewg-plan`, `hewg-implement`, and `hewg-verify`, and it routes requests with its own always-on rules. Two routing systems in one session would fight over which skill to load.

## Decision

Do not install superpowers. Cover each of its workflows with a hewg skill or feature written from scratch:

| Superpowers workflow | hewg |
|---|---|
| Always-on routing | Guidance block (ADR 0001) |
| Brainstorming | `hewg-grill` |
| Writing and executing plans | `hewg-plan`, `hewg-implement` |
| Subagents and parallel agents | `hewg-delegate` |
| Test-driven development | `hewg-tdd` |
| Systematic debugging | `hewg-debug` |
| Requesting and receiving review | `hewg-review`, `hewg-pr-comments` |
| Verification before completion | `hewg-verify` |
| Finishing a branch | `hewg-ship` |
| Git worktrees | `hewg-guardrails` |
| Writing skills | `hewg-write-skill` |
| Diagnosing sessions | `hewg-retro` |

## Alternatives

- Install it beside hewg: conflicting routing and duplicated context on every turn.
- Install it instead of hewg's workflow skills: loses hewg's standards lookup, plans folder, and guardrails.

## Consequences

- hewg maintains these skills itself.
- Good ideas from superpowers updates must be ported by hand, in hewg's own words.
