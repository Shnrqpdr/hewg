import pytest
import yaml

from forge import install

CLAUDE = install.CLIENTS["claude"]


def skill_names(folder):
    return sorted(p.name for p in folder.iterdir())


def test_install_copies_all_skills_and_is_idempotent(tmp_path):
    """Re-running install must converge to the same state, not duplicate or fail."""
    install.install_skills(CLAUDE, tmp_path)
    first = skill_names(tmp_path / ".claude/skills")
    install.install_skills(CLAUDE, tmp_path)
    assert skill_names(tmp_path / ".claude/skills") == first
    assert first == [p.name for p in install.bundled_skills()]


def test_install_never_touches_foreign_skills(tmp_path):
    """Skills from other tools live in the same folder and must survive."""
    foreign = tmp_path / ".claude/skills/other-tool"
    foreign.mkdir(parents=True)
    (foreign / "SKILL.md").write_text("mine")
    install.install_skills(CLAUDE, tmp_path)
    assert (foreign / "SKILL.md").read_text() == "mine"


def test_install_removes_stale_forge_skills(tmp_path):
    """A renamed or deleted forge skill must not linger in the client."""
    stale = tmp_path / ".claude/skills/forge-old"
    stale.mkdir(parents=True)
    install.install_skills(CLAUDE, tmp_path)
    assert not stale.exists()


def test_install_replaces_symlink_without_touching_its_target(tmp_path):
    """Deleting through a symlink would destroy the user's real folder."""
    real = tmp_path / "real-skill"
    real.mkdir()
    (real / "SKILL.md").write_text("keep")
    skills = tmp_path / ".claude/skills"
    skills.mkdir(parents=True)
    (skills / "forge-plan").symlink_to(real)
    install.install_skills(CLAUDE, tmp_path)
    assert (real / "SKILL.md").read_text() == "keep"
    assert not (skills / "forge-plan").is_symlink()


def test_dry_run_writes_nothing(tmp_path):
    """--dry-run is how the user previews changes, so it must be side-effect free."""
    actions = install.install_skills(CLAUDE, tmp_path, dry_run=True)
    assert actions
    assert not (tmp_path / ".claude").exists()


def test_all_selects_only_installed_clients(tmp_path):
    """--client all must not create config folders for tools the user does not have."""
    (tmp_path / ".codex").mkdir()
    assert [c.name for c in install.select_clients("all", tmp_path)] == ["codex"]
    with pytest.raises(ValueError, match="unknown client"):
        install.select_clients("vim", tmp_path)


def test_bundled_skills_have_valid_frontmatter():
    """Clients reject or ignore skills without a matching name and a description."""
    for folder in install.bundled_skills():
        text = (folder / "SKILL.md").read_text()
        meta = yaml.safe_load(text.split("---\n")[1])
        assert meta["name"] == folder.name
        assert meta["description"].strip()
