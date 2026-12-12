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
| Why no line joins the parts | none | `unlinked` (plan or step): a reason, read by `rules.py`, never shown |

Required, optional: a lesson of a course (`lessons/<slug>`) must have `page.table` and `page.learn`
(`rules.py plan-scenes`); a note or a course intro has neither. `page.eyebrow` is the course or topic
name. `code_panel` (with `page.code_title`) is optional: only when the cited statements show code.

## The cast: the same picture in every lesson

A lesson of a course draws its recurring things from the course's `cast.json` (skill `plan-course`):

```json
{"layout": "...", "things": {"harness": {"label": "Agent harness", "component": "agent", "at": [7, 0]},
                             "claude-md": {"label": "CLAUDE.md", "general_label": "Instruction file",
                                           "component": "instructions", "at": [0, 0]}},
 "lines": [{"from": "harness", "to": "model", "style": "external-call"}],
 "kept": {"05-a-good-harness": {"harness": {"at": [6.6, 0]}}},
 "kept_lines": {"05-a-good-harness": [["harness", "model"]]}}
```

`rules.py plan-scenes` fails:

- a thing with a cast id that differs from the cast in `component` or `at`, or in `label` unless it is
  the cast's `general_label` (the same part under the wider name its sources use);
- a thing another lesson also uses that is not in the cast;
- a copy of a cast part: a lesson-only thing with the component of a cast thing the lesson leaves out (a
  second "Agent" beside the cast's "Agent harness", a new "Instructions" beside the cast's CLAUDE.md),
  whatever its label. Use the cast's part, under its `general_label` when the sources speak of the kind;
- a course line (`lines`) whose two ends the lesson shows and does not draw, or draws in another style.
  `unlinked` does not excuse it.

`kept` and `kept_lines` entries are written only by `teach.py cast --from-lessons` and
`--lines-from-lessons`, for a lesson whose scene form passed before the cast (or its lines) existed; they
hold for that lesson only. `teach.py cast <course>` checks the file, lists how every lesson matches it,
and says when the cast's spread leaves a lesson no room for its own parts.

## The picture rules (`rules.py plan-scenes`)

| Rule | Why |
|---|---|
| A part stays on screen from the step it arrives in to the last (dim it when unused) | the picture never jumps |
| The lesson draws at least one line, or the plan says why not in `unlinked`; a plan-level `unlinked` never stands beside a line | parts do not float unconnected |
| A step with two or more lit parts (`active`, `ok`, `error`) has a line among its parts, or says why not in its `unlinked` | what works together is shown joined |
| At most 2 notes a step, each at most 2 lines and 10 words | a note points; the card and the voice say the sentence |
| Advisory: a lesson with lines and no packet | where a cited sentence says something travels, send it |
| Advisory: a lesson-only part with no line to any part | a part the lesson adds usually works with one already there |
| Advisory: a course lesson with no beats | its page is voiced; beats make the picture follow the voice |
| Advisory: a step whose parts spread more than about 18 grid units left to right (x - y) or 30 top to bottom (x + y) | the build's 9 px label check will likely fail |

A line is lesson-wide in the engine: it shows in every step where both its ends are on screen, also
before the step whose `connections` lists it.

Everything the pilot builder chose (packet label "player's message", table values such as
"a container", rail labels, tags) now lives in the scene plan, where the scene gate sees it.

## Beats: the picture follows the voice

A step may carry `beats`: each holds back one thing the step already shows until the sentence that
says it begins (the engine's "Beats" in `references/lesson-format.md`). Without beats a step shows
everything when it starts, as before.

```json
"beats": [{"sentence": 1, "action": "send", "target": "program>agent", "label": "run_sync()"},
          {"sentence": 2, "action": "send", "target": "agent>model", "label": "prompts + user message"},
          {"sentence": 3, "action": "reveal", "target": "messages", "label": "Messages"}],
"still": false
```

| Field | Meaning |
|---|---|
| `sentence` | the body sentence of the step card it lands on, counted from 1; the title and the background line are not counted (`page_voice.body_sentences`) |
| `action` | `focus` (a part the step lights: status `active`, or its `focus`), `reveal` (a part the step adds: on screen in this step and not in the step before), `send` (one of the step's packets travels, once), `note` (one of the step's notes appears), `state` (a part's status ok, error or dim, or its count, changes) |
| `target` | a thing id; for `send`, `from>to` |
| `label` | optional; to say which note or packet the beat means when there are several: the note's whole `text` or the packet's `label`, the same words (a two-line note's label is both lines; the line break may stay or be a space). For `state`, the new status (`ok`, `error`, `dim`). Never new words |
| `still` (step) | `true` marks the lesson's one deliberately still step (a recap); it has no beats |

`scene_to_lesson.py` writes them as the engine's beats (`{sentence, action, node | note | flow}`) and
refuses a beat that names a sentence the card does not have, a thing that is not in the plan or not on
screen in the step, something the step does not show (a reveal of a part already there, a focus on a
part the step does not light, a note or packet the step does not have), the same thing twice, beats out
of sentence order, or a label whose words are not in the script or the scene plan (the beat's own label
does not count as a source). The calm rules (one beat a sentence, at most 4 a step, 2.5 s apart, a
change after every step's first second, one still step at most) are in `rules.py plan-scenes`. A
packet a beat sends is backed by its sentence's step citations, as every packet is (form `scene`, S3
and S5).

## The kit look

A kit plan names kit component ids in `component` (from the engine's `kit.js`; the classic `tray`
is still allowed), and every connection needs a kit `style` (`call-and-reply`, `external-call`, ...).
Kit components have a fixed size, so `shape` is refused on them; `queues` is refused. The kit's own
lanes and trays that count (those with a `count` in the kit, such as `message-history` and
`retry-budget`) take `steps[].counts` and, for a total, `steps[].of` (`null` drops it); both carry
forward, and a count past its total is refused. A count is a fact like any other: cite it in
`pictured_facts`. Packet kinds use kit names (`request`, `response`, `event`, `failure`, `batch`).

## Code steps (kit look)

A step may show code in place of the diagram: `steps[].code_scene: {file, lines, mark, console: {run: [...]}}`
becomes the page's `scene: {kind: 'code', ...}` (lesson-format.md, "Code steps"), and `steps[].transition`
(`fade`, the default, or `cut`) its `transition`. A code step leaves the diagram as the step before left it:
leave out `on_screen` (or repeat the step before's), and it has no connections, focus, notes, status, packets,
counts or beats. The file name, the lines and what is typed at the prompt are on-screen words like any
other, checked verbatim against the plan. The console's output is never in the plan: the engine's
`code_runs.py` runs the code and writes it to `code-runs.js` beside the page.

## Timeline and screen steps (kit look)

The same way, `steps[].timeline_scene: {lanes, until, unit, bars, dots, stop, history}` becomes
`scene: {kind: 'timeline', ...}` and `steps[].screen_scene: {device, title, rows, active, button, tap,
state, address}` becomes `scene: {kind: 'screen', ...}` (lesson-format.md, "Timeline steps" and "Screen
steps"). A step shows one scene, and like a code step it leaves the diagram as it was. Lane names,
bar labels and notes, the stop label, history rows, and the screen's title, button and address are
on-screen words, checked verbatim against the plan. The engine's build check checks what is inside.

`steps[].transition` may also be `{"zoom": "<thing>"}` between a diagram step and a screen step next to
it: on the screen step it zooms into the thing, on the diagram step after a screen step it zooms back
out. The thing is a `mobile-app` (a `phone` screen) or a `browser` (a `browser` screen), on screen in the
diagram step.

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
