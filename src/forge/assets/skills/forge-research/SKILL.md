---
name: forge-research
description: Research a technical question and write the answer with linked evidence. Use when the user asks to compare libraries or approaches, investigate how something works, or gather facts before a plan.
---

# Research a question

## Steps

1. Write the question in one sentence and confirm it with the user if it is vague.
2. Create the file with `forge research new <slug>` (it writes `.forge/research/YYYY-MM-DD-<slug>.md`).
3. Gather sources: official docs and source code first, then changelogs and issues, then articles. Note each source's date.
4. Record evidence as short findings, each with a link to the exact page or `path:line` that shows it. Separate what you verified from what a source claims.
5. Write the recommendation: the answer, its trade-offs, and what would change it.
6. Give the user the answer in a few lines and the file path.

## Rules

- No claim without a link or a command you ran.
- Prefer current versions; say when a source may be outdated.
