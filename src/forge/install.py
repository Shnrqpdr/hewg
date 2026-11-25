"""Install forge skills into AI clients.

Each client reads skills from one user-level folder. forge owns only the ``forge-*``
folders there: it replaces them on every run, removes ``forge-*`` folders it no longer
ships, and never touches anything else.
"""

import shutil
from dataclasses import dataclass
from importlib.resources import files
from pathlib import Path

SKILLS_ROOT = Path(str(files("forge") / "assets" / "skills"))
PREFIX = "forge-"


@dataclass(frozen=True)
class Client:
    """Where one AI client keeps its user-level files.

    Attributes:
        name: Client id used on the command line.
        home: Folder whose existence means the client is installed, relative to ``$HOME``.
        skills: Skills folder, relative to ``$HOME``.
    """

    name: str
    home: str
    skills: str


CLIENTS = {
    "copilot": Client("copilot", ".copilot", ".copilot/skills"),
    "claude": Client("claude", ".claude", ".claude/skills"),
    # Codex reads user skills from ~/.agents/skills, not ~/.codex.
    "codex": Client("codex", ".codex", ".agents/skills"),
}


def bundled_skills() -> list[Path]:
    """Return the skill folders shipped with forge, sorted by name."""
    return sorted(p for p in SKILLS_ROOT.iterdir() if (p / "SKILL.md").is_file())


def _remove(path: Path) -> None:
    """Delete a skill folder, or only the link if it is a symlink.

    Args:
        path: Folder or symlink to remove.
    """
    if path.is_symlink() or path.is_file():
        path.unlink()
    else:
        shutil.rmtree(path)


def install_skills(client: Client, home: Path, dry_run: bool = False) -> list[str]:
    """Copy forge skills into ``client``'s skills folder.

    Args:
        client: Target client.
        home: User home folder.
        dry_run: Report what would change without writing.

    Returns:
        One line per action, e.g. ``install forge-plan -> /home/u/.claude/skills``.
    """
    target = home / client.skills
    shipped = {p.name: p for p in bundled_skills()}
    actions = []
    if target.is_dir():
        for existing in sorted(target.iterdir()):
            if existing.name.startswith(PREFIX) and existing.name not in shipped:
                actions.append(f"remove {existing.name} from {target}")
                if not dry_run:
                    _remove(existing)
    for name, source in shipped.items():
        actions.append(f"install {name} -> {target}")
        if dry_run:
            continue
        dest = target / name
        if dest.exists() or dest.is_symlink():
            _remove(dest)
        shutil.copytree(source, dest)
    return actions


def select_clients(choice: str, home: Path) -> list[Client]:
    """Resolve the ``--client`` option.

    ``all`` picks only clients that look installed (their home folder exists); a named
    client is always picked.

    Args:
        choice: ``all`` or a client name.
        home: User home folder.

    Returns:
        Clients to install into.

    Raises:
        ValueError: If ``choice`` is not ``all`` or a known client.
    """
    if choice == "all":
        return [c for c in CLIENTS.values() if (home / c.home).is_dir()]
    if choice not in CLIENTS:
        raise ValueError(f"unknown client {choice!r}; choose all, {', '.join(CLIENTS)}")
    return [CLIENTS[choice]]
