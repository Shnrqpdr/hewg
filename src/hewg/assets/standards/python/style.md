---
id: python-style
description: Formatting, naming, typing, and structure rules for Python code.
applies_to: ["**/*.py"]
topics: [python, style]
category: standard
related: [python-docstrings, python-testing]
---
# Python style

- Format and lint with ruff; the configured rules win over personal taste.
- Type-annotate every public function signature. Prefer built-in generics (`list[str]`) and `X | None`.
- Names: `snake_case` for functions and variables, `PascalCase` for classes, `UPPER_CASE` for constants.
- Keep functions small and single-purpose; return early instead of nesting.
- Prefer the standard library. Add a dependency only when it removes real code or risk.
- No bare `except:`. Catch the narrowest exception and say why in a comment if it is swallowed.
- Use `pathlib.Path` for file paths, f-strings for formatting.
