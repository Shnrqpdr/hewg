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

## Install the skills in your AI clients

forge ships five skills: `forge-plan`, `forge-implement`, `forge-verify`, `forge-review`, and `forge-docs`. Preview, then install:

```bash
uv run forge install --dry-run
uv run forge install
```

Expected output (one line per skill and client):

```
copilot: install forge-plan -> /Users/you/.copilot/skills
claude: install forge-plan -> /Users/you/.claude/skills
codex: install forge-plan -> /Users/you/.agents/skills
```

`--client all` (the default) installs only into clients found on this machine. Use `--client copilot`, `claude`, or `codex` to pick one. forge only writes `forge-*` folders; your other skills are never touched. Re-run after updating forge.

## Look up standards

Standards are short Markdown rules for code, tests, docs, and commits. Ask which ones apply to the files you are touching:

```bash
uv run forge standards route src/app.py README.md
```

Expected output (id, then description):

```
docs-layout        Structure and tone for README files and the docs folder.
git-commits        Commit message format and commit scope.
python-docstrings  When and how to write docstrings and comments in Python.
python-style       Formatting, naming, typing, and structure rules for Python code.
```

Read one with `uv run forge standards show python-style`, or list all with `uv run forge standards list`.

To add a standard, create a Markdown file under `src/forge/assets/standards/` with this header:

```markdown
---
id: my-rule
description: One line saying what it covers.
applies_to: ["**/*.py"]   # `*` = one folder level, `**` = any depth
---
```

### Use the standards from an AI agent (MCP)

`forge mcp serve standards` runs a read-only MCP server with three tools: `standards_route`, `standards_search`, and `standards_read`. Automatic registration in Copilot, Claude Code, and Codex is coming in `forge install`; until then, point your client at:

```json
{"command": "uv", "args": ["run", "--project", "/path/to/forge", "forge", "mcp", "serve", "standards"]}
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
