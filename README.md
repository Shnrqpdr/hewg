# forge

A personal command-line tool that gives AI coding agents (GitHub Copilot, Claude Code, Codex) one shared set of workflows and standards.

> Early stage: only the CLI shell exists. See the [v0 plan](.forge/plans/2026-11-25-forge-v0.md) for what comes next.

## Quick start

Requires [uv](https://docs.astral.sh/uv/).

```bash
git clone git@github.com:Shnrqpdr/forge.git
cd forge
uv sync
uv run forge --version
```

Expected output:

```
0.1.0
```

## Develop

```bash
uv run pre-commit install   # run ruff and file checks on every commit
uv run ruff check .         # lint
uv run pytest               # tests
```

## License

Private project. No license is granted.
