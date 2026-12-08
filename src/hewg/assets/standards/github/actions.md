---
id: github-actions
description: Security and maintenance rules for GitHub Actions workflows.
applies_to: [".github/workflows/**", ".github/actions/**"]
topics: [ci, github, security]
category: standard
related: [secrets-handling, shell-scripts]
---
# GitHub Actions

- Set `permissions:` at the top of every workflow, starting from `contents: read`, and widen per job only when needed.
- Pin third-party actions to a full commit SHA with the version in a comment: `uses: owner/action@<sha> # v4.1.0`.
- Never put `${{ github.event.* }}` or other untrusted input directly in `run:`. Pass it through `env:` and quote it: `run: echo "$TITLE"`.
- Avoid `pull_request_target`; if you must use it, never check out or run the pull request's code.
- Read secrets only in the steps that need them, through `env:`. Never echo them; prefer OIDC over long-lived cloud keys.
- Set `timeout-minutes` on jobs and use `concurrency` to cancel superseded runs.
- Keep workflows thin: call `make` or project scripts so CI and local runs match.

Sources: GitHub Docs, "Security hardening for GitHub Actions" (docs.github.com/actions/security-guides); OpenSSF Scorecard checks (github.com/ossf/scorecard).
