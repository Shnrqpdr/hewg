# forge — agent guide

Read this before changing anything in this repository.

## Context

- What this project is: see `README.md`.
- Where the docs are: `docs/README.md`.
- Architecture decisions: `docs/adr/`.

## Workflow

1. Resolve open design choices with `forge-grill`, then plan non-trivial work with `forge-plan`. Plans live in `.forge/plans/`.
2. Before editing files, look up the standards that apply: `forge standards route <paths>` or the `forge-standards` MCP.
3. Implement with `forge-implement`, and prove it with `forge check` before saying it is done.
4. Keep docs current with `forge-docs`, and run `forge docs check`.
5. Ship only when asked, with `forge-ship`. `make check` runs the same checks as CI.

## Rules

- Inside this checkout, run forge as `uv run forge ...` so you test the working copy.
- Everything here is written from scratch. Never copy code, text, or names from an employer's repositories.
- Skills, agents, standards, the guidance block, and templates ship in `src/forge/assets/`. Change them there, then re-run `uv run forge install` to try them.
- Per-client plugin exceptions live only in `src/forge/plugins.py`; re-test them against the real clients before a release.
- Never commit secrets or terms from the private denylist (`~/.config/forge/denylist.txt`).
- Do not commit, push, or open pull requests unless asked.
