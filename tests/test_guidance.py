import pytest

from forge import guidance


def test_install_appends_then_is_byte_identical(tmp_path):
    """Re-running install must not churn the user's instructions file."""
    path = tmp_path / ".claude/CLAUDE.md"
    path.parent.mkdir()
    path.write_text("# Mine\n")
    guidance.install("claude", tmp_path)
    first = path.read_bytes()
    assert first.startswith(b"# Mine\n\n" + guidance.BEGIN.encode())
    assert guidance.install("claude", tmp_path) == [f"keep guidance in {path}"]
    assert path.read_bytes() == first


def test_render_keeps_text_around_block():
    """Text outside the markers belongs to the user."""
    text = f"before\n{guidance.BEGIN}\nold\n{guidance.END}\nafter\n"
    assert guidance.render(text, "new") == f"before\n{guidance.BEGIN}\nnew\n{guidance.END}\nafter\n"
    assert guidance.remove(text) == "before\nafter\n"
    assert guidance.remove(guidance.render("# Mine\n", "x")) == "# Mine\n"
    assert guidance.remove(guidance.render("", "x")) == ""


def test_malformed_block_raises_and_leaves_file(tmp_path):
    """Guessing where a half-block ends could delete user text."""
    path = tmp_path / ".codex/AGENTS.md"
    path.parent.mkdir()
    path.write_text(f"x\n{guidance.BEGIN}\nno end\n")
    with pytest.raises(ValueError, match="malformed"):
        guidance.install("codex", tmp_path)
    assert path.read_text() == f"x\n{guidance.BEGIN}\nno end\n"


def test_dry_run_writes_nothing(tmp_path):
    assert guidance.install("copilot", tmp_path, dry_run=True)
    assert not (tmp_path / ".copilot").exists()


def test_guidance_stays_short():
    """The block loads every turn; the plan caps it at 60 lines."""
    assert len(guidance.GUIDANCE.read_text().splitlines()) < 60
