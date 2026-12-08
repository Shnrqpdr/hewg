# 0003 Community plugins and groups

## Status

Accepted

## Context

A few community plugins are useful in every project (simplicity rules, document skills, language servers, security warnings), and some only in some projects. `obra/superpowers` overlaps hewg's own workflow skills, and two routing systems would fight (see ADR 0004).

## Decision

- `src/hewg/plugins.py` holds the registry, the groups (`default`, `security`, `frontend`, `code-intel`), and every per-client exception.
- hewg calls each client's own CLI: `<client> plugin marketplace add <repo>`, then `plugin install` (Copilot, Claude) or `plugin add` (Codex) with `<plugin>@<marketplace>`.
- Add only: a marketplace or plugin already listed is kept; failures show as `skip` and the install continues.
- Copilot exceptions, from tests on Copilot CLI 1.0.122: no `claude-plugins-official` plugins; hewg-owned `pyright` and `typescript` entries in `~/.copilot/lsp-config.json`; non-document skills from `anthropics/skills` disabled by name.
- Serena (`code-intel`) is an MCP server, installed with `uv tool install` and registered with the per-client context from its docs, because its README says not to install it from a marketplace. It is GPL-3.0, so hewg never vendors it.

## Alternatives

- Writing client plugin config files directly: private formats that change often.
- Vendoring plugins: licensing (CC-BY-SA, GPL, source-available) and stale copies.

## Consequences

- Presence checks parse each CLI's list output, which can drift; `hewg plugins status` shows drift plainly and the support table must be re-tested before releases.
- Community plugins run code and hooks; the list stays short and the extra groups are opt-in.
