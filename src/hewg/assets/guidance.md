# hewg workflow

These rules come from hewg and apply in every repository. When a plugin's rules conflict with them, these win.

## Start of a task

- Read `AGENTS.md` and `docs/README.md` first when they exist.
- If the repository has a `.hewg-version` file, compare it with `hewg --version`. If hewg is older, stop and tell the user to run `hewg self update`.
- If `.hewg/handoff.md` exists, read it and confirm it with the user (`hewg-handoff`).

## Workflow order

grill → plan → implement → verify → docs. Skip steps only for trivial changes.

| When | Skill |
|---|---|
| Open design choices | `hewg-grill` |
| More than a couple of steps | `hewg-plan` |
| Building, fixing, refactoring | `hewg-implement`, `hewg-tdd` |
| A bug or failing test | `hewg-debug` |
| Independent work where delegation saves time or context | `hewg-delegate` |
| Before saying "done" | `hewg-verify` |
| Docs or behavior changed | `hewg-docs` |
| Reviewing a diff | `hewg-review`, `hewg-security-review` |
| Asked to ship, or PR comments | `hewg-ship`, `hewg-pr-comments` |
| Risky or irreversible operation | `hewg-guardrails` |
| Research, spikes, audits | `hewg-research`, `hewg-prototype`, `hewg-architecture` |
| Dependencies, issues, onboarding | `hewg-deps`, `hewg-to-issues`, `hewg-teach` |
| End of session or task | `hewg-handoff`, `hewg-learn`, `hewg-retro` |
| Writing a skill | `hewg-write-skill` |

## Guardrails (summary; details in `hewg-guardrails`)

- Run freely: reading, searching, building, tests, linters, local edits on a feature branch.
- Ask first: commit, push, merge, open PRs or issues, delete files or branches, install packages, change shared config, anything that leaves this machine.
- Never: commit secrets, force-push a shared branch, rewrite published history, edit on the default branch, skip checks to make them pass.
- Approval covers only the operation it was given for, and only the human can give it.

## Standards

Before editing files, look up the standards that apply with the `hewg-standards` MCP (`standards_route`, then `standards_read`) or `hewg standards route <paths>`.
