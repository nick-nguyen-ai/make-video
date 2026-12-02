# lesson-components MCP server

`rank_server.py` lets an agent find drawing components for a lesson diagram. It is a thin wrapper around the one ranking function in `scripts/rank.py`; the command line `python "${CLAUDE_PLUGIN_ROOT}/scripts/rank.py" "<need>"` gives the same ranking.

It uses only the Python standard library (no `mcp` package) and speaks JSON-RPC 2.0 over stdin and stdout, one message per line. It logs to stderr only.

## Tools

| Tool | Arguments | Returns |
|---|---|---|
| `rank_components` | `need` (a sentence: what the thing is and what it does), `k` (default 5, at most 50), `level` (optional: beginner, intermediate, advanced) | The top `k` components, best first, each with id, name, score, represents, summary, aliases, not_for and confused_with |
| `get_component` | `id` | The full kit entry (component, connection or packet) |
| `list_connections` | none | Every connection, not ranked |
| `list_packets` | none | Every packet, not ranked |

How to use the results (from `retrieval-test/RESULTS.md`): pick one of the top three components by reading summary, not_for and confused_with. Connections and packets are too few to rank, so read them all and pick.

Components are ranked on id, name, represents, aliases, known_as, suits and summary, with a bonus when a whole naming phrase appears in the need. not_for is not used for ranking.

## Run

The server loads `../scripts/rank.py` from inside the plugin, so it runs from any copy of the plugin.
Start it in the workspace folder (it looks for the kit from there) or set `LESSON_KIT_DIR`:

```
python "${CLAUDE_PLUGIN_ROOT}/mcp/rank_server.py"
```

The plugin's `.mcp.json` starts it as `python ${CLAUDE_PLUGIN_ROOT}/mcp/rank_server.py`.

Quick check by hand (prints the initialize reply and the ranked hits):

```
printf '%s\n' \
  '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{}}}' \
  '{"jsonrpc":"2.0","method":"notifications/initialized"}' \
  '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"rank_components","arguments":{"need":"a queue of jobs waiting for a worker"}}}' \
  | python "${CLAUDE_PLUGIN_ROOT}/mcp/rank_server.py"
```

## Environment

| Variable | Meaning | Default |
|---|---|---|
| `LESSON_KIT_DIR` | Folder holding the kit's `components.json` | the nearest `lesson-kit` folder at or above the folder the server starts in |
| `LESSON_KIT_ADDITIONS` | Optional JSON file of proposed metadata kept outside the kit (for example `known_as` product names), merged in without duplicates | `<workspace>/retrieval-test/metadata-additions.json` when it exists. Set it to an empty value to rank the kit as delivered |

The kit is read on the first tool call and read again when `components.json` or the additions file changes. If the kit folder is missing, the server still starts and every tool call returns an error result that names the missing path and `LESSON_KIT_DIR`.

Most proposed additions are already in the kit. Without the file, all 73 retrieval cases score 75% right first and 92% in the top three, against 77% and 95% with it (`retrieval-test`, `python evaluate.py cases-lessons.json cases-blind.json [--kit-only]`).

## Tests

```
python -m pytest "${CLAUDE_PLUGIN_ROOT}/scripts/tests/test_rank_server.py" -q
```
