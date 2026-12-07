---
name: forge-teach
description: Give a new person a guided tour of a repository, with small exercises checked by running real commands. Read-only. Use when someone asks to learn, onboard onto, or understand a codebase.
---

# Teach a repository

Read-only: explain and run commands, change no files unless an exercise asks the learner to.

## Steps

1. Ask what the learner already knows and what they need to do first, then adapt the depth.
2. Tour, one stop at a time, waiting for questions between stops:
   1. **What it does**: the problem it solves, in two or three lines, from `README.md`.
   2. **How to run it**: setup and check commands. Run them and show the output.
   3. **The main flow**: follow one real request or command from entry point to result, with `path:line` references.
   4. **Where to change things**: which folder holds what, and where tests and docs go (`AGENTS.md`, `docs/README.md`).
3. After each stop, give one small exercise, such as "find where X is validated" or "run only the tests for Y", and check the answer by running the real command.
4. End with a short list of the files and commands they will use most.

## Rules

- Show, do not lecture: every claim comes with a file reference or a command output.
- Never invent behavior. If unsure, read the code or run it first.
