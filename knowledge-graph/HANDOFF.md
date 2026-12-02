# Live knowledge graph - handoff for the knowledge base session

Written 2026-11-30. This folder is a finished, working visual demo that runs on invented data. The next job is to
connect it to the real knowledge base. This file is everything a new session needs to do that; `PLAN.md` is the
build history and is only needed for the reasons behind a design choice.

## Prompt to paste into the other session

> I have copied a folder `knowledge-graph/` into this project. It is a working 3D "living knowledge graph" page
> built in another session, currently driven by mock data. Read `knowledge-graph/HANDOFF.md` first (it is the
> brief; do not start from the source code). Then read our knowledge base plan in this session. I want a plan,
> before any code, for how the graph should show our real knowledge base: what a dot is, what a link is, what
> counts as an update, and which of the page's features map to real things in our process. Use the "Questions
> this session must answer" section of the handoff as the agenda, tell me where the plan and the graph disagree,
> and propose the adapter described in "How to connect real data". Do not edit knowledge files; the graph is
> read-only on the knowledge base.

## What it is

One self-contained HTML page (`dist/knowledge-graph.html`, about 130 KB, no network, no libraries, opens from
disk) showing a knowledge base as a ball of about 1,250 glowing notes that you can rotate, zoom and click.

What the viewer sees:

- **An update arrives.** A message appears in the activity feed, a comet flies from that message into the ball
  and lands on a note, and a pulse runs outward from it link by link, lighting the related area. The camera
  turns to face it. Counters, the folder card and the log change at the same moment.
- **You can type an update.** The text is matched to the closest area, becomes a new note beside the note it
  relates to, and grows links to it and its three nearest notes.
- **A question is answered.** Lines grow from the answer to the three notes it was based on.
- **You can inspect a note.** Click a dot (or a feed message, or a log line): the camera zooms to it, its linked
  notes light up, and a detail panel shows title, folder, file, who saved it and when, a summary and its links.
- **Background life.** Every line in the live log is a visible event in the ball (a spark along a real link,
  a ping on the notes a search found). Six agents orbit the ball; the active ones show their name.

Published copy (shared by link, updates in place): https://claude.ai/artifact/Aj6RHjpBs1bDyeSeXze9WU
Screenshots: `preview/night.png`, `preview/day-reduced-motion.png`.

## Run, build, test

```
python build.py                 # inlines src/ into dist/knowledge-graph.html and dist/knowledge-graph-artifact.html
node --test tests/*.test.js     # 27 tests, Node built-in runner, no packages
python package.py               # packs this folder into ../knowledge-graph-handoff.zip
```

Needs Python 3 and Node 20 or later, nothing else. Open `dist/knowledge-graph.html` in a browser.
Useful address options: `?t=12.5` freeze at a time, `?seed=3` other mock data, `?theme=light` day look,
`?say=some text` open with that update typed, `#note-123` open on a note. In the console, `kg.renderAt(t)`,
`kg.update(text)`, `kg.select(id)`.

## Files

| File | Lines | Role | Changes for real data? |
|---|---|---|---|
| `src/mock.js` | 358 | Invented notes, links, agents, script; matches typed text to a note | **Replaced** by the adapter's output plus a small loader |
| `src/layout.js` | 209 | Geometry: projection, quaternions, links between neighbours, pulse paths (`buildRegion`) | Reused; `nearestLinks` not needed when links are real |
| `src/timeline.js` | 482 | Pure functions of time: event phases, counters, feed, log, labels, picking, note detail | Mostly reused; counters, log and feed read real events |
| `src/camera.js` | 183 | Automatic camera (spring toward each event), label sides | Unchanged |
| `src/draw-graph.js` | 393 | Canvas renderer: sprites, depth of field, pulses, growth, selection, agents, labels | Unchanged |
| `src/draw-signals.js` | 141 | Comet, impact, question lines on the overlay | Unchanged |
| `src/panels.js` | 158 | Header numbers, feed, folder cards, log, detail panel (HTML) | Small: card set, extra detail fields |
| `src/main.js` | 439 | Clock, render(t), mouse, zoom, selection, theme, typing | Small: loader, live event source |
| `src/tokens.css` | 88 | Every colour and font, night and day | Add a colour per real folder and agent |
| `src/page.html`, `src/page.css` | 194 | Page shell and panel styles | Names and captions |
| `src/prng.js` | 20 | Seeded random numbers | Unchanged |
| `build.py` | 60 | Inlines everything into one file | Add: embed `graph.json` |
| `tests/` | 342 | Data, timing, camera, labels, picking, growth, log | Keep; add adapter tests |

## The one design rule that must survive

**The picture is a function of time.** `render(t)` draws the whole page for any time `t` from the data and the
list of events; nothing is remembered between frames. That is why the page can be frozen, stepped, tested frame
by frame and recorded. Real data must arrive as *data plus timestamped events*, not as callbacks that mutate
state. A live change is appended to an event list with its time; it is never "applied".

## The data the page runs on

This is the contract. Today `generate(seed)` in `mock.js` returns it; an adapter must produce the same thing.

```js
data = {
  notes:     [ note ],          // index = note id
  positions: [ [x, y, z] ],     // same order; a point inside the unit ball (length <= 1)
  links:     Int32Array,        // flat pairs [a0, b0, a1, b1, ...], a < b, no duplicates
  adj:       [ [noteId] ],      // linked notes of each note (both directions)
  named:     [ noteId ],        // notes important enough to get a label and to be the centre of a pulse
  regions:   Map(noteId -> region),   // built by layout.buildRegion for every named note
  agents:    [ { id, name, orbit } ],
  script:    [ event ],         // the scripted loop (mock only)
  saves:     [ event ],         // script filtered to saves
  base:      { notes, links, noteRate, linkRate, day },   // header counters (mock only)
  perLoop:   { saves, links, folder },                     // (mock only)
  dust, seed
}

note = {
  id, folder,              // folder: index into FOLDERS (0..5), or 6 / 7 = unfiled (two greys)
  pos, size,               // size 2..7: drawn radius; bigger = more important
  title, file, summary,    // shown in the detail panel and in log lines
  named, label, feed, words,   // named notes only: graph label, feed sentence, keywords for matching typed text
  spare, bornT             // slots for notes created while the page is open
}

event (save) = { id, kind: 'save', t, agent, note, folder, linksAdded, grow: [noteId] }
event (ask)  = { id, kind: 'ask',  t, agent, question, answer, reads: [noteId, noteId, noteId] }
event (typed)= { id, kind: 'save', user: true, t, note (the new note), hub (the note it was filed beside),
                 folder, text, label, links: [noteId], linksAdded }

region = { center, radius, members, arrive, parent, parentArrive, links, grow }
// arrive[i]: when the pulse reaches member i (shortest path along links, scaled 0..1); parent[i]: where from.
```

## What is invented and what would be real

| On the page | Today | With the knowledge base |
|---|---|---|
| Notes, titles, files, summaries | Generated from word lists | Real items (see question 1) |
| Links | 4 nearest neighbours in space plus 60 random long ones | Real relations |
| Positions | Random, grouped by folder into areas of the ball | Computed once from the real graph, stable across runs |
| Folders (6) and their colours | People, Sources, Projects, Ideas, Daily, Decisions | Whatever the real top-level grouping is |
| Lit area around a note | Notes within a distance; pulse follows links inside it | Real neighbourhood, a few links out |
| Agents (6 coding agents, own colours) | Invented actions under real product names, marked "demo data" | Whoever really writes: named jobs or people from the change record |
| Scripted saves every 1.4 s, questions every 9 s | A 40 s loop | Replay of real changes, or live |
| Counters | Start values plus invented rates | Real counts |
| Background log lines | Random, but each names real notes in the mock | Real change-record lines |
| Typed update | Keyword match, creates a note in a spare slot, in the browser only | A draft that goes through the governed flow (see question 5) |
| Question and its three notes | Scripted | Real retrieval result and its cited sources |

## How to connect real data

Proposed, not built. Three parts, in this order.

**1. Adapter script (Python, read-only): knowledge folder -> `graph.json`.**
Deterministic, so it fits the "scripts first" rule. It emits `notes`, `links`, `named`, per-note `folder`,
`size`, `title`, `file`, `summary`, and a `changes` list (id, time, who, what kind, which notes). Positions
are computed here too, with a fixed seed, so adding one item does not reshuffle the ball: place each top-level
group in its own area, then relax positions along links for a fixed number of steps. `build.py` embeds
`graph.json` into the HTML, so the page stays one offline file.

**2. Loader in the page: `graph.json` -> `data`.**
A small replacement for `generate()`: builds `positions`, `adj`, calls `buildRegion` for every named note, and
creates agents from the distinct writers in `changes`. Nothing else in the page needs to know the data is real.

**3. Event source: `changes` -> events.**
Two modes, both feeding the same event list:
- *Replay:* a period of real changes compressed into a loop (for showing how the base grew).
- *Live:* a small local server watches the folder and appends each change with its time.

Things in the code that assume the mock and must be generalised when doing this:

- `N_NOTES = 1250` and `SPARES = 48` are constants; one test hard-codes 1250.
- `FOLDERS` has exactly 6 entries, each needing a `--f-<id>` colour in `tokens.css`; folder indices 6 and 7
  mean "unfiled". `CARD_FOLDERS` picks 4 of them for the cards.
- `AGENTS` has exactly 6 entries, each needing an `--agent-<id>` colour and two-letter initials.
- `LOOP = 40` drives the scripted loop, the camera's loop seam and the closing fade.
- `counters()` uses `data.base` rates.
- `matchNote()` is a keyword match over `named` notes.

## Limits to design around

- **Size.** Canvas 2D is comfortable to a few thousand dots (about 3 ms a frame at 1,250). Past roughly 5,000
  it needs grouping (show concepts, expand on click) or a WebGL renderer. A very small base has the opposite
  problem: under about 200 dots the ball looks empty.
- **Labels.** At most four at a time, only on named notes, never overlapping each other or an agent. Long real
  titles need a short form (30 characters).
- **Layout stage.** The page is a fixed 1080 x 1348 stage scaled to fit. On a phone the text is small.
- **Typed updates live in the browser only** and vanish on reload.
- **No write path.** Nothing in this folder writes to disk or to a server.

## Questions this session must answer

1. **What is a dot?** Concept file, statement, source, or all three at different sizes? The ball needs several
   hundred to a few thousand dots to look right; concept files alone may be too few.
2. **What is a link?** Which relations become lines (typed relations, citations to sources, "must be understood
   before")? Should relation types differ in colour or style?
3. **What are the colours?** The top-level grouping that replaces the six mock folders.
4. **What is an "update" the audience should see?** A new statement, a changed statement, a source refresh, a
   grounding check passing or failing, a flag raised (conflict, stale, disputed)? Each can be an event kind
   with its own look. Flags have no visual yet.
5. **What happens to a typed update?** It should not write to the knowledge base directly. Proposed: it becomes
   a draft in the governed flow and is shown as "pending" until approved. This needs a decision on whether the
   page may call anything at all, given the offline constraint.
6. **Who are the agents?** Real automated jobs, people, or both? The mock uses real product names with invented
   actions and says "demo data"; real data should name only real writers.
7. **Replay or live first?** Replay needs only the change record and stays one offline file. Live needs a local
   process next to the page.
8. **What does the question feature show?** It should display a real retrieval: the items actually returned and
   the sources actually cited.
9. **Which look?** Night is the default, day is a toggle; all colours are in `tokens.css`. If this goes in front
   of the same audience as the lessons, decide whether it should follow the lessons' look.

## Rules carried over from the owner

- Never use the em dash; use a plain hyphen.
- Must run offline: no external services, fonts, scripts or media.
- Prefer deterministic scripts over model work; keep structures as plain files; do not over-engineer.
- Text must never overlap a component.
- The graph is read-only on the knowledge base. Every change still goes through the governed flow.
