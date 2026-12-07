---
id: forge-markers
description: Marker comments for known shortcuts and deliberate rule exceptions.
applies_to: ["**"]
topics: [review, style]
category: standard
related: [python-docstrings]
---
# Marker comments

Mark code that knowingly falls short or breaks a rule, so reviewers and future sessions can find it with `grep -rn "forge-"`.

- A known shortcut: `# forge-simplicity: <limit>, revisit when <trigger>`
  - Example: `# forge-simplicity: loads the whole file in memory, revisit when inputs exceed 100 MB`
- A deliberate exception to a standard: `# forge-exception: <rule>, because <reason>`
  - Example: `# forge-exception: python-style no bare except, because the plugin API raises anything`

Rules:

- Use the comment syntax of the file's language (`//`, `#`, `<!-- -->`).
- Name a concrete trigger or reason. "Later" or "for now" is not one.
- Remove the marker when the shortcut is fixed or the exception no longer applies.
