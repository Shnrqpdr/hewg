---
name: forge-handoff
description: Hand work over between sessions through .forge/handoff.md. Use before a session ends or the context is compacted with work still open, and at the start of a session when .forge/handoff.md exists.
---

# Hand off between sessions

## Writing (end of session)

Write `.forge/handoff.md` with these sections, each a few lines:

- **Goal**: what the work is for, and the plan file if there is one.
- **Done**: what is finished and verified.
- **Next step**: the single next action, concrete enough to start without rereading everything.
- **Open decisions**: questions waiting on the user.
- **Files in play**: paths being changed, and the branch.

The file is gitignored (`forge init` adds the entry). Never put secrets in it.

## Reading (start of session)

1. Read `.forge/handoff.md`.
2. Summarize it to the user in a few lines and confirm it is still right.
3. Delete the file once confirmed, so a stale handoff never misleads the next session.
