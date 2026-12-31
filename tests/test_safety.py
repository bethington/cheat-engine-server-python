"""Check the limits the README promises: what the server refuses, and what edits keep.

These start the real server, or use the real launcher, against throwaway files
and processes that the tests start themselves.
"""

import asyncio
import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from pathlib import Path

import psutil
import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parent.parent
SERVER = ROOT / "server" / "main.py"
sys.path.insert(0, str(ROOT / "server"))

from cheatengine.table_parser import CheatTableParser  # noqa: E402
from config.whitelist import ProcessWhitelist  # noqa: E402
from process.launcher import ApplicationLauncher, LaunchedApplication  # noqa: E402

TABLE = """<?xml version="1.0" encoding="utf-8"?>
<CheatTable CheatEngineTableVersion="45">
  <CheatEntries>
    <CheatEntry>
      <ID>1</ID>
      <Description>"Group"</Description>
      <GroupHeader>1</GroupHeader>
      <CheatEntries>
        <CheatEntry>
          <ID>2</ID>
          <Description>"Health"</Description>
          <ShowAsHex>1</ShowAsHex>
          <VariableType>4 Bytes</VariableType>
          <Address>game.dll+10</Address>
          <Offsets><Offset>1C</Offset></Offsets>
        </CheatEntry>
      </CheatEntries>
    </CheatEntry>
    <CheatEntry>
      <ID>3</ID>
      <Description>"Script"</Description>
      <VariableType>Auto Assembler Script</VariableType>
      <AssemblerScript>[ENABLE]
nop
[DISABLE]</AssemblerScript>
    </CheatEntry>
    <CheatEntry>
      <ID>4</ID>
      <Description>"Symbol"</Description>
      <VariableType>4 Bytes</VariableType>
      <Address>hp_ptr</Address>
    </CheatEntry>
  </CheatEntries>
  <UserdefinedSymbols>
    <SymbolEntry><Name>hp_ptr</Name><Address>game.dll+20</Address></SymbolEntry>
  </UserdefinedSymbols>
</CheatTable>
"""


def call_tools(cwd, *calls, args=()):
    """Start the server in cwd, call each (tool, arguments) and return the replies."""

    async def run():
        params = StdioServerParameters(
            command=sys.executable, args=[str(SERVER), *args], cwd=str(cwd)
        )
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                replies = []
                for name, arguments in calls:
                    result = await session.call_tool(name, arguments)
                    replies.append("".join(item.text for item in result.content))
                return replies

    return asyncio.run(asyncio.wait_for(run(), timeout=60))


def allow(cwd, *names):
    entries = [{"process_name": name} for name in names]
    (cwd / "process_whitelist.json").write_text(json.dumps({"enabled": True, "entries": entries}))


@pytest.fixture
def table(tmp_path):
    path = tmp_path / "game.CT"
    path.write_text(TABLE, encoding="utf-8")
    return path


@pytest.fixture
def sleeper():
    process = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)"])
    yield process
    process.kill()
    process.wait()


def entries(path):
    return {e.findtext("ID"): e for e in ET.parse(path).getroot().iter("CheatEntry")}


def assert_rest_of_table_kept(path):
    found = entries(path)
    assert found["1"].findtext("GroupHeader") == "1"
    assert found["2"].findtext("ShowAsHex") == "1"
    assert found["2"].findtext("Offsets/Offset") == "1C"
    assert "nop" in found["3"].findtext("AssemblerScript")
    assert found["4"].findtext("Address") == "hp_ptr"
    root = ET.parse(path).getroot()
    assert root.get("CheatEngineTableVersion") == "45"
    assert root.findtext("UserdefinedSymbols/SymbolEntry/Name") == "hp_ptr"


# Stopping programs


def test_refuses_to_stop_a_program_it_did_not_start(tmp_path, sleeper):
    [reply] = call_tools(tmp_path, ("terminate_application", {"pid": sleeper.pid, "force": True}))
    assert "not started by this server" in reply
    with pytest.raises(subprocess.TimeoutExpired):
        sleeper.wait(timeout=2)


def test_stops_a_program_it_started(tmp_path):
    allow(tmp_path, Path(sys.executable).name)
    script = tmp_path / "sleep.py"
    script.write_text("import time; time.sleep(120)")
    launched, stopped = call_tools(
        tmp_path,
        ("launch_application", {"process_name": sys.executable, "arguments": str(script)}),
        ("terminate_all_launched_applications", {"force": True}),
    )
    assert launched.startswith("SUCCESS")
    assert "Terminated: 1" in stopped


def tracked(process, **changes):
    values = dict(
        process_name=Path(sys.executable).name,
        pid=process.pid,
        exe_path=sys.executable,
        launch_time=datetime.now(),
        command_line=[],
        working_directory="",
        create_time=psutil.Process(process.pid).create_time(),
    )
    return LaunchedApplication(**{**values, **changes})


def test_does_not_stop_a_program_that_reused_a_process_id(sleeper):
    launcher = ApplicationLauncher(ProcessWhitelist())
    earlier = psutil.Process(sleeper.pid).create_time() - 3600
    launcher.launched_applications[sleeper.pid] = tracked(sleeper, create_time=earlier)
    launcher.terminate_application(sleeper.pid, force=True)
    with pytest.raises(subprocess.TimeoutExpired):
        sleeper.wait(timeout=2)


@pytest.mark.parametrize("hours, restored", [(0, True), (1, False)])
def test_saved_session_restores_only_the_same_program(tmp_path, sleeper, hours, restored):
    created = psutil.Process(sleeper.pid).create_time() - hours * 3600
    app = tracked(sleeper, create_time=created).to_dict()
    session = tmp_path / "session.json"
    session.write_text(json.dumps({"launched_applications": [app]}))
    launcher = ApplicationLauncher(ProcessWhitelist())
    launcher.set_session_file(str(session))
    assert (sleeper.pid in launcher.launched_applications) is restored


def test_does_not_adopt_a_program_started_long_after_the_launch(sleeper):
    launcher = ApplicationLauncher(ProcessWhitelist())
    gone = 999_999_999
    launcher.launched_applications[gone] = tracked(
        sleeper, pid=gone, launch_time=datetime.now() - timedelta(hours=1)
    )
    launcher.get_launched_applications()
    assert list(launcher.launched_applications) == [gone]
    assert launcher.launched_applications[gone].status == "terminated"


# Starting programs


def test_a_program_name_cannot_run_another_command(tmp_path):
    entry = {"process_name": "test*.exe", "exact_match": False}
    (tmp_path / "process_whitelist.json").write_text(json.dumps({"entries": [entry]}))
    call_tools(tmp_path, ("launch_application", {"process_name": "test&echo>ran.txt&x.exe"}))
    assert not (tmp_path / "ran.txt").exists()


def test_wildcard_entries_match_the_whole_name():
    whitelist = ProcessWhitelist()
    assert whitelist.is_allowed("Test_Game.exe")
    assert not whitelist.is_allowed("test_game.exe.other")


# Attaching


def test_whitelist_applies_when_attaching_by_process_id(tmp_path, sleeper):
    attach = ("attach_to_process", {"identifier": str(sleeper.pid)})
    allow(tmp_path, "notepad.exe")
    [refused] = call_tools(tmp_path, attach)
    allow(tmp_path, psutil.Process(sleeper.pid).name())
    [allowed] = call_tools(tmp_path, attach)
    assert "not in whitelist" in refused
    assert "Successfully attached" in allowed


# Editing tables


def test_modify_changes_only_what_was_asked(tmp_path, table):
    call_tools(
        tmp_path,
        ("modify_address_in_cheat_table",
         {"file_path": str(table), "entry_id": "2", "description": "HP"}),
    )
    entry = entries(table)["2"]
    assert entry.findtext("Description") == '"HP"'
    assert entry.findtext("Address") == "game.dll+10"
    assert_rest_of_table_kept(table)


def test_modify_can_set_each_field(tmp_path, table):
    edit = {"file_path": str(table), "entry_id": "4"}
    call_tools(
        tmp_path,
        ("modify_address_in_cheat_table",
         {**edit, "address": "other.dll+30", "variable_type": "Float",
          "offsets": "0x8,0x10", "enabled": True}),
    )
    entry = entries(table)["4"]
    assert entry.findtext("Address") == "other.dll+30"
    assert entry.findtext("VariableType") == "Float"
    assert [int(o.text, 16) for o in entry.iter("Offset")] == [8, 16]
    assert CheatTableParser().parse_file(str(table)).entries[3].enabled

    call_tools(tmp_path, ("modify_address_in_cheat_table", {**edit, "enabled": False}))
    assert not CheatTableParser().parse_file(str(table)).entries[3].enabled


def test_add_keeps_the_rest_of_the_table(tmp_path, table):
    call_tools(
        tmp_path,
        ("add_address_to_cheat_table",
         {"file_path": str(table), "description": "Mana", "address": "game.dll+40"}),
    )
    assert "game.dll+40" in [e.findtext("Address") for e in entries(table).values()]
    assert_rest_of_table_kept(table)


def test_remove_deletes_one_entry_and_keeps_the_ones_grouped_under_it(tmp_path, table):
    call_tools(
        tmp_path,
        ("remove_address_from_cheat_table", {"file_path": str(table), "entry_id": "1"}),
    )
    found = entries(table)
    assert set(found) == {"2", "3", "4"}
    assert found["2"].findtext("Address") == "game.dll+10"
    assert "nop" in found["3"].findtext("AssemblerScript")


def test_copy_is_exact(tmp_path, table):
    copy = tmp_path / "copy.CT"
    call_tools(
        tmp_path,
        ("write_cheat_table_to_file",
         {"source_file_path": str(table), "destination_file_path": str(copy)}),
    )
    assert copy.read_bytes() == table.read_bytes()


def test_edit_leaves_a_file_it_cannot_read_alone(tmp_path):
    broken = tmp_path / "broken.CT"
    broken.write_bytes(b"<CheatTable><CheatEntries>")
    parser = CheatTableParser()
    assert not parser.remove_address_from_table(str(broken), "1")
    assert broken.read_bytes() == b"<CheatTable><CheatEntries>"


# Replacing files


def test_creating_a_table_backs_up_the_file_it_replaces(tmp_path, table):
    call_tools(tmp_path, ("create_new_cheat_table", {"file_path": str(table)}))
    [backup] = tmp_path.glob("game_backup_*.CT")
    assert backup.read_text(encoding="utf-8") == TABLE
    assert entries(table) == {}


def test_backups_made_in_the_same_second_are_all_kept(table):
    parser = CheatTableParser()
    backups = {parser.create_backup(str(table)) for _ in range(3)}
    assert len(backups) == 3
    assert all(Path(backup).exists() for backup in backups)


# Starting the server


def test_read_only_blocks_every_tool_that_changes_something(tmp_path, table):
    path = str(table)
    new = str(tmp_path / "new.CT")
    calls = [
        ("launch_application", {"process_name": "notepad.exe"}),
        ("terminate_application", {"pid": 999_999_999}),
        ("terminate_all_launched_applications", {}),
        ("create_cheat_table_backup", {"file_path": path}),
        ("add_address_to_cheat_table", {"file_path": path, "description": "x", "address": "0x1"}),
        ("modify_address_in_cheat_table", {"file_path": path, "entry_id": "2", "description": "x"}),
        ("remove_address_from_cheat_table", {"file_path": path, "entry_id": "2"}),
        ("create_new_cheat_table", {"file_path": new}),
        ("write_cheat_table_to_file", {"source_file_path": path, "destination_file_path": new}),
        ("load_cheat_table", {"file_path": path}),
    ]
    *blocked, loaded = call_tools(tmp_path, *calls, args=["--read-only"])
    assert [reply for reply in blocked if "read-only mode" not in reply] == []
    assert "Health" in loaded
    assert [file.name for file in tmp_path.glob("*.CT")] == ["game.CT"]
    assert table.read_text(encoding="utf-8") == TABLE


def test_server_starts_with_the_arguments_in_the_manifest(tmp_path):
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    entry_point, *args = manifest["server"]["mcp_config"]["args"]
    assert entry_point == "${__dirname}/server/main.py"
    for key, option in manifest["user_config"].items():
        args = [a.replace("${user_config.%s}" % key, str(option["default"])) for a in args]
    [reply] = call_tools(tmp_path, ("get_launched_applications", {}), args=args)
    assert reply
