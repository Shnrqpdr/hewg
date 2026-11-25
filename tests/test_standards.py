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
