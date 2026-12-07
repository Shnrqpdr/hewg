"""Write forge's always-on guidance block into each AI client's user instructions file.

The block sits between ``BEGIN`` and ``END`` markers. forge owns only the text between
them: it rewrites that text on every run and never touches anything outside it.
"""

from importlib.resources import files
from pathlib import Path

BEGIN = "<!-- forge:begin -->"
END = "<!-- forge:end -->"
GUIDANCE = Path(str(files("forge") / "assets" / "guidance.md"))

# Instructions file each client loads in every session, relative to $HOME.
FILES = {
    "copilot": ".copilot/copilot-instructions.md",
    "claude": ".claude/CLAUDE.md",
    "codex": ".codex/AGENTS.md",
}


def render(text: str, block: str) -> str:
    """Return ``text`` with its forge block replaced by ``block``, or appended.

    Args:
        text: Current file content.
        block: Guidance content, without markers.

    Returns:
        The new file content.

    Raises:
        ValueError: If the markers are unbalanced or out of order.
    """
    managed = f"{BEGIN}\n{block.strip()}\n{END}\n"
    begins, ends = text.count(BEGIN), text.count(END)
    if begins == ends == 0:
        separator = "" if not text else ("\n" if text.endswith("\n") else "\n\n")
        return f"{text}{separator}{managed}"
    start, stop = text.find(BEGIN), text.find(END)
    if begins != 1 or ends != 1 or stop < start:
        raise ValueError(f"malformed forge block: expected one {BEGIN} before one {END}")
    after = text[stop + len(END) :].removeprefix("\n")
    return text[:start] + managed + after


def remove(text: str) -> str:
    """Return ``text`` without its forge block.

    Args:
        text: Current file content.

    Returns:
        The content with the block and its trailing newline removed.

    Raises:
        ValueError: If the markers are unbalanced or out of order.
    """
    if BEGIN not in text and END not in text:
        return text
    marker = "\x00forge\x00"
    before, after = render(text, marker).split(f"{BEGIN}\n{marker}\n{END}\n")
    if not after:  # drop the blank line render() put before an appended block
        before = before.rstrip("\n") + "\n" if before.strip() else ""
    return before + after


def install(client: str, home: Path, dry_run: bool = False) -> list[str]:
    """Write the guidance block into ``client``'s instructions file.

    Args:
        client: ``copilot``, ``claude``, or ``codex``.
        home: User home folder.
        dry_run: Report without writing.

    Returns:
        One action line.

    Raises:
        ValueError: If the file holds a malformed block; the file is left unchanged.
    """
    path = home / FILES[client]
    current = path.read_text(encoding="utf-8") if path.exists() else ""
    new = render(current, GUIDANCE.read_text(encoding="utf-8"))
    if new == current:
        return [f"keep guidance in {path}"]
    if not dry_run:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(new, encoding="utf-8")
    return [f"write guidance -> {path}"]
