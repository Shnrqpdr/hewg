---
id: shell-scripts
description: Safe, portable rules for Bash and POSIX shell scripts.
applies_to: ["**/*.sh", "**/*.bash"]
topics: [shell]
category: standard
related: [secrets-handling]
---
# Shell scripts

- Start with `#!/usr/bin/env bash` and `set -euo pipefail` so failures and unset variables stop the script.
- Quote every expansion: `"$var"`, `"$@"`, `"$(cmd)"`. Unquoted expansions split on spaces and expand globs.
- Use `[[ ... ]]` for tests in Bash, `$(...)` instead of backticks, and `local` for function variables.
- Create temporary files with `mktemp` and remove them in a `trap '...' EXIT`.
- Never `eval` input, and never build commands from untrusted strings; pass arguments as an array.
- Prefer long options (`--force`) for readability; check that required tools exist with `command -v`.
- Keep scripts short. When one grows past about 100 lines or needs data structures, rewrite it in Python.
- Lint with `shellcheck`.

Sources: GNU Bash manual (gnu.org/software/bash/manual), ShellCheck wiki (shellcheck.net/wiki).
