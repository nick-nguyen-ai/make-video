---
name: build
description: Produce the animated page for a governed teaching lesson whose script and scene plan have passed their gates (and its narration and video when asked), using the system-lessons page engine, then look at it by procedure - the engine's audit, pictures of every step at fixed sizes in both themes, a fresh checker's visual form and a side-by-side comparison with the sample lesson - and record the scene and build gates. Use for the production step of the teaching pipeline, not for a free-standing explainer page.
---

# Build: page, narration and video

Read `../../RULES.md` and `../../FIELD-NOTES.md` (notes 21 to 26, 30 to 35) first. Run every command
from the workspace folder. `L` is the lesson folder, `T` its topic folder. `<engine>` is the
`skills/system-lessons` folder of the system-lessons plugin: `python "${CLAUDE_PLUGIN_ROOT}/scripts/doctor.py"`
prints it as its second line, `  <engine> = <folder>`, and again under `page engine`. Use that folder
as it is (it ends in `skills\system-lessons`); `<engine>/template/engine` is the page engine itself.
Read its `references/lesson-format.md` and `references/verification.md`.

Order: steps 1 to 3, then the page voice (required when the scene plan has beats, optional otherwise),
then the beats check, then steps 4 to 8. Both are below the steps.

- Inputs: `verify_stage.py plan-scenes L` prints PASS; the sample pictures in `../../samples/<style>/look/`.
- Outputs: `L/page/lesson.js`, `L/page/dist/<name>.html` (engine), `L/look.json` and `L/look/`
  (script), `L/checks/visual/` (script and checker), `L/build-report.json` (builder), `L/gates.json` (script).
- Gates: scene (its script half) `../../checklists/scene.md`; build `../../checklists/build.md`.

Never start before the script gate has passed (note 27). The script is never rewritten here: a step
that cannot be shown well goes back to skill `write-script`.

## Steps

1. **Read the sample.** Open every picture in `../../samples/<style>/look/`. Your page is not done until
   it is as good as the sample on the visual form's items V1 to V6 (text clear, nothing hidden, drawn
   right, counts match, paths and badges, card on the first screen). Form question V9 compares them.
2. **Scaffold.** Skip this step when `L/page` exists (skill `plan-scenes`, step 7, made it). Otherwise
   run `python <engine>/scripts/new_lesson.py L/page`.
   Expect `L/page/` to hold `index.html`, `engine/` and a starter `lesson.js`.
3. **Page data.**
   1. Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/scene_to_lesson.py" L -o L/page/lesson.js --replace-page --look kit`.
      Expect `wrote L/page/lesson.js: N nodes, M steps, look kit`. Never edit `lesson.js` by hand: fix
      the scene plan (skill `plan-scenes`) or the script.
   2. Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/teach.py" check-scene T --lesson L`. Expect `scene check
      passed: ...`. It records the result with fingerprints of the page and the cited statements;
      `forms.py stage visual` and `verify_stage` read that record while both are unchanged.
   3. Only when a step shows code (`kind: 'code'` in `L/page/lesson.js`): run
      `python "<engine>/scripts/code_runs.py" L/page` (`<engine>` as `doctor.py` prints it). Expect
      `code runs OK: ...`. It runs each program offline and writes its real output to `code-runs.js`;
      the done gate runs it again with `--check` and fails while the console is not that output.
4. **Look.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/look.py" L`. It runs the engine audit, builds the
   page, takes a picture of every step at 1440x900 and 1280x720, light and dark, into `L/look/`, and
   drives the built page in a headless browser (`page_checks.mjs`, a temporary profile, no server,
   always stopped). Expect `look L: PASS (audit passed, 0 warning(s), N of N pictures ..., 9 of 9 page
   checks passed)` (10 with beats). It records the audit in `L/look.json`; the build gate reads it there.
   1. On an audit error or warning, fix it in the scene plan (move parts apart, shorten a label) and go
      back to step 3. While you try fixes, run only the audit: step 3's `scene_to_lesson.py` command,
      then `python "${CLAUDE_PLUGIN_ROOT}/scripts/look.py" L --audit-only` (under a second: no pictures,
      no page checks, no voice; it writes no `look.json`). The audit includes the line rules: expect
      `line checks: PASS`. A `line check:` line names the step and the fault, measured on the path the
      page draws: a line (or a packet's path) that runs through a part or a name tag it does not
      connect (move a part off the line, or give the connection `"bend": "x"` or `"y"` so it turns its
      corner the other way). An `ADVISORY line check:` line names a packet label longer than its line: it
      does not fail; look at that step's picture, and if the label crowds a part or a name tag, shorten
      it or stand the two parts further apart. For a note the audit could put on no side
      ("no side is free"), it prints a `hint:` line: the parts next to that note's part on screen and
      the sides with nothing next to it. Try naming a clear side in the note's `"side"` first, then a
      full grid step (6 to 7) more room, or a place on the edge of the picture. Shortening helps only
      when a shorter note fits the gap. A note on a lit part that overlaps the part's own highlight or
      name tag on every side is the exception: make it one line, and keep one note on that part. A
      note has no `dx` or `dy`. When you change a note's words, change the beat that shows it too:
      the two must match word for word. Run the full `look.py L` once the audit passes.
   2. On a failed page check (Next, Back, Replay, Play all, theme toggle, every part reachable at
      1280x720, labels readable at 1280x720), fix the scene plan or report the engine fault, and go back
      to step 3. No checker answers these. `labels readable` fails when a step's smallest text is under
      9 px. The canvas fits the box round the step's parts, names and notes, so the text shrinks as that
      box grows; the message says on which screen axis the box is too big (left to right is x - y on the
      plan, top to bottom is x + y), how far the parts spread on it, and the spread that fits. Bring it in
      by moving a lesson-only part to a free place inside the spread the cast parts already use, by
      shortening the notes on the outermost parts, or by leaving out a cast part the lesson's story does
      not use. A cast place changes only in `C/cast.json` (skill `plan-course`, step 4, then
      `teach.py cast C` and the stale checks); if the cast alone fills the room (`teach.py cast C` says
      so), stop and report: the cast needs a closer grid (skill `plan-course`, "The cast").
      The layout should already be settled (skill `plan-scenes`, step 7). A changed place changes no
      scene verdict (places are the visual form's to judge), but an added or removed connection,
      packet or beat, or a changed word in the plan (a `change`, the `layout` sentence's step text),
      sends that step to a checker again.
   3. A phone-width line marked `ADVISORY` does not block. Fix it when you can; otherwise list it in
      `could_not_do`.
   4. A lesson with beats also gets a picture at each beat (`L/look/beats-1280x720-light/step-NN-beat-K.png`:
      the step after K of its beats; K = 0 is its opening picture) and the page check `beats follow the
      voice` (see "Beats" below).
5. **Visual check.** Follow RULES.md "Starting a checker" with form `visual`, target L and
   `prompts/check-visual.md`.
   1. Run `forms.py stage visual L`. It refuses while a page check fails. Its first line counts the units:
      the step pictures (steps times 2 sizes times 2 themes), the beat pictures and the lesson question
      V9. `snapshots_reviewed` in the build report is the pictures without V9. It sends only the pictures
      whose inputs changed (the step's page data, the engine, size and theme), and the lesson question
      V9 only when the lesson-wide data or the sample changed. A new capture of the same page sends
      nothing.
   2. Run `forms.py ready visual L` right before you start the checker. On `NOT READY`, stage again.
   3. Start one NEW checker that can open images and send it exactly the text of the message file that
      `stage` and `ready` print (`checks/visual/prompt-run-1.md`: `prompts/check-visual.md` with the run
      folder's absolute path filled in). It needs no browser.
   4. Record its tokens with the command `stage` printed, `forms.py tokens visual L --run 1 --tokens <n>`
      (the same `--run 1` in every round; add the split when you have it), then run `forms.py check
      visual L`.
   5. On `DISPUTE`, run `forms.py stage visual L --dispute`, start one NEW checker per printed folder
      (each holds only the flagged pictures), record their tokens, and check again.
   6. Expect `form visual <id>: PASS`. For each blocking line, fix the scene plan, then go back to step
      3. The next round sends only the pictures that changed.
6. **Build report.** Write `L/build-report.json` (fields below) after the visual form passes, for this
   build. Read the file first if it exists and write it whole again: a report left from an earlier round
   fails the gate. `visual_result` is the id the visual form printed in its PASS line
   (`form visual L: PASS (result <id>; ...)`), `steps` is the script's number of steps and
   `snapshots_reviewed` the number of pictures `look.py` took. List in `could_not_do` everything not
   checked, and every advisory phone-width line that is still open.
7. **Evidence.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/gates.py" T L`. It finds the lesson's reader
   file in `T/evaluation/reader/` (the one named `<n>-<lesson id>.txt`; give `--reader-file <n>-<id>.txt`,
   the name only, when there are several). Expect `script: passed`, `scene: passed`, `build: passed`; a
   `NOT passed` line says which part of the evidence failed.
8. **Done gate.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/verify_stage.py" build L`.
   Expect `verify_stage build L: PASS`. You are not done until it prints PASS.

After any engine change, run steps 4 to 8 for every existing lesson, not only this one (note 35).

### `build-report.json`

```json
{ "visual_result": "3f9a1c0b7d2e", "steps": 8, "scene_check": "<the check-scene line>",
  "snapshots_reviewed": 32, "visual_issues_fixed": ["step 3: the Instructions tag touched the agent block; moved it up"],
  "could_not_do": ["..."] }
```

`gates.py` reads `snapshots_reviewed` and `could_not_do` from here; the engine audit it reads from
`look.json`, which `look.py` writes (copy no audit line by hand). Never claim a check that did not run.
`verify_stage` trusts `look.json` and the visual form, not this file; it checks only that this file is
of this build (`visual_result`, `steps`, `snapshots_reviewed`).

## Page voice (a Voice button that reads each step card aloud)

Required when the scene plan has beats: the beats are timed to the voice's sentences, and the build
stage checks them against it. Optional otherwise. Do it after step 3 and before step 4, so the pictures
show the page as it ships.

1. Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/page_voice.py" make L`. It speaks each step's title and
   body paragraphs from `script.json` (not the background line) with the local Kokoro voice
   (`am_puck`, speed 0.92) through the video template's offline runner, and writes
   `L/page/voice/step-NN.mp3`, `voice.json` and `voice.js`. Expect `voice text check L: PASS`. If it
   prints `STOP` (the voice tried to reach the network, or the model is not on the machine), stop and
   report; never download it here. A `warning: ... words a second` means listen to that step.
2. Steps 4 to 8 as usual: `look.py` builds the page with the sound inlined (`build.py`), the pictures
   show the Voice button, and `verify_stage build L` adds the line `voice says the step cards`.
3. After the script changes, run `make` again: only changed steps are spoken again.
4. Play all waits for each step's sound to finish before it moves on.
5. Bridges (optional, spoken only): `L/page/voice/bridges.json` holds, per step, a `before` line that
   recalls the previous step and an `after` line that says what the next step covers; step 1 has no
   `before`, and the last step's `after` closes the lesson ("That's the end of this lesson."):
   `{"steps": [{"step": 1, "after": "..."}, {"step": 2, "before": "...", "after": "..."}]}`.
   A lesson with a storyboard already links most of its steps on the card: a step that ends on its
   hand-over question leads into the next, which opens by picking it up. Give that link no bridge: no
   `after` on the step that ends on a question and no `before` on the step after it;
   `page_voice.py` refuses them (`... ends on its hand-over question, which replaces this bridge;
   remove the line`). A step that ends without a question keeps its bridges, and the last step keeps
   its closing `after`. A lesson from before storyboards keeps every bridge.
   Write them with ONE fresh writer agent for the whole course (give it each step's title and card
   text; record its tokens). Rules, checked by `page_voice.py` before it speaks and again by
   `verify_stage`: one sentence of at most 25 words (aim for 15); no digits and no number words, not
   even "one" or "first"; nothing code-shaped (backticks, underscores, camelCase); no em dash; every
   capitalised or technical word must appear in the title or card of the step the line refers to (a
   closing line may name none); no new facts. Rewrite a failing line by hand; do not start a second
   writer. The card on screen does not change: the voice says `before`, the card word for word, then
   `after`, and `voice.json` keeps them apart (`before`, `card`, `after`). Then run `make` again and
   steps 4 to 8: the new sound changes the built page, so `look.py` runs again. When every picture
   comes out byte for byte the same, `look.py` records that the earlier `look.json` still describes
   them (`same_page_as`), and `forms.py stage visual` then keeps every visual verdict with no checker
   run; the scene check does not read the sound at all.

## Beats: checking that the picture follows the voice

For a scene plan with `beats` (skill `plan-scenes`). Do it after the page voice and before step 5.

1. Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/rules.py" plan-scenes L` once the voice is made. The
   spacing rule now uses the voice's real sentence times. On `apart`, drop or move one of the two
   beats in the scene plan, run step 3 again (no new voice is needed: the words did not change).
2. In step 4, `look.py` runs `beat_sync.mjs`: headless Chrome plays the built page with the Voice on
   (a real click), arrives at every step with beats, and reads `audio.currentTime` in the first frame
   each beat's change is on screen. Expect `page check beats follow the voice: PASS (N beats, each
   within 0.3 s of its sentence (worst ...))`. It takes about as long as the steps' sound up to their
   last beat. A beat that never lands or lands late is an engine or voice fault: report it; do not
   loosen the check.
3. Open the beat pictures with the step pictures: the opening picture must already make sense, each
   beat adds one thing in place, and nothing a beat adds covers a label. The visual checker sees them
   as ordinary pictures.
4. Play two steps yourself with the Voice on (or ask the person in review mode): each change should
   land as its sentence begins, never crowded. No script replaces this.

## Narration and video (only when the form includes video)

1. Narration is the approved `narration` field of each step, checked at the script gate. Write no new spoken text.
2. Follow `<engine>/references/video.md`. Apply the topic's pronunciation list; the voice is local.
3. Bundle fonts and the animation library locally and render with the network off. If a render
   needs the network, stop and report (note 30).
4. Say in the report when the video template does not match the course look (note 31).
5. Hold the video until a person has listened once (note 32). The page can go ahead.

## When to stop for a person

The two checker rounds of rule 6 are spent at the build gate (open items in `_review/<lesson>-open.md`). In review mode: after step 8 prints PASS.
