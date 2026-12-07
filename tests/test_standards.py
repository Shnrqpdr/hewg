from pathlib import Path

import pytest

from forge import standards


def write(root: Path, name: str, meta: str, body: str = "body") -> None:
    (root / name).write_text(f"---\n{meta}\n---\n{body}\n")


@pytest.mark.parametrize(
    ("glob", "path", "expected"),
    [
        ("**/*.py", "a.py", True),
        ("**/*.py", "src/pkg/a.py", True),
        ("*.py", "src/a.py", False),
        ("tests/**", "tests/unit/test_a.py", True),
        ("docs/**", "src/docs.py", False),
        ("**/README.md", "README.md", True),
    ],
)
def test_route_glob_semantics(glob, path, expected):
    """Routing decides which rules an agent reads, so glob semantics must be exact."""
    s = standards.Standard("x", "d", (glob,), "")
    assert (standards.route([path], (s,)) == [s]) is expected


def test_route_normalizes_dot_slash_and_backslashes():
    """Agents send paths in many shapes; all must route the same."""
    s = standards.Standard("x", "d", ("src/**",), "")
    assert standards.route(["./src/a.py"], (s,)) == [s]
    assert standards.route(["src\\a.py"], (s,)) == [s]


def test_load_rejects_duplicate_ids(tmp_path):
    """Duplicate ids would make standards_read ambiguous."""
    write(tmp_path, "a.md", 'id: same\ndescription: d\napplies_to: ["**"]')
    write(tmp_path, "b.md", 'id: same\ndescription: d\napplies_to: ["**"]')
    with pytest.raises(ValueError, match="duplicate"):
        standards.load_all(tmp_path)


def test_load_rejects_missing_keys(tmp_path):
    """A standard without applies_to would silently never route."""
    write(tmp_path, "a.md", "id: a\ndescription: d")
    with pytest.raises(ValueError, match="applies_to"):
        standards.load_all(tmp_path)


def test_bundled_standards_load():
    """Shipped standards must parse, or the CLI and MCP server break at runtime."""
    ids = {s.id for s in standards.load_all()}
    assert "python-style" in ids


def test_search_requires_all_words_and_ranks_by_frequency():
    """Search must narrow results, not return everything that shares one word."""
    a = standards.Standard("a", "d", (), "tests tests coverage")
    b = standards.Standard("b", "d", (), "tests")
    assert standards.search("tests", (b, a)) == [a, b]
    assert standards.search("tests coverage", (a, b)) == [a]


def test_search_filters_by_topic_and_category():
    """Filters must narrow to exact matches, and an empty query lists the filtered set."""
    a = standards.Standard("a", "d", (), "x", topics=("python",), category="guide")
    b = standards.Standard("b", "d", (), "x", topics=("shell",))
    assert standards.search("", (a, b), topic="python") == [a]
    assert standards.search("x", (a, b), category="standard") == [b]


def test_related_unknown_id_fails_loading(tmp_path):
    """A dangling link would send agents to a standard that does not exist."""
    write(tmp_path, "a.md", 'id: a\ndescription: d\napplies_to: ["**"]\nrelated: [ghost]')
    with pytest.raises(ValueError, match="ghost"):
        standards.load_all(tmp_path)


def test_old_frontmatter_still_loads_with_defaults(tmp_path):
    write(tmp_path, "a.md", 'id: a\ndescription: d\napplies_to: ["**"]')
    (s,) = standards.load_all(tmp_path)
    assert (s.topics, s.category, s.related) == ((), "standard", ())


def test_related_is_symmetric():
    a = standards.Standard("a", "d", (), "", related=("b",))
    b = standards.Standard("b", "d", (), "")
    assert standards.related("b", (a, b)) == [a]
    assert standards.related("a", (a, b)) == [b]
