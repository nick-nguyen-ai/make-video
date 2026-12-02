"""Call the lesson-components MCP server over its real stdio JSON-RPC protocol.

Usage:
  python tools/mcp_pick.py <needs.json> <out.json>

needs.json: [{"key": "<lesson>/<thing>", "tool": "rank_components", "arguments": {...}}, ...]
Starts plugin/mcp/rank_server.py once, sends initialize, notifications/initialized, then one
tools/call per need, and writes every request and its parsed result to out.json.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parent
SERVER = WORKSPACE / "plugin" / "mcp" / "rank_server.py"


def main(needs_path: str, out_path: str) -> int:
    needs = json.loads(Path(needs_path).read_text(encoding="utf-8"))
    env = dict(os.environ)
    env.setdefault("LESSON_KIT_DIR", r"D:\Project\make-video\lesson-kit")
    proc = subprocess.Popen([sys.executable, str(SERVER)], cwd=str(WORKSPACE), env=env,
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            text=True, encoding="utf-8")

    def send(msg):
        proc.stdin.write(json.dumps(msg) + "\n")
        proc.stdin.flush()

    def recv():
        line = proc.stdout.readline()
        if not line:
            raise RuntimeError("server closed: " + proc.stderr.read())
        return json.loads(line)

    send({"jsonrpc": "2.0", "id": 0, "method": "initialize",
          "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                     "clientInfo": {"name": "builder", "version": "1"}}})
    init = recv()
    send({"jsonrpc": "2.0", "method": "notifications/initialized"})
    results = []
    for i, need in enumerate(needs, 1):
        send({"jsonrpc": "2.0", "id": i, "method": "tools/call",
              "params": {"name": need["tool"], "arguments": need.get("arguments", {})}})
        reply = recv()
        res = reply.get("result", {})
        payload = res.get("structuredContent")
        if payload is None:
            texts = [c.get("text", "") for c in res.get("content", []) if c.get("type") == "text"]
            try:
                payload = json.loads(texts[0]) if texts else reply
            except json.JSONDecodeError:
                payload = texts
        results.append({"key": need.get("key"), "tool": need["tool"],
                        "arguments": need.get("arguments", {}), "isError": res.get("isError", False),
                        "result": payload})
    proc.stdin.close()
    proc.wait(timeout=10)
    Path(out_path).write_text(json.dumps({"server": init.get("result", {}).get("serverInfo"),
                                          "calls": results}, indent=1), encoding="utf-8")
    print(f"{len(results)} MCP tools/call sent to {init.get('result', {}).get('serverInfo', {}).get('name')}; "
          f"errors: {sum(1 for r in results if r['isError'])}; -> {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
