# 0002 Custom agents

## Status

Accepted

## Context

The plan asked for four custom agents (planner, implementer, reviewer, explorer) in every client, with Codex only if its format was documented.

## Decision

Each agent has one Markdown source in `src/forge/assets/agents/` with `name`, `description`, and `read_only` frontmatter. `forge install` renders it per client:

- Copilot: `~/.copilot/agents/<name>.agent.md`, read-only agents get `tools: [read, search, execute]`.
- Claude Code: `~/.claude/agents/<name>.md`, read-only agents get `tools: Read, Grep, Glob, Bash`.
- Codex: `~/.codex/agents/<name>.toml` with `name`, `description`, and `developer_instructions`, read-only agents get `sandbox_mode = "read-only"`. Confirmed in the Codex source (`codex-rs/agent-roles`), which discovers `*.toml` role files in `<config>/agents/`.

## Alternatives

- Skip Codex: not needed, its format is documented.
- One file per client in the repo: three copies of the same text drift apart.

## Consequences

- Copilot and Claude read-only agents keep a shell for `git diff`, so read-only is enforced by instructions there; only Codex enforces it with a sandbox.
