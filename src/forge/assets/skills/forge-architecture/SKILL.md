---
name: forge-architecture
description: Audit a codebase's structure for shallow modules, dead code, tangled dependencies, and missing boundaries, and propose ranked plans. Read-only. Use when the user asks for an architecture review, a refactoring roadmap, or what to clean up.
---

# Architecture audit

Read-only: write the report, change no code.

## Steps

1. Map the codebase: entry points, main modules, and who imports whom. Use `forge-explorer` or `forge-delegate` for large repositories.
2. Look for:
   - **Shallow modules**: wrappers whose interface is as complex as what they hide.
   - **Dead code**: unused functions, flags, files, and dependencies.
   - **Tangled dependencies**: cycles, or low-level modules importing high-level ones.
   - **Missing boundaries**: I/O, business rules, and presentation mixed in one place; one change that must touch many files.
   - **Risky gaps**: critical paths without tests.
3. Create the report with `forge review new architecture-<topic>` and write each finding with `path:line` evidence.
4. Propose fixes as small plans, ranked by value (pain removed) over cost (files touched, risk), each ready for `forge-plan`.

## Rules

- Evidence for every finding; no "feels messy".
- Prefer deleting and merging over adding layers.
