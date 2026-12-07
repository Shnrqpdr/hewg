---
id: python-testing
description: What to test, at which level, and how to structure pytest tests.
applies_to: ["tests/**", "**/test_*.py"]
topics: [python, testing]
category: standard
related: [python-style]
---
# Testing

- Test behavior that matters: contracts, business rules, data integrity, failure modes.
- Each test must name the guarantee that breaks if it is deleted. If none, do not write it.
- Pick the cheapest level that proves the guarantee: unit first, integration when boundaries matter.
- Do not test framework behavior, constants, or trivial accessors.
- Use `tmp_path` and environment overrides instead of touching real user files.
- One behavior per test; name it `test_<behavior>_<condition>`.
