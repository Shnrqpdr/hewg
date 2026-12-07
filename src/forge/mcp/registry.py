"""The MCP servers forge registers, described once for every client.

``forge-standards`` is owned by forge: its connection keys are rewritten on every run.
Third-party servers are added only when the client has no entry with that id, so an
entry created by the user or another tool is never changed.
"""

import sys
from dataclasses import dataclass, field

GITHUB_TOKEN_ENV = "GITHUB_PERSONAL_ACCESS_TOKEN"


@dataclass(frozen=True)
class Server:
    """One MCP server.

    Attributes:
        id: Name used in every client's config.
        command: Executable and arguments for a local stdio server.
        url: Endpoint for a remote HTTP server.
        token_env: Environment variable holding a bearer token, for clients that need one.
        owned: True when forge manages the entry and may rewrite it.
    """

    id: str
    command: list[str] = field(default_factory=list)
    url: str = ""
    token_env: str = ""
    owned: bool = False


def servers() -> list[Server]:
    """Return the servers to register.

    ``forge-standards`` runs with the current Python interpreter, which is the one
    inside forge's environment whether forge runs from a checkout or a ``uv tool`` install.
    """
    return [
        Server(
            "forge-standards",
            command=[sys.executable, "-m", "forge.cli", "mcp", "serve", "standards"],
            owned=True,
        ),
        Server("github", url="https://api.githubcopilot.com/mcp/", token_env=GITHUB_TOKEN_ENV),
        Server("context7", url="https://mcp.context7.com/mcp"),
        Server("markitdown", command=["uvx", "markitdown-mcp"]),
    ]


def serena(context: str) -> Server:
    """Return the Serena MCP server with the client context its docs recommend.

    Serena is third-party (GPL-3.0): forge installs it with uv and registers it, never
    vendors it, and never rewrites an entry that already exists.

    Args:
        context: Serena context for the client, e.g. ``claude-code``.
    """
    return Server(
        "serena",
        command=["serena", "start-mcp-server", "--project-from-cwd", f"--context={context}"],
    )
