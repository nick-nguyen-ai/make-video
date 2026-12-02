---
name: build
description: Produce the animated page for a governed teaching lesson whose script and scene plan have passed their gates (and its narration and video when asked), using the system-lessons page engine, then look at it by procedure - the engine's audit, pictures of every step at fixed sizes in both themes, a fresh checker's visual form and a side-by-side comparison with the sample lesson - and record the scene and build gates. Use for the production step of the teaching pipeline, not for a free-standing explainer page.
---

# Build: page, narration and video

Read `../../RULES.md` and `../../FIELD-NOTES.md` (notes 21 to 26, 30 to 35) first. Run every command
from the workspace folder. `L` is the lesson folder. `<engine>` is the `skills/system-lessons` folder
of the system-lessons plugin; read its `references/lesson-format.md` and `references/verification.md`.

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
2. **Scaffold.** Run `python <engine>/scripts/new_lesson.py L/page`.
   Expect `L/page/` to hold `index.html`, `engine/` and a starter `lesson.js`.
3. **Page data.**
   1. Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/scene_to_lesson.py" L -o L/page/lesson.js --replace-page --look kit`.
      Expect `wrote L/page/lesson.js: N nodes, M steps, look kit`. Never edit `lesson.js` by hand: fix
      the scene plan (skill `plan-scenes`) or the script.
   2. Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/teach.py" check-scene T --lesson L`. Expect `scene check
      passed: ...`. It records the result with fingerprints of the page and the cited statements;
      `forms.py stage visual` and `verify_stage` read that record while both are unchanged.
4. **Look.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/look.py" L`. It runs the engine audit, builds the
   page, takes a picture of every step at 1440x900 and 1280x720, light and dark, into `L/look/`, and
   drives the built page in a headless browser (`page_checks.mjs`, a temporary profile, no server,
   always stopped). Expect `look L: PASS (audit passed, 0 warning(s), N of N pictures ..., 8 of 8 page
   checks passed)`.
   1. On an audit error or warning, fix it in the scene plan (move parts apart, shorten a label) and go
      back to step 3.
   2. On a failed page check (Next, Back, Replay, Play all, theme toggle, every part reachable at
      1280x720), fix the scene plan or report the engine fault, and go back to step 3. No checker
      answers these.
   3. A phone-width line marked `ADVISORY` does not block. Fix it when you can; otherwise list it in
      `could_not_do`.
5. **Visual check.** Follow RULES.md "Starting a checker" with form `visual`, target L and
   `prompts/check-visual.md`.
   1. Run `forms.py stage visual L`. It refuses while a page check fails. It sends only the pictures
      whose inputs changed (the step's page data, the engine, size and theme), and the lesson question
      V9 only when the lesson-wide data or the sample changed. A new capture of the same page sends
      nothing.
   2. Run `forms.py ready visual L` right before you start the checker. On `NOT READY`, stage again.
   3. Start one NEW checker that can open images, on the printed folder. It needs no browser.
   4. Record its tokens (`forms.py tokens`, with the split when you have it), then run `forms.py check
      visual L`.
   5. On `DISPUTE`, run `forms.py stage visual L --dispute`, start one NEW checker per printed folder
      (each holds only the flagged pictures), record their tokens, and check again.
   6. Expect `form visual <id>: PASS`. For each blocking line, fix the scene plan, then go back to step
      3. The next round sends only the pictures that changed.
6. **Build report.** Write `L/build-report.json` (fields below). List in `could_not_do` everything not
   checked, and every advisory phone-width line that is still open.
7. **Evidence.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/gates.py" T L --reader-file <n>-<id>.txt`.
   Expect `script: passed`, `scene: passed`, `build: passed`.
8. **Done gate.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/verify_stage.py" build L`.
   Expect `verify_stage build L: PASS`. You are not done until it prints PASS.

After any engine change, run steps 4 to 8 for every existing lesson, not only this one (note 35).

### `build-report.json`

```json
{ "steps": 8, "build_check": "<the audit line from look.py>", "scene_check": "<the check-scene line>",
  "snapshots_reviewed": 32, "visual_issues_fixed": ["step 3: the Instructions tag touched the agent block; moved it up"],
  "could_not_do": ["..."] }
```

`gates.py` reads `build_check`, `snapshots_reviewed` and `could_not_do`. Copy the lines; never claim a
check that did not run. `verify_stage` trusts `look.json` and the visual form, not this file.

## Page voice (optional: a Voice button that reads each step card aloud)

Do it after step 3 and before step 4, so the pictures show the page as it ships.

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

## Narration and video (only when the form includes video)

1. Narration is the approved `narration` field of each step, checked at the script gate. Write no new spoken text.
2. Follow `<engine>/references/video.md`. Apply the topic's pronunciation list; the voice is local.
3. Bundle fonts and the animation library locally and render with the network off. If a render
   needs the network, stop and report (note 30).
4. Say in the report when the video template does not match the course look (note 31).
5. Hold the video until a person has listened once (note 32). The page can go ahead.

## When to stop for a person

The two checker rounds of rule 6 are spent at the build gate (open items in `_review/<lesson>-open.md`). In review mode: after step 8 prints PASS.
