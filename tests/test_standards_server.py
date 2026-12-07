import sys

import anyio
from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client


async def _session_calls():
    params = StdioServerParameters(
        command=sys.executable, args=["-m", "forge.cli", "mcp", "serve", "standards"]
    )
    async with stdio_client(params) as (read, write), ClientSession(read, write) as session:
        await session.initialize()
        tools = {t.name: t for t in (await session.list_tools()).tools}
        routed = await session.call_tool("standards_route", {"paths": ["src/app.py"]})
        body = await session.call_tool("standards_read", {"standard_id": "python-style"})
        missing = await session.call_tool("standards_read", {"standard_id": "nope"})
        return tools, routed, body, missing


def test_standards_server_round_trip_over_stdio():
    """Proves agents can start the server, route a path, and read a standard."""
    tools, routed, body, missing = anyio.run(_session_calls)
    assert set(tools) == {
        "standards_route",
        "standards_search",
        "standards_read",
        "standards_info",
        "standards_related",
    }
    assert all(t.annotations.read_only_hint for t in tools.values())
    ids = {item["id"] for item in routed.structured_content["result"]}
    assert "python-style" in ids
    assert "# Python style" in body.content[0].text
    assert missing.is_error and "known:" in missing.content[0].text
