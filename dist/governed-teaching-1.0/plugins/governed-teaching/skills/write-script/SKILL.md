---
name: write-script
description: Write and gate the script.json of one governed teaching note or lesson in a story style, citing only Verified and Current statements, then run the script gate - exact number, name, qualifier and story checks by script, sentences the script settles kept from the checkers, a grounding form filled by one fresh checker (two more only on a dispute, combined by vote), and a first-time reader form. Use when drafting, revising or re-checking the words of a lesson or note (and its narration when a video is wanted), before any scene is planned.
---

# Write script: the words of a lesson, and the script gate

Read `../../RULES.md` and `../../FIELD-NOTES.md` (notes 11 to 13, 16 to 20, 27) first. Run every
command from the workspace folder.

`L` is the lesson folder: `T/courses/<course>/lessons/<slug>/`, a course introduction
`T/courses/<course>/intro/`, or a note `T/notes/<slug>/`. The script is finished and passes its gate
before any scene is planned or page built (note 27).

- Inputs: Verified statements in `T/knowledge/`; for a course lesson, the course plan (its
  `verify_stage.py plan-course` prints PASS); the style file `../../story-styles/<style>.yaml`; the
  sample `../../samples/<style>/script.json`.
- Outputs: `L/script.json` (builder; the script adds `built_from`), `L/grounding-report.json`,
  `L/checks/grounding/` and `L/checks/reader/` (scripts and checkers), `L/gates.json` (script).
- Gate: `../../checklists/script.md`.

## Steps

1. **Read the sample.** Read `../../samples/<style>/script.json`. Your script is not done until it is as
   good as the sample on: opening on a situation, one new idea per step, the carried example in every
   step, short plain sentences, one-line background, a last step that answers the question (form
   question G11 compares them). If the sample is missing, `verify_stage` fails: report it.
2. **Write `L/script.json`** (format and writing rules below). For every sentence, find the words in a
   cited statement that say it; if you cannot, delete the sentence (note 16). List every technical
   word as assumed (in `assumed_terms` and the `prerequisite` line), explained in a step (`terms`),
   or explained in a `background` line (note 18).
3. **Exact checks.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/teach.py" check-script T --lesson L`.
   Expect `exact checks passed: ...`. Fix what every `warning:` line names. The checks include the
   qualifier rule: a sentence drawn from one clause of a cited statement keeps that clause's
   qualifiers ("by default", "can", "if specified", and the topic's scope phrases in `profile.yaml`
   `grounding.qualifiers`). A course-meta sentence ("The first lesson shows ...") must name a lesson
   that exists and say what the course plan says of it.
4. **Exact rules.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/rules.py" write-script L`.
   Expect `rules write-script: PASS`. After any fix, go back to step 3.
5. **See what goes to the checker.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/settle.py" L`. Each
   sentence is `settled` (a cited statement's own words, no checker reads it), `course-meta` (checked
   against the course plan, no checker reads it) or `judge`. Expect the last line to end in `PASS`.
6. **Packs.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/packs.py" T <lesson> [<lesson> ...]` with every
   lesson of the course in reading order, in one call. Expect `packs written for N lessons`.
7. **Grounding (one checker, two more on a dispute).** Follow RULES.md "Starting a checker" with form
   `grounding`, target L and `prompts/judge-grounding.md`:
   1. `forms.py stage grounding L`. Only the `judge` sentences, and the step and lesson questions
      whose inputs changed, go to the checker.
   2. `forms.py ready grounding L` right before the checker starts. On `NOT READY`, stage again. Edit
      nothing the form reads until step 4 has run.
   3. One NEW checker on the run folder; when it finishes, record its tokens with the command `stage`
      printed: `forms.py tokens grounding L --run 1 --tokens <n>` (`--model opus` when it was not
      `sonnet`). Type `--run 1` in every round: the record goes to the round staged now. Dispute
      checkers are `--run 2` and `--run 3`.
   4. `forms.py check grounding L`. On `INCOMPLETE`, the same checker repairs from `fix.md`. On
      `DISPUTE`, either run `forms.py stage grounding L --dispute`, start two NEW checkers and check
      again, or concede: fix the flagged sentence and stage again. Every sentence run 1 did not flag is
      kept either way, so only the changed sentence goes back.
   5. Expect `form grounding <id>: PASS`. A blocking line needs two of three runs on the same sentence
      and question; fix that sentence. Advisory lines (G12 joins, single-run flags): improve the lesson
      when it is cheap.
8. **First-time reader.** The same procedure with form `reader` and `prompts/first-time-reader.md`.
   `stage` fills `{LEVEL}` in `prompt-run-1.md` from `learner.level` in `T/profile.yaml`; send that
   file's text as it is.
   1. The reader reads this lesson and `earlier.txt`: the words earlier lessons explained or assumed
      that this lesson uses, with the words that explained them. Its result goes stale only when one of
      those changes, not on any other edit to an earlier lesson.
   2. `forms.py stage reader L` says `no checker needed: the recorded result stands` while the result is
      current; start no checker then.
   3. A blocking word is either explained in a step or a background line, or declared in
      `assumed_terms` and the `prerequisite` when the level allows it; then go back to step 3.
9. **Evidence.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/gates.py" T L --reader-file <n>-<id>.txt`
   (add `--kind note` for a note; the file name is in `T/evaluation/reader/`). Expect `script: passed`.
   For a lesson, `scene` and `build` show `NOT passed` until skills `plan-scenes` and `build` have run.
10. **Done gate.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/verify_stage.py" write-script L`.
    Expect `verify_stage write-script L: PASS`. You are not done until it prints PASS. Its `COST` line
    is the stage's checker runs, units sent and tokens: copy it into your report.

When a form fails, fix the script, then run steps 3 to 10 again. The second round re-checks only the
sentences that changed (a kept verdict stays while its sentence and cited statements are the same),
plus the lesson questions (G8 to G11) if the step order or the last step changed. After two rounds,
`forms.py check` writes `_review/<id>-open.md` and you stop for the person (RULES.md rule 6).

## `script.json`

```json
{ "id": "02-using-tools", "title": "...", "question": "one question the lesson answers",
  "answer": "the answer in one sentence", "level": "beginner", "story_style": "walkthrough",
  "prerequisite": "shown to the reader; names every assumed term", "assumed_terms": ["Python", "function"],
  "carried_example": ["dice game"],
  "terms": [{"term": "tool return", "step": 5}],
  "steps": [{ "title": "at most six words", "body": ["paragraph", "paragraph"],
              "note": {"title": "Key idea", "text": "one sentence"},
              "background": "general knowledge, marked on screen as not from the source; no numbers, no API names",
              "narration": "only when a video is wanted: the spoken text of this step",
              "cites": ["statement-id"] }],
  "check_questions": [{"q": "...", "a": "...", "cites": ["statement-id"]}] }
```

`id` is the folder name. `note`, `background`, `narration` and `assumed_terms` are optional. A step may
carry an `illustration` (an invented example, marked to the learner, with no real number or name)
unless the profile sets `grounding.illustrations: off`.

## Writing rules (scripts check the ones marked *)

- * The style's step range (a note: 3 to 5); at most 60 words and two paragraphs per step body; a title of at most six words.
- One new idea per step.
- Use the documentation's own wording for facts. Paraphrase is where errors enter.
- * Exact API names in backticks, and only names found in the step's cited statements.
- * No digits, number words (one to ten) or counting words ("once", "twice") unless one cited
  statement has that number and the same subject. Use "a", "a single", "another" (note 11).
  Ordinals ("first", "second") are not checked by script, so the grounding checkers must judge any
  order or count they imply.
- * Keep every qualifier: "by default", "can", "if specified", the topic's scope phrases (script);
  "in the example", "on the text output path" (checker, G4).
- * A sentence about the course itself ("The second lesson shows ...") names a lesson that exists and
  says what the course plan says of it. No checker reads it.
- Never add a reason, a consequence or a generalisation the statement does not contain.
- Two cited facts may share a sentence, and a short linking sentence may restate what the step
  shows, when the joining words add nothing: no cause ("so", "because"), no order or time ("then",
  "when it arrives"), no condition, no comparison or generalisation and no new fact (form G2; the
  join itself is only advisory, G12). A sentence that states a fact no cited statement says is
  always blocking.
- When the source splits a fact by case, state the case the lesson's example is in first (note 17).
- * A term is explained in the step listed for it, never used earlier. One word, one meaning per course (note 19).
- * The carried example is named in every step. The last step answers the opening question.
- * General knowledge goes in `background`, one line, never in `body`.
- * The key idea (`note.text`) is one sentence. No long dash anywhere in our own text.
- * Every assumed term is in the `prerequisite` line, or in an earlier lesson of the course.
- * Check questions cite Verified statements, and their numbers and names are in them.
- Never cite a different statement that "also sort of says it" to get past a rejected one (note 13).
- * Narration has the same numbers as the body; it says the same facts, no more and no fewer.

## Calibration and auto mode

Auto mode is switched on per topic only after the checker has been measured against planted errors
(detection overall, for critical errors, and the false alarm rate) and the owner has agreed.
`python "${CLAUDE_PLUGIN_ROOT}/scripts/calibrate.py" make|exact|score --topic T ...` plants and scores.
Calibration from before form `grounding` version 3 does not count (version 4 only relaxed joined facts), and `calibrate.py` does not yet
stage the form (its checker prompt and folders predate it). Until calibration of the form flow is
scripted and run, stay in review mode.

## When to stop for a person

- A grounding or reader failure after the two checker rounds (case 3, rule 6), in both modes: the
  open items are in `_review/<id>-open.md`.
- A gap the course plan does not settle (case 2).
- In review mode: after step 10 prints PASS, before scenes are planned.
