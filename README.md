# Cheat Engine tables for AI assistants

An MCP server that lets an AI assistant read and edit Cheat Engine tables (`.CT` files), and list, start and stop Windows programs.

It does **not** read, scan or change another program's memory. Cheat Engine itself is not needed.

## What you can ask for

- "What's in this cheat table?" Addresses, structures, the Lua script and disassembler comments.
- "Export its addresses as CSV."
- "Add this address to the table." The original is backed up first, unless the assistant turns that off.
- "Is Notepad running? Start it."

## Before you use it

**This server is not read-only unless you start it with `--read-only`.** Use it with an assistant that asks before each tool call, and read this list first:

- **It can write files anywhere your account can.** A file it changes or replaces is backed up beside the original first, unless the assistant turns that off.
- **It can start programs, but only ones whose file name is on the whitelist.** A program such as PowerShell can do anything your account can, so choose entries with care.
- **It can stop only programs it started.** Unsaved work in them is lost.
- **There is no audit log.** Messages go to standard error only.

With `--read-only`, the tools that start or stop programs or write tables refuse to run. The server still writes its own whitelist and session files.

**Known bug:** the tools that read a table show "Not set" or "None" for an address that isn't a plain number, such as `game.dll+10`. Editing the table keeps the address.

## Install

You need Windows and Python 3.11 or newer.

```powershell
git clone https://github.com/bethington/cheat-engine-server-python.git
cd cheat-engine-server-python
pip install -r requirements.txt
```

Then add the server to your MCP client. For Claude Desktop, edit `%APPDATA%\Claude\claude_desktop_config.json`, use your own path, and restart Claude Desktop:

```json
{
  "mcpServers": {
    "cheat-engine": {
      "command": "python",
      "args": ["C:\\path\\to\\cheat-engine-server-python\\server\\main.py"],
      "cwd": "C:\\path\\to\\cheat-engine-server-python"
    }
  }
}
```

To check it, ask: "List the running programs you can see." Only programs on the whitelist are shown.

Windows may refuse to open some programs unless your MCP client runs as Administrator.

## Tools

### Read cheat tables

| Tool | What it does |
|---|---|
| `list_cheat_tables` | Lists the `.CT` files in a folder. The default is `Documents\My Cheat Tables`. |
| `browse_cheat_tables_directory` | Shows a folder's files and sizes |
| `load_cheat_table` | Reads a table and its addresses |
| `extract_cheat_table_addresses` | Lists addresses in a format you choose, such as CSV |
| `extract_cheat_table_structures` | Lists structure definitions |
| `extract_cheat_table_lua_script` | Shows the table's Lua script. It is never run. |
| `extract_cheat_table_disassembler_comments` | Lists disassembler comments |
| `extract_unitplayer_structure` | Finds the `UnitPlayer` structure in a Diablo II table |
| `comprehensive_cheat_table_analysis` | Summarizes all of the above |

### Change cheat tables

| Tool | What it does |
|---|---|
| `create_cheat_table_backup` | Copies a table to a time-stamped file beside it |
| `add_address_to_cheat_table` | Adds an entry |
| `modify_address_in_cheat_table` | Changes an entry |
| `remove_address_from_cheat_table` | Removes an entry. Entries grouped under it are kept. |
| `create_new_cheat_table` | Creates an empty table. A file already there is backed up, then replaced. |
| `write_cheat_table_to_file` | Copies a table to another file |

### Programs

| Tool | What it does |
|---|---|
| `list_processes` | Lists running programs that are on the whitelist |
| `attach_to_process` | Opens a program by name or process ID |
| `get_process_info` | Shows details of the attached program |
| `detach_process` | Closes it again. The program keeps running. |
| `get_whitelisted_applications` | Lists programs the server may start |
| `launch_application` | Starts a whitelisted program |
| `get_launched_applications` | Lists programs the server started |
| `get_application_info` | Shows details of one of them |
| `terminate_application` | Stops a program the server started, by process ID |
| `terminate_all_launched_applications` | Stops every program the server started |
| `cleanup_terminated_applications` | Forgets programs that have already stopped |

The source also contains memory-reading, desktop-control and Cheat Engine version code. The server doesn't offer any of it as tools today.

## Whitelist

The server reads `process_whitelist.json` from the folder it runs in, and creates one with default entries if it's missing. Add a program like this:

```json
{
  "enabled": true,
  "entries": [
    { "process_name": "notepad.exe", "description": "Notepad" },
    { "process_name": "test*.exe", "description": "My test programs", "exact_match": false }
  ]
}
```

Restart the server after a change. Setting `enabled` to `false` turns the whitelist off.

## Command-line options

| Option | What it does |
|---|---|
| `--config FILE` | Reads settings from a JSON file. The whitelist is then looked up beside that file. |
| `--debug` | Shows more detail on standard error |
| `--read-only` | Blocks the tools that start or stop programs or write tables |

## Tests

```powershell
pip install pytest
python -m pytest tests/test_ce_bridge_advanced.py tests/test_ce_bridge_integration.py tests/test_server_startup.py tests/test_safety.py
```

GitHub Actions runs these on Windows with Python 3.11 to 3.14. They start the server, check the limits described above, and check that this page lists exactly the tools it offers. The other scripts in `tests/` need a desktop session or Cheat Engine.

## More

The pages in [`docs/`](docs/) are older, and are marked where they are out of date.

## License

[MIT](LICENSE)
