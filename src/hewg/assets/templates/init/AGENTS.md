# $name — agent guide

Read this before changing anything in this repository.

## Context

- What this project is: see `README.md`.
- Where the docs are: `docs/README.md`.
- Architecture decisions: `docs/adr/`.

## Workflow

1. Plan non-trivial work with the `hewg-plan` skill. Plans live in `.hewg/plans/`.
2. Before editing files, look up the standards that apply: `hewg standards route <paths>` or the `hewg-standards` MCP.
3. Implement with `hewg-implement`, and prove it with `hewg check` before saying it is done.
4. Keep docs current with `hewg-docs`, and run `hewg docs check`.

## Rules

- Never commit secrets or terms from the private denylist (`~/.config/hewg/denylist.txt`).
- Do not commit, push, or open pull requests unless asked.
