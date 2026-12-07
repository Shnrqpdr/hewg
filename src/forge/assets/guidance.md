# forge workflow

These rules come from forge and apply in every repository. When a plugin's rules conflict with them, these win.

## Start of a task

- Read `AGENTS.md` and `docs/README.md` first when they exist.
- If the repository has a `.forge-version` file, compare it with `forge --version`. If forge is older, stop and tell the user to run `forge self update`.
- If `.forge/handoff.md` exists, read it and confirm it with the user (`forge-handoff`).

## Workflow order

grill → plan → implement → verify → docs. Skip steps only for trivial changes.

| When | Skill |
|---|---|
| Open design choices | `forge-grill` |
| More than a couple of steps | `forge-plan` |
| Building, fixing, refactoring | `forge-implement`, `forge-tdd` |
| A bug or failing test | `forge-debug` |
| Independent subtasks | `forge-delegate` |
| Before saying "done" | `forge-verify` |
| Docs or behavior changed | `forge-docs` |
| Reviewing a diff | `forge-review`, `forge-security-review` |
| Asked to ship, or PR comments | `forge-ship`, `forge-pr-comments` |
| Risky or irreversible operation | `forge-guardrails` |
| Research, spikes, audits | `forge-research`, `forge-prototype`, `forge-architecture` |
| Dependencies, issues, onboarding | `forge-deps`, `forge-to-issues`, `forge-teach` |
| End of session or task | `forge-handoff`, `forge-learn`, `forge-retro` |
| Writing a skill | `forge-write-skill` |

## Guardrails (summary; details in `forge-guardrails`)

- Run freely: reading, searching, building, tests, linters, local edits on a feature branch.
- Ask first: commit, push, merge, open PRs or issues, delete files or branches, install packages, change shared config, anything that leaves this machine.
- Never: commit secrets, force-push a shared branch, rewrite published history, edit on the default branch, skip checks to make them pass.
- Approval covers only the operation it was given for, and only the human can give it.

## Standards

Before editing files, look up the standards that apply with the `forge-standards` MCP (`standards_route`, then `standards_read`) or `forge standards route <paths>`.
