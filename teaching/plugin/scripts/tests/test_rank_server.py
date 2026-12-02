"""Start plugin/mcp/rank_server.py as a subprocess and talk MCP to it over stdin/stdout."""
import json
import os
import subprocess
import sys
from pathlib import Path

SERVER = Path(__file__).resolve().parents[2] / "mcp" / "rank_server.py"


def entry(cid, kind="component", **kw):
    e = {"id": cid, "type": kind, "name": cid.replace("-", " ").title(), "status": "draft", "summary": "",
         "represents": [], "aliases": [], "suits": [], "not_for": [], "confused_with": [],
         "states": {"active": ""}, "level": ["beginner"]}
    if kind == "component":
        e["appearance"] = {"looks": ["player"]}
    e.update(kw)
    return e


KIT = [
    entry("queue", represents=["queue"], aliases=["job queue"], summary="Jobs wait in line.",
          not_for=["a stream (use stream)"], confused_with=[{"id": "stream", "choose_this_when": "each job goes once"}]),
    entry("background-worker", represents=["worker"], suits=["pulling jobs"], summary="Runs jobs."),
    entry("relational-database", represents=["database", "table"], summary="Rows and tables."),
    entry("call-and-reply", "connection", represents=["call"], carries=["request"]),
    entry("one-way-message", "connection", represents=["message"]),
    entry("request", "packet", represents=["request"]),
]

HANDSHAKE = [
    {"jsonrpc": "2.0", "id": 1, "method": "initialize",
     "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "test", "version": "0"}}},
    {"jsonrpc": "2.0", "method": "notifications/initialized"},
]


def talk(messages, kit_dir, extra_lines=()):
    env = dict(os.environ, LESSON_KIT_DIR=str(kit_dir), LESSON_KIT_ADDITIONS="", PYTHONIOENCODING="utf-8")
    text = "".join(json.dumps(m) + "\n" for m in messages) + "".join(line + "\n" for line in extra_lines)
    p = subprocess.run([sys.executable, str(SERVER)], input=text.encode("utf-8"), capture_output=True,
                       env=env, timeout=30)
    assert p.returncode == 0, p.stderr.decode("utf-8", "replace")
    replies = [json.loads(line) for line in p.stdout.decode("utf-8").splitlines() if line.strip()]
    return {r["id"]: r for r in replies}, replies, p.stderr.decode("utf-8", "replace")


def call(i, name, args=None):
    return {"jsonrpc": "2.0", "id": i, "method": "tools/call", "params": {"name": name, "arguments": args or {}}}


def payload(reply):
    assert reply["result"]["isError"] is False, reply
    return json.loads(reply["result"]["content"][0]["text"])


def make_kit(tmp_path):
    kit = tmp_path / "kit"
    kit.mkdir()
    (kit / "components.json").write_text(json.dumps(KIT), encoding="utf-8")
    return kit


def test_handshake_tools_and_every_tool(tmp_path):
    msgs = HANDSHAKE + [
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        call(3, "rank_components", {"need": "a job queue that a worker reads", "k": 2}),
        call(4, "get_component", {"id": "queue"}),
        call(5, "list_connections"),
        call(6, "list_packets"),
        {"jsonrpc": "2.0", "id": 7, "method": "ping"},
        {"jsonrpc": "2.0", "method": "notifications/something-new"},
    ]
    by_id, replies, stderr = talk(msgs, make_kit(tmp_path))
    assert sorted(r["id"] for r in replies) == [1, 2, 3, 4, 5, 6, 7]   # notifications get no reply

    init = by_id[1]["result"]
    assert init["protocolVersion"] == "2025-06-18"
    assert init["serverInfo"]["name"] == "lesson-components"
    assert "tools" in init["capabilities"]

    names = {t["name"] for t in by_id[2]["result"]["tools"]}
    assert names == {"rank_components", "get_component", "list_connections", "list_packets"}

    hits = payload(by_id[3])["hits"]
    assert [h["id"] for h in hits] == ["queue", "background-worker"]
    for f in ("id", "name", "score", "represents", "summary", "aliases", "not_for", "confused_with"):
        assert f in hits[0]

    assert payload(by_id[4]) == KIT[0]
    assert [c["id"] for c in payload(by_id[5])] == ["call-and-reply", "one-way-message"]
    assert [c["id"] for c in payload(by_id[6])] == ["request"]
    assert by_id[7]["result"] == {}
    assert "loaded 6 entries" in stderr                        # logging goes to stderr


def test_errors(tmp_path):
    msgs = HANDSHAKE + [
        {"jsonrpc": "2.0", "id": 2, "method": "resources/list"},
        call(3, "no_such_tool"),
        call(4, "get_component", {"id": "queu"}),
        call(5, "rank_components", {"need": ""}),
        call(6, "rank_components", {"need": "a queue", "k": True}),
    ]
    by_id, _, _ = talk(msgs, make_kit(tmp_path), extra_lines=["{not json"])
    assert by_id[2]["error"]["code"] == -32601
    assert by_id[3]["error"]["code"] == -32602
    assert by_id[4]["result"]["isError"] and "Did you mean: queue" in by_id[4]["result"]["content"][0]["text"]
    assert by_id[5]["result"]["isError"]
    assert by_id[6]["result"]["isError"]
    assert by_id[None]["error"]["code"] == -32700


def test_missing_kit_is_a_clear_tool_error(tmp_path):
    msgs = HANDSHAKE + [call(2, "rank_components", {"need": "a queue"})]
    by_id, _, _ = talk(msgs, tmp_path / "no-kit-here")
    assert by_id[1]["result"]["serverInfo"]["name"] == "lesson-components"   # still starts
    res = by_id[2]["result"]
    assert res["isError"] and "LESSON_KIT_DIR" in res["content"][0]["text"]


def test_unknown_protocol_version_gets_the_latest(tmp_path):
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "1999-01-01"}}]
    by_id, _, _ = talk(msgs, make_kit(tmp_path))
    assert by_id[1]["result"]["protocolVersion"] >= "2025-06-18"


def test_the_server_lists_what_a_level_left_out_like_the_command_line(tmp_path):
    kit = tmp_path / "kit"
    kit.mkdir()
    entries = KIT + [entry("stream", represents=["stream", "queue"], summary="Events in order.", level=["advanced"])]
    (kit / "components.json").write_text(json.dumps(entries), encoding="utf-8")
    by_id, _, _ = talk(HANDSHAKE + [call(2, "rank_components", {"need": "a job queue", "level": "beginner"})], kit)
    hits = payload(by_id[2])["hits"]
    assert hits[0]["id"] == "queue" and hits[-1]["id"] == "stream" and "outside_level" in hits[-1]
