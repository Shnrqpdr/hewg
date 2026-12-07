---
name: forge-review
description: Review a diff, branch, or pull request for bugs, over-engineering, and drift from its plan. Use when the user asks to review changes or check an implementation against a plan. Gives terse, one-line findings.
---

# Review a change

## Steps

1. Get the diff: `git diff`, `git diff main...HEAD`, or `gh pr diff <n>`.
2. If a plan under `.forge/plans/` drives the change, compare the diff with its tasks and decisions.
3. Route the changed paths through `standards_route` and check the diff against each returned standard.
4. Look for, in this order: bugs and logic errors, security problems, missing tests for important behavior, code that could be deleted or simplified, shortcuts or rule exceptions without a `forge-markers` comment, drift from the plan, and stale docs.

## Output

One line per finding, most severe first:

`[bug|security|test|simplify|plan|docs] path:line — problem → fix`

Skip style nits a linter would catch. If there are no findings, say so in one line.

For a review worth keeping (a large PR, an audit), also write it to a file with `forge review new <slug>` (`.forge/reviews/YYYY-MM-DD-<slug>.md`).
