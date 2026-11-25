---
id: python-docstrings
description: When and how to write docstrings and comments in Python.
applies_to: ["**/*.py"]
---
# Docstrings and comments

- Every module, public class, and public function gets a Google-style docstring.
- First line: one sentence saying what it does, in the imperative.
- Document `Args`, `Returns`, and `Raises` when they exist. Keep them in sync with the signature.
- Tests: at most one line saying which guarantee the test protects.
- Comments explain *why*, never restate *what* the code does.
