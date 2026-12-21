# hewg

![A smith at the anvil, hammering a glowing blade](docs/assets/hewg.jpg)

*Art by Victor Garcia ([ArtStation](https://www.artstation.com/victorgarcia)).*

hewg is a personal command-line tool that gives AI coding agents (GitHub Copilot, Claude Code, Codex) one shared set of workflows and standards. It is named after Smithing Master Hewg, the blacksmith of the Roundtable Hold in Elden Ring: one bench where every agent's tools get made and kept sharp.

What it does:

- installs the same skills, agents, and guidance into every client (`hewg install`)
- serves coding standards to agents by path (`hewg standards`, or the `hewg-standards` MCP server)
- scaffolds and checks projects: plans, docs, lint, tests (`hewg init`, `hewg check`)

More docs: [docs/README.md](docs/README.md).

## Quick start

Requires [uv](https://docs.astral.sh/uv/) and SSH access to the private repo. Install `hewg` as a global command:

```bash
uv tool install git+ssh://git@github.com/Shnrqpdr/hewg
hewg --version
```

Expected output (the version comes from the latest git tag):

```
2.0.0
```

A project can require a minimum hewg with a `.hewg-version` file holding a bare version (`hewg init` writes the current one). `hewg check` stops when hewg is older, and agents are told to stop too. Update with `hewg self update`, which reinstalls hewg at the newest `vX.Y.Z` tag on GitHub and then runs `hewg install`. This also works when hewg was installed pinned to a tag, which `uv tool upgrade` cannot move.

Pin a release with `git+ssh://git@github.com/Shnrqpdr/hewg@v2.0.0`. To update, run `hewg self update`. A build from an untagged commit gets a dev version such as `2.0.1.dev3+g1a2b3c4`.

To cut a release, tag a commit on `main` and push the tag: `git tag v2.1.0 && git push origin v2.1.0`.

To work on hewg itself, clone it instead:

```bash
git clone git@github.com:Shnrqpdr/hewg.git
cd hewg
uv sync
uv run hewg --version
```

## Install into your AI clients

`hewg install` does these things in Copilot, Claude Code, and Codex:

- copies the `hewg-*` skills (run `ls src/hewg/assets/skills` for the list)
- installs four custom agents: `hewg-planner`, `hewg-implementer`, `hewg-reviewer` (read-only), `hewg-explorer` (read-only)
- writes an always-on guidance block (workflow order, skill routing, guardrails) into `~/.copilot/copilot-instructions.md`, `~/.claude/CLAUDE.md`, and `~/.codex/AGENTS.md`
- registers four MCP servers: `hewg-standards` (bundled), `github`, `context7`, and `markitdown` (`uvx markitdown-mcp`, converts documents to Markdown)
- installs community plugins through each client's own CLI (see [Community plugins](#community-plugins))

Preview, install, then check (drop `uv run` if you installed with `uv tool install`):

```bash
uv run hewg install --dry-run
uv run hewg install
uv run hewg mcp doctor
```

Expected `doctor` output:

```
ok    hewg-standards: 5 tools
ok    github: HTTP 401
ok    context7: HTTP 405
ok    markitdown: 1 tools
```

An HTTP error from a remote server still means it is reachable; `doctor` fails only when a server does not answer or a token variable is missing. Run `uv run hewg mcp status` to see what is registered in each client.

What hewg changes, and what it leaves alone:

| Item | Behavior |
|---|---|
| Guidance | Only the text between `<!-- hewg:begin -->` and `<!-- hewg:end -->`. Text outside the block is never touched; a broken block (begin without end) is reported and the file left as is. |
| Agents | Only `hewg-*` files in `~/.copilot/agents` (`*.agent.md`), `~/.claude/agents` (`*.md`), and `~/.codex/agents` (`*.toml`). Other agents are never touched. |
| Copilot instructions | Each standard becomes `~/.copilot/instructions/hewg/<id>.instructions.md` with `applyTo` set from its globs, so Copilot applies it by path. hewg owns that folder only. |
| Skills | Only `hewg-*` folders in `~/.copilot/skills`, `~/.claude/skills`, `~/.agents/skills` (Codex). Other skills are never touched. |
| `hewg-standards` | Owned by hewg: its command is rewritten on every run. Your other keys on it (tool lists, approval mode) are kept. |
| `github`, `context7`, `markitdown` | Added only if the client has no entry with that name. An existing entry is never changed. |
| Copilot | Edits `~/.copilot/mcp-config.json`. |
| Codex | Edits `~/.codex/config.toml`, keeping comments; `hewg-standards` tools are auto-approved unless you set another mode. |
| Claude Code | Uses `claude mcp add-json -s user`. |
| Tokens | Never written. Codex and Claude read the GitHub token from `GITHUB_PERSONAL_ACCESS_TOKEN`; Copilot signs in on its own. |

`--client all` (the default) only touches clients found on this machine; use `--client copilot`, `claude`, or `codex` to pick one. Re-run `hewg install` after updating or moving hewg, because `hewg-standards` is registered with the Python interpreter that ran the install.

### Community plugins

`hewg install` always adds the `default` group. Add others with `--plugins security,frontend`, or skip all with `--no-plugins`. `hewg plugins list` shows the groups; `hewg plugins status` shows each plugin per client.

| Group | Installs |
|---|---|
| `default` | `ponytail`, Anthropic `document-skills`, and from `anthropics/claude-plugins-official`: `pyright-lsp`, `typescript-lsp`, `security-guidance` |
| `security` | Trail of Bits `agentic-actions-auditor`, `property-based-testing`, `mutation-testing` |
| `frontend` | Vercel `agent-browser` |
| `code-intel` | Serena MCP server: `uv tool install -p 3.13 serena-agent`, then registered in each client |

hewg only adds: it never updates or removes a plugin you already have, and a client that cannot install one shows `skip` with its error. In Copilot:

- the `claude-plugins-official` plugins are skipped (Copilot rejects that marketplace); hewg writes `pyright` and `typescript` entries into `~/.copilot/lsp-config.json` instead, keeping your other entries;
- after `document-skills`, hewg runs `copilot skill disable` for the 15 non-document skills Copilot loads with it (`copilot skill disable` is global by name);
- ponytail loads as skills only, and plugin hooks run only in folders you trusted.

hewg does not install `pyright-langserver` or `typescript-language-server`; `hewg plugins status` warns when they are missing. Plugins run code from their upstream repos: review the list before installing, and use `--no-plugins` if in doubt.

### Uninstall

`hewg uninstall` (with `--dry-run` and `--client` like `install`) removes only what hewg owns: `hewg-*` skills and agents, `~/.copilot/instructions/hewg/`, the guidance block, the `hewg-standards` MCP entry, and hewg's Copilot LSP entries. Plugins, Serena, and other MCP servers stay.

### Clean reinstall (supernova)

`hewg --supernova` removes everything hewg installs, in every client found: everything `hewg uninstall` removes, plus the plugins and marketplaces in hewg's registry, the `github`, `context7`, `markitdown`, and `serena` MCP servers, the Serena uv tool, and the Copilot skills hewg disabled (re-enabled). It also removes them if you had them before hewg. It lists everything and asks before deleting; `hewg --supernova --dry-run` only lists. Then run `hewg install` for a clean install.

## Start or tidy a project

Run these inside any project folder (from this checkout, prefix with `uv run --project /path/to/hewg`):

| Command | What it does |
|---|---|
| `hewg init` | Adds `AGENTS.md`, `README.md`, `docs/README.md`, `docs/CONTRIBUTING.md`, `docs/SECURITY.md`, `docs/GLOSSARY.md`, `docs/adr/`, `.hewg-version`, `.hewg/plans/`, `.hewg/research/`, `.hewg/reviews/`, `.pre-commit-config.yaml`, `.gitignore`, a `Makefile` (`help`, `setup`, `check`), and a GitHub Actions workflow that runs `make check` on push and pull request. Existing files are kept. |
| `hewg plan new add-login` | Creates `.hewg/plans/YYYY-MM-DD-add-login.md` from the plan template. |
| `hewg research new pick-orm` | Creates `.hewg/research/YYYY-MM-DD-pick-orm.md` (question, sources, evidence, recommendation). |
| `hewg review new auth-pr` | Creates `.hewg/reviews/YYYY-MM-DD-auth-pr.md` for a review worth keeping. |
| `hewg check` | Runs `ruff check`, `ruff format --check`, and `pytest`, stopping at the first failure. |
| `hewg docs check` | Fails on a missing `docs/README.md`, a `CONTRIBUTING.md`, `SECURITY.md`, or `GLOSSARY.md` in `docs/` without a router entry, broken relative links, or empty sections. |

Expected output of `hewg init` in an empty folder:

```
create  .github/workflows/check.yml
create  .gitignore
create  .hewg/plans/.gitkeep
create  .hewg/research/.gitkeep
create  .hewg/reviews/.gitkeep
create  .hewg-version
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

To change what `hewg check` runs, list the commands in `pyproject.toml`. They run without a shell, so write one command per entry instead of joining them with `&&`:

```toml
[tool.hewg]
checks = ["uv run ruff check .", "uv run pytest -q"]
```

## Look up standards

Standards are short Markdown rules for code, tests, docs, and commits. Ask which ones apply to the files you are touching:

```bash
uv run hewg standards route src/app.py README.md
```

Expected output (id, then description):

```
docs-layout        Structure and tone for README files and the docs folder.
git-commits        Commit message format and commit scope.
hewg-markers       Marker comments for known shortcuts and deliberate rule exceptions.
python-docstrings  When and how to write docstrings and comments in Python.
python-style       Formatting, naming, typing, and structure rules for Python code.
secrets-handling   How to store, pass, and keep secrets out of code, logs, and history.
```

Read one with `uv run hewg standards show python-style`, list all with `uv run hewg standards list`, or filter with `uv run hewg standards search [WORDS] --topic security --category standard`.

To add a standard, create a Markdown file under `src/hewg/assets/standards/` with this header:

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

`hewg install` registers `hewg-standards`, a read-only MCP server with five tools: `standards_route`, `standards_search` (with optional `topic` and `category` filters), `standards_read`, `standards_info` (counts and filter values), and `standards_related`. To run it by hand: `uv run hewg mcp serve standards`.

## Develop

```bash
make                        # list targets: setup, check
uv run pre-commit install   # run ruff and file checks on every commit
uv run ruff check .         # lint
uv run pytest               # tests
```

### Private-terms guard

`hewg denylist FILE...` (run by a pre-commit hook here and in projects made with `hewg init`) blocks any commit that contains a term from your private list at `~/.config/hewg/denylist.txt` (one term per line, `#` for comments). The list never lives in the repo. If the file is missing, commits fail.

```bash
mkdir -p ~/.config/hewg
echo "my-employer" >> ~/.config/hewg/denylist.txt
```

## License

Private project. No license is granted.
