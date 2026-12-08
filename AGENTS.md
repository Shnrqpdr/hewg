# hewg — agent guide

Read this before changing anything in this repository.

## Context

- What this project is: see `README.md`.
- Where the docs are: `docs/README.md`.
- Architecture decisions: `docs/adr/`.

## Workflow

1. Resolve open design choices with `hewg-grill`, then plan non-trivial work with `hewg-plan`. Plans live in `.hewg/plans/`.
2. Before editing files, look up the standards that apply: `hewg standards route <paths>` or the `hewg-standards` MCP.
3. Implement with `hewg-implement`, and prove it with `hewg check` before saying it is done.
4. Keep docs current with `hewg-docs`, and run `hewg docs check`.
5. Ship only when asked, with `hewg-ship`. `make check` runs the same checks as CI.

## Rules

- Inside this checkout, run hewg as `uv run hewg ...` so you test the working copy.
- Everything here is written from scratch. Never copy code, text, or names from an employer's repositories.
- Skills, agents, standards, the guidance block, and templates ship in `src/hewg/assets/`. Change them there, then re-run `uv run hewg install` to try them.
- Per-client plugin exceptions live only in `src/hewg/plugins.py`; re-test them against the real clients before a release.
- Never commit secrets or terms from the private denylist (`~/.config/hewg/denylist.txt`).
- Do not commit, push, or open pull requests unless asked.
