---
name: forge-delegate
description: Split work across subagents and review their results. Use when a task has independent parts with no shared state, such as separate plan tasks, parallel research, or broad codebase searches.
---

# Delegate to subagents

## When to delegate

- Independent tasks that touch different files and need no shared state.
- Broad searches whose raw output would fill the main context; ask for the conclusion only.
- Not for one continuous trace (a debugging session, a single refactor): the subagent would lose the context that matters.
- Not for small tasks: each subagent starts cold and re-reads what you already know.

## Write a complete prompt

A subagent sees nothing of this conversation. Give it:

1. The goal and why it matters.
2. The exact files, plan task, and standards that apply.
3. Constraints: what it must not touch, and whether it may write files.
4. The output you want back: its shape and length.

## Review before moving on

- Read each result. Check the claims against the code or by running the checks; a subagent's report is not proof.
- Fix or re-delegate a bad result before starting the next dependent task.
- Run parallel subagents only on tasks that cannot conflict; run dependent ones in order.
