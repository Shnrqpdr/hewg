---
id: hewg-markers
description: Marker comments for known shortcuts and deliberate rule exceptions.
applies_to: ["**"]
topics: [review, style]
category: standard
related: [python-docstrings]
---
# Marker comments

Mark code that knowingly falls short or breaks a rule, so reviewers and future sessions can find it with `grep -rn "hewg-"`.

- A known shortcut: `# hewg-simplicity: <limit>, revisit when <trigger>`
  - Example: `# hewg-simplicity: loads the whole file in memory, revisit when inputs exceed 100 MB`
- A deliberate exception to a standard: `# hewg-exception: <rule>, because <reason>`
  - Example: `# hewg-exception: python-style no bare except, because the plugin API raises anything`

Rules:

- Use the comment syntax of the file's language (`//`, `#`, `<!-- -->`).
- Name a concrete trigger or reason. "Later" or "for now" is not one.
- Remove the marker when the shortcut is fixed or the exception no longer applies.
