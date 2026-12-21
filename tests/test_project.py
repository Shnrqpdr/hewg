import re
import sys
from datetime import date

import pytest

from hewg import docs_check, project

BASELINE = {
    "AGENTS.md",
    "README.md",
    "docs/README.md",
    "docs/adr/README.md",
    "docs/CONTRIBUTING.md",
    "docs/SECURITY.md",
    "docs/GLOSSARY.md",
    ".hewg-version",
    ".hewg/plans/.gitkeep",
    ".hewg/research/.gitkeep",
    ".hewg/reviews/.gitkeep",
    ".pre-commit-config.yaml",
    ".gitignore",
    ".github/workflows/check.yml",
    "Makefile",
}


def test_init_creates_baseline_then_changes_nothing(tmp_path):
    """init must be safe to re-run on an existing project."""
    root = tmp_path / "my-app"
    first = project.init(root)
    assert {path for path, created in first if created} == BASELINE
    assert "# my-app" in (root / "README.md").read_text()
    assert "$$1" in (root / "Makefile").read_text()  # template escaping must survive
    assert ".hewg/handoff.md" in (root / ".gitignore").read_text().splitlines()
    assert all(not created for _, created in project.init(root))


def test_init_never_overwrites_existing_files(tmp_path):
    """User content always wins over templates."""
    (tmp_path / "README.md").write_text("mine")
    project.init(tmp_path)
    assert (tmp_path / "README.md").read_text() == "mine"


def test_init_output_passes_docs_check(tmp_path):
    """The scaffold must satisfy hewg's own docs rules out of the box."""
    project.init(tmp_path)
    assert docs_check.check(tmp_path) == []


def test_new_plan_validates_slug_and_refuses_overwrite(tmp_path):
    """Plans are named predictably and never clobber an existing one."""
    path = project.new_plan(tmp_path, "add-login", today=date(2026, 1, 2))
    assert path == tmp_path / ".hewg/plans/2026-01-02-add-login.md"
    assert "# Plan: Add login" in path.read_text()
    with pytest.raises(FileExistsError):
        project.new_plan(tmp_path, "add-login", today=date(2026, 1, 2))
    with pytest.raises(ValueError, match="invalid slug"):
        project.new_plan(tmp_path, "Add Login")


def test_check_commands_default_and_override(tmp_path):
    """Projects can replace the default checks in pyproject.toml."""
    assert project.check_commands(tmp_path) == project.DEFAULT_CHECKS
    (tmp_path / "pyproject.toml").write_text('[tool.hewg]\nchecks = ["make test"]\n')
    assert project.check_commands(tmp_path) == ["make test"]


def test_run_checks_stops_at_first_failure(tmp_path):
    """A failing check must fail hewg check and skip the rest."""
    marker = tmp_path / "ran"
    commands = [
        f'{sys.executable} -c "raise SystemExit(3)"',
        f"{sys.executable} -c \"open('{marker}', 'w')\"",
    ]
    assert project.run_checks(tmp_path, commands, echo=lambda _: None) == 3
    assert not marker.exists()


def test_docs_check_reports_router_links_and_empty_sections(tmp_path):
    """Each docs rule must produce a located, actionable message."""
    (tmp_path / "README.md").write_text(
        "# App\n\n## Empty\n\n## Usage\n\nSee [guide](docs/guide.md) and [web](https://x.y).\n"
        "\n```\n[ignored](nope.md)\n```\n"
    )
    problems = docs_check.check(tmp_path)
    assert problems == [
        "docs/README.md: missing (it routes readers to the other docs)",
        "README.md:7: broken link docs/guide.md",
        "README.md:3: empty section ## Empty",
    ]


def test_docs_check_allows_subsections_and_anchors(tmp_path):
    """A heading followed by a deeper heading is not empty; anchors are not files."""
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs/README.md").write_text("# Docs\n\n## Part\n\n### Detail\n\n[top](#docs)\n")
    assert docs_check.check(tmp_path) == []


@pytest.mark.parametrize(("kind", "folder"), [("research", "research"), ("review", "reviews")])
def test_new_artifact_dated_and_never_overwrites(tmp_path, kind, folder):
    """Research and review files follow the plan naming and never clobber."""
    path = project.new_artifact(tmp_path, kind, "pick-orm", today=date(2026, 1, 2))
    assert path == tmp_path / f".hewg/{folder}/2026-01-02-pick-orm.md"
    assert "Pick orm" in path.read_text()
    with pytest.raises(FileExistsError):
        project.new_artifact(tmp_path, kind, "pick-orm", today=date(2026, 1, 2))


@pytest.mark.parametrize(
    ("pin", "current", "too_old"),
    [
        ("0.3.0", "0.2.9", True),
        ("0.3.0", "0.3.0", False),
        ("0.3.0", "0.3.1.dev2+gabc", False),
        (None, "0.0.1", False),
    ],
)
def test_version_problem(tmp_path, pin, current, too_old):
    """A project pin stops an older hewg; equal, newer, or no pin pass."""
    if pin:
        (tmp_path / ".hewg-version").write_text(pin + "\n")
    assert (project.version_problem(tmp_path, current) is not None) is too_old


def test_init_writes_release_version(tmp_path):
    project.init(tmp_path)
    assert re.fullmatch(r"\d+\.\d+\.\d+\n", (tmp_path / ".hewg-version").read_text())


def test_docs_check_requires_router_entry(tmp_path):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs/README.md").write_text("# Docs\n\nNothing here.\n")
    (tmp_path / "docs/GLOSSARY.md").write_text("# Glossary\n\nTerms.\n")
    assert docs_check.check(tmp_path) == ["docs/README.md: no router entry for GLOSSARY.md"]


def test_latest_tag_picks_newest_release_numerically():
    """Guards self update: v2.10.0 must beat v2.9.0, and non-release tags are ignored."""
    ls_remote = (
        "a1\trefs/tags/v2.9.0\n"
        "b2\trefs/tags/v2.10.0\n"
        "c3\trefs/tags/v2.10.0^{}\n"
        "d4\trefs/tags/v3.0.0-rc1\n"
        "e5\trefs/tags/nightly\n"
    )
    assert project.latest_tag(ls_remote) == "v2.10.0"


def test_latest_tag_without_release_returns_none():
    """Guards self update: no release tag must stop the update, not crash."""
    assert project.latest_tag("a1\trefs/tags/nightly\n") is None
