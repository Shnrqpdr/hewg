---
id: secrets-handling
description: How to store, pass, and keep secrets out of code, logs, and history.
applies_to: ["**"]
topics: [security]
category: standard
related: [github-actions, git-commits]
---
# Secrets handling

- Never commit secrets: keys, tokens, passwords, connection strings with credentials, private certificates.
- Read secrets from environment variables or a secret manager at runtime. Commit an `.env.example` with names only; keep `.env` gitignored.
- Never log, print, or include secrets in error messages, test fixtures, or URLs.
- Give each secret the least privilege and shortest lifetime that works; prefer short-lived tokens (OIDC) over static keys.
- If a secret is committed, treat it as leaked: revoke and rotate it first, then remove it from history.
- Run a secret scanner in pre-commit or CI.

Sources: OWASP Secrets Management Cheat Sheet (cheatsheetseries.owasp.org); GitHub Docs, "About secret scanning" (docs.github.com/code-security).
