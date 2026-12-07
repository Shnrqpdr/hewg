"""Load coding and docs standards and find the ones that apply to a file.

Standards are Markdown files under ``forge/assets/standards`` with YAML frontmatter:
``id``, ``description``, and ``applies_to`` (a list of globs), plus optional ``topics``,
``category`` (one of ``CATEGORIES``), and ``related`` (ids of other standards). Globs use
``*`` for one path segment and ``**`` for any number of segments.
"""

import re
from dataclasses import dataclass
from functools import cache
from importlib.resources import files
from pathlib import Path

import yaml

STANDARDS_ROOT = Path(str(files("forge") / "assets" / "standards"))
CATEGORIES = ("standard", "guide", "pattern")


@dataclass(frozen=True)
class Standard:
    """One standard document.

    Attributes:
        id: Unique, stable identifier.
        description: One line saying what the standard covers.
        applies_to: Globs of repository-relative paths it governs.
        body: Markdown content without frontmatter.
        topics: Free-form tags for filtering, e.g. ``python``.
        category: One of ``CATEGORIES``.
        related: Ids of standards worth reading alongside this one.
    """

    id: str
    description: str
    applies_to: tuple[str, ...]
    body: str
    topics: tuple[str, ...] = ()
    category: str = "standard"
    related: tuple[str, ...] = ()


def _parse(path: Path) -> Standard:
    """Parse one standard file.

    Args:
        path: Markdown file with frontmatter.

    Returns:
        The parsed standard.

    Raises:
        ValueError: If the frontmatter is missing, lacks a required key, or has an unknown
            category.
    """
    text = path.read_text(encoding="utf-8")
    parts = text.split("---\n", 2)
    if not text.startswith("---\n") or len(parts) < 3:
        raise ValueError(f"{path}: missing frontmatter")
    meta = yaml.safe_load(parts[1]) or {}
    missing = {"id", "description", "applies_to"} - meta.keys()
    if missing:
        raise ValueError(f"{path}: missing {sorted(missing)}")
    category = meta.get("category", "standard")
    if category not in CATEGORIES:
        raise ValueError(f"{path}: category {category!r} is not one of {CATEGORIES}")
    return Standard(
        meta["id"],
        meta["description"],
        tuple(meta["applies_to"]),
        parts[2].strip(),
        topics=tuple(meta.get("topics") or ()),
        category=category,
        related=tuple(meta.get("related") or ()),
    )


@cache
def load_all(root: Path = STANDARDS_ROOT) -> tuple[Standard, ...]:
    """Load every standard under ``root``, sorted by id.

    Args:
        root: Folder to scan recursively for ``*.md`` files.

    Returns:
        All standards.

    Raises:
        ValueError: If two files share an id, ``related`` names an unknown id, or a file is
            malformed.
    """
    standards = sorted((_parse(p) for p in root.rglob("*.md")), key=lambda s: s.id)
    ids = [s.id for s in standards]
    duplicates = {i for i in ids if ids.count(i) > 1}
    if duplicates:
        raise ValueError(f"duplicate standard ids: {sorted(duplicates)}")
    for s in standards:
        unknown = set(s.related) - set(ids)
        if unknown:
            raise ValueError(f"{s.id}: related names unknown ids {sorted(unknown)}")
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


def search(
    query: str,
    standards: tuple[Standard, ...] | None = None,
    topic: str | None = None,
    category: str | None = None,
) -> list[Standard]:
    """Find standards containing every word of ``query``, best matches first.

    Args:
        query: Free-text words, matched case-insensitively. Empty matches every standard
            that passes the filters.
        standards: Standards to search; defaults to the bundled set.
        topic: Keep only standards with this topic.
        category: Keep only standards in this category.

    Returns:
        Matching standards ranked by how often the words appear.
    """
    standards = load_all() if standards is None else standards
    words = query.lower().split()
    scored = []
    for s in standards:
        if (topic and topic not in s.topics) or (category and s.category != category):
            continue
        text = f"{s.id} {s.description} {s.body}".lower()
        if all(w in text for w in words):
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


def related(standard_id: str, standards: tuple[Standard, ...] | None = None) -> list[Standard]:
    """Return the standards linked to ``standard_id`` in either direction.

    Args:
        standard_id: Id to start from.
        standards: Standards to search; defaults to the bundled set.

    Returns:
        Linked standards sorted by id.

    Raises:
        KeyError: If no standard has that id.
    """
    standards = load_all() if standards is None else standards
    start = get(standard_id, standards)
    return [
        s
        for s in standards
        if s.id != start.id and (s.id in start.related or start.id in s.related)
    ]


def info(standards: tuple[Standard, ...] | None = None) -> dict:
    """Summarize the standards: count and the values each filter accepts.

    Args:
        standards: Standards to summarize; defaults to the bundled set.

    Returns:
        ``count``, ``topics`` (topic to count), and ``categories`` (category to count).
    """
    standards = load_all() if standards is None else standards
    topics: dict[str, int] = {}
    categories: dict[str, int] = {}
    for s in standards:
        for topic in s.topics:
            topics[topic] = topics.get(topic, 0) + 1
        categories[s.category] = categories.get(s.category, 0) + 1
    return {
        "count": len(standards),
        "topics": dict(sorted(topics.items())),
        "categories": categories,
    }
