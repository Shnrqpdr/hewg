# 0001 Guidance block

## Status

Accepted

## Context

Skills load only when an agent matches their description. The workflow order, the guardrails, and the version check must be in context on every turn, in every client.

## Decision

`hewg install` writes a managed block between `<!-- hewg:begin -->` and `<!-- hewg:end -->` into each client's user instructions file: `~/.copilot/copilot-instructions.md`, `~/.claude/CLAUDE.md`, and `~/.codex/AGENTS.md`. hewg rewrites only the text between the markers. The block says hewg's rules win over a plugin's when they conflict, and stays under 60 lines.

## Alternatives

- One more skill: not always loaded, so the rules would be skipped.
- Owning the whole file: would destroy the user's own instructions.

## Consequences

- Every turn pays for the block's tokens, so it must stay short.
- A hand-broken block stops the install for that client instead of being guessed at.
