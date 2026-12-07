---
name: forge-debug
description: Find and fix the root cause of a bug, failing test, crash, or unexpected behavior. Use before proposing any fix for something that does not work.
---

# Debug systematically

## Steps

1. **Reproduce**: get a command or test that shows the failure every time. If you cannot reproduce it, gather more evidence (logs, inputs, versions) before changing anything.
2. **Read**: the full error message and stack trace, then what changed recently (`git log -p`, `git diff`, dependency bumps).
3. **Hypothesize**: state one cause and the observation that would confirm or refute it.
4. **Test the hypothesis**: add a print, a breakpoint, or a smaller input. Change one thing at a time. Discard refuted hypotheses and record them.
5. **Prove the root cause**: explain why the code fails, not only where. A fix that "makes it go away" without an explanation is not done.
6. **Fix**: write a regression test that fails first (`forge-tdd`), then fix the cause once in shared code, not at each call site.
7. **Verify**: run the full checks with `forge-verify` and remove debug output.

## Rules

- After three failed fixes, stop and question the design or your assumptions with the user.
- Do not silence errors, add retries, or widen exception handling to hide a symptom.
