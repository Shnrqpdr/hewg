# $name — agent guide

Read this before changing anything in this repository.

## Context

- What this project is: see `README.md`.
- Where the docs are: `docs/README.md`.
- Architecture decisions: `docs/adr/`.

## Workflow

1. Plan non-trivial work with the `forge-plan` skill. Plans live in `.forge/plans/`.
2. Before editing files, look up the standards that apply: `forge standards route <paths>` or the `forge-standards` MCP.
3. Implement with `forge-implement`, and prove it with `forge check` before saying it is done.
4. Keep docs current with `forge-docs`, and run `forge docs check`.

## Rules

- Never commit secrets or terms from the private denylist (`~/.config/forge/denylist.txt`).
- Do not commit, push, or open pull requests unless asked.
