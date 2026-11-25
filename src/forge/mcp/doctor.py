"""Check that forge's MCP servers start and answer."""

import urllib.error
import urllib.request

import anyio
from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

from forge.mcp.registry import Server

TIMEOUT_SECONDS = 15


async def _list_tools(command: list[str]) -> list[str]:
    """Start a stdio server and return its tool names.

    Args:
        command: Executable and arguments.

    Returns:
        Tool names the server exposes.
    """
    params = StdioServerParameters(command=command[0], args=command[1:])
    with anyio.fail_after(TIMEOUT_SECONDS):
        async with stdio_client(params) as (read, write), ClientSession(read, write) as session:
            await session.initialize()
            return [t.name for t in (await session.list_tools()).tools]


def check(server: Server) -> tuple[bool, str]:
    """Check one server.

    A local server must start and list at least one tool. A remote server must answer
    HTTP at all; an auth error still proves the endpoint is up, and tokens are checked
    separately.

    Args:
        server: Server to check.

    Returns:
        ``(ok, detail)``.
    """
    if server.command:
        try:
            tools = anyio.run(_list_tools, server.command)
        except Exception as error:  # report any startup failure instead of crashing doctor
            return False, f"did not start: {error!r}"
        return bool(tools), f"{len(tools)} tools"
    try:
        with urllib.request.urlopen(server.url, timeout=TIMEOUT_SECONDS) as response:
            return True, f"HTTP {response.status}"
    except urllib.error.HTTPError as error:
        return error.code < 500, f"HTTP {error.code}"
    except (urllib.error.URLError, TimeoutError) as error:
        return False, f"unreachable: {error}"
