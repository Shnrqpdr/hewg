---
name: forge-write-skill
description: Write or improve an agent skill (a SKILL.md folder). Use when the user asks to create, edit, or debug a skill, or when a repeated workflow should become one.
---

# Write a skill

## Steps

1. Name the trigger: which user requests or situations should load the skill. If you cannot name them, it is not a skill yet.
2. Create `<skill-name>/SKILL.md` with frontmatter:
   - `name`: the folder name, lowercase with hyphens, verb-first.
   - `description`: what it does, then "Use when ..." with the concrete triggers. This is the only text the agent sees before loading it.
3. Write the body as short imperative steps and rules. Stay under about 80 lines.
4. Move long detail (reference tables, examples, scripts) into `references/` or `scripts/` next to `SKILL.md`, and link to it from the steps.
5. Dry run: pick a real prompt that should trigger it, follow the skill literally, and fix every step that was vague, wrong, or skipped. Then try a prompt that should not trigger it.

## Rules

- One skill, one job. Link to other skills instead of repeating them.
- No rules the agent already follows by default; every line must change behavior.
