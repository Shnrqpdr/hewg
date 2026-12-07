---
id: git-commits
description: Commit message format and commit scope.
applies_to: ["**"]
topics: [git]
category: standard
related: []
---
# Commits

- Subject: imperative, ≤ 72 characters, no trailing period ("Add plan template").
- Body: what changed and why, as short bullets. Wrap at 72.
- One logical change per commit. Tests and docs ship with the code they cover.
- Never commit secrets, generated artifacts, or terms from the private denylist.
