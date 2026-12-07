---
name: forge-deps
description: Upgrade dependencies safely, one group at a time, with changelog review and checks. Use when the user asks to update, bump, or audit dependencies, or to fix a vulnerable or outdated package.
---

# Upgrade dependencies

Installing or upgrading packages is "ask first" (`forge-guardrails`): show the groups and wait for approval.

## Steps

1. List what is outdated: `uv tree --outdated`, `npm outdated`, or the ecosystem's equivalent.
2. Group upgrades: one major bump alone; related packages together (a framework and its plugins); patch and minor bumps of the rest in one group.
3. For each group, in order:
   1. Read the changelog or release notes between the current and target versions, and list breaking changes.
   2. Bump with the package manager, never by hand-editing the lock file: `uv lock --upgrade-package <name>`, `npm install <name>@<version>`.
   3. Fix code broken by the breaking changes.
   4. Run `forge check`. If it fails and the fix is not small, revert that group and report it.
4. Summarize per group: old → new version, breaking changes that mattered, and code changed.

## Rules

- Never upgrade everything at once; a failure must point at one group.
- Do not loosen version constraints just to make a resolver pass without telling the user.
