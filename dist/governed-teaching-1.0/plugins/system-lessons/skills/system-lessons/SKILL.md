---
name: system-lessons
description: Turn a technical process (an internal system, a request path, a pipeline, a protocol, an algorithm, an incident) into an animated, step-by-step isometric lesson page that teammates click through. Each step adds one thing to a 3D-style diagram, packets move between components, a side card explains the step, and metrics update as you go. Ships as one self-contained HTML file, and can also become a narrated MP4 video with a locally generated voice. Use when the user wants to explain, teach, onboard or document how something works visually, asks for an "interactive explainer", "animated walkthrough", "step-by-step diagram" or a lesson like designed-to-scale / protocol explorer, or wants to share their understanding of a system with their team.
---

# System lessons

You turn "how does X work?" into a page where a reader steps through X one change at a time.
The engine is done: you write **one data file**, `lesson.js`, that describes the components, their
positions on an isometric grid, and what happens at each step. The page animates between steps.

What a finished lesson has:
- a diagram of rounded blocks (services, workers, databases, clients, people, external systems) and queue lanes on an isometric grid, joined by arrows that follow the grid;
  or, for algorithm and data lessons, trays that carry a count of small cubes and single cubes with a value
- a look: `paper` (monospaced, ink outlines, for system diagrams) or `coral` (a sans face and one coral accent, for algorithm lessons)
- optionally a code panel whose lines light up step by step, and the numbers as a table beside the diagram
- packets that travel between them (request, response, event, failure), with short labels
- one step = one new idea: a title, 2 short paragraphs, an optional "key idea" box, notes pinned to components
- a metrics strip (latency, counts...) that changes as the story moves
- a step rail, Back / Next, arrow keys, `#step-N` links, a "You'll learn" checklist, light and dark themes

Paths below are relative to this skill's folder (`<skill>`).

## Workflow

### 1. Understand the process before drawing anything

- If the process lives in a codebase you can read, trace the real path: entry point, every hop,
  every store, every async boundary, the retries and failure handling. Use subagents for wide sweeps
  and keep only the conclusions. Real names, real numbers (timeouts, batch sizes, ports, SLAs) and
  real failure modes make a lesson worth reading.
- If it doesn't, ask the user for the components and the flow, or work from docs they point to.
- Settle **one question** the lesson answers ("What happens after a customer taps Place order?").
  If the topic is bigger than ~12 steps, split it into several lessons.

### 2. Storyboard (read `references/storyboarding.md`)

Write the step list first, in plain text, before any code: for each step its title, what appears,
what moves, what the reader should take away. Good lessons follow
**problem → happy path → the trick that makes it work → what breaks → the fix → recap**.
For a large or ambiguous topic, show the user the outline and confirm before building.

### 3. Scaffold

```bash
python <skill>/scripts/new_lesson.py <lessons-dir>/<lesson-name>
# or start from the worked example:
python <skill>/scripts/new_lesson.py <lessons-dir>/<lesson-name> --example order-flow
# a film starts from a flat example (kit look, flat view):
python <skill>/scripts/new_lesson.py <lessons-dir>/<lesson-name> --example journey-flat     # for leaders: screens, a zoom
python <skill>/scripts/new_lesson.py <lessons-dir>/<lesson-name> --example decorator-flat   # for engineers: real code
```

Put lessons wherever the user keeps docs (a `docs/lessons/` folder in their repo is a good default).
The folder gets `index.html`, `styles.css`, `engine/` and a starter `lesson.js` (the classic look;
an example also brings its `code-runs.js` and `grounding.md`). Each flat example has its film's
narration and beats in `video/examples/<name>`: `new_video.py <lesson> <video> --example <name>`.

### 4. Write `lesson.js` (read `references/lesson-format.md`)

That file is the format reference: node kinds, layout rules, step fields, packet timing with `seq()`,
notes, metrics, and the checklist of common mistakes. Three complete lessons to copy patterns from:
`examples/order-flow/lesson.js` (a backend request path with queues, retries and failures),
`examples/github-actions/lesson.js` (a beginner CI/CD pipeline with fan-out and a person approving) and
`examples/big-o/lesson.js` (an algorithm lesson: trays of cubes, a code panel, a facts table, the coral look).
Two films in the kit look and flat view: `examples/journey-flat/lesson.js` (a user journey: phone
screens at both ends, a zoom, an agent flow between) and `examples/decorator-flat/lesson.js` (real
Python with its real output, and `grounding.md`). `scripts/kit_parts.py [words]` lists the kit parts.

### 5. Check, then look at every step

**Work through `references/verification.md`, every gate, before calling a lesson done.** In short:

```bash
python <skill>/scripts/code_runs.py <lesson-dir>              # code steps only: runs the code, writes code-runs.js
python <skill>/scripts/build.py <lesson-dir> --check-only      # must end "lesson OK ... no overlaps"
python <skill>/scripts/snapshot.py <lesson-dir>                # <lesson-dir>/snapshots/step-NN.png, 1440x900
python <skill>/scripts/snapshot.py <lesson-dir> --dark
```

The build check audits every step for overlapping text with the same placement code the page draws
with: names against other nodes, notes and packet labels against nodes and each other, and leaders
that cross a name tag or another note. An overlap
is an error, with a message that names the step, the text and what it hits. Fix it in `lesson.js`
(drop the note's `side`, shorten the text, or move nodes apart); never ship with `--no-check`.

A passing check means nothing overlaps. It does not mean the step is clear. `snapshot.py` opens the
lesson from disk in headless Chrome or Edge (set `LESSON_CHROME` if neither is found) with reduced
motion, so each frame shows every packet and label of the step at once. Read **every** frame against
the checklist in `verification.md`, then fix in `lesson.js`:
- a step where the camera is crowded or the text is small (spread nodes out, or `remove` nodes the step doesn't need)
- links or packets that cut through an unrelated box (move nodes; see the layout patterns)
- a leader line that is long or points at the wrong thing (move the nodes it runs between)
Re-shoot the steps you changed, in both themes. For phone width use a real
mobile viewport (a browser pane's mobile preset or DevTools device mode at 375 px), not
`snapshot.py`: desktop Chrome won't make a window narrower than about 500 px. On phones nothing
scrolls sideways, the diagram included: each step is zoomed out to the frame's width, down to text
of 6 px; a step that needs more room keeps what it is about (the parts it adds, lights, notes or
moves packets between) whole in view and lets the rest run off the sides. A step whose text drops
under 6 px or whose dimmed parts are cut off on a phone is too wide: fold the layout.

To watch the animation itself, run `python <skill>/scripts/serve.py <lessons-dir> --port 4321` and
open `http://localhost:4321/<lesson-name>/index.html#step-1` (add a new `?r=N` after each edit;
changing only the hash does not reload scripts).

### 6. Ship

```bash
python <skill>/scripts/build.py <lesson-dir>                 # -> <lesson-dir>/dist/<name>.html, one file
python <skill>/scripts/build.py <lesson-dir> --fragment -o out.html   # for a claude.ai Artifact
```

The single HTML file works offline and never reaches the network: the kit look embeds its fonts,
the other looks use the fonts of the machine, and the check fails if a built page names any
http(s) address (XML namespaces aside). It can be attached to Slack, a wiki or a PR, or committed
next to the code it explains. When the user wants a link, publish the `--fragment` build as an
Artifact (it already follows the artifact page rules: theme tokens, `#step-N` hash routing, no
external scripts).

Optional voice: put `voice/voice.json` and one sound file per step next to `lesson.js` (spoken
locally from the step card's words), and the page gets a Voice button, off by default, that reads
each step aloud; `build.py` inlines the sound. See "Voice" in `references/lesson-format.md`.
Optional beats: a step's `beats` time its changes to the sentences of its card (with the voice, at the
start of each spoken sentence; without it, at reading pace), so the picture changes when the words
say so. See "Beats" in `references/lesson-format.md`.

### 7. A narrated video (when the user asks for one)

A finished lesson can become an MP4 with a voice-over: same diagram, same engine, every change
landing on the words that describe it. Read `references/video.md` and follow it:

Every command below names its folders in full, so it runs from any folder (`<skill>` is this
skill's folder, `<lesson-dir>` the lesson, `<video-dir>` the video):

```bash
python <skill>/scripts/new_video.py <lesson-dir> <video-dir>     # scaffold (add --example decorator-flat to start from one)
# write <video-dir>/narration.json (one scene per step, phrases are cue points) and <video-dir>/assets/beats.js
python <video-dir>/scripts/make_voice.py                         # local voice, nothing leaves the machine
node <video-dir>/scripts/build.mjs                               # same overlap audit; must end "no overlaps"
python <skill>/scripts/grounding_check.py <lesson-dir> --docs <docs-folder>   # must end "grounding check PASS"
node <video-dir>/scripts/hf.mjs check --json > <video-dir>/check.json        # 0 errors, 0 warnings
```

The grounding check reads `<lesson-dir>/grounding.md` (what each spoken line rests on; `video.md`,
"Grounding the spoken words") and `<video-dir>/narration.json`; leave out `--docs` when no row cites
a documentation page. Once per machine, `node <video-dir>/scripts/hf.mjs pin` keeps the HyperFrames
CLI (`doctor.py` says when it is needed). Then snapshot every scene, render and measure the sound as
`video.md` describes. The voice is generated on the machine (Kokoro by default, any local TTS
command, or a person's recordings).

## Rules of thumb

- One new thing per step. If a step needs two "key ideas", it is two steps.
- Show, then tell: the packet moves first, the card explains why.
- Use the reader's names: real service names, real field names, a concrete example record (`#4821`, `$42.00`).
- Every failure step is followed by the fix step.
- Prefer 8-12 steps and 5-10 components. Dim (`status: 'dim'`) what doesn't matter in a step instead of hiding it.
- Notes are short: 1-3 lines, under ~30 characters per line. Node names: one or two short words, so they fit on the node.
- Space is what keeps a diagram readable: 4-5 units between linked nodes. Text never sits on a component.
- Don't edit `engine/` per lesson (`shapes.js` draws, `layout.js` places text and audits overlaps,
  `scene.js` animates, `player.js` runs the page). If the engine needs a new shape or behaviour, change it in
  `<skill>/template/engine/`, then refresh lessons with `new_lesson.py <dir> --force` (keeps `lesson.js`).
