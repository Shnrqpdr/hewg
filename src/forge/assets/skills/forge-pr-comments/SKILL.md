---
name: forge-pr-comments
description: Work through review comments on a pull request. Use when the user asks to address, answer, or fix PR review feedback.
---

# Handle PR review comments

## Steps

1. Fetch the threads: `gh pr view <n> --comments` and `gh api repos/{owner}/{repo}/pulls/<n>/comments`.
2. For each unresolved comment, decide on technical merit, not on who wrote it:
   - **Agree**: fix it.
   - **Disagree**: reply with evidence (code, a test, a doc link) and a proposed alternative.
   - **Unclear**: ask a specific question in the thread.
3. Group related fixes, then run `forge-verify`.
4. Reply to each thread with what changed or why not: `gh api` to reply to review comments, or `gh pr comment <n>`.
5. Summarize for the user: fixed, pushed back, waiting on an answer.

## Rules

- Do not commit or push unless the user asked (`forge-guardrails`).
- Do not agree just to close a thread; a wrong suggestion gets a polite, reasoned reply.
- Never resolve a thread someone else opened unless the user asks.
