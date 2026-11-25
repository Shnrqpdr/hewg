---
name: forge-verify
description: Prove work is complete before saying so. Use before any claim that something is done, fixed, or passing, and before committing or opening a pull request. Runs the real checks and reports their output.
---

# Verify before claiming done

## Steps

1. Run the project's checks. Prefer `forge check` when it exists. Otherwise run the project's own commands, such as `uv run ruff check .`, `uv run pytest`, and `pre-commit run --all-files`.
2. Read the output. A command you did not run, or whose output you did not read, proves nothing.
3. If anything fails, fix it and run the checks again. Do not weaken or delete a test to make it pass unless the user agrees the test is wrong.
4. Exercise the change the way a user would, for example by running the CLI command or calling the endpoint, and show the result.
5. Report what you ran, the result, and anything you could not verify, with the reason.
