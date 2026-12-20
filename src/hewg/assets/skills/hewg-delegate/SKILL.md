---
name: hewg-delegate
description: Delegate work and verify results. Use when independent tasks benefit from parallel work or a broad search would fill the main context.
---

# Delegate to subagents

## When to delegate

- Keep quick checks, a single debugging trace and tightly coupled edits in the current session.
- Run independent tasks in parallel when the time saved outweighs the cost of briefing and reviewing each agent. Give each writer separate files.
- For a broad search, ask one agent for findings and file references so the raw output stays out of the main conversation.

## Share only the context needed

- Prefer a fresh context when the client supports it and the task stands alone. Give the agent the goal, relevant files and standards, write permissions and expected result.
- When the agent inherits the conversation, state its assignment and any new constraints. Skip details it already has.
- Group related follow-ups in one message to the same agent.

## Pick the agent

Use hewg's agents when the client has them; their output is already short:

- `hewg-explorer` for a broad search or "how does this flow work".
- `hewg-reviewer` for a diff, branch, or pull request.
- `hewg-implementer` for one approved plan task.
- `hewg-planner` for a plan, when the planning should not fill the main context.

## Review before moving on

- Verify each result against the code or run the relevant checks. Resolve issues before starting dependent work.
