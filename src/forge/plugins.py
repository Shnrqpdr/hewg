"""Install curated community plugins into AI clients through each client's own CLI.

forge only adds: it never updates or removes a plugin, and a client that cannot install
one reports ``skip`` with its error instead of failing the install. Every per-client
exception from the tested support table in the v1 plan lives in this module.
"""

import json
import shutil
import subprocess
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from forge.mcp import register, registry

Runner = Callable[..., subprocess.CompletedProcess]
_CAPTURE = {"capture_output": True, "text": True}


@dataclass(frozen=True)
class Plugin:
    """One plugin in a marketplace.

    Attributes:
        name: Plugin name.
        marketplace: Marketplace name, as the ``@`` suffix of the plugin id.
        repo: GitHub ``owner/repo`` that hosts the marketplace.
        group: Group that selects it.
    """

    name: str
    marketplace: str
    repo: str
    group: str

    @property
    def id(self) -> str:
        """Return ``name@marketplace``, the id every client's install command takes."""
        return f"{self.name}@{self.marketplace}"


OFFICIAL = ("claude-plugins-official", "anthropics/claude-plugins-official")
TRAIL_OF_BITS = ("trailofbits", "trailofbits/skills")
PLUGINS = (
    Plugin("ponytail", "ponytail", "DietrichGebert/ponytail", "default"),
    Plugin("document-skills", "anthropic-agent-skills", "anthropics/skills", "default"),
    Plugin("pyright-lsp", *OFFICIAL, "default"),
    Plugin("typescript-lsp", *OFFICIAL, "default"),
    Plugin("security-guidance", *OFFICIAL, "default"),
    Plugin("agentic-actions-auditor", *TRAIL_OF_BITS, "security"),
    Plugin("property-based-testing", *TRAIL_OF_BITS, "security"),
    Plugin("mutation-testing", *TRAIL_OF_BITS, "security"),
    Plugin("agent-browser", "agent-browser", "vercel-labs/agent-browser", "frontend"),
)
# code-intel is the Serena MCP server, not a plugin.
GROUPS = ("default", "security", "frontend", "code-intel")

# Copilot rejects this marketplace's manifest, so it gets forge-owned LSP entries instead.
COPILOT_SKIPPED_MARKETPLACES = {"claude-plugins-official"}
COPILOT_LSP = {
    "pyright": {
        "command": "pyright-langserver",
        "args": ["--stdio"],
        "fileExtensions": {".py": "python", ".pyi": "python"},
    },
    "typescript": {
        "command": "typescript-language-server",
        "args": ["--stdio"],
        "fileExtensions": {
            ".ts": "typescript",
            ".tsx": "typescriptreact",
            ".js": "javascript",
            ".jsx": "javascriptreact",
            ".mts": "typescript",
            ".cts": "typescript",
        },
    },
}
# Copilot loads every skill in anthropics/skills with document-skills; keep only these.
DOCUMENT_SKILLS = {"docx", "pdf", "pptx", "xlsx"}
ANTHROPIC_SKILLS = (
    "academy-guide algorithmic-art brand-guidelines canvas-design claude-api discernment-nudge "
    "doc-coauthoring docx frontend-design internal-comms mcp-builder pdf pptx skill-creator "
    "slack-gif-creator theme-factory web-artifacts-builder webapp-testing xlsx"
).split()
COPILOT_DISABLED_SKILLS = sorted(set(ANTHROPIC_SKILLS) - DOCUMENT_SKILLS)

INSTALL_COMMAND = {"copilot": "install", "claude": "install", "codex": "add"}
SERENA_CONTEXT = {"copilot": "copilot-cli", "claude": "claude-code", "codex": "codex"}


def parse_groups(value: str | None, enabled: bool = True) -> list[str]:
    """Resolve ``--plugins`` and ``--no-plugins`` into the groups to install.

    Args:
        value: Comma-separated extra groups, or None.
        enabled: False when ``--no-plugins`` was given.

    Returns:
        Groups in ``GROUPS`` order; empty when plugins are disabled.

    Raises:
        ValueError: If a group name is unknown, so nothing runs.
    """
    extra = [g.strip() for g in (value or "").split(",") if g.strip()]
    unknown = sorted(set(extra) - set(GROUPS))
    if unknown:
        raise ValueError(f"unknown plugin group {unknown}; choose from {', '.join(GROUPS)}")
    if not enabled:
        return []
    return [g for g in GROUPS if g == "default" or g in extra]


def _output(run: Runner, args: list[str]) -> str:
    """Run a read-only listing command and return its stdout, or ``""`` if it fails.

    Args:
        run: Command runner.
        args: Command and arguments.

    Returns:
        Standard output of a successful run.
    """
    try:
        result = run(args, capture_output=True, text=True)
    except OSError:
        return ""
    return result.stdout if result.returncode == 0 else ""


def _works(client: str, run: Runner) -> bool:
    """Tell whether ``client``'s CLI runs, not only whether something with its name is on PATH.

    A stub can sit on PATH (VS Code ships a ``copilot`` shim) and fail every command.

    Args:
        client: CLI name.
        run: Command runner.

    Returns:
        True when ``<client> --version`` exits 0.
    """
    try:
        return run([client, "--version"], **_CAPTURE).returncode == 0
    except OSError:
        return False


def _error(result: subprocess.CompletedProcess) -> str:
    """Return the last line a failing command printed, for a one-line ``skip`` reason."""
    text = (result.stderr or result.stdout or f"exit {result.returncode}").strip()
    return text.splitlines()[-1] if text else f"exit {result.returncode}"


def install(
    client: str,
    groups: list[str],
    home: Path,
    dry_run: bool = False,
    run: Runner = subprocess.run,
) -> list[str]:
    """Install the plugins in ``groups`` into ``client``.

    Args:
        client: ``copilot``, ``claude``, or ``codex``.
        groups: Groups from ``parse_groups``.
        home: User home folder.
        dry_run: Report what would run without changing anything.
        run: Command runner, replaceable in tests.

    Returns:
        One line per action, ``skip ...`` for anything the client could not do.
    """
    if not groups:
        return []
    if not _works(client, run):
        return [f"skip plugins: the {client} CLI is missing or not working"]
    # shortcut: presence is a substring match on each CLI's list output, whose format is
    # undocumented; switch to `--json` once all three clients support it.
    marketplaces = _output(run, [client, "plugin", "marketplace", "list"])
    installed = _output(run, [client, "plugin", "list"])
    actions, failed_markets = [], set()
    for plugin in (p for p in PLUGINS if p.group in groups):
        if client == "copilot" and plugin.marketplace in COPILOT_SKIPPED_MARKETPLACES:
            actions.append(f"skip {plugin.id} (copilot cannot load {plugin.marketplace})")
            continue
        if plugin.marketplace in failed_markets:
            actions.append(f"skip {plugin.id} (marketplace {plugin.repo} could not be added)")
            continue
        if plugin.marketplace not in marketplaces:
            actions.append(f"add marketplace {plugin.repo}")
            if not dry_run:
                result = run([client, "plugin", "marketplace", "add", plugin.repo], **_CAPTURE)
                if result.returncode != 0:
                    failed_markets.add(plugin.marketplace)
                    actions[-1] = f"skip marketplace {plugin.repo}: {_error(result)}"
                    actions.append(f"skip {plugin.id} (marketplace not added)")
                    continue
            marketplaces += f"\n{plugin.marketplace}"
        if plugin.id in installed:
            actions.append(f"keep {plugin.id} (already installed)")
            continue
        actions.append(f"install {plugin.id}")
        if not dry_run:
            result = run([client, "plugin", INSTALL_COMMAND[client], plugin.id], **_CAPTURE)
            if result.returncode != 0:
                actions[-1] = f"skip {plugin.id}: {_error(result)}"
    if client == "copilot" and "default" in groups:
        actions += _copilot_extras(home, dry_run, run)
    if "code-intel" in groups:
        actions += _serena(client, home, dry_run, run)
    return actions


def _copilot_extras(home: Path, dry_run: bool, run: Runner) -> list[str]:
    """Write forge's LSP entries and disable non-document skills in Copilot.

    Args:
        home: User home folder.
        dry_run: Report without changing anything.
        run: Command runner.

    Returns:
        One line per action.
    """
    actions = write_copilot_lsp(home, dry_run=dry_run)
    for name in COPILOT_DISABLED_SKILLS:
        actions.append(f"disable skill {name} (from document-skills)")
        if not dry_run:
            result = run(["copilot", "skill", "disable", name], **_CAPTURE)
            if result.returncode != 0:
                actions[-1] = f"skip disabling skill {name}: {_error(result)}"
    return actions


def write_copilot_lsp(home: Path, dry_run: bool = False) -> list[str]:
    """Add forge's language servers to ``~/.copilot/lsp-config.json``.

    forge owns the ``pyright`` and ``typescript`` entries and rewrites them; every other
    entry and key is kept.

    Args:
        home: User home folder.
        dry_run: Report without writing.

    Returns:
        One action line per server.

    Raises:
        register.RegistrationError: If the existing file is not valid JSON.
    """
    path = home / ".copilot" / "lsp-config.json"
    try:
        config = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    except json.JSONDecodeError as error:
        raise register.RegistrationError(f"{path} is not valid JSON: {error}") from None
    servers = config.setdefault("lspServers", {})
    actions = [
        f"{'keep' if servers.get(n) == e else 'write'} lsp {n} in {path}"
        for n, e in COPILOT_LSP.items()
    ]
    servers.update(COPILOT_LSP)
    if not dry_run:
        register._write_atomic(path, json.dumps(config, indent=2) + "\n")
    return actions


def remove_copilot_lsp(home: Path) -> list[str]:
    """Remove forge's language servers from ``~/.copilot/lsp-config.json``.

    Args:
        home: User home folder.

    Returns:
        One action line per removed server.
    """
    path = home / ".copilot" / "lsp-config.json"
    if not path.exists():
        return []
    config = json.loads(path.read_text(encoding="utf-8"))
    servers = config.get("lspServers", {})
    removed = [n for n in COPILOT_LSP if servers.pop(n, None) is not None]
    if removed:
        register._write_atomic(path, json.dumps(config, indent=2) + "\n")
    return [f"remove lsp {n} from {path}" for n in removed]


def _serena(client: str, home: Path, dry_run: bool, run: Runner) -> list[str]:
    """Install Serena with uv once, then register it as an MCP server in ``client``.

    Args:
        client: Target client.
        home: User home folder.
        dry_run: Report without changing anything.
        run: Command runner.

    Returns:
        One line per action.
    """
    actions = []
    if "serena-agent" not in _output(run, ["uv", "tool", "list"]):
        actions.append("install serena (uv tool install -p 3.13 serena-agent)")
        if not dry_run:
            result = run(["uv", "tool", "install", "-p", "3.13", "serena-agent"], **_CAPTURE)
            if result.returncode != 0:
                return [f"skip serena: {_error(result)}"]
    server = registry.serena(SERENA_CONTEXT[client])
    writer = register.WRITERS[client]
    kwargs = {"run": run} if client == "claude" else {}
    try:
        actions += writer([server], home, dry_run=dry_run, **kwargs)
    except register.RegistrationError as error:
        actions.append(f"skip serena MCP: {error}")
    return actions


def status(client: str, home: Path, run: Runner = subprocess.run) -> list[str]:
    """Describe each known plugin's state in ``client``.

    Args:
        client: ``copilot``, ``claude``, or ``codex``.
        home: User home folder.
        run: Command runner, replaceable in tests.

    Returns:
        Lines of ``plugin-id<TAB>state``.
    """
    if not _works(client, run):
        return [f"*\t-\tskip: the {client} CLI is missing or not working"]
    installed = _output(run, [client, "plugin", "list"])
    lines = []
    for plugin in PLUGINS:
        if client == "copilot" and plugin.marketplace in COPILOT_SKIPPED_MARKETPLACES:
            state = "skip: not supported by copilot"
        else:
            state = "installed" if plugin.id in installed else "missing"
        lines.append(f"{plugin.id}\t{plugin.group}\t{state}")
    if client == "copilot":
        path = home / ".copilot" / "lsp-config.json"
        config = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        for name, entry in COPILOT_LSP.items():
            state = "configured" if name in config.get("lspServers", {}) else "missing"
            if shutil.which(entry["command"]) is None:
                state += f" (warning: {entry['command']} not on PATH)"
            lines.append(f"lsp:{name}\tdefault\t{state}")
        lines.append(f"skills forge disables\tdefault\t{', '.join(COPILOT_DISABLED_SKILLS)}")
        lines.append("note\t-\tplugin hooks run only in folders you have trusted in copilot")
    return lines


def purge(
    client: str, home: Path, dry_run: bool = False, run: Runner = subprocess.run
) -> list[str]:
    """Remove every plugin, marketplace, and third-party MCP server forge can install.

    Used by ``forge --supernova`` for a clean reinstall. Unlike the rest of forge this
    also removes items the user may have had before forge, so the caller must confirm.

    Args:
        client: ``copilot``, ``claude``, or ``codex``.
        home: User home folder.
        dry_run: Report without changing anything.
        run: Command runner, replaceable in tests.

    Returns:
        One line per action, ``skip ...`` when the client refuses.
    """
    actions = []

    def do(label: str, args: list[str]) -> None:
        actions.append(label)
        if not dry_run:
            result = run(args, **_CAPTURE)
            if result.returncode != 0:
                actions[-1] = f"skip {label}: {_error(result)}"

    if not _works(client, run):
        actions.append(f"skip plugins: the {client} CLI is missing or not working")
    else:
        installed = _output(run, [client, "plugin", "list"])
        marketplaces = _output(run, [client, "plugin", "marketplace", "list"])
        for plugin in PLUGINS:
            if plugin.id in installed:
                do(f"remove plugin {plugin.id}", [client, "plugin", "remove", plugin.id])
        for name in dict.fromkeys(p.marketplace for p in PLUGINS):
            if name in marketplaces:
                do(f"remove marketplace {name}", [client, "plugin", "marketplace", "remove", name])
        if client == "copilot":
            for name in COPILOT_DISABLED_SKILLS:
                do(f"enable skill {name}", ["copilot", "skill", "enable", name])
    for server in [*registry.servers(), registry.serena("")]:
        if not server.owned:
            actions += register.unregister(client, server.id, home, dry_run=dry_run, run=run)
    return actions


def purge_serena(dry_run: bool = False, run: Runner = subprocess.run) -> list[str]:
    """Uninstall the Serena uv tool if it is installed.

    Args:
        dry_run: Report without changing anything.
        run: Command runner, replaceable in tests.

    Returns:
        One action line, or none.
    """
    if "serena-agent" not in _output(run, ["uv", "tool", "list"]):
        return []
    if not dry_run:
        result = run(["uv", "tool", "uninstall", "serena-agent"], **_CAPTURE)
        if result.returncode != 0:
            return [f"skip uninstall serena-agent: {_error(result)}"]
    return ["uninstall serena-agent (uv tool)"]
