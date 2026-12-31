"""Start the real server and talk to it as an MCP client would.

Most scripts in this folder drive desktop apps or only print their results.
This one fails if the server cannot start with the installed dependencies.
"""

import asyncio
import json
import re
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parent.parent
SERVER = ROOT / "server" / "main.py"


async def _list_tool_names(cwd):
    params = StdioServerParameters(command=sys.executable, args=[str(SERVER)], cwd=str(cwd))
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            return {tool.name for tool in (await session.list_tools()).tools}


def test_server_starts_and_lists_its_tools(tmp_path):
    names = asyncio.run(asyncio.wait_for(_list_tool_names(tmp_path), timeout=60))
    assert {"create_new_cheat_table", "write_cheat_table_to_file"} <= names


async def _call_tool(name, cwd, home):
    params = StdioServerParameters(
        command=sys.executable,
        args=[str(SERVER)],
        cwd=str(cwd),
        env={"USERPROFILE": str(home)},
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool(name, {})
            return "".join(item.text for item in result.content)


def test_cheat_tables_default_to_the_current_users_documents(tmp_path):
    tables = tmp_path / "Documents" / "My Cheat Tables"
    tables.mkdir(parents=True)
    (tables / "Sample.CT").write_text("<CheatTable/>")

    listing = asyncio.run(
        asyncio.wait_for(_call_tool("list_cheat_tables", tmp_path, tmp_path), timeout=60)
    )

    assert str(tables / "Sample.CT") in listing


def test_readme_and_manifest_list_exactly_the_tools_offered(tmp_path):
    names = asyncio.run(asyncio.wait_for(_list_tool_names(tmp_path), timeout=60))
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))

    assert set(re.findall(r"^\| `(\w+)` \|", readme, re.M)) == names
    assert {tool["name"] for tool in manifest["tools"]} == names
