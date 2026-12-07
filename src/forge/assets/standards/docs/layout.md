---
id: docs-layout
description: Structure and tone for README files and the docs folder.
applies_to: ["**/README.md", "docs/**"]
topics: [docs]
category: standard
related: [python-docstrings]
---
# Docs layout

- The root README gets a new reader running in 10 minutes: what it is, quick start with expected output, how to develop.
- `docs/README.md` is a router: a table of "I want to..." → page.
- Write for people: short sentences, commands they can copy, real output.
- Describe current behavior only. History belongs in commits; decisions belong in ADRs under `docs/adr/`.
- Every relative link must resolve.
