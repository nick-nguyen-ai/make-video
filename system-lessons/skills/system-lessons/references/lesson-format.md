# lesson.js format

`lesson.js` sets `window.LESSON`. It is plain JavaScript (no build step), so you can use
`seq()` and template strings. Body text is trusted HTML: `<p>`, `<b>`, `<code>`.

```js
(function () {
  const seq = window.Lessons.seq;
  window.LESSON = {
    title: 'Life of an Order',                 // page heading and <title> (the built file is named after the folder)
    eyebrow: 'Checkout platform · Lesson 1',   // small caps line in the top bar
    summary: 'One sentence: what the reader will understand by the end.',
    minutes: 8, level: 'Onboarding',           // shown as chips; both optional
    theme: 'paper',                            // optional: 'paper' (default), 'coral', 'player' or 'kit', see Looks
    view: 'flat',                              // optional, kit look only: draw the parts face-on, see The flat view

    nodes: { /* id: { kind, x, y, label, ...shape overrides } */ },
    links: [ /* { from, to, style } */ ],
    metrics: [ /* { id, label, unit } */ ],
    table: { title: 'Steps taken' },           // optional: show the metrics as a table beside the diagram
    code: { title: 'Pseudocode', lines: [] },  // optional: a code panel; steps light lines of it
    changes: false,                            // optional: no automatic "What changed" list
    learn: [ /* { text, step } */ ],
    legend: [ /* optional: { kind, label } to rename the packet legend */ ],
    routing: 'grid',                           // optional: 'grid' (default) or 'straight', see Links
    steps: [ /* see below */ ],
  };
})();
```

## Looks

`theme` picks how the whole page is dressed. The lesson's content does not change.

| theme | looks like | made for |
|---|---|---|
| `paper` (default) | warm paper, one monospaced face, ink outlines, paper tags with a hard shadow, green accent | system diagrams: services, queues, packets |
| `coral` | cream page, a sans face (Inter), soft cards, one coral accent, ink tags with light text | algorithm and data lessons: trays, cubes, a code panel, a facts table |
| `player` | steps left, diagram centre, explanation right; white, grey, yellow and black; system fonts; light only | lessons delivered inside the organisation (classic node kinds) |
| `kit` | the `player` page drawn with the design-system kit: its 156 components, glyphs, line styles, colours and embedded fonts; light and dark, following the viewer's system until they pick one with the theme button | lessons built from the design system |

The first three looks work with every node kind in the table below. When the user points at a
reference site, pick the look that matches it, and say so if neither does.

### The kit look (`theme: 'kit'`)

A kit lesson names nodes by **kit component id** (`agent`, `language-model`, `tool`, `vector-store`,
`your-program`, `model-server` and so on: `id` in the kit's `components.json`), not by the classic
kinds below. `python <skill>/scripts/kit_parts.py [words]` lists them, with what each is for
(`kit_parts.py phone`, `kit_parts.py retry`). The node's `label` is the name on the page and may
differ from the part's name: `{ kind: 'tool', label: 'search rooms' }`. Each draws with the kit's own base shape, glyph and fill, at a fixed size (a 2 x 2 cell
footprint), so `hx`, `hy`, `h`, `cols`, `rows` and `queues` do not apply. Every link names its
**kit connection** in `style` (`call-and-reply`, `one-way-message`, `external-call`, `stream-flow`,
`conditional-route`, `blocked-route`, `ghost-link`, `depends-on`, `copy`); the line pattern and
arrows come from the kit. Packets may use the kit names `request`, `response`, `event`, `failure`,
`batch`, and must be ones the connection carries (the check warns otherwise).

**Counts on kit lanes and trays.** The kit's lanes and trays that count (`queue`, `message-history`,
`retry-budget`, `context-window`, `token-budget`, `stream` and the rest with a `count` in
`components.json`) show a number the same way steps set everything else:

```js
budget: { kind: 'retry-budget', x: 0, y: 6, label: 'Retries', of: 3 },   // optional count and of on the node
// in a step: both carry forward, like metrics
counts: { budget: 2 },      // how many are used or held
of: { budget: 3 },          // optional total; of: { budget: null } drops it again
```

- 1 to 8 (count and total): slots on the part, filled for each one used, dashed for each one still
  free (only when there is a total), front row first, four to a row; the glyph moves to the far end.
- Above 8, and 0 with no total: no slots; the name tag carries the number in a black chip (`Jobs 50`,
  `Retries 0`, or `Window 12/50` and `Window 0/50` with a total). The part then shows none of the
  things its drawing holds when it does not count (the cubes on a tray, the lines on a lane), so
  0/50 reads as empty. The tag keeps the room of its widest number in any step, so it never moves.
- A count that changes between steps fills or empties its slots one after another.
- Only kit lanes and trays count: the check fails on `count`, `counts` or `of` for any other kit
  part, and on a count past its total.

**Depends on and copy.** `depends-on` points from the part that needs to the part it needs (ticks
along the line, an open arrow head at the needed part). Nothing travels on it: the check fails on a
packet between its two ends. When the needed part (`to`) has status `error`, the line turns red with
the kit's cross; give the part that needs it `error` too (the check warns). `copy` points from the
source to the copy (a chevron every 28 px, one arrow head); a `batch` rides it for a scheduled copy,
`event`s for change-by-change replication.

Lessons written before the kit could count borrowed the classic `tray` (with `cols`, `rows` and
`counts`), dressed in the kit's colours. That still works, but a new kit lesson counts with the
kit's own lanes and trays. No other classic kind is allowed.

The kit is imported, never hand-copied: `python scripts/import_kit.py <kit-dir>` writes
`template/engine/kit.js`, `template/kit.css` and `scripts/kit_parts.json` (all generated: the kit's drawings, tokens, fonts,
and the rules that dress the engine's names, notes, lines and packets, which the narrated video
shares), then `new_lesson.py <lesson> --force` refreshes a lesson. Pick components with the ranking
in the teaching repo, not from memory.

### The flat view (`view: 'flat'`, kit look only)

The same kit parts drawn front-on, for films and pictures where 3D is too much. The check fails on
`view: 'flat'` with any other look. What changes:

- **The grid.** `x` runs to the right and `y` down the screen; one cell is 48 px. A block is about
  2 cells wide and 1 high, so parts 5 to 6 cells apart leave room for a line, its packet label
  and the names. Every part keeps its kit size; only the drawing is front-on, with an 8 px side band
  under each solid part as the only depth.
- **States** are drawn as the kit draws them: `active` a yellow pad under the part, `ok` a green
  tick on its upper right corner, `error` the part grey with a red cross where its glyph was, `dim`
  ghost greys. A fully yellow part still means "outside our control".
- **Names** are plain bold text under the part (no tag), on a side no link leaves from. A plain note
  is a white box with an ink line.
- **Lines** turn two corners, half way between their ends, and leave along the axis where the ends
  are further apart (`bend: 'x'` or `'y'` chooses; `'none'` is straight). Links that leave the same
  side of a part are spread along that side.
- **Regions.** A part on the kit's area base (`boundary-area`, `region`, `subnet`, `cluster`, `pod`
  and the rest) is a region drawn round the parts it holds, with their names and notes, its name
  in a tab on its upper left corner. It takes `holds` instead of `x` and `y`, and has no links,
  packets, notes or status:

  ```js
  ours: { kind: 'boundary-area', label: 'our system', holds: ['agent', 'model', 'search', 'book'] },
  ```

  The camera frames the parts, not the region's empty room.
- There is no floor grid, and the classic `tray` cannot be borrowed (count with kit lanes and trays).

The overlap audit, `line_checks.mjs` and the video all use the same flat geometry. Lessons without
`view` are drawn isometric, as before.

## Nodes

| kind | looks like | use for |
|---|---|---|
| `client` | laptop | browser, mobile app, CLI |
| `person` | standing figure | one human actor (customer, on-call engineer) |
| `crowd` | several figures on a slab | many users at once (set `count`, 1 to 9) |
| `service` | blue block, server icon | API, gateway, backend service |
| `worker` | green block, gear icon | consumers, cron jobs, background workers |
| `external` | sand block, dashed outline, cloud icon | third parties (payment provider, email API, partner) |
| `cache` | low orange block, bolt icon | Redis, CDN edge, in-memory cache |
| `db` | violet cylinder | databases, object stores |
| `queue` | dashed lane on the floor, waiting messages as dots | Kafka topic, SQS, Pub/Sub, job queue |
| `dlq` | short red lane | dead-letter queues, quarantine |
| `tray` | dark slab, name slanted on its left face, striped right face, small cubes standing on top | a count you can see: steps of work, items in a batch, rows scanned |
| `cube` | one cube with its value on the left face | an array item, a tree or graph node |

Every block is a rounded shape with an ink outline, an icon on its top and its name on its front.

Overrides (rarely needed):
- `color`: `blue`, `green`, `sand`, `orange`, `violet`, `pink`, `grey`, `red` (two services that must
  be told apart, a person in another colour).
- `icon`: `server`, `gear`, `cloud`, `bolt`, `db`, `globe`, `lock`, `mail`, `code`, `box`, or `none`.
- shape: `hx`, `hy` (half width along x / y), `h` (height), `r` (cylinder radius), `top` (the
  node's visual top). A queue lane is turned along the flow with `hx: 3, hy: 0.62`.

### Trays: counts you can see

A tray carries one small cube per thing counted. `cols` and `rows` set how many cells it has (and
so how large it is: about 0.7 units per cell plus a margin); `count` says how many cells hold a
cube (default: all); `h` is how tall the slab is. A step can change the number with
`counts: { trayId: 5 }`, which carries forward like metrics.

```js
quad: { kind: 'tray', label: 'O(n²)', cols: 8, rows: 8, x: -3.1, y: -8, h: 3.3 },
```

- **A tray cannot change size.** To show something growing, declare one tray per size
  (`lin2`, `lin4`, `lin8`), and have the step `remove` one and `add` the next. Two nodes may
  stand on the same ground as long as no step shows both.
- `window.Lessons.traySize(cols, rows)` returns a tray's half width and depth (`{ hx, hy }`), so
  a lesson can line trays up without repeating the numbers.
- **Stairs.** Several trays read best as stairs: line up their **right** ends (same `x + hx`),
  put each one in front of the last (`y` larger by both half depths plus a gap of 0.6), and make
  each about 0.9 lower than the one behind. The strip of the left face that stays in view above
  the tray in front is where the name is written, and the row of right ends stays free for notes.
- A note on a tray hangs off a corner: `side: 'right'` (the default) puts it just below the right
  corner, `'above'` over the back corner, `'left'` and `'below'` likewise. Notes of trays in
  stairs then form a neat diagonal of their own.
- Status on a tray or cube: `active` colours its cubes, `dim` turns it into a pale ghost (still
  solid, so nothing shows through). Neither gets the floor highlight other kinds get.
- Give notes `tone: 'quiet'` on the trays you dim, and `tone: 'accent'` on the one in focus.

`examples/big-o/lesson.js` is a full lesson built this way.

### Names

A node's `label` is its name, and **the name is written on the node itself**: on the front of a
block or cylinder (under the icon), along the lane of a queue, in capitals, and slanted along the
left face of a tray or cube. It can then never
cover a neighbour. Keep names to one or two words of up to about 10 characters each
(`GitHub Actions`, `Orders DB`, `Payment worker`).

A queue's lane also shows how many messages wait, when there is room (`EXPORT QUEUE · 1,200`):
make the lane long enough for the text (about 0.21 units per character).

A name that does not fit on its node, and every laptop, person and crowd, gets a small tag beside
the node instead; the layout tries above, below, right, then left and takes the first spot that
touches nothing. `labelAt: 'face' | 'above' | 'below' | 'left' | 'right'` forces one (the check
tells you if a forced spot overlaps).

### Placing nodes

The grid is isometric: **+x runs to the lower right, +y to the lower left**, one unit = one grid cell.
Where a node lands on screen, in px before zoom:

```
screen x = (x - y) * 29.4        screen y = (x + y) * 17 - z * 34
```

It is often easiest to sketch the layout in screen space first (who sits left/right, above/below)
and convert back: `x = (sx / 29.4 + sy / 17) / 2`, `y = (sy / 17 - sx / 29.4) / 2`.

Patterns that work:

**Put linked nodes on a shared grid line.** A link between two nodes with the same `x` or the same
`y` is one straight line along the grid. Any other pair gets a path with one corner (see Links).
Lessons look tidiest when most links are straight and the rest turn once.

**Give every labelled hop room.** A packet label is a tag beside the middle of its path. It needs
about **2.7 units of visible path** between the two node edges (so centres about 5 units apart for
two blocks), and parallel paths with a label between them want **3.4 units** between them. Notes sit
beside their node, so a node that carries notes wants a free side. When the check reports an
overlap, or warns that a label only fits far from its path, the usual fix is more room, a shorter
label, or the label on another hop of the same step.

**Stay compact.** The frame is about 912 x 560 px and text is drawn at 11 px times the zoom, so a
lesson whose whole scene is near that size (and that shape, about 1.6 : 1) reads best. A long thin
diagonal wastes the frame: fold it, for example with the consumers in front of the queue instead of
further along the flow. On a phone the frame is about 340 px wide: a step up to about 620 px wide
(drawing px) shows whole with text at 6 px or more; a wider one shows its focus and crops the rest.

- **Pipeline** (each hop hands off to the next): main flow along **+x**, about 5 units apart, same
  `y`. On screen this runs diagonally down to the right.
- **Queue and consumers**: turn the lane along the flow (`hx: 3.6, hy: 0.62`), line the workers up
  in a row parallel to it (same `y`, `x` inside the lane's span, 3.2+ units apart), and put what
  they all write to behind the row. Each worker then gets one straight arrow from the lane, and
  labels go on the outer arrows.
- **Fan-out** (one sender, several receivers): give each receiver its own grid line from the
  sender, or accept one shared trunk with a corner per receiver.
- **Three parties** (a protocol where A talks to B and to C, like OAuth): put them on an L, not a
  line, so the A-C path does not pass through B.
- Data stores sit "in front" of their owner: same `x`, `y + 5`.
- External systems go at the far end of the flow, with extra space before them.
- People stand in front of the client they use (same `x`, `y + 2.6`).

## Links

`{ from, to, style, bend, arrows }`. A link shows once both ends are on screen. Links are scenery:
packets don't need a link to travel, but readers expect one, and a packet between two nodes always
follows the same path as their link.

- `style`: `sync` (solid, default), `async` (dashed), `external` (dash-dot), `dead` (red dashed).
- **Paths follow the grid.** Two nodes on one grid line are joined straight. Otherwise the path
  turns one corner: the engine takes the corner that passes fewer other nodes, then the one nearer
  the viewer. `bend: 'x'` leaves `from` along x first, `bend: 'y'` along y first, `bend: 'none'`
  cuts straight across. `routing: 'straight'` on the lesson makes every link cut straight across.
- `arrows`: `both`, `end`, `none` or `open-end` (an open head, as on a dependency). Default: both ends
  for `sync` and `external` (a call and its reply), the `to` end for `async` and `dead`; a kit
  connection's own arrows in a kit lesson.

Links that carry a packet in the current step are drawn in full ink; the others are faded.

## Metrics

`metrics: [{ id: 'wait', label: 'Customer waits', unit: 'ms' }]`. Steps set values with
`metrics: { wait: 31 }`. Values **carry forward** to later steps until changed. Unset shows a dash.
Pick 3-5 numbers the story actually changes (latency, retries, counts, cost, queue depth).
Values can be text too (`'2 / 2'`, `'v1.4.2'`, `'1m 05s'`). Keep labels to **17 characters** or
fewer; longer ones are cut off on phones (the check warns).

`sub` adds a quiet word after the label (`{ id: 'lin', label: 'O(n)', sub: 'linear' }`).

### As a table

With `table: { title: 'Steps taken' }` the metrics are not chips above the diagram but rows of a
table in the side column: label, `sub`, value. A step lights a row with `row: 'lin'` (or a list of
ids) and can set the line under the table with `tableNote: 'Steps for a list of 8 accounts.'`,
which stays until a later step replaces it. Use the table when the numbers are the point of the
lesson and the reader compares them row against row.

## Code panel

`code: { title: 'Pseudocode', lines: ['total(accounts):', '    for each account:', ...] }` adds a
dark code panel under the step card. Lines are numbered from 1; leading spaces indent; text after
`//` is shown as a comment; `for each`, `for`, `while`, `repeat`, `if`, `else`, `return` and
`function` are coloured (`keywords: [...]` replaces that list). Keep lines to 38 characters.

A step lights the lines it is about with `code: [8, 9, 10]`. The other lines fade and the panel
scrolls the lit lines into view. A step without `code` shows every line the same.

## Code steps (kit look): real code in place of the diagram

A step may show code instead of the diagram: an editor and, optionally, a console with the program's
real output, drawn as the plan/15 reference sheet draws them (keywords and decorators bold, strings
green, line numbers dim, the marked line a yellow tint with a yellow bar; JetBrains Mono 34 px in a
1920 x 1080 film, scaled to fit on the page). It is a **scene part** of the engine, not a kit
component.

```js
{
  title: 'Every call is logged',
  body: '<p>Call <code>greet</code> again. It prints the line first.</p>',
  transition: 'cut',                       // optional: 'fade' (default) or 'cut', between code and diagram
  scene: {
    kind: 'code',
    file: 'greet.py',                      // the name in the editor's title bar
    lines: ['@log', 'def greet(name):', '    return f"Hello, {name}!"'],
    mark: 1,                               // optional: the line being explained (1-based)
    console: { run: ['greet("Ana")'] },    // optional: typed at >>>; the output comes from running it
  },
}
```

- **For** engineers: a film or page that shows the real code. **Not for** pseudocode beside a
  diagram (use the code panel) or a film for leaders (show the picture without the code).
- **It changes nothing of the diagram.** No `add`, `remove`, `status`, `notes`, `flows`, counts or
  `beats`; the next diagram step comes back as the one before left it.
- **The console is never typed by hand.** `python <skill>/scripts/code_runs.py <lesson-dir>` writes
  the program (`lines`) to a file named `file` in a fresh temporary folder, runs it with the local
  Python (isolated, network blocked, 10 s timeout), evaluates each `run` line as the `>>>` prompt
  does (a value shows as its repr, so a string comes back in quotes), and writes what it printed to
  `code-runs.js` beside `lesson.js`. Each program runs twice: output that differs (a time, a random
  number, set order) fails, as does a program that raises. Python only (`file` ends in `.py`).
  A `run` line may be one line of a compound statement, as typed at the prompt
  (`with Tag(): print("block")`, `for x in xs: print(x)`).
- **Showing an error.** A program or `run` line that raises is rejected: the film shows one real run,
  and a traceback is not one. Catch it and print what happened (`except ZeroDivisionError as e:` then
  `print("error:", e)`), or show the outcome in a `run` line (`f.closed` after the failing block).
- **Size and place.** The editor grows to its longest line, up to the frame's width less its margins:
  **76 characters** at 34 px; 9 lines. The console sits beside the editor while both fit, else below
  it; the two are centred in the frame as one group. Code steps of the same file in a row share one
  place: the editor as wide and tall as the widest and longest of them, with the console's room kept
  where any of them has one, so a cut or fade between them moves nothing. Code is drawn without ligatures (`==` is two
  characters, as typed).
- **Timing in a film**: by default the new lines arrive one by one over the narration and the console
  rows on the last phrase (`references/video.md`, "A code step").
- **The checks.** `build.py --check-only` fails when `code-runs.js` is missing or stale (the code or
  the input changed since it ran: run `code_runs.py` again), and runs the **scene check**: every
  line fits the editor (`line 3 is 81 characters; the editor holds 76 ...: split the line`), every
  console row fits the console, the two do not overlap, and the `mark` is on a line with code
  (never a blank one). `code_runs.py <lesson-dir> --check` runs every program again and fails
  if the file no longer holds its output.

## Timeline steps (kit look): one story on a time axis

A step may show a timeline instead of the diagram, drawn as the reference sheet's section F: named
lanes on a time axis, bars for work, event dots, a stop, and a history log. All text is 28 px in a
1920 x 1080 film. **One story per picture**: "a worker stops and another replays the history" is one
picture; a retry with backoff is another. Event names are the source's own, shortened, never made up.

```js
scene: {
  kind: 'timeline',
  until: 10, unit: 's',                    // optional: the axis runs 0..until (default: the last time)
  lanes: [{ id: 'wf', label: 'Workflow' }, { id: 'a', label: 'Worker A' }, { id: 'b', label: 'Worker B' }],
  dots: [{ lane: 'wf', at: 0.1 }, { lane: 'wf', at: 2.6 }],          // optional: events, on a lane of their own
  bars: [
    { lane: 'a', from: 0.6, to: 2.6, label: 'charge', state: 'done' },     // a green tick
    { lane: 'a', from: 2.9, to: 4.6, label: 'email', state: 'stopped' },   // ends where its lane stops
    { lane: 'b', from: 6.2, to: 7.9, label: 'replay', state: 'replay',     // a ghost
      note: 'Worker B reads the history' },                                 // a dashed arrow from the event lane
    { lane: 'b', from: 8.1, to: 9.9, label: 'email', state: 'running' },   // the yellow pad of "now"
  ],
  stop: { lane: 'a', at: 4.6, label: 'stops' },     // optional: a red cut, the lane grey after it
  history: { title: 'history', rows: [{ text: 'ActivityTaskScheduled', of: 'charge' }] },  // optional; the newest row is marked
}
```

- **For** durable work over time: workers, retries, schedules, a sequence of events. **Not for** a
  request path (use the diagram) or two stories at once.
- **The scene check** (`build.py --check-only` and the film's `build.mjs`): every bar holds its label
  with room on both sides, bars on a lane never touch, nothing overlaps (names, times, labels, the
  stop, the note, dots), the lanes leave room for the axis, everything fits under the title. A
  failure names the fix: `the bar "replay" on Worker B is 102 px wide; its label needs 110 px at
  28 px: make it longer (from, to) or the label shorter`.
- A timer ring and backoff dots are not drawn yet (each is its own picture; see plan/15).

## Screen steps (kit look): a phone or browser up close

A step may show a device's screen instead of the diagram, drawn as the reference sheet's section G:
a plain phone or browser frame, no real product drawn. Text is 34 to 46 px in a film, so keep the
words short:

| Text | Fits about |
|---|---|
| phone `title` (42 px) | 13 characters: `Book a room` fits, `Check your email` does not |
| browser `title` (46 px) | 48 characters |
| `button` (34 px) | 10 characters beside a tap, 12 without |
| browser `address` (30 px) | 48 characters |

```js
scene: {
  kind: 'screen',
  device: 'phone',                         // or 'browser'
  title: 'Book a room',                    // the words at the top of the screen
  rows: 3,                                 // optional: grey placeholder rows
  active: 2,                               // optional: the one row in yellow ("now")
  button: 'Ask', tap: true,                // optional: a yellow button, and a tap on it
  state: 'done',                           // optional: 'loading' (a spinner), 'done' (a tick), 'error' (a cross)
  address: 'rooms / booking',              // browser only: the address bar
}
```

- **For** user journeys, and the start and end of a flow that begins on a device. **Not for** a real
  product's screen (draw no logos or brand colours).
- **The scene check**: the title fits the screen, the button's words fit beside the tap (the message
  says how many characters fit), rows, the button and the state never overlap (`row 3 and the done
  mark overlap: show fewer rows`).

**Zoom into a part.** `transition: { zoom: '<part id>' }` on a screen step that follows a diagram step
zooms the camera into that part and the screen takes over the frame; on a diagram step that follows
a screen step it zooms back out. The part is a `mobile-app` (for `device: 'phone'`) or a `browser`
(for `device: 'browser'`): the only kit devices with a screen to zoom into (`python
<skill>/scripts/kit_parts.py device` lists every device part; the others, such as `command-line` or
`dashboard`, are drawn but not zoomed into). It must be on screen in the diagram step: in that step's
`add`, or added by an earlier step and not removed; `build.py --check-only` names the step when it is
not. Only a film draws the zoom. The page shows no zoom: it fades from the diagram to the screen (or
back) as between any two steps.

## "You'll learn"

`learn: [{ text: 'Why the customer only waits for the fast part', step: 4 }]`. The item is ticked
once the reader reaches that step (1-based) and is clickable to jump there. `text` is trusted HTML
like `body`, so `<code>` works.

## Steps

```js
{
  title: 'Answer right away: 202 Accepted',  // card heading
  short: 'Respond fast',                     // rail and "Next: ..." button label (keep under ~18 chars)
  tag: 'Key idea',                           // chip: Problem, How it works, Technique, Concept, Failure, Fix, Recap...
  tone: 'event',                             // optional chip color override: plain | accent | bad | ok | event
  add: ['bus'],                              // nodes that appear at this step (cumulative)
  remove: [],                                // nodes that leave (cumulative)
  body: `<p>...</p><p>...</p>`,              // 2 short paragraphs, ~70 words total (a <p class="background"> paragraph is not counted)
  key: { label: 'Key idea', text: '...' },   // optional highlighted box; one sentence
  changed: ['Uploads x10', '...'],           // optional: replaces the automatic "What changed" list
  counts: { lin: 5 },                        // cubes on a tray, or a kit lane's or tray's count; carries forward
  of: { budget: 3 },                         // kit lanes and trays: the total a count is out of; carries forward
  code: [8, 9, 10],                          // lines of the code panel this step is about
  row: 'lin',                                // the row of the metrics table this step is about
  tableNote: 'Steps for 8 accounts.',        // the line under the table; carries forward
  status: { browser: 'ok', orders: 'active', email: 'dim' },  // this step only
  metrics: { wait: 31 },                     // cumulative
  queues: { bus: 1 },                        // messages drawn on a queue/dlq node; cumulative
  notes: [{ node: 'browser', text: 'line one\nline two', tone: 'ok' }],  // this step only
  flows: seq( ... ),                         // packets for this step; loop until the next step
  beats: [{ sentence: 2, action: 'reveal', node: 'bus' }],  // optional: changes timed to the card's sentences
  scene: { kind: 'code', file, lines, mark, console },  // optional, kit look: code, a timeline or a screen in place
                                             // of the diagram ("Code steps", "Timeline steps", "Screen steps")
  transition: 'cut',                         // optional: 'fade' (default), 'cut', or { zoom: 'phone' } into or out of a screen
}
```

`queues`: the lane shows one dot per waiting message until the row is full (a default lane holds
7, a longer lane more). The number itself is written after the lane's name when there is room, so
`queues: { bus: 1200 }` shows a full row and `BUS · 1,200`.

"What changed" (under the key idea) is filled in for you: the nodes the step adds or removes and
every metric it changes, as `Jobs waiting: 1,200 -> 400`. Write `changed` only to say it better.

`status` values: `active` (a green pad lights up under the node: the thing doing the work now),
`ok` (green check badge; on a kit part it stands beside the part's upper right, the same distance
from every base, and notes and labels keep off it), `error` (the block turns grey with a red cross in place of its icon),
`dim` (faded: on screen but not part of this step). The pad of an active node reaches 0.3 units
past its footprint and labels keep clear of it.

`notes`: leave `side` out and the layout puts the note on the first free side of its node (right,
left, above, below), clear of every node, name, other note and packet label. Its leader never runs
through a name tag or another note: a note above or below a node whose tag sits on that side hangs
beside the tag, its leader passing the tag on the left or right. Name a `side` only when
you want a particular one; the check fails if that spot overlaps. `dx` / `dy` nudge a note by that
many px. `tone` is `plain`, `ok`, `bad`, `event` or `accent`. Keep notes to 1-3 lines (4 for a
short list).

Tag colors come from the tag text when `tone` is not set: problem / failure → red, fix / technique /
how → blue, key / idea / concept → amber, recap / summary → green.

## Beats (optional): the picture follows the voice

Without `beats` a step shows everything it adds when it starts, as before. With them, the step's
fields still describe its **final picture**, and each beat holds back one thing of that picture until
the sentence it belongs to begins. One clear change per idea, when the voice says it.

```js
beats: [
  { sentence: 1, action: 'focus', node: 'program' },   // the part's status (active) lights up
  { sentence: 2, action: 'reveal', node: 'model' },    // a part the step adds appears (with its links and notes)
  { sentence: 3, action: 'note', note: 0 },            // the step's note number 0 appears
  { sentence: 3, action: 'send', flow: 1 },            // the step's packet number 1 travels, once, and rests
  { sentence: 4, action: 'state', node: 'tests' },     // the part's status (ok, error, dim) or count changes
]
```

- `sentence` counts the body sentences of the card from 1 (not the title, not a background
  paragraph), split after `.`, `!` or `?` followed by a space and a capital, a quote or a code mark,
  so `result.output` never splits (`Lessons.bodySentences`). Beats go in sentence order.
- A beat only holds back what the step already shows: `reveal` a node in `add`, `focus` a node whose
  `status` is `active`, `state` a node with a `status`, `counts` or `of`, `note` and `send` by index
  into `notes` and `flows`. A packet a beat sends travels once when its beat lands; the step's
  other packets loop as before. The build check refuses a beat that holds back nothing, names a
  sentence the card does not have, or holds the same thing twice.
- **Timing.** With the voice on, a beat lands when the step's sound reaches the start of its
  sentence (`audio.currentTime` against `sentences` in `voice/voice.json`), checked every frame, so
  Pause holds beats and voice together. With the voice off (or a browser that refuses to play it),
  beats land at reading pace: 0.8 s, then 0.3 s per word of the title and the sentences before
  (`Lessons.readTimes`). Play all stays on a step until its voice ends, and at least until its last
  beat has had 3 s on screen.
- **Opening and final picture.** Arriving at a step (Next, Back, the rail, a link, Play all) starts it
  from its **opening picture**: the final picture without what its beats hold back. Its **final
  picture** is what the step's fields say; it is what the next step builds on, so leaving a step early
  loses nothing. To see a step's final picture at once: click the step on the rail again, or press
  End. Replay starts the step again from its opening picture, with its voice from the first word.
  Reduced motion and `snapshot.py` show the final picture. A page whose frames do not run (a hidden
  tab) holds its current picture; its beats land, in order, as soon as it is shown again.
- Layout and camera come from the final picture, so a beat never moves anything else: what it held
  appears in place. The overlap audit checks the final picture; every opening and in-between picture
  shows a part of it.
- `#step-3-beat-2` opens step 3 with its first 2 beats landed and holds it there (pictures:
  `snapshot.py --beats 3-2`). On the page, a part a beat holds carries `data-beat="k"` (a status:
  `data-beat-status="k"`, and `data-landed` once drawn in its new state), which the teaching
  plugin's sync check reads.

## Packets: `seq()`

`seq(...items)` lays packets out one after another and returns them with timing. The whole step
loops with a short pause at the end.

```js
flows: seq(
  { from: 'browser', to: 'gateway', label: 'POST /orders' },             // request (blue)
  { from: 'gateway', to: 'orders', label: 'POST /orders' },              // starts after the previous ends
  { from: 'orders', to: 'db', label: 'INSERT', dur: 1200 },              // slower hop
  { from: 'db', to: 'orders', kind: 'res', label: 'COMMIT' },            // response (green)
  { from: 'bus', to: 'payment', kind: 'event', label: 'OrderPlaced' },   // event (amber)
  { from: 'bus', to: 'email', kind: 'event', with: true },               // same moment as the previous item
  { from: 'psp', to: 'payment', kind: 'error', label: 'timeout' },       // failure (red), bursts on arrival
  { burst: 'inventory', kind: 'error' },                                 // a red burst on one node, no travel
  { burst: 'prod', kind: 'res' },                                        // a green burst: "this worked"
  { from: 'inventory', to: 'dlq', kind: 'dead', wait: 600 },             // extra pause before it
)
```

Requests and responses travel as dots, events and dead letters as small squares.

A packet's `label` is **not** carried by the moving packet. It is a fixed tag beside the middle of
the packet's path, with a short leader to the path; it lights up while its packet travels. The
layout picks the nearest free spot (either side of the path, then further out), so a label never
sits on a node. Two packets with the same label on the same hop share one tag. A label that only
fits far away, on a long leader, gets a warning: fix those too.

Item fields: `from`, `to`, `kind` (`req` default, `res`, `event`, `error`, `dead`), `label` (2-3
words, under ~24 chars), `dur` ms (default 1100; bursts 700), `wait` ms pause before it (default 140),
`with: true` to start together with the previous item. After an `error` or `dead` packet, `seq()`
leaves 450 ms more so its burst can play before the next item. A burst is a ring on the floor round
the part that widens and fades, under every part; a still frame (reduced motion) shows none.

For readers who turn on reduced motion (and in `snapshot.py` frames), nothing moves: every packet of
the step is drawn at once, spread along its path, and every label pill is lit. Look at those frames too.

Use speed to tell the story: fast hops for the cheap path, slow ones for the expensive call. A recap
step can replay the whole path at `dur: 450`.

## Voice (optional): a Voice button that reads each step aloud

A lesson can carry one recorded sound per step. The page then shows a **Voice** button in the dock,
after Play all, Replay and Pause. It is off until the reader turns it on (remembered in
localStorage), `aria-pressed` says its state, and it works from the keyboard like any button. While
it is on, arriving at a step plays that step's sound from the start, leaving the step stops it,
Pause holds it and Resume goes on, and turning it off stops it. Replay and the animation keep their
own timing; Play all waits after its usual dwell until the step's sound has finished, then moves on.
A lesson without voice has no button and no audio element, and builds exactly as before.

The voice is not part of `lesson.js`. It lives next to it:

```
voice/voice.json   {"steps": [{"step": 1, "file": "voice/step-01.mp3", "text": "...", "duration": 17.4, "sha256": "..."}]}
voice/voice.js     window.LESSON_VOICE = <the same JSON>;   (for the page opened from disk)
voice/step-01.mp3  one file per step; mono MP3 at about 48 kbps plays in every browser
```

`index.html` loads `voice/voice.js` before `engine/player.js`. `build.py` replaces that tag with an
inline script carrying every sound as a `data:` URI, so the single file and the `--fragment` play
offline; without `voice/voice.json` it drops the tag. Each step's sound reaches about 120 to 170 KB
of page (a lesson of 8 steps: about 1.3 MB more).

To make it: speak the step card's words (the title, then the body paragraphs; not the background
line or the key idea) with a local voice, never a cloud one. In the governed teaching plugin,
`page_voice.py make <lesson>` does all of it with the local Kokoro voice through the video
template's offline runner (`video/template/scripts/hf.mjs`), and `page_voice.py check <lesson>`
proves the spoken text equals the card word for word. By hand: write the files above with any local
TTS (see `video.md` for the voice set-up), then run `build.py`.

Bridges (optional, spoken only) make the voice flow from step to step. `voice/bridges.json` gives a
step a `before` line that recalls the previous step ("We just saw ...") and an `after` line that says
what the next step covers ("Next, we ..."); step 1 has no `before`, and the last step's `after` closes
the lesson ("That's the end of this lesson."). The card on screen does not change: the voice says
`before`, then the card word for word, then `after`, and each manifest entry keeps them apart:

```
voice/bridges.json {"steps": [{"step": 1, "after": "..."}, {"step": 2, "before": "...", "after": "..."}]}
voice/voice.json   {"steps": [{"step": 2, "before": "...", "card": "...", "after": "...", "text": "<before card after>", ...}]}
```

The engine plays one file per step. `page_voice.py` speaks each sentence on its own and records, per
step, `sentences`: `{part: before | title | body | after, n (body sentences, from 1), bridge (true on
before and after), text, start, end}` in seconds on the step's sound; `build.py` inlines them with the
sound, and beats follow them. Bridges never carry beats. In the governed teaching plugin,
`page_voice.py` checks every bridge line before it speaks: one sentence of at most 25 words, no
digits or number words (not even "one" or "first"), nothing code-shaped, no em dash, and every
capitalised or technical word found in the title or card of the step the line refers to (a closing
line may name nothing). A failing line is rewritten by hand; `check` also catches a bridges.json
edited after the voice was made.

## Common mistakes (`build.py --check-only` catches most)

The check fails on unknown node ids, kinds, statuses, sides, tones, packet kinds and misspelled step
fields, and on **every text overlap** in every step (names, notes and packet labels against nodes and
each other, and leaders that cross a name tag or another note; see `verification.md`). It warns about long bodies, notes, `short` labels, metric labels,
packet paths that cross an unrelated node and labels pushed far from their path. Treat warnings as
work to do: a finished lesson has none. It cannot judge whether a step is clear: that is what
`snapshot.py` and your eyes are for.

- A node used in `status`, `notes` or `flows` before any step `add`s it.
- Flows written as a plain array without `seq()`, so they have no timing.
- A metric set in a step but not declared in `metrics`.
- `learn[].step` counted from 0 (it is 1-based).
- Nodes packed 3 units apart: nowhere for labels and notes to go. Use about 5 between centres.
- Linked nodes that share no grid line, so every arrow turns a corner. Line them up.
- A label on the middle one of several parallel arrows. Put it on an outer one.
- Trays in stairs with less than 0.9 between their heights: the tray in front hides the name
  on the one behind, and the check says which.
- A lesson with a code panel, a table and a "You'll learn" list: the side column no longer fits
  one screen. Pick two. (In the player and kit looks the panels under the step card scroll on their
  own and follow the step's lit table row, so the card stays whole; a lit code line can still
  scroll out of view when the row needs the room.)
- Long node names (three words, 12+ characters a word): they fall off the node into a chip. Shorten.
- A `side` on every note out of habit: leave it out and let the layout choose.
