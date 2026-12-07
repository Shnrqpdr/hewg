---
name: forge-to-issues
description: Turn an approved plan into GitHub issues, one per task. Use when the user asks to create issues or a backlog from a plan under .forge/plans/.
---

# Plan to issues

Creating issues is an "ask first" operation (`forge-guardrails`): show the list and wait for approval.

## Steps

1. Read the plan. Only approved plans with no open questions qualify.
2. Draft one issue per task:
   - **Title**: the task name, imperative.
   - **Body**: the goal sentence from the plan, the files, the acceptance criteria as a checklist, the test that proves it, and a link to the plan file.
   - **Labels**: existing repository labels only (`gh label list`).
   - **Blocked by**: the issue numbers of tasks it depends on.
3. Show the drafts and get approval.
4. Create them in dependency order with `gh issue create --title ... --body-file ... --label ...`, so "blocked by" numbers exist.
5. Write each issue number next to its task in the plan file, and report the URLs.
