# 15 - Films in flat 2D, for any topic

Status: built, in release 1.1.0 (2026-12-13, not yet committed). The owner approved the look on
the reference sheet on 2026-12-12. Steps 1 to 4 of the build plan are done, step 5 in part, step 6
except a fresh Sonnet run of the last fixes. What is not proven is in `FIELD-NOTES.md`, entry 40.
Reference sheet: `plan/15-reference-sheet.html` (open it in a browser; picture in `plan/15-reference-sheet.png`).

## The problem

The owner wants short videos on many kinds of subject, not only lessons:

- code (a Python design pattern, with the real code on screen);
- an agent flow from end to end (a user asks, the agent calls tools, the answer comes back);
- a user journey through a product;
- how a durable workflow engine such as Temporal keeps going when a worker stops.

Today there are two ways to make a video, and neither fits:

1. **The lesson video** (`system-lessons/.../references/video.md`). It turns a lesson into an MP4. It
   already has:
   - the Kokoro voice, with each change landing on its words;
   - a camera inside each step (`shots`, `focus`);
   - sound effects;
   - contact sheets;
   - the beat-sync check;
   - the offline guard.

   Two things are missing:
   - Every frame is the isometric diagram of one lesson. There is no code editor, no timeline and no
     screen.
   - There is no flat view.
2. **The `code-rendered-video` skill**. It is someone else's (MIT, version 0.4) and was tried on
   2026-12-12 with a 30-second Decorator film. It can film anything, but every film draws its own
   parts: the builder wrote about 500 lines for one code editor. Its 3D engine is heavy for diagrams,
   its gates are people looking, and it has no grounding check.

The owner's direction (2026-12-12): one reusable design system, 2D, for any subject. 3D is too much
for most of this work.

## What we already have

The 2D design system mostly exists. It is the lesson kit.

| Already there | Where |
|---|---|
| 156 components, each with: meaning, "not for", "confused with", states (`active`, `ok`, `error`, `dim`), motion and layout rules | `lesson-kit/components.json` |
| 9 connection kinds and 5 packet kinds | same file |
| 14 base shapes, 156 glyphs on a 24-unit grid, 4 fills (`white`, `light`, `pale`, `yellow`) | `lesson-kit/vocabulary.json` |
| The player look: one accent, yellow, for "what is happening now"; ink, greys, ok, fail and code colours, light and dark | `lesson-kit/canvas/project/player.css` |
| Fonts on disk: Instrument Sans, JetBrains Mono (OFL) | `lesson-kit/fonts/` |
| An offline renderer: HTML and GSAP, captured by headless Chrome through the HyperFrames CLI, behind a network tripwire | `system-lessons/.../video/template/`, `scripts/hf.mjs` |
| A local voice with cue times | `video/template/scripts/make_voice.py` |
| A layout audit (overlaps, line clearance, smallest text 28 px) and a beat-sync check | `teaching/plugin/scripts/look.py`, `video.md` |

What is isometric is only how the 14 base shapes are drawn. The glyphs are flat already.

## The proposal in one paragraph

Give the lesson kit a **flat view**. Add three small families of parts the kit lacks (code,
timeline, screen). Let a lesson video hold **scenes that are not diagram steps**. A film is then a
lesson in the flat view, filmed by the renderer we already have, with the voice, camera, contact
sheets and gates we already have. A film is drawn only from kit parts. A builder never draws its
own box, arrow, editor or timeline.

## Part A - The flat view

1. Each of the 14 base shapes gets a front-on drawing beside its isometric one. The only depth is
   an 8 px side band under each solid part. Because every component is a base shape plus a glyph,
   these 14 drawings give all 156 components a flat form, and no component is drawn twice.
   The flat drawings and outlines are written by the engine's kit importer
   (`scripts/import_kit.py`), next to the isometric outlines it already holds. Nothing in
   `lesson-kit/` changes.
2. The view is a setting of the lesson (`view: 'flat'`), allowed only with the kit look; `build.py`
   rejects it with any other look, so the classic kinds stay as they are. It is not a colour look,
   so `components.json` does not change. Lessons keep the isometric view unless they ask.
3. The isometric view is not in one place. It sits in the kit artwork and in about 20 places in
   `shapes.js` and `layout.js` (corners, routes, packet hops, note corners, badge shift, depth
   order, the burst ring, the floor grid). The flat view replaces the projection behind all of
   them, so the overlap audit, the line checks and the video use the same flat geometry.
4. States are drawn exactly as `player.css` draws them:

   | State | Drawing |
   |---|---|
   | `active` | A yellow pad under the part. The part itself does not change colour |
   | `ok` | A green tick |
   | `error` | The part turns grey and a red cross takes the glyph's place |
   | `dim` | Ghost greys |

   A fully yellow part keeps its kit meaning: outside our control.
5. **Colour carries no story meaning.** Yellow means "now", green means done, red means failed;
   nothing else has a colour. A part is told apart by its name, its place and the camera, never by
   a new colour. This keeps a film to the kit's 4 fills.
6. Lines run on a 2D grid with right-angle bends. Packets use the 5 kit kinds.

## Part B - Three new families

These are not kit components. The kit accepts only a base shape plus a glyph (`merge.py` checks
this), and an editor, a lane or a screen is neither. They are **scene parts** of the engine:
drawn by the video's scene renderer from the kit's tokens and fonts, listed with their meaning and
"not for" in `references/lesson-format.md`.

| Family | Parts | For |
|---|---|---|
| Code | `code-editor` (title bar, line numbers, the marked line), `console` (prompt, input, output), `code-card`, `code-chip` | code explainers, configuration, API calls |
| Timeline | `time-lane`, `history-log`, `timer`, `backoff`, `worker-stop` | durable workflows, retries, schedules, sequences |
| Screen | `screen` (a `mobile-app` or `browser` seen up close: the camera zooms into the device and the screen takes over the frame), `tap`, `screen-state` (loading, done, error) | user journeys; the start and end of an agent flow |

Code colours for films:
- keywords bold;
- names and other text in the code ink;
- strings green (one new token, `--code-str`);
- line numbers dim;
- yellow only for the line being explained.

The kit's `--code-kw` is yellow today. Films override it, so yellow keeps one meaning.

**One story per picture.** A timeline shows one thing. The sheet shows "a worker stops and a new
worker replays the history". A retry with backoff is a different picture. Event names are the real
ones from the source (for Temporal: `WorkflowExecutionStarted`, `ActivityTaskScheduled`,
`ActivityTaskCompleted`), shortened, never invented.

## Part C - A film is a lesson with more kinds of scene

No new file format. A film is a lesson folder (`lesson.js`, `narration.json`, `beats.js`), with
three additions. They are real work in the video, because `film.js` today is one continuous
diagram on one timeline, with no cuts and no step that is not a diagram. `build.py` rejects
unknown step fields, and the video never reads `code`. The new step fields must also come through
`scene-plan.json` and `scene_to_lesson.py`, since `lesson.js` is generated in a course.

1. `view: 'flat'` for the whole film.
2. A step may be a **code scene** or a **screen scene** instead of a diagram. It uses the same
   cues, notes and camera.
3. Transitions between steps, three only for version 1:
   - cut;
   - cross-fade;
   - zoom into a part (the screen scene uses it).

Everything else stays as it is:
- the voice and its cue times;
- `shots` and `focus`;
- sound effects;
- the contact sheets;
- the beat-sync check;
- the offline guard.

Music is left out of version 1. The films are voiced explainers for leaders; music comes back when
a real film asks for it.

## Part D - Gates

Same rule as everywhere: scripts decide before models do. Only the last row is new.

| Gate | Checks |
|---|---|
| engine audit (`build.py --check-only`) | every part is a kit component; no overlaps; the flat view gets the same audit as the isometric one |
| layout (`look.py`) | no text over a part or a line; smallest text 28 px; nothing in the caption band |
| timing (`beat_sync.mjs`) | each change lands within 0.3 s of its words |
| grounding | every spoken or written claim traces to a source |
| **scene check** (new) | a code or screen scene: every line fits its box, text at least 28 px, clear of the caption band |
| **code runs** (new) | every snippet on screen runs offline, and the console shows its real output, captured at build time, never typed by hand |

## What we take from the `code-rendered-video` skill

Ideas only. Our renderer is HTML and GSAP, theirs is WebGL, so none of its code is needed.

| Take | Leave |
|---|---|
| Every frame is a function of time, so a still stands for the film | The WebGL engine and 3D effects |
| Must show / must never show, for each scene | Hand-drawn parts in each film |
| Contact-sheet review, in the order content, layout, polish | Gates that are only people looking |
| An animatic (cards with the voice) before the build | The audience rule that hides code from beginners |
| | Music, until a film needs it |

## How we prove it

1. The owner approves the reference sheet: the look of every part, once.
2. Two 30-second films built only from kit parts:
   - the Decorator film, in flat 2D;
   - an agent flow: a user asks, the agent calls two tools, one times out and is tried again, the
     answer comes back.

   If either needs a part drawn by hand, the part goes into the kit, not into the film.
3. A Sonnet model rebuilds one of them from the skill text alone and passes the gates.

## Decided in this note

- Films live in `system-lessons`, next to the lesson video, because the renderer and the drawing
  code are there.
- Version 1 has three transitions and no music.
- The smallest text in a film is 28 px, as in lesson videos.

## Answered by the owner (2026-12-12, the proposed defaults)

1. **Code on screen.** Films for engineers show real code. Films for leaders show the picture
   without the code.
2. **Size and theme.** 16:9 (1920 x 1080), light theme only.
3. **Grounding a general topic.** The source is the official documentation saved on the laptop
   (for the Decorator film, the Python documentation). The film's claims are checked against it,
   as a lesson's are checked against its sources.
4. **Yellow for "outside our control" (2026-12-13).** In the flat view a part outside our control
   keeps its yellow fill, as in the kit. "Now" stays the yellow pad under a part.

## Build plan

Each slice ends with its gates passing and stills checked by eye. The work is on a branch, because
`~/.claude/skills/system-lessons` is a link to the source and an engine edit goes live at once.

1. **Baseline.** Before any change: `build.py --check-only` output and stills of every example and
   existing lesson, to prove later that isometric pages did not change (MAINTAINING section 5).
2. **Flat view.** `import_kit.py` (flat drawings and outlines), `shapes.js`, `layout.js`,
   `scene.js` and `film.js` (floor), `build.py` (`view`), `lesson-format.md`. Then the sheet's
   section H frame drawn by the engine, compared with the approved picture.
3. **Agent-flow film.** Needs only the flat view. Made in a workspace outside the repo and taken
   through every gate.
4. **Code scene and the code-runs gate**, then the Decorator film, grounded in the Python
   documentation already on the laptop (`pythoncore-3.14-64/Doc/html`).
5. **Timeline and screen parts**, each with a small check of its own, or reported as unproven.
6. **Release.** Minor version bump (1.1.0) in the three manifests and `build_bundle.py`, a
   FIELD-NOTES entry, tests, the dist rebuild, then a Sonnet model rebuilds one film from the skill
   text alone.

### Where each step stands (2026-12-13)

| Step | State |
|---|---|
| 1. Baseline | At release, `build.py --check-only` passes on the three isometric examples and the ten existing lesson pages. A still-by-still comparison with the baseline is not on record in this note |
| 2. Flat view | Done: `view: 'flat'` with the kit look; `journey-flat` and `decorator-flat` pass the engine check |
| 3. Agent-flow film | Done as `journey-flat` (phone screens, a zoom, an agent flow between). It has no `grounding.md` yet, so its grounding check fails |
| 4. Code scene, code-runs gate, Decorator film | Done: `decorator-flat`; `code_runs.py --check` and `grounding_check.py` against the saved Python documentation pass. Frames in `plan/15-decorator-frames/` |
| 5. Timeline and screen parts | In part. Screen scenes and the zoom are in films. The timeline scene has stills only, no film (no local documentation of a durable workflow engine). The timer ring and backoff dots are left out. The page shows a zoom as a fade |
| 6. Release | Done except the last run: version 1.1.0, FIELD-NOTES entry 40, tests, dist rebuilt. Two rounds of Sonnet runs made four films and passed every gate; the second round's fixes are not yet re-run by a fresh Sonnet |

Left to do:
- a fresh Sonnet run of one film from the skill text, after the second round's fixes;
- a person listens to the voice in each film;
- the grounding table for `journey-flat`;
- a timeline film, once a durable workflow engine's documentation is saved on the laptop;
- the timer ring and backoff dots.
