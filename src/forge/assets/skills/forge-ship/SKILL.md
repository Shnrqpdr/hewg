---
name: forge-ship
description: Finish a development branch by committing, pushing, and opening a pull request, keeping it, or discarding it. Use only when the user explicitly asks to ship, commit, push, or open a PR.
---

# Ship a branch

Only run this when the user asked. Every step that leaves the machine is an "ask first" operation (`forge-guardrails`) unless the user's request already covers it.

## Steps

1. Run `forge-verify`. Stop if anything fails.
2. Check `git status` and `git diff --staged`: no secrets, no temporary files, no unrelated changes.
3. Commit with a message that follows the `git-commits` standard.
4. Ask which ending the user wants, unless they already said:
   - **Pull request**: `git push -u origin <branch>`, then `gh pr create` with a title and a body that names the plan, what changed, and how it was verified. Use the repository's PR template if it has one.
   - **Keep the branch**: leave it local and report its name.
   - **Discard**: only after explicit approval, `git switch <default>` then `git branch -D <branch>`.
5. Report the PR URL or the branch state.

## Rules

- Merging is "ask first", even for your own PR.
- Never force-push a shared branch or skip hooks (`--no-verify`).
