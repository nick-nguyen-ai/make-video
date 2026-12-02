# Live knowledge graph - build plan

Status: built 2026-11-30. Open `dist/knowledge-graph.html` from disk. Rebuild with `python build.py`, test with `node --test tests/*.test.js`. Section 13 lists where the build differs from this plan.

Goal: a self-contained page that shows a large knowledge graph as a sphere of notes, driven by mock data, where every update is shown as a signal that travels from outside the graph (the activity feed) into the part of the graph it changes, and every question is shown as lines reaching from the answer to the notes it read.

Reference: a 20 second clip (1080x1348, 30 fps, no audio, one continuous take, rendered in a browser). The evidence is in `research/kg-video/`:

| File | Shows |
|---|---|
| `source.mp4` | the clip |
| `frames/f_001.jpg` to `f_040.jpg` | full frames, one every 0.5 s |
| `seq_save1.jpg`, `seq_beam.jpg` | one update, start to finish (0 to 2.4 s) |
| `seq_save2.jpg` | three updates in a row (4.6 to 7.0 s) |
| `seq_query.jpg`, `seq_qbeam.jpg`, `bottom_query.jpg` | one question (8.4 to 10.8 s) |

Read these before writing code. Every number below was measured from them, in pixels of the 1080x1348 frame.

---

## 1. What the reference does

### 1.1 Page layout

One white card (inset 23, corner radius 16) on a pale grey page.

| Band | y range | Content |
|---|---|---|
| Title bar | 23 to 66 | three grey dots left, centred monospaced title |
| Rule | 67 to 69 | 2 px gradient line, green to amber to purple |
| Header | 70 to 162 | brand block (315 wide: icon, serif title, small "LIVE - day N" line), then four stat cells of 180 (small caps label, large serif number, small caption) separated by hairlines |
| Graph panel | 164 to 938 | caption top left, status text top right (purple, changes with activity), sphere centred at about (540, 555) with radius about 355 |
| Bottom row | 938 to 1326 | split at x = 540. Left: activity feed. Right: four folder cards and a live log |

### 1.2 The sphere

- About 1,250 dots, radius 1.5 to 7 px. Most are dark grey, some pale grey. Six folder colours sit in loose regions: green at the top, blue on the left rim, orange right of centre, red on the lower right rim, amber lower left, purple spread through the middle.
- Dots are packed tighter near the rim than in the middle, which is what a ball of points looks like when viewed flat. Regions on the rim look squeezed (see the blue update in `seq_save2.jpg`).
- Links are hairlines in pale lavender, almost all between near neighbours.
- A soft lavender glow sits behind the middle, a faint outline marks the rim, and a few tiny dots float just outside it.
- The whole sphere drifts very slowly: named notes move about 15 px in 4 s.

### 1.3 Agents

- Six agents. Each is a black disc (26 px) with a thin purple ring and two short white eye marks, with a small bold name under it.
- Each travels along its own dashed purple ellipse that passes through and outside the sphere.
- Two or three are active at a time. The others are shown as small grey ghosts without a name.

### 1.4 Update event (the main effect)

Measured on the first update, "Secretary saved -> Anna is my editor":

| Time from start of event | What happens |
|---|---|
| 0.00 s | a grey pill appears at the bottom of the feed, older pills move up and fade |
| 0.00 to 0.50 s | a coloured dot with a thin fading tail leaves the feed area below the graph and flies along a curved path to one point in the sphere. The colour is the folder colour of the note being saved |
| 0.50 s | it lands. The target dot grows to about 8 px and takes the folder colour for good. Counters go up, the matching folder card gets a coloured border and its file line changes, a log line is added |
| 0.50 to 1.00 s | a wave spreads outward from the target through its neighbours: 120 to 200 dots within about 130 px turn the folder colour and grow slightly, the links between them thicken and take the colour, and a soft glow of that colour appears behind |
| 0.65 s | a label fades in next to the target: white pill, coloured border, text like "Anna - editor", and under it the folder name in tiny coloured capitals |
| 1.00 to 1.40 s | the lit region holds at full strength |
| 1.40 to 2.40 s | the region fades back to normal. The enlarged coloured target stays. The label stays about 4 s, then fades |

Updates arrive every 1.2 to 1.6 s, so the next signal is often in flight while the previous region is fading. Paths differ: some go straight in, one curves around the outside of the sphere to reach the top.

### 1.5 Question event

Measured on "Secretary - draft the launch email" at 8.8 s:

| Time from start of event | What happens |
|---|---|
| 0.00 s | a black pill appears in the feed. Status text changes to "SEARCHING VAULT" |
| 0.40 s | status changes to "BOT READING 3 NOTES". An answer block appears under the pill: small grey caption, serif answer text, three coloured chips naming the folders used |
| 0.40 to 0.90 s | three straight thin lines grow from one point below the graph (where the answer is) to three notes saved earlier. Each line has the colour of its note's folder, and small dots run along it |
| 0.60 s | the labels of those three notes fade back in. One agent moves next to one of the notes |
| 0.90 to 2.60 s | lines hold, dots keep running |
| 2.60 to 3.20 s | lines and labels fade |

### 1.6 Always running

- The link counter climbs steadily (about 50 per second in the clip) and the note counter by about 2 per second.
- The log gains a line every 0.4 s or so: coloured diamond, time, monospaced text ("link: a.md <-> b.md", "search: "pricing" -> 3 notes", "saved: Daily/Nov 28.md"). Older lines fade towards the bottom.
- The day number in the header steps up.

---

## 2. What we build

A single HTML file, `knowledge-graph/dist/knowledge-graph.html`, that opens from disk with no network, no install and no external font, script or image. This matches how the lessons are delivered.

Decisions already made:

1. **Own identity, same mechanics.** Do not reuse the product names, logo or wording from the clip. Use the mock domain in section 4. All colours, fonts and sizes come from one token block so the page can later be restyled to the `player` look without touching logic.
2. **Canvas for the graph, HTML for the panels.** 1,250 dots and about 2,600 links redrawn 30 to 60 times a second is comfortable for Canvas 2D and too heavy for SVG. Text panels stay as HTML so text is crisp and selectable.
3. **One overlay canvas over the whole card** for signals. The signal starts in the feed and ends in the graph, so it cannot live inside the graph canvas.
4. **The picture is a function of time.** `render(t)` draws the complete page for any time `t` from the data and the event script, with no hidden state carried between frames. This makes the page seekable, testable frame by frame, and recordable to video later.
5. **No libraries.** No d3, no force simulation at run time. Positions are computed once from a seed.
6. **Seeded mock data.** The same seed gives the same graph and the same show every time.

Not in scope: real data sources, editing the graph by hand, zoom and pan, mobile layout, narration, video export (section 9 keeps the door open).

---

## 3. Files

```
knowledge-graph/
  PLAN.md
  src/
    tokens.css        colours, fonts, sizes (the only place they are defined)
    page.html         card, header, panels, three canvases
    page.css
    prng.js           seeded random numbers (mulberry32)
    mock.js           builds notes, links, agents and the event script from a seed
    layout.js         3D positions on the ball, projection, neighbour lists
    timeline.js       pure functions: event phases, counters, feed and log content at time t
    draw-graph.js     base sphere, lit regions, labels, agents
    draw-signals.js   update signals and question lines on the overlay
    panels.js         writes header numbers, feed, folder cards, log into the HTML
    main.js           clock, controls, calls render(t)
  build.py            inlines src/ into dist/knowledge-graph.html
  tests/
    timeline.test.js  run with the built-in Node test runner, no packages
    layout.test.js
  dist/
    knowledge-graph.html
```

`build.py` only concatenates and inlines. It must not need pip packages.

---

## 4. Mock data

Domain: a small product team's shared notes, kept up to date by six helper agents. Keep every name invented.

### 4.1 Folders

| id | Name | Colour | Region centre on the ball (longitude, latitude in degrees) | Share of notes |
|---|---|---|---|---|
| people | People | `#E8590C` orange | (35, 10) | 8% |
| sources | Sources | `#12A87B` green | (0, 70) | 8% |
| projects | Projects | `#2F6FDE` blue | (-75, 25) | 7% |
| ideas | Ideas | `#7C3AED` purple | spread everywhere | 12% |
| daily | Daily | `#C9971C` amber | (-50, -45) | 5% |
| decisions | Decisions | `#E03131` red | (65, -35) | 6% |
| (none) | unfiled | `#3F3F46` and `#A1A1AA` | everywhere | 54% |

Longitude 0 faces the viewer, positive is to the right, latitude positive is up.

### 4.2 Shapes

```js
note   = { id, folder, title, file, size, pos: [x, y, z], hub: false }
link   = { a, b }                       // note ids, a < b
agent  = { id, name, orbit: { rx, ry, tilt, phase, period } }
event  = { t, kind: 'save' | 'ask', agent, ... }
  save: { note, label, feedText, linksAdded }
  ask:  { question, answer, reads: [noteId, noteId, noteId] }
```

### 4.3 Generation (in `mock.js`, all from one seed)

1. 1,250 notes. Unfiled and `ideas` notes are placed uniformly inside the ball. Notes of the other folders are placed in a cone of 38 degrees around the folder's region centre, at a depth between 0.55 and 1.0 of the radius.
2. Size: 70% small (1.5 to 2.5 px), 25% medium (3 to 4.5), 5% large (5 to 7).
3. Links: each note links to its 2 nearest neighbours in 3D, plus 60 random long links across the ball. Remove duplicates. Expect about 2,600.
4. Six agents: Scribe, Scout, Ledger, Planner, Night desk, Tutor. Each gets an ellipse with radii between 0.6 and 1.25 of the sphere radius, a random tilt, and a period between 40 and 70 s.
5. Twelve named notes, two per folder, chosen from medium or large notes near the region centre. These are the targets of the script. Examples: "Mira - editor", "launch -> March 3", "rival +20% - source", "decided: $49", "idea - onboarding course", "daily - Nov 28".
6. Event script for a 40 s loop: a save every 1.4 s on average (jitter of 0.2 s), cycling through folders so that two neighbouring regions are never lit back to back, and an `ask` at 9 s, 18 s, 27 s and 36 s. Each `ask` reads three notes that were saved earlier in the loop, from three different folders.
7. Ambient log lines: one every 0.4 s, built from templates and note file names.

The loop ends by fading every hub and label back to rest during the last 1.5 s, so it restarts cleanly.

---

## 5. Drawing the sphere (`layout.js`, `draw-graph.js`)

### 5.1 Projection

- Rotate every position about the vertical axis by `angle = t * 0.5 degrees`. Flat projection: `sx = cx + x * R`, `sy = cy - y * R`. No perspective.
- Depth cue: dots at the back (z < 0) are drawn first at 55% opacity and 85% size.
- R is 46% of the graph panel's shorter side. Everything else scales from R.

### 5.2 Draw order for one frame

1. Lavender radial glow, centre to 0.6 R.
2. Rim: 1 px circle at 8% opacity, and 40 tiny dots just outside it.
3. All links in one path, 0.5 px, lavender at 25% opacity.
4. Agent orbit ellipses, dashed 4/3, purple at 45% opacity.
5. Back dots, then front dots. Group by colour so each colour is one path and one fill.
6. Lit regions (section 6): glow, then coloured links, then coloured dots.
7. Hub dots.
8. Agents.
9. Labels.

With a device pixel ratio of 2 this is about 1,300 arcs and 2,600 segments per frame. If the frame time on a normal office laptop exceeds 12 ms, draw steps 1 to 5 to an offscreen canvas and refresh it only every third frame. Measure before doing this.

### 5.3 Neighbour lists

Build the adjacency list once. For each of the twelve named notes also precompute its region: a breadth-first walk over links, limited to notes within 0.37 R in 3D, storing for each note its hop count. Typical result is 120 to 200 notes and 4 to 7 hops. A region is `{ noteId: hop }` plus the list of links whose two ends are both inside.

---

## 6. The update signal (`timeline.js`, `draw-signals.js`)

This is the part to get exactly right. All times are seconds since the event's `t`.

### 6.1 Phases

```
FLY    0.00 - 0.50   signal travels from the feed to the note
LAND   0.50          side effects fire
SPREAD 0.50 - 1.00   wave moves outward through the region
HOLD   1.00 - 1.40
FADE   1.40 - 2.40
```

`timeline.js` exposes `savePhase(event, t)` returning `{ fly, spread, strength }`, each from 0 to 1, with easing already applied. Nothing else knows the durations.

### 6.2 The flight path

- **Start point**: the left edge of the newest pill in the feed, read from the page with `getBoundingClientRect()` and converted to overlay canvas coordinates. This is what makes the signal read as "this message went into the graph". If the feed is not visible, use the middle of the bottom edge of the graph panel's left half.
- **End point**: the note's current projected position. Recompute each frame, because the sphere drifts.
- **Path**: a quadratic curve. The control point is the midpoint pushed sideways by 25% of the distance, to the side away from the sphere's centre. If the straight line would cross more than 1.2 R of the sphere (far-side targets such as the top region), push the control point outside the rim instead, so the signal sweeps around the sphere and enters from the near side.
- **Motion**: position along the curve is `easeInOutCubic(fly)`.
- **Look**: head is a filled dot of 4 px in the folder colour. Tail is the last 35% of the travelled curve, 1.5 px, fading from the colour to nothing. Draw the tail as 12 short segments with decreasing opacity.
- At `fly = 1` the head merges into the target dot and a single ring expands from 8 to 22 px while fading over 0.3 s.

### 6.3 The spreading region

For each note in the region with hop `h` and the region's largest hop `H`:

```
reach    = spread * (H + 1)                 // how far the wave front has got
local    = clamp(reach - h, 0, 1)           // this note's own 0..1
lit      = local * strength                 // strength is 1 until FADE, then 1 -> 0
colour   = mix(restColour, folderColour, lit)
radius   = restRadius * (1 + 0.35 * lit)
```

A link inside the region uses the smaller `lit` of its two ends: width `0.5 + 1.0 * lit`, colour mixed the same way, opacity `0.25 + 0.65 * lit`.

The glow is a radial gradient centred on the target, radius 0.42 R, folder colour at `0.16 * strength * spread` opacity in the centre and zero at the edge. Clip nothing: on rim regions the glow spills a little outside the sphere, as in the clip.

When two regions overlap, the one whose event started later wins for shared notes.

### 6.4 Landing side effects

All of these are derived from `t`, not triggered once, so seeking backwards and forwards stays correct:

- Note counter and link counter: base value plus the ambient rate times `t`, plus the totals of every save event with `t >= event.t + 0.5`.
- Folder card: coloured border and tinted background from landing for 1.2 s, then eased back. Its file line shows the most recent landed note of that folder.
- Log: the save line is in the list from landing onward.
- The note's `hub` look (8 px, folder colour, white 1.5 px outline) is on from landing until the loop's closing fade.

### 6.5 Labels

- White pill, 1 px folder-colour border, radius 6, 11 px semi-bold text, 4 px by 8 px padding. Under it, the folder name in 8 px monospaced capitals in the folder colour.
- Fades in over 0.25 s starting 0.15 s after landing. Stays 4 s. Fades out over 0.5 s. Comes back for the duration of any `ask` that reads the note.
- Placement: try right of the note, then left, above, below, each with a 10 px gap. Take the first position that does not overlap another visible label, an active agent or its name, and stays inside the graph panel. If none fits, shorten the visible time of the oldest label so it leaves first. Labels must never overlap each other or an agent. This is a hard rule in this project.

---

## 7. The question event

Phases, in seconds since the event's `t`:

```
SEARCH 0.00 - 0.40   black pill in the feed, status "SEARCHING"
REACH  0.40 - 0.90   answer block appears, three lines grow to the notes
READ   0.90 - 2.60   lines hold, dots run along them
FADE   2.60 - 3.20
```

- Start point of all three lines: the left edge of the answer block's first text line, in overlay coordinates.
- Each line is straight, 1 px, in the folder colour of the note it reaches, at 80% opacity. It grows from the start point with `easeOutCubic`.
- Each line carries 3 dots of 2 px that move from the answer towards the note, taking 1.2 s for the whole length, repeating.
- The three notes' labels show for the whole event.
- The agent named in the event leaves its orbit and eases to a spot 30 px from the first note during REACH, stays during READ, and eases back to its orbit position during FADE. Compute both positions from `t` and blend, so there is no stored state.
- Status text in the graph panel: "AGENTS SAVING NOTES" by default, "SEARCHING" in SEARCH, "READING 3 NOTES" from REACH to the end.
- Answer block: small grey monospaced caption ("searched, did not ask you"), answer in the serif face, three chips in the folder colours of the notes read.

---

## 8. Panels (`panels.js`)

Panels are plain HTML updated from the same `t`. To avoid rebuilding the page every frame, `panels.js` computes a small state object, compares it with the last one it wrote, and touches the page only where something changed.

- **Header**: brand block with our own name and a simple mark, then four stat cells: NOTES, LINKS, AGENTS, and one fixed cell (for example "ASKED TWICE: 0"). Numbers use thousands separators and tabular figures so they do not jitter.
- **Feed** (left): newest pill at the bottom, right aligned. Six pills visible. Opacity by age: 1, 1, 0.8, 0.6, 0.4, 0.2. A new pill slides up 16 px while fading in over 0.25 s and pushes the others up. Save pills are grey with the agent name in bold. Question pills are black with white text. Answer blocks are left aligned and full width.
- **Folder cards** (right, top): 2 by 2 grid of the four folders that have the most named notes. Each shows folder name in its colour, note count, and "+ file.md".
- **Log** (right, bottom): ten lines, newest on top, opacity falling from 1 to 0.15 down the list. Diamond in the colour of the folder concerned, time in grey, text monospaced.

Fonts: system stacks only. Serif for the title, numbers and answers (`Georgia, 'Times New Roman', serif`), sans for pills and labels (`'Segoe UI', system-ui, sans-serif`), monospaced for captions and the log (`Consolas, 'Courier New', monospace`).

The card keeps the 1080 by 1348 proportion and scales as one unit to fit the window height (CSS `transform: scale` on a fixed-size stage). Do not reflow the layout at other sizes.

---

## 9. Clock and controls (`main.js`)

- `t` comes from `performance.now()` and wraps at the loop length.
- `?t=12.5` in the address freezes the page at that time. `window.kg.seek(seconds)` does the same from the console. Both are needed for checking frames and for recording a video later with the offline renderer.
- `?seed=7` changes the graph and the script.
- Space bar pauses and resumes. Left and right arrows step 0.1 s while paused.
- If the system asks for reduced motion, stop the sphere's drift and the agents' travel, and replace the flying signal with a 0.3 s fade-in of the region. Keep the information, drop the movement.

---

## 10. Build order

Each step ends with something that can be opened and looked at.

| Step | Work | Done when |
|---|---|---|
| 1 | `prng.js`, `mock.js`, `layout.js` with tests | tests pass: same seed gives identical data; every note is inside the ball; no duplicate links; every named note has a region of 100 to 220 notes; every `ask` reads notes saved before it |
| 2 | Static sphere: page shell, tokens, `draw-graph.js` steps 1 to 5 and 7 | `?t=0` looks like the sphere in `frames/f_001.jpg`: tight rim, coloured regions in the right places, hairline links |
| 3 | Drift and agents | sphere turns slowly, agents travel their ellipses, two or three active |
| 4 | `timeline.js` with tests, then the lit region without the signal | `?t=` at SPREAD, HOLD and FADE of the first save matches rows 3 and 4 of `seq_save1.jpg` |
| 5 | Overlay canvas and the flying signal | the signal leaves the newest pill and lands exactly on the note at every seek time between 0 and 0.5 s of an event |
| 6 | Labels with placement rule | no overlap in any frame of the loop (checked by script, see section 11) |
| 7 | Panels: counters, feed, cards, log | values at a seek time are the same whether reached by playing or by seeking |
| 8 | Question event | matches `seq_query.jpg` rows 2 and 3 |
| 9 | `build.py`, reduced motion, loop closing fade | `dist/knowledge-graph.html` opens from disk with the network disabled and the browser console is clean |

---

## 11. Checks

Automated, in `tests/` (Node built-in runner, no packages):

- Data checks from step 1.
- `savePhase` and the ask phases at the boundary times of sections 6.1 and 7.
- Counters never decrease within a loop and are equal for the same `t` regardless of call order.
- Label check: for `t` from 0 to the loop length in steps of 0.1 s, compute all visible label boxes and active agent boxes and assert that no two intersect. Label boxes are computed in `timeline.js` and `layout.js` from measured text widths passed in as a table, so this runs without a browser.

By eye, in a browser, against the reference frames:

- Seek to five moments of one save event (fly at 0.25, landing 0.5, spread 0.75, hold 1.2, fade 1.9) and compare with `seq_beam.jpg` and `seq_save1.jpg`.
- Seek to three moments of an ask event and compare with `seq_query.jpg`.
- Watch two full loops. Look for: a signal that misses its note, a region that pops instead of fading, text touching text, counters that jump backwards at the loop point, a frame rate below 30.
- Open the built file with the network off.

---

## 12. Things that are easy to get wrong

1. **Signal and note in different coordinate systems.** The feed is HTML, the note is on a scaled canvas. Convert both to overlay canvas pixels in one helper and use only that helper.
2. **Landing on a moving target.** The sphere drifts during the 0.5 s flight. Always aim at the note's position at the current `t`, never at its position when the event began.
3. **State hidden in animation callbacks.** Anything set once "when the signal lands" breaks seeking. Derive it from `t`.
4. **Uniform points on a disc instead of in a ball.** The rim then looks thin and the picture loses its depth. Sample in 3D and project.
5. **Random long links everywhere.** More than about 60 turns the sphere into grey fog and regions stop reading as regions.
6. **Lighting the region all at once.** The hop-by-hop delay is what makes it read as knowledge spreading from the new note. Keep it.
7. **Too many labels.** Never more than four visible, and only on named notes.

---

## 13. As built: changes from this plan

Each change was made because the plan, followed literally, would not have matched the reference or would have broken a check in section 11.

| Plan said | Built | Why |
|---|---|---|
| Notes placed uniformly inside the ball | Mostly in a thin shell near the surface (84 to 87%), the rest inside | A filled ball projected flat is densest in the middle. The reference's dense rim comes from a shell. |
| Region = breadth-first walk within 0.37 R | Region = notes within a 3D radius chosen so it holds about 150 notes (radius 0.3 to 0.62). Hop = distance ring, 6 rings | 2 nearest-neighbour links break into small pieces, so a walk found too few notes. Rings also give an even, round wave. |
| Rotation `t * 0.5 deg`, counters `base + rate * t` | Rotation is a +-10 deg sine with a 40 s period. Counters, feed, log and agents use absolute time; the script repeats every loop | Otherwise the sphere, counters and feed jump at the loop seam. |
| 2 nearest-neighbour links | 4 nearest neighbours plus 60 long links (about 3,200) | Lit regions looked stringy next to the reference. |
| 12 named notes | 24 (4 per folder), each lit 1 or 2 times per loop | About 20 saves per loop. |
| Labels stay 4 s | Scripted labels 3.2 s, typed ones 6 s. At most 4. An active question's labels take priority and save labels fade while it runs. A label with no free spot is hidden | 4 s with saves every 1.4 s plus 3 question labels exceeded the cap of 4. Hiding keeps placement a pure function of time. |
| Question lines start at the answer text | They start at the answering bot's avatar | A start point in front of the text read as a stray bullet. |
| Signal start: newest pill | Same, also for typed updates | |
| Font and sizes | Dot radius = size x 1.12; most unfiled dots dark | Matched by eye against `frames/f_005.jpg`. |

Added beyond the plan:

- **Typed updates.** An input box with an **Update** button under the feed. The text is matched to the nearest named note by keywords (note words count double, folder words 1.5, no match goes to Ideas), stored with its absolute time, and then follows the same path as a scripted save: pill in the feed ("You saved"), signal from the pill into the graph, spreading region, a 6 s label with the typed text, folder card, log line and counters. Its note keeps the saved look for 30 s.
- `kg.update(text)` does the same from the console. `kg.renderAt(t)` draws one frame at once, for frame checks and recording.

Measured (Chrome, device pixel ratio 1.5): one frame takes 3.7 ms median, about 10 ms worst case when the panels rebuild every frame.

---

## 14. 3D view (added 2026-11-30)

The ball is now a real 3D object you can turn, and it turns itself to show each update.

- **Projection.** Camera orientation is a quaternion; perspective with the viewer 5 sphere radii away. Sphere radius is now 318 px so agents fit inside the panel from every angle. Dots are drawn back to front in three depth bands: nearer is larger and darker. Lit regions on the far side fade strongly.
- **Automatic camera** (`src/camera.js`, a pure function of time). A critically damped spring follows a target set by each event, stepped on a fixed 1/120 s grid from the start of the loop, so a turn that starts mid-turn keeps its speed and the same time always gives the same view. A cache makes playback cheap without changing results.
  - Scripted save: turn only until the note is within 34 degrees of the front (no full swings every 1.4 s).
  - Typed update: turn fully to face the viewer; scripted events leave the camera alone for 3.5 s after it.
  - Question: turn to the view that puts the least visible of its three notes as far front as possible.
  - A small sway on top; the last 1.5 s of each loop ease back to the resting view.
- **Mouse.** Drag to rotate (horizontal spins, vertical tips), with momentum after a flick. Your view holds 3.5 s, then eases back over 1.6 s. Double-click hands back at once; typing an update also hands back so the camera can turn to it. Works while paused.
- **Agents** travel circles of radius 1.0 to 1.03 around the ball in their own tilted planes. Behind the ball they fade and their names disappear, so names never lie across dots.
- **Labels** keep the side their note was on when the label appeared, and slide up or down past anything in the way instead of jumping sides.
- **Reduced motion**: the camera stays at the resting view, no sway and no momentum; dragging still works.

Known limit: a typed update in the last 1.5 s of a loop is overridden by the ease back to the resting view.

Tests added: camera never moves more than 4 degrees per 0.01 s (with typed updates at odd times and across the seam), same time gives the same view, all three question notes face the viewer while read, scripted saves come near the front, typed updates face the viewer for 3.5 s, labels change side at most once while the ball turns, and agents stay inside the panel from random viewing angles.

---

## 15. Night look, link pulses and growth (added 2026-11-30)

A redesign pass to make the graph feel alive. The mechanics from sections 1 to 14 stay; what changed:

- **Night theme by default, day theme on a toggle** (button in the title bar, `?theme=light`, remembered in the browser). Both are token sets in `tokens.css`; `--blend` tells the canvas whether light adds up (`lighter`, night) or paints over (`source-over`, day).
- **Glow renderer** (`draw-graph.js`). Every dot is a pre-rendered sprite: core plus halo, in three focus levels. Near dots are sharp, far dots soft and dim (depth of field). Notes drift by about a pixel so the ball never looks frozen.
- **The pulse travels along real links.** `buildRegion` now computes, for every note in a region, the shortest path along links from the saved note: `arrive` (when the wave gets there), `parent` (the note it comes from). A bright packet rides each link at the wave front, links light as it passes, and each note flashes when reached. Save timing is now fly 0.5 s, spread to 1.3 s, hold to 1.7 s, fade to 2.9 s.
- **The graph grows.** A typed update becomes a new note: one of 48 spare slots is placed beside the note it relates to and linked to it and its three nearest notes; the links grow out as lines. A scripted save grows 3 to 8 new links from its note to nearby notes. The link counter rises by exactly the links drawn.
- **The log is the graph.** Every background log line names real notes: a "link:" line is a spark along a link that exists, a "search:" line pings the notes found. Log lines and feed messages are clickable and open their note.
- **Camera.** It pushes in slightly on each save (more on a typed one). Selecting a note turns and zooms to its neighbourhood (1.4x to 3.2x). The wheel zooms (0.6x to 3.2x). Hovering a dot shows its name.
- **Signals.** The update is a comet with a tapering tail and sparks; it lands with a flash and two rings. Agents trail a short arc of their orbit in their own colour.
- `?say=some text` opens the page with that update already typed.

Measured (Chrome, device pixel ratio 1.5): about 3 ms per frame median, under 7 ms at the 95th percentile, including a typed update and a selected note.
