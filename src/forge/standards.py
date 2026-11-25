"""Load coding and docs standards and find the ones that apply to a file.

Standards are Markdown files under ``forge/assets/standards`` with YAML frontmatter:
``id``, ``description``, and ``applies_to`` (a list of globs). Globs use ``*`` for one path
segment and ``**`` for any number of segments.
"""

import re
from dataclasses import dataclass
from functools import cache
from importlib.resources import files
from pathlib import Path

import yaml

STANDARDS_ROOT = Path(str(files("forge") / "assets" / "standards"))


@dataclass(frozen=True)
class Standard:
    """One standard document.

    Attributes:
        id: Unique, stable identifier.
        description: One line saying what the standard covers.
        applies_to: Globs of repository-relative paths it governs.
        body: Markdown content without frontmatter.
    """

    id: str
    description: str
    applies_to: tuple[str, ...]
    body: str


def _parse(path: Path) -> Standard:
    """Parse one standard file.

    Args:
        path: Markdown file with frontmatter.

    Returns:
        The parsed standard.

    Raises:
        ValueError: If the frontmatter is missing or lacks a required key.
    """
    text = path.read_text(encoding="utf-8")
    parts = text.split("---\n", 2)
    if not text.startswith("---\n") or len(parts) < 3:
        raise ValueError(f"{path}: missing frontmatter")
    meta = yaml.safe_load(parts[1]) or {}
    missing = {"id", "description", "applies_to"} - meta.keys()
    if missing:
        raise ValueError(f"{path}: missing {sorted(missing)}")
    return Standard(meta["id"], meta["description"], tuple(meta["applies_to"]), parts[2].strip())


@cache
def load_all(root: Path = STANDARDS_ROOT) -> tuple[Standard, ...]:
    """Load every standard under ``root``, sorted by id.

    Args:
        root: Folder to scan recursively for ``*.md`` files.

    Returns:
        All standards.

    Raises:
        ValueError: If two files share an id or a file is malformed.
    """
    standards = sorted((_parse(p) for p in root.rglob("*.md")), key=lambda s: s.id)
    ids = [s.id for s in standards]
    duplicates = {i for i in ids if ids.count(i) > 1}
    if duplicates:
        raise ValueError(f"duplicate standard ids: {sorted(duplicates)}")
    return tuple(standards)


@cache
def _glob_regex(glob: str) -> re.Pattern[str]:
    """Compile a path glob where ``**`` spans folders and ``*`` stays within one.

    Args:
        glob: Pattern such as ``tests/**`` or ``**/*.py``.

    Returns:
        A regex matching whole relative paths.
    """
    out = []
    i = 0
    while i < len(glob):
        if glob.startswith("**/", i):
            out.append("(?:.*/)?")
            i += 3
        elif glob.startswith("**", i):
            out.append(".*")
            i += 2
        elif glob[i] == "*":
            out.append("[^/]*")
            i += 1
        elif glob[i] == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(glob[i]))
            i += 1
    return re.compile("".join(out) + r"\Z")


def route(paths: list[str], standards: tuple[Standard, ...] | None = None) -> list[Standard]:
    """Return the standards whose globs match at least one of ``paths``.

    Args:
        paths: Repository-relative file paths (``./`` prefixes and backslashes are normalized).
        standards: Standards to match against; defaults to the bundled set.

    Returns:
        Matching standards, sorted by id.
    """
    standards = load_all() if standards is None else standards
    normalized = [p.replace("\\", "/").removeprefix("./") for p in paths]
    return [
        s
        for s in standards
        if any(_glob_regex(g).match(p) for g in s.applies_to for p in normalized)
    ]


def search(query: str, standards: tuple[Standard, ...] | None = None) -> list[Standard]:
    """Find standards containing every word of ``query``, best matches first.

    Args:
        query: Free-text words, matched case-insensitively.
        standards: Standards to search; defaults to the bundled set.

    Returns:
        Matching standards ranked by how often the words appear.
    """
    standards = load_all() if standards is None else standards
    words = query.lower().split()
    scored = []
    for s in standards:
        text = f"{s.id} {s.description} {s.body}".lower()
        if words and all(w in text for w in words):
            scored.append((-sum(text.count(w) for w in words), s.id, s))
    return [s for *_, s in sorted(scored)]


def get(standard_id: str, standards: tuple[Standard, ...] | None = None) -> Standard:
    """Return the standard with ``standard_id``.

    Args:
        standard_id: Id to look up.
        standards: Standards to search; defaults to the bundled set.

    Returns:
        The matching standard.

    Raises:
        KeyError: If no standard has that id.
    """
    standards = load_all() if standards is None else standards
    for s in standards:
        if s.id == standard_id:
            return s
    raise KeyError(standard_id)
