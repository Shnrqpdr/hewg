---
name: forge-security-review
description: Review a diff for security problems such as leaked secrets, injection, unsafe deserialization, path traversal, broad permissions, and GitHub Actions risks. Read-only. Use when the user asks for a security review, or before shipping changes to auth, input handling, CI, or dependencies.
---

# Security review

Read-only: report findings, change nothing.

## Steps

1. Get the diff: `git diff`, `git diff main...HEAD`, or `gh pr diff <n>`.
2. Read the connected code where untrusted input enters and where it is used.
3. Check, in order:
   - **Secrets**: keys, tokens, passwords, or private URLs in code, config, tests, or logs.
   - **Injection**: untrusted input in shell commands, SQL, templates, regexes, or `eval`.
   - **Unsafe deserialization**: `pickle`, `yaml.load` without a safe loader, and similar on untrusted data.
   - **Path traversal**: user-controlled paths joined without resolving and checking the base folder.
   - **Permissions**: tokens, IAM roles, file modes, or CORS broader than needed.
   - **GitHub Actions**: `${{ github.event.* }}` inside `run:`, `pull_request_target` checking out PR code, actions not pinned to a full SHA, `permissions` missing or write-all.
4. If the `security` plugin group is installed, also use its skills (for example the actions auditor) on the relevant files.

## Output

One line per finding, most severe first, in the `forge-review` format:

`[security] path:line — problem → fix`

If there are no findings, say so in one line and list what you checked.
