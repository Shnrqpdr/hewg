import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).parents[1] / "scripts" / "checks" / "denylist.py"


def run(tmp_path, content, terms="acme\n"):
    target = tmp_path / "file.txt"
    target.write_text(content)
    env = {"FORGE_DENYLIST": str(tmp_path / "deny.txt")}
    if terms is not None:
        (tmp_path / "deny.txt").write_text(terms)
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(target)], env=env, capture_output=True, text=True
    )


def test_blocks_denylisted_word_case_insensitive(tmp_path):
    """A private term must stop the commit."""
    result = run(tmp_path, "works at ACME corp\n")
    assert result.returncode == 1
    assert "file.txt:1: ACME" in result.stderr


def test_passes_clean_file_and_partial_word(tmp_path):
    """Only whole words match, so unrelated text is not blocked."""
    assert run(tmp_path, "acmeology is fine\n").returncode == 0


def test_missing_denylist_fails(tmp_path):
    """Without the list the guard cannot protect, so it fails closed."""
    result = run(tmp_path, "anything\n", terms=None)
    assert result.returncode == 1
    assert "denylist not found" in result.stderr
