---
name: forge-docs
description: Write or fix human documentation such as README files, docs/, docstrings, comments, and CLI help. Use when creating or editing any of these, or after a change that alters user-visible behavior.
---

# Write human docs

## Steps

1. Read the `docs-layout` standard (`standards_read docs-layout`), plus `python-docstrings` for code.
2. Write for a new reader who must succeed in 10 minutes: what it is, how to run it, and the expected output.
3. Use copy-pasteable commands with their real output. Run them to make sure the output is current.
4. Describe how things work now. Put decision history in ADRs (`docs/adr/`) and change history in commits, not in docs.
5. Check that every relative link resolves. Use `forge docs check` when available.

## Rules

- Fix any doc you read that breaks these rules, in the same change.
- Plain words, short sentences, no internal jargon without a definition.
