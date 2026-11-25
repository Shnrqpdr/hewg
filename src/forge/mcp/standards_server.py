"""Read-only MCP server that lets AI agents look up forge standards."""

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from forge import standards

READ_ONLY = ToolAnnotations(
    read_only_hint=True, destructive_hint=False, idempotent_hint=True, open_world_hint=False
)

server = MCPServer(
    name="forge-standards",
    instructions=(
        "Coding and docs standards. Before creating or editing files, call standards_route "
        "with the repository-relative paths and read every returned standard with "
        "standards_read. Use standards_search for topics no path covers."
    ),
)


def _summary(s: standards.Standard) -> dict[str, str]:
    """Return the id and description an agent needs to decide what to read.

    Args:
        s: Standard to summarize.

    Returns:
        A dict with ``id`` and ``description``.
    """
    return {"id": s.id, "description": s.description}


@server.tool(annotations=READ_ONLY)
def standards_route(paths: list[str]) -> list[dict[str, str]]:
    """List the standards that apply to the given repository-relative file paths."""
    return [_summary(s) for s in standards.route(paths)]


@server.tool(annotations=READ_ONLY)
def standards_search(query: str) -> list[dict[str, str]]:
    """Find standards that contain every word of the query, best matches first."""
    return [_summary(s) for s in standards.search(query)]


@server.tool(annotations=READ_ONLY)
def standards_read(standard_id: str) -> str:
    """Return the full Markdown text of one standard by id."""
    try:
        return standards.get(standard_id).body
    except KeyError:
        known = ", ".join(s.id for s in standards.load_all())
        raise ToolError(f"unknown standard {standard_id!r}; known: {known}") from None


def run() -> None:
    """Serve over stdio until the client disconnects."""
    server.run("stdio")
