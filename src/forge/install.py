"""Install forge skills into AI clients.

Each client reads skills from one user-level folder. forge owns only the ``forge-*``
folders there: it replaces them on every run, removes ``forge-*`` folders it no longer
ships, and never touches anything else.
"""

import json
import shutil
from dataclasses import dataclass
from importlib.resources import files
from pathlib import Path

import yaml

from forge import guidance, plugins, standards
from forge.mcp import register

SKILLS_ROOT = Path(str(files("forge") / "assets" / "skills"))
AGENTS_ROOT = Path(str(files("forge") / "assets" / "agents"))
PREFIX = "forge-"


@dataclass(frozen=True)
class Client:
    """Where one AI client keeps its user-level files.

    Attributes:
        name: Client id used on the command line.
        home: Folder whose existence means the client is installed, relative to ``$HOME``.
        skills: Skills folder, relative to ``$HOME``.
        agents: Custom agents folder, relative to ``$HOME``.
        agent_suffix: File suffix the client expects for an agent.
    """

    name: str
    home: str
    skills: str
    agents: str
    agent_suffix: str


CLIENTS = {
    "copilot": Client("copilot", ".copilot", ".copilot/skills", ".copilot/agents", ".agent.md"),
    "claude": Client("claude", ".claude", ".claude/skills", ".claude/agents", ".md"),
    # Codex reads user skills from ~/.agents/skills, not ~/.codex.
    "codex": Client("codex", ".codex", ".agents/skills", ".codex/agents", ".toml"),
}

# Tools a read-only agent gets; Codex enforces read-only with its sandbox instead.
READ_ONLY_TOOLS = {"copilot": ["read", "search", "execute"], "claude": "Read, Grep, Glob, Bash"}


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


def render_agent(client: str, source: Path) -> str:
    """Render one agent source file in ``client``'s format.

    Args:
        client: ``copilot``, ``claude``, or ``codex``.
        source: Markdown file with ``name``, ``description``, and ``read_only`` frontmatter.

    Returns:
        The file content to install.
    """
    _, front, body = source.read_text(encoding="utf-8").split("---\n", 2)
    meta = yaml.safe_load(front)
    body = body.strip() + "\n"
    if client == "codex":
        # JSON strings are valid TOML basic strings.
        lines = [f"{k} = {json.dumps(meta[k])}" for k in ("name", "description")]
        if meta["read_only"]:
            lines.append('sandbox_mode = "read-only"')
        lines.append(f"developer_instructions = {json.dumps(body)}")
        return "\n".join(lines) + "\n"
    header = {"name": meta["name"], "description": meta["description"]}
    if meta["read_only"]:
        header["tools"] = READ_ONLY_TOOLS[client]
    return f"---\n{yaml.safe_dump(header, sort_keys=False, width=1000)}---\n\n{body}"


def install_agents(client: Client, home: Path, dry_run: bool = False) -> list[str]:
    """Write forge's custom agents into ``client``'s agents folder.

    forge owns only files named ``forge-*`` with the client's agent suffix; stale ones
    are removed and every other file is left alone.

    Args:
        client: Target client.
        home: User home folder.
        dry_run: Report what would change without writing.

    Returns:
        One line per action.
    """
    target = home / client.agents
    shipped = {p.stem + client.agent_suffix: p for p in sorted(AGENTS_ROOT.glob("forge-*.md"))}
    actions = []
    if target.is_dir():
        for existing in sorted(target.glob(f"{PREFIX}*{client.agent_suffix}")):
            if existing.name not in shipped:
                actions.append(f"remove agent {existing.name} from {target}")
                if not dry_run:
                    existing.unlink()
    for name, source in shipped.items():
        actions.append(f"install agent {target / name}")
        if not dry_run:
            target.mkdir(parents=True, exist_ok=True)
            (target / name).unlink(missing_ok=True)  # replace a symlink, never write through it
            (target / name).write_text(render_agent(client.name, source), encoding="utf-8")
    return actions


def install_instructions(home: Path, dry_run: bool = False) -> list[str]:
    """Render each standard as a Copilot instructions file applied by path.

    forge owns ``~/.copilot/instructions/forge/``: it rewrites the files there and
    removes ones it no longer ships. Other instruction folders are never touched.

    Args:
        home: User home folder.
        dry_run: Report what would change without writing.

    Returns:
        One line per action.
    """
    target = home / ".copilot" / "instructions" / "forge"
    wanted = {
        f"{s.id}.instructions.md": f'---\napplyTo: "{",".join(s.applies_to)}"\n---\n\n{s.body}\n'
        for s in standards.load_all()
    }
    actions = []
    if target.is_dir():
        for existing in sorted(target.iterdir()):
            if existing.name not in wanted:
                actions.append(f"remove instructions {existing.name} from {target}")
                if not dry_run:
                    _remove(existing)
    for name, text in wanted.items():
        actions.append(f"install instructions {target / name}")
        if not dry_run:
            target.mkdir(parents=True, exist_ok=True)
            (target / name).unlink(missing_ok=True)
            (target / name).write_text(text, encoding="utf-8")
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


def uninstall(client: Client, home: Path, dry_run: bool = False) -> list[str]:
    """Remove everything forge owns from ``client``, and nothing else.

    Removes ``forge-*`` skills and agents, Copilot's ``instructions/forge/`` and forge's
    LSP entries, the guidance block, and the ``forge-standards`` MCP entry. Plugins,
    Serena, and third-party MCP servers stay.

    Args:
        client: Target client.
        home: User home folder.
        dry_run: Report what would change without writing.

    Returns:
        One line per action.

    Raises:
        ValueError: If the guidance block is malformed; nothing in that file changes.
    """
    owned = [
        p for p in sorted((home / client.skills).glob(f"{PREFIX}*")) if p.is_dir() or p.is_symlink()
    ]
    owned += sorted((home / client.agents).glob(f"{PREFIX}*{client.agent_suffix}"))
    if client.name == "copilot" and (home / ".copilot/instructions/forge").exists():
        owned.append(home / ".copilot/instructions/forge")
    actions = [f"remove {p}" for p in owned]
    path = home / guidance.FILES[client.name]
    if path.exists():
        text = path.read_text(encoding="utf-8")
        if guidance.remove(text) != text:
            actions.append(f"remove guidance from {path}")
            if not dry_run:
                path.write_text(guidance.remove(text), encoding="utf-8")
    if not dry_run:
        for p in owned:
            _remove(p)
        if client.name == "copilot":
            actions += plugins.remove_copilot_lsp(home)
    return actions + register.unregister(client.name, "forge-standards", home, dry_run=dry_run)
