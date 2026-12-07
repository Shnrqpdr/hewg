# 0004 Cover superpowers natively

## Status

Accepted

## Context

`obra/superpowers` is a popular plugin of 15 workflow skills. Its planning, implementing, and verifying skills overlap `forge-plan`, `forge-implement`, and `forge-verify`, and it routes requests with its own always-on rules. Two routing systems in one session would fight over which skill to load.

## Decision

Do not install superpowers. Cover each of its workflows with a forge skill or feature written from scratch:

| Superpowers workflow | forge |
|---|---|
| Always-on routing | Guidance block (ADR 0001) |
| Brainstorming | `forge-grill` |
| Writing and executing plans | `forge-plan`, `forge-implement` |
| Subagents and parallel agents | `forge-delegate` |
| Test-driven development | `forge-tdd` |
| Systematic debugging | `forge-debug` |
| Requesting and receiving review | `forge-review`, `forge-pr-comments` |
| Verification before completion | `forge-verify` |
| Finishing a branch | `forge-ship` |
| Git worktrees | `forge-guardrails` |
| Writing skills | `forge-write-skill` |
| Diagnosing sessions | `forge-retro` |

## Alternatives

- Install it beside forge: conflicting routing and duplicated context on every turn.
- Install it instead of forge's workflow skills: loses forge's standards lookup, plans folder, and guardrails.

## Consequences

- forge maintains these skills itself.
- Good ideas from superpowers updates must be ported by hand, in forge's own words.
