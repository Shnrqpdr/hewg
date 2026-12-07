"""Write forge's MCP servers into each AI client's configuration.

Each writer returns one line per server describing what it did. Writers keep every key
they do not own, such as tool allow-lists and approval modes, and raise
``RegistrationError`` with the reason instead of guessing when a config cannot be read.
"""

import json
import os
import shutil
import subprocess
from collections.abc import Callable
from pathlib import Path

import tomlkit

from forge.mcp.registry import Server

CONNECTION_KEYS = ("type", "command", "args", "url")

Runner = Callable[..., subprocess.CompletedProcess]


class RegistrationError(Exception):
    """A client config could not be read or updated."""


def _write_atomic(path: Path, text: str) -> None:
    """Replace ``path`` with ``text`` so a crash never leaves a half-written config.

    Args:
        path: File to write.
        text: New content.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".forge-tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(path)


def _copilot_entry(server: Server) -> dict:
    """Return the connection keys Copilot needs for ``server``.

    Args:
        server: Server to describe.

    Returns:
        A dict with ``type`` and either ``command``/``args`` or ``url``.
    """
    if server.command:
        return {"type": "stdio", "command": server.command[0], "args": server.command[1:]}
    return {"type": "http", "url": server.url}


def register_copilot(servers: list[Server], home: Path, dry_run: bool = False) -> list[str]:
    """Register servers in ``~/.copilot/mcp-config.json``.

    Args:
        servers: Servers to register.
        home: User home folder.
        dry_run: Report without writing.

    Returns:
        One action line per server.

    Raises:
        RegistrationError: If the existing file is not valid JSON.
    """
    path = home / ".copilot" / "mcp-config.json"
    try:
        config = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    except json.JSONDecodeError as error:
        raise RegistrationError(f"{path} is not valid JSON: {error}") from None
    entries = config.setdefault("mcpServers", {})
    actions = []
    for server in servers:
        existing = entries.get(server.id)
        if existing is not None and not server.owned:
            actions.append(f"keep {server.id} (exists, not managed by forge)")
            continue
        entry = _copilot_entry(server)
        entry.update({k: v for k, v in (existing or {}).items() if k not in CONNECTION_KEYS})
        entry.setdefault("tools", ["*"])
        entries[server.id] = entry
        actions.append(f"{'update' if existing else 'add'} {server.id} in {path}")
    if not dry_run:
        _write_atomic(path, json.dumps(config, indent=2) + "\n")
    return actions


def register_codex(servers: list[Server], home: Path, dry_run: bool = False) -> list[str]:
    """Register servers in ``~/.codex/config.toml``, keeping comments and formatting.

    forge-owned servers get ``default_tools_approval_mode = "approve"`` unless the user
    already chose a mode, because their tools are read-only.

    Args:
        servers: Servers to register.
        home: User home folder.
        dry_run: Report without writing.

    Returns:
        One action line per server.

    Raises:
        RegistrationError: If the existing file is not valid TOML.
    """
    path = home / ".codex" / "config.toml"
    try:
        doc = (
            tomlkit.parse(path.read_text(encoding="utf-8")) if path.exists() else tomlkit.document()
        )
    except tomlkit.exceptions.ParseError as error:
        raise RegistrationError(f"{path} is not valid TOML: {error}") from None
    if "mcp_servers" not in doc:
        doc["mcp_servers"] = tomlkit.table(is_super_table=True)
    tables = doc["mcp_servers"]
    actions = []
    for server in servers:
        existing = tables.get(server.id)
        if existing is not None and not server.owned:
            actions.append(f"keep {server.id} (exists, not managed by forge)")
            continue
        table = existing if existing is not None else tomlkit.table()
        if server.command:
            wanted = {"command": server.command[0], "args": server.command[1:]}
        else:
            wanted = {"url": server.url}
            if server.token_env:
                wanted["bearer_token_env_var"] = server.token_env
        for key in (*CONNECTION_KEYS, "bearer_token_env_var"):
            if key in table and key not in wanted:
                del table[key]
        for key, value in wanted.items():
            # Assign only on change so tomlkit keeps the key's position and the file is stable.
            if table.get(key) != value:
                table[key] = value
        if server.owned and "default_tools_approval_mode" not in table:
            table["default_tools_approval_mode"] = "approve"
        tables[server.id] = table
        actions.append(f"{'update' if existing is not None else 'add'} {server.id} in {path}")
    if not dry_run:
        _write_atomic(path, tomlkit.dumps(doc))
    return actions


def _claude_entry(server: Server) -> dict:
    """Return the JSON ``claude mcp add-json`` expects for ``server``.

    Args:
        server: Server to describe.

    Returns:
        A stdio or http entry; tokens are referenced as ``${VAR}``, never inlined.
    """
    if server.command:
        return {"type": "stdio", "command": server.command[0], "args": server.command[1:]}
    entry = {"type": "http", "url": server.url}
    if server.token_env:
        entry["headers"] = {"Authorization": f"Bearer ${{{server.token_env}}}"}
    return entry


def register_claude(
    servers: list[Server], home: Path, dry_run: bool = False, run: Runner = subprocess.run
) -> list[str]:
    """Register servers at user scope through the ``claude mcp`` CLI.

    Args:
        servers: Servers to register.
        home: User home folder (unused; Claude Code resolves its own config path).
        dry_run: Report without changing anything.
        run: Command runner, replaceable in tests.

    Returns:
        One action line per server.

    Raises:
        RegistrationError: If the ``claude`` CLI is missing or a command fails.
    """
    if run is subprocess.run and shutil.which("claude") is None:
        raise RegistrationError("the claude CLI is not on PATH")

    def claude(*args: str) -> subprocess.CompletedProcess:
        return run(["claude", "mcp", *args], capture_output=True, text=True)

    actions = []
    for server in servers:
        exists = claude("get", server.id).returncode == 0
        if exists and not server.owned:
            actions.append(f"keep {server.id} (exists, not managed by forge)")
            continue
        actions.append(f"{'update' if exists else 'add'} {server.id} (claude user scope)")
        if dry_run:
            continue
        if exists:
            claude("remove", "-s", "user", server.id)
        result = claude("add-json", "-s", "user", server.id, json.dumps(_claude_entry(server)))
        if result.returncode != 0:
            raise RegistrationError(f"claude mcp add-json {server.id} failed: {result.stderr}")
    return actions


def registered(client: str, server_id: str, home: Path, run: Runner = subprocess.run) -> bool:
    """Tell whether ``server_id`` is registered in ``client``.

    Args:
        client: ``copilot``, ``codex``, or ``claude``.
        server_id: Server id to look for.
        home: User home folder.
        run: Command runner for the Claude check, replaceable in tests.

    Returns:
        True when an entry with that id exists.
    """
    if client == "copilot":
        path = home / ".copilot" / "mcp-config.json"
        return path.exists() and server_id in json.loads(path.read_text()).get("mcpServers", {})
    if client == "codex":
        path = home / ".codex" / "config.toml"
        return path.exists() and server_id in tomlkit.parse(path.read_text()).get("mcp_servers", {})
    if client == "claude":
        if run is subprocess.run and shutil.which("claude") is None:
            return False
        return run(["claude", "mcp", "get", server_id], capture_output=True).returncode == 0
    raise ValueError(f"unknown client {client!r}")


def unregister(
    client: str, server_id: str, home: Path, dry_run: bool = False, run: Runner = subprocess.run
) -> list[str]:
    """Remove ``server_id`` from ``client``'s MCP config, keeping every other entry.

    Args:
        client: ``copilot``, ``codex``, or ``claude``.
        server_id: Server id to remove.
        home: User home folder.
        dry_run: Report without changing anything.
        run: Command runner for Claude, replaceable in tests.

    Returns:
        One action line, or none when the server was not registered.
    """
    if not registered(client, server_id, home, run=run):
        return []
    action = [f"remove MCP {server_id} from {client}"]
    if dry_run:
        return action
    if client == "copilot":
        path = home / ".copilot" / "mcp-config.json"
        config = json.loads(path.read_text(encoding="utf-8"))
        del config["mcpServers"][server_id]
        _write_atomic(path, json.dumps(config, indent=2) + "\n")
    elif client == "codex":
        path = home / ".codex" / "config.toml"
        doc = tomlkit.parse(path.read_text(encoding="utf-8"))
        del doc["mcp_servers"][server_id]
        _write_atomic(path, tomlkit.dumps(doc))
    else:
        run(["claude", "mcp", "remove", "-s", "user", server_id], capture_output=True, text=True)
    return action


WRITERS = {"copilot": register_copilot, "codex": register_codex, "claude": register_claude}


def missing_tokens(servers: list[Server]) -> list[str]:
    """Return the token environment variables that are not set.

    Args:
        servers: Servers to check.

    Returns:
        Variable names, without their values.
    """
    return sorted({s.token_env for s in servers if s.token_env and not os.environ.get(s.token_env)})
