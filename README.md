# forge

A personal command-line tool that gives AI coding agents (GitHub Copilot, Claude Code, Codex) one shared set of workflows and standards.

> Early stage: commands are listed in `forge --help` but most exit with code 2 (not implemented yet). See the [v0 plan](.forge/plans/2026-11-25-forge-v0.md) for what comes next.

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

### Private-terms guard

A pre-commit hook blocks any commit that contains a term from your private list at `~/.config/forge/denylist.txt` (one term per line, `#` for comments). The list never lives in the repo. If the file is missing, commits fail.

```bash
mkdir -p ~/.config/forge
echo "my-employer" >> ~/.config/forge/denylist.txt
```

## License

Private project. No license is granted.
