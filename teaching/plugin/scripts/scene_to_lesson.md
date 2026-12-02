# scene_to_lesson.py: scene plan to lesson.js

Replaces the pilot step where a builder agent wrote each `page/lesson.js` by hand.

```
python "${CLAUDE_PLUGIN_ROOT}/scripts/scene_to_lesson.py" <lesson-dir> -o <out/lesson.js> [--plan <scene-plan.json>] [--look player|kit]
                                [--topic <topic-dir>] [--compare <other/lesson.js>]
```

- **Words.** Lesson title, summary (the opening question), level, step titles, bodies, background
  lines and the key idea come from `script.json` only. A scene plan cannot carry them: unknown
  fields are refused. Every other word comes from the scene plan. Before writing, every on-screen
  string is checked to be a verbatim piece of one of the two files; anything else stops the build.
- **Fixed text.** The course's background marker ("General background, not from the
  documentation:"), `changes: false`, and the legend words for the packet kinds the lesson uses.
- **Pictures.** Taken as given from the scene plan. Nothing is laid out automatically.
- **Scene plan check.** `teach.py check-scene-plan T --lesson <lesson-dir>` validates these build
  fields before any build: component ids, connection styles and packet kinds are kit ids (read with
  `rank.py`'s loader), every thing has `at`, and every packet travels on a link (in either direction)
  whose style carries its kind. It is the script half of the scene gate in skill `plan-scenes`.
- `--topic` also runs the scene check (every number and API name on screen must be in the cited
  statements) and writes nothing if it fails. `--compare` loads both files in Node.js the way the
  engine's check does and lists every difference. `<lesson-dir>/page/lesson.js` is never written
  unless `--replace-page` is given.

## Gaps: what the page needed that the scene plan did not carry

| The page needs | Pilot scene plan | Addition |
|---|---|---|
| Positions, lane and tray sizes | prose `layout` only | `things.<id>.at: [x, y]` (grid units), `things.<id>.shape: {hx, hy, h, cols, rows, count, labelAt}` |
| Link style, bend | `"a - b"` strings | a connection may be `{from, to, style, bend, arrows}` |
| Packets: ends, kind, label, speed, order, bursts | prose `change` | `steps[].packets: [{from, to, kind, label, dur, wait, with} or {burst, kind}]` |
| State of each node | `focus` (one node) | `steps[].status: {id: active/ok/error/dim}`; without it the focus is `active` |
| Note tone, side, line breaks | `notes[].on/text` | `notes[].tone`, `notes[].side`; `\n` in `text` where the line breaks |
| Notes for bursts ("arguments invalid") | prose | ordinary notes |
| Things drawn only in prose (L02 `retries` tray) | missing | list them in `things` and `on_screen` |
| Rail label, chip | none | `steps[].short` (default: the title), `steps[].tag`, `steps[].tone` |
| Facts table: title, rows, values, lit row, note under it | prose `metrics` | `page.table: {title, rows: [{id, label}]}`; `steps[].row`, `steps[].values`, `steps[].table_note` |
| Messages on a lane, cubes on a tray | prose | `steps[].queues`, `steps[].counts`; kit totals `steps[].of` |
| Eyebrow, code panel title and keywords | none | `page.eyebrow`, `page.code_title`, `page.code_keywords` |
| "You'll learn" | none | `page.learn: [{question: n, step: s}]`: the text is the script's check question `n` word for word; the step is stated (no rule on cites gives all nine pilot steps) |
| Look | `look: "coral"` in all three plans, while the course profile says `player` | the plan's `look` must be an engine look; `--look` overrides |

Everything the pilot builder chose (packet label "player's message", table values such as
"a container", rail labels, tags) now lives in the scene plan, where the scene gate sees it.

## The kit look

A kit plan names kit component ids in `component` (from the engine's `kit.js`; the classic `tray`
is still allowed), and every connection needs a kit `style` (`call-and-reply`, `external-call`, ...).
Kit components have a fixed size, so `shape` is refused on them; `queues` is refused. The kit's own
lanes and trays that count (those with a `count` in the kit, such as `message-history` and
`retry-budget`) take `steps[].counts` and, for a total, `steps[].of` (`null` drops it); both carry
forward, and a count past its total is refused. A count is a fact like any other: cite it in
`pictured_facts`. Packet kinds use kit names (`request`, `response`, `event`, `failure`, `batch`).

## Example

```json
"things": {"agent": {"what": "...", "component": "service", "label": "Agent", "reason": "...", "at": [6.6, 0]},
           "messages": {"...": "...", "component": "queue", "at": [9.9, 6.0], "shape": {"hx": 2.5, "hy": 0.62}}},
"page": {"eyebrow": "Pydantic AI", "code_title": "Dice game",
         "table": {"title": "Parts of a run", "rows": [{"id": "run", "label": "Run"}]},
         "learn": [{"question": 1, "step": 3}]},
"steps": [{"...": "...", "short": "Run", "tag": "How it works", "row": "run", "values": {"run": "a conversation"},
           "queues": {"messages": 2},
           "notes": [{"on": "messages", "text": "a run is\na conversation", "tone": "event"}],
           "packets": [{"from": "program", "to": "agent", "label": "player's message", "dur": 1200}]}]
```
