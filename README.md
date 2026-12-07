# forge

A personal command-line tool that gives AI coding agents (GitHub Copilot, Claude Code, Codex) one shared set of workflows and standards.

More docs: [docs/README.md](docs/README.md).

## Quick start

Requires [uv](https://docs.astral.sh/uv/) and SSH access to the private repo. Install `forge` as a global command:

```bash
uv tool install git+ssh://git@github.com/Shnrqpdr/forge
forge --version
```

Expected output (the version comes from the latest git tag):

```
0.1.0
```

A project can require a minimum forge with a `.forge-version` file holding a bare version (`forge init` writes the current one). `forge check` stops when forge is older, and agents are told to stop too. Update with `forge self update`, which runs `uv tool upgrade forge` and then `forge install`.

Pin a release with `git+ssh://git@github.com/Shnrqpdr/forge@v0.1.0`. To update, run `uv tool upgrade forge`, then `forge install` again. A build from an untagged commit gets a dev version such as `0.1.1.dev3+g1a2b3c4`.

To cut a release, tag a commit on `main` and push the tag: `git tag v0.2.0 && git push origin v0.2.0`.

To work on forge itself, clone it instead:

```bash
git clone git@github.com:Shnrqpdr/forge.git
cd forge
uv sync
uv run forge --version
```

## Install into your AI clients

`forge install` does these things in Copilot, Claude Code, and Codex:

- copies the `forge-*` skills (run `ls src/forge/assets/skills` for the list)
- installs four custom agents: `forge-planner`, `forge-implementer`, `forge-reviewer` (read-only), `forge-explorer` (read-only)
- writes an always-on guidance block (workflow order, skill routing, guardrails) into `~/.copilot/copilot-instructions.md`, `~/.claude/CLAUDE.md`, and `~/.codex/AGENTS.md`
- registers four MCP servers: `forge-standards` (bundled), `github`, `context7`, and `markitdown` (`uvx markitdown-mcp`, converts documents to Markdown)
- installs community plugins through each client's own CLI (see [Community plugins](#community-plugins))

Preview, install, then check (drop `uv run` if you installed with `uv tool install`):

```bash
uv run forge install --dry-run
uv run forge install
uv run forge mcp doctor
```

Expected `doctor` output:

```
ok    forge-standards: 5 tools
ok    github: HTTP 401
ok    context7: HTTP 405
ok    markitdown: 1 tools
```

An HTTP error from a remote server still means it is reachable; `doctor` fails only when a server does not answer or a token variable is missing. Run `uv run forge mcp status` to see what is registered in each client.

What forge changes, and what it leaves alone:

| Item | Behavior |
|---|---|
| Guidance | Only the text between `<!-- forge:begin -->` and `<!-- forge:end -->`. Text outside the block is never touched; a broken block (begin without end) is reported and the file left as is. |
| Agents | Only `forge-*` files in `~/.copilot/agents` (`*.agent.md`), `~/.claude/agents` (`*.md`), and `~/.codex/agents` (`*.toml`). Other agents are never touched. |
| Copilot instructions | Each standard becomes `~/.copilot/instructions/forge/<id>.instructions.md` with `applyTo` set from its globs, so Copilot applies it by path. forge owns that folder only. |
| Skills | Only `forge-*` folders in `~/.copilot/skills`, `~/.claude/skills`, `~/.agents/skills` (Codex). Other skills are never touched. |
| `forge-standards` | Owned by forge: its command is rewritten on every run. Your other keys on it (tool lists, approval mode) are kept. |
| `github`, `context7`, `markitdown` | Added only if the client has no entry with that name. An existing entry is never changed. |
| Copilot | Edits `~/.copilot/mcp-config.json`. |
| Codex | Edits `~/.codex/config.toml`, keeping comments; `forge-standards` tools are auto-approved unless you set another mode. |
| Claude Code | Uses `claude mcp add-json -s user`. |
| Tokens | Never written. Codex and Claude read the GitHub token from `GITHUB_PERSONAL_ACCESS_TOKEN`; Copilot signs in on its own. |

`--client all` (the default) only touches clients found on this machine; use `--client copilot`, `claude`, or `codex` to pick one. Re-run `forge install` after updating or moving forge, because `forge-standards` is registered with the Python interpreter that ran the install.

### Community plugins

`forge install` always adds the `default` group. Add others with `--plugins security,frontend`, or skip all with `--no-plugins`. `forge plugins list` shows the groups; `forge plugins status` shows each plugin per client.

| Group | Installs |
|---|---|
| `default` | `ponytail`, Anthropic `document-skills`, and from `anthropics/claude-plugins-official`: `pyright-lsp`, `typescript-lsp`, `security-guidance` |
| `security` | Trail of Bits `agentic-actions-auditor`, `property-based-testing`, `mutation-testing` |
| `frontend` | Vercel `agent-browser` |
| `code-intel` | Serena MCP server: `uv tool install -p 3.13 serena-agent`, then registered in each client |

forge only adds: it never updates or removes a plugin you already have, and a client that cannot install one shows `skip` with its error. In Copilot:

- the `claude-plugins-official` plugins are skipped (Copilot rejects that marketplace); forge writes `pyright` and `typescript` entries into `~/.copilot/lsp-config.json` instead, keeping your other entries;
- after `document-skills`, forge runs `copilot skill disable` for the 15 non-document skills Copilot loads with it (`copilot skill disable` is global by name);
- ponytail loads as skills only, and plugin hooks run only in folders you trusted.

forge does not install `pyright-langserver` or `typescript-language-server`; `forge plugins status` warns when they are missing. Plugins run code from their upstream repos: review the list before installing, and use `--no-plugins` if in doubt.

### Uninstall

`forge uninstall` (with `--dry-run` and `--client` like `install`) removes only what forge owns: `forge-*` skills and agents, `~/.copilot/instructions/forge/`, the guidance block, the `forge-standards` MCP entry, and forge's Copilot LSP entries. Plugins, Serena, and other MCP servers stay.

### Clean reinstall (supernova)

`forge --supernova` removes everything forge installs, in every client found: everything `forge uninstall` removes, plus the plugins and marketplaces in forge's registry, the `github`, `context7`, `markitdown`, and `serena` MCP servers, the Serena uv tool, and the Copilot skills forge disabled (re-enabled). It also removes them if you had them before forge. It lists everything and asks before deleting; `forge --supernova --dry-run` only lists. Then run `forge install` for a clean install.

## Start or tidy a project

Run these inside any project folder (from this checkout, prefix with `uv run --project /path/to/forge`):

| Command | What it does |
|---|---|
| `forge init` | Adds `AGENTS.md`, `README.md`, `docs/README.md`, `docs/CONTRIBUTING.md`, `docs/SECURITY.md`, `docs/GLOSSARY.md`, `docs/adr/`, `.forge-version`, `.forge/plans/`, `.forge/research/`, `.forge/reviews/`, `.pre-commit-config.yaml`, `.gitignore`, a `Makefile` (`help`, `setup`, `check`), and a GitHub Actions workflow that runs `make check` on push and pull request. Existing files are kept. |
| `forge plan new add-login` | Creates `.forge/plans/YYYY-MM-DD-add-login.md` from the plan template. |
| `forge research new pick-orm` | Creates `.forge/research/YYYY-MM-DD-pick-orm.md` (question, sources, evidence, recommendation). |
| `forge review new auth-pr` | Creates `.forge/reviews/YYYY-MM-DD-auth-pr.md` for a review worth keeping. |
| `forge check` | Runs `ruff check`, `ruff format --check`, and `pytest`, stopping at the first failure. |
| `forge docs check` | Fails on a missing `docs/README.md`, a `CONTRIBUTING.md`, `SECURITY.md`, or `GLOSSARY.md` in `docs/` without a router entry, broken relative links, or empty sections. |

Expected output of `forge init` in an empty folder:

```
create  .forge/plans/.gitkeep
create  .forge/research/.gitkeep
create  .forge/reviews/.gitkeep
create  .forge-version
create  .github/workflows/check.yml
create  .gitignore
create  .pre-commit-config.yaml
create  AGENTS.md
create  Makefile
create  README.md
create  docs/CONTRIBUTING.md
create  docs/GLOSSARY.md
create  docs/README.md
create  docs/SECURITY.md
create  docs/adr/README.md
```

To change what `forge check` runs, list the commands in `pyproject.toml`. They run without a shell, so write one command per entry instead of joining them with `&&`:

```toml
[tool.forge]
checks = ["uv run ruff check .", "uv run pytest -q"]
```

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
secrets-handling   How to store, pass, and keep secrets out of code, logs, and history.
```

Read one with `uv run forge standards show python-style`, list all with `uv run forge standards list`, or filter with `uv run forge standards search [WORDS] --topic security --category standard`.

To add a standard, create a Markdown file under `src/forge/assets/standards/` with this header:

```markdown
---
id: my-rule
description: One line saying what it covers.
applies_to: ["**/*.py"]   # `*` = one folder level, `**` = any depth
topics: [python]          # optional, for filtering
category: standard        # optional: standard (default), guide, or pattern
related: [python-style]   # optional, ids of other standards
---
```

### Use the standards from an AI agent (MCP)

`forge install` registers `forge-standards`, a read-only MCP server with five tools: `standards_route`, `standards_search` (with optional `topic` and `category` filters), `standards_read`, `standards_info` (counts and filter values), and `standards_related`. To run it by hand: `uv run forge mcp serve standards`.

## Develop

```bash
make                        # list targets: setup, check
uv run pre-commit install   # run ruff and file checks on every commit
uv run ruff check .         # lint
uv run pytest               # tests
```

### Private-terms guard

`forge denylist FILE...` (run by a pre-commit hook here and in projects made with `forge init`) blocks any commit that contains a term from your private list at `~/.config/forge/denylist.txt` (one term per line, `#` for comments). The list never lives in the repo. If the file is missing, commits fail.

```bash
mkdir -p ~/.config/forge
echo "my-employer" >> ~/.config/forge/denylist.txt
```

## License

Private project. No license is granted.
