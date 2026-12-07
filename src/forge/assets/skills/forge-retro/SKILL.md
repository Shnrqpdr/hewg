---
name: forge-retro
description: Diagnose a session that went wrong, such as repeated work, a skill that did not fire, wrong guidance, or high cost, and propose concrete fixes to forge skills or standards. Use when the user asks why a session went badly or how to stop it happening again.
---

# Retro on a bad session

## Steps

1. Get the evidence: the transcript, a summary, or the user's account. Ask for the transcript path if there is one.
2. List what went wrong as facts with where they happened: "re-read the same file 6 times", "forge-verify never ran", "followed plugin rules over forge rules".
3. For each problem, find the cause in forge's own text:
   - a skill whose `description` did not match the request, so it never loaded;
   - a step that was vague, missing, or contradicted another skill or plugin;
   - a missing standard, or guidance that pushed the wrong way.
4. Propose one concrete edit per cause: the file under `src/forge/assets/`, the old text, the new text, and why it fixes the problem.
5. Rank the edits by how much they would have saved, and ask which to apply.

## Rules

- Blame the instructions, not the model: the fix is always a change someone can make to a file.
- One session is one data point. Prefer small edits; do not rewrite a skill over a single miss.
