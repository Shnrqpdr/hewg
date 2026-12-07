---
name: forge-tdd
description: Drive a change with tests, red then green then refactor. Use when adding or changing behavior that matters, such as business rules, contracts, data integrity, or failure handling, and when deciding whether a change needs a test at all.
---

# Test-driven development

## Does it need a test?

- Yes: business rules, public contracts, data integrity, security, failure handling, a bug that already happened once.
- Usually no: renames, formatting, config values, one-line wiring the type checker or an existing test already covers.
- Unclear what must be guaranteed: ask the user which behavior must never break, offering your recommendation.

## Pick the cheapest level that proves it

Unit test for logic, integration test for a boundary (file system, database, CLI, HTTP), end-to-end only when nothing smaller proves the guarantee. Use real collaborators when they are fast; fake only slow or external ones.

## Loop

1. **Red**: write one test for one behavior. Run it and watch it fail for the expected reason.
2. **Green**: write the least code that makes it pass. Run the whole suite.
3. **Refactor**: remove duplication and improve names while the suite stays green.
4. Repeat for the next behavior.

## Rules

- A test that never failed proves nothing.
- Name tests after the behavior, and say in one line why it matters.
- Never weaken or delete a test to make it pass unless the user agrees the test is wrong.
