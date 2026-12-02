"""lesson-components: a stdio MCP server that finds drawing components for lesson diagrams.

A thin wrapper around the one ranking function in <plugin>/scripts/rank.py. Standard library only.
JSON-RPC 2.0 over stdin/stdout, one message per line. Logs go to stderr only.

Environment:
  LESSON_KIT_DIR        folder holding the kit's components.json (default: <plugin>/kit, as the release
                        bundle ships it; else the nearest lesson-kit folder at or above the folder the
                        server starts in, the workspace; else at or above the plugin folder)
  LESSON_KIT_ADDITIONS  optional metadata additions file (default: <workspace>/retrieval-test/
                        metadata-additions.json when present; an empty value means rank the kit as delivered)
"""
from __future__ import annotations

import difflib
import importlib.util
import json
import sys
import traceback
from pathlib import Path

SERVER_NAME = "lesson-components"
SERVER_VERSION = "1.0.0"
PROTOCOL_VERSIONS = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")  # newest first
RANK_PY = Path(__file__).resolve().parent.parent / "scripts" / "rank.py"
MAX_K = 50

INSTRUCTIONS = (
    "Find drawing components for a lesson diagram. For each thing on screen call rank_components with a "
    "plain sentence saying what it is and what it does, then pick one of the top three by reading "
    "summary, not_for and confused_with. Lines between things come from list_connections and moving dots "
    "from list_packets: those are few, so read them all and pick. get_component returns a full entry."
)

TOOLS = [
    {
        "name": "rank_components",
        "title": "Rank components",
        "description": ("Rank the kit's components for one need, best first. Each hit carries id, name, score, "
                        "represents, summary, aliases, not_for and confused_with; choose among the top three."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "need": {"type": "string", "description": "What the thing is and what it does, in a sentence."},
                "k": {"type": "integer", "minimum": 1, "maximum": MAX_K, "default": 5,
                      "description": "How many hits to return."},
                "level": {"type": "string", "enum": ["beginner", "intermediate", "advanced"],
                          "description": "Optional: rank only components that fit this lesson level. A component outside it that a hit's not_for line points to, or that matches the need better than the last hit, is listed after the hits with an outside_level note."},
            },
            "required": ["need"],
            "additionalProperties": False,
        },
        "annotations": {"readOnlyHint": True, "openWorldHint": False},
    },
    {
        "name": "get_component",
        "title": "Get component",
        "description": "The full kit entry for one id (component, connection or packet).",
        "inputSchema": {
            "type": "object",
            "properties": {"id": {"type": "string", "description": "Entry id, for example 'queue'."}},
            "required": ["id"],
            "additionalProperties": False,
        },
        "annotations": {"readOnlyHint": True, "openWorldHint": False},
    },
    {
        "name": "list_connections",
        "title": "List connections",
        "description": "Every connection (line between components), not ranked: there are too few to rank.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
        "annotations": {"readOnlyHint": True, "openWorldHint": False},
    },
    {
        "name": "list_packets",
        "title": "List packets",
        "description": "Every packet (dot that travels along a connection), not ranked: there are too few to rank.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
        "annotations": {"readOnlyHint": True, "openWorldHint": False},
    },
]


def log(msg: str) -> None:
    print(f"[{SERVER_NAME}] {msg}", file=sys.stderr, flush=True)


class ToolError(Exception):
    """Reported to the agent as a tool result with isError, so it can read the text and correct itself."""


class RpcError(Exception):
    def __init__(self, code: int, message: str):
        super().__init__(message)
        self.code = code


# ---------------------------------------------------------------- the kit, through scripts/rank.py

_rank_module = None
_cache: dict = {"key": None, "entries": None, "ranker": None}


def rank_module():
    global _rank_module
    if _rank_module is None:
        if not RANK_PY.exists():
            raise ToolError(f"ranking function not found: {RANK_PY}. The plugin is incomplete: "
                            "scripts/rank.py must sit next to the mcp folder.")
        spec = importlib.util.spec_from_file_location("lesson_rank", RANK_PY)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _rank_module = mod
    return _rank_module


def kit():
    """Entries and ranker, reloaded when the kit or additions file changes on disk."""
    r = rank_module()
    kit_dir, add = r.kit_dir(), r.additions_path()

    def stamp(p):
        try:
            return p.stat().st_mtime_ns if p else None
        except OSError:
            return None
    key = (str(kit_dir), str(add), stamp(kit_dir / "components.json"), stamp(add))
    if _cache["key"] != key:
        try:
            entries = r.load_kit(kit_dir, add)
        except r.KitError as e:
            raise ToolError(str(e)) from e
        _cache.update(key=key, entries=entries, ranker=r.Ranker(entries))
        log(f"loaded {len(entries)} entries from {kit_dir}" + (f" with additions {add}" if add else ""))
    return _cache["entries"], _cache["ranker"]


def tool_rank_components(args: dict):
    need = args.get("need")
    if not isinstance(need, str) or not need.strip():
        raise ToolError("'need' must be a non-empty string saying what the thing is and what it does")
    k = args.get("k", 5)
    if isinstance(k, bool) or not isinstance(k, (int, float)) or int(k) != k:
        raise ToolError("'k' must be a whole number")
    k = max(1, min(MAX_K, int(k)))
    level = args.get("level")
    if level is not None and level not in ("beginner", "intermediate", "advanced"):
        raise ToolError("'level' must be beginner, intermediate or advanced")
    _, ranker = kit()
    hits = ranker.rank(need, "component", level, k, outside=True)
    return {"need": need, "hits": hits}


def tool_get_component(args: dict):
    cid = args.get("id")
    if not isinstance(cid, str) or not cid.strip():
        raise ToolError("'id' must be a non-empty string")
    entries, _ = kit()
    e = rank_module().get(entries, cid.strip())
    if e is None:
        near = difflib.get_close_matches(cid.strip(), [x["id"] for x in entries], n=3)
        raise ToolError(f"no entry with id '{cid}'" + (f". Did you mean: {', '.join(near)}?" if near else ""))
    return e


def tool_list(kind: str):
    def run(args: dict):
        entries, _ = kit()
        return rank_module().list_kind(entries, kind)
    return run


HANDLERS = {
    "rank_components": tool_rank_components,
    "get_component": tool_get_component,
    "list_connections": tool_list("connection"),
    "list_packets": tool_list("packet"),
}


# ---------------------------------------------------------------- JSON-RPC

def on_initialize(params: dict) -> dict:
    asked = params.get("protocolVersion")
    version = asked if asked in PROTOCOL_VERSIONS else PROTOCOL_VERSIONS[0]
    return {
        "protocolVersion": version,
        "capabilities": {"tools": {"listChanged": False}},
        "serverInfo": {"name": SERVER_NAME, "title": "Lesson components", "version": SERVER_VERSION},
        "instructions": INSTRUCTIONS,
    }


def on_tools_call(params: dict) -> dict:
    name = params.get("name")
    if name not in HANDLERS:
        raise RpcError(-32602, f"unknown tool: {name!r}. Tools: {', '.join(HANDLERS)}")
    args = params.get("arguments") or {}
    if not isinstance(args, dict):
        raise RpcError(-32602, "'arguments' must be an object")
    try:
        result = HANDLERS[name](args)
    except ToolError as e:
        log(f"{name}: {e}")
        return {"content": [{"type": "text", "text": str(e)}], "isError": True}
    return {"content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False, indent=1)}],
            "isError": False}


METHODS = {
    "initialize": on_initialize,
    "ping": lambda params: {},
    "tools/list": lambda params: {"tools": TOOLS},
    "tools/call": on_tools_call,
}


def handle(msg) -> dict | None:
    """One incoming message to at most one reply. Notifications never get a reply."""
    if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0":
        return {"jsonrpc": "2.0", "id": msg.get("id") if isinstance(msg, dict) else None,
                "error": {"code": -32600, "message": "invalid request: expected one JSON-RPC 2.0 object"}}
    method = msg.get("method")
    if "id" not in msg:
        if method not in ("notifications/initialized", "notifications/cancelled"):
            log(f"ignored notification {method!r}")
        return None
    mid = msg["id"]
    if not isinstance(method, str):
        return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32600, "message": "invalid request: no method"}}
    if method not in METHODS:
        return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"method not found: {method}"}}
    params = msg.get("params") or {}
    if not isinstance(params, dict):
        return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32602, "message": "'params' must be an object"}}
    try:
        return {"jsonrpc": "2.0", "id": mid, "result": METHODS[method](params)}
    except RpcError as e:
        return {"jsonrpc": "2.0", "id": mid, "error": {"code": e.code, "message": str(e)}}
    except Exception as e:  # noqa: BLE001 - one bad call must not stop the server
        log(traceback.format_exc())
        return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32603, "message": f"internal error: {e}"}}


def serve(inp=None, out=None) -> None:
    inp = inp or sys.stdin.buffer
    out = out or sys.stdout.buffer
    log(f"ready (ranking function {RANK_PY})")
    for raw in inp:
        # Windows PowerShell pipes put a byte order mark before the first line.
        line = raw.decode("utf-8", errors="replace").lstrip("﻿").strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError as e:
            reply = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": f"parse error: {e}"}}
        else:
            reply = handle(msg)
        if reply is not None:
            out.write((json.dumps(reply, ensure_ascii=False) + "\n").encode("utf-8"))
            out.flush()
    log("stdin closed, exiting")


if __name__ == "__main__":
    try:
        serve()
    except KeyboardInterrupt:
        pass
