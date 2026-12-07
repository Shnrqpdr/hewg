"""Check a project's Markdown docs: router present, links resolve, no empty sections."""

import re
from pathlib import Path

SKIP_DIRS = {".git", ".venv", "node_modules", "dist", "build"}
LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
HEADING = re.compile(r"(#{1,6})\s")
ROUTED = ("CONTRIBUTING.md", "SECURITY.md", "GLOSSARY.md")


def _markdown_files(root: Path) -> list[Path]:
    """Return Markdown files under ``root``, skipping hidden and build folders.

    Args:
        root: Project folder.

    Returns:
        Sorted Markdown paths.
    """
    return sorted(
        p
        for p in root.rglob("*.md")
        if not any(
            part in SKIP_DIRS or part.startswith(".") for part in p.relative_to(root).parts[:-1]
        )
    )


def _prose_lines(text: str) -> list[tuple[int, str]]:
    """Return ``(line number, line)`` pairs outside fenced code blocks.

    Args:
        text: Markdown content.

    Returns:
        Lines that are not inside a code fence.
    """
    lines, fenced = [], False
    for number, line in enumerate(text.splitlines(), start=1):
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if not fenced:
            lines.append((number, line))
    return lines


def check(root: Path) -> list[str]:
    """Return one ``path:line: problem`` message per issue found.

    Checks that ``docs/README.md`` exists and links each of ``ROUTED`` present in
    ``docs/``, that every relative link points at an existing
    file or folder, and that no heading is directly followed by a heading of the same or
    higher level.

    Args:
        root: Project folder.

    Returns:
        Problems, empty when the docs pass.
    """
    problems = []
    router = root / "docs" / "README.md"
    if not router.is_file():
        problems.append("docs/README.md: missing (it routes readers to the other docs)")
    else:
        routed = router.read_text(encoding="utf-8")
        for name in ROUTED:
            if (root / "docs" / name).is_file() and f"]({name})" not in routed:
                problems.append(f"docs/README.md: no router entry for {name}")
    for path in _markdown_files(root):
        relative = path.relative_to(root)
        lines = _prose_lines(path.read_text(encoding="utf-8"))
        for number, line in lines:
            for target in LINK.findall(line):
                if re.match(r"[a-z][a-z0-9+.-]*:|#", target):
                    continue
                file_part = target.split("#", 1)[0]
                if not (path.parent / file_part).exists():
                    problems.append(f"{relative}:{number}: broken link {target}")
        content = [(n, line) for n, line in lines if line.strip()]
        for (number, line), (_, following) in zip(content, content[1:], strict=False):
            here, after = HEADING.match(line), HEADING.match(following)
            if here and after and len(after.group(1)) <= len(here.group(1)):
                problems.append(f"{relative}:{number}: empty section {line.strip()}")
        if content and HEADING.match(content[-1][1]):
            problems.append(f"{relative}:{content[-1][0]}: empty section {content[-1][1].strip()}")
    return problems
