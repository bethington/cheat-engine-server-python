"""Start the real server and talk to it as an MCP client would.

Most scripts in this folder drive desktop apps or only print their results.
This one fails if the server cannot start with the installed dependencies.
"""

import asyncio
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER = Path(__file__).resolve().parent.parent / "server" / "main.py"


async def _list_tool_names(cwd):
    params = StdioServerParameters(command=sys.executable, args=[str(SERVER)], cwd=str(cwd))
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            return {tool.name for tool in (await session.list_tools()).tools}


def test_server_starts_and_lists_its_tools(tmp_path):
    names = asyncio.run(asyncio.wait_for(_list_tool_names(tmp_path), timeout=60))
    assert {"create_new_cheat_table", "write_cheat_table_to_file"} <= names
