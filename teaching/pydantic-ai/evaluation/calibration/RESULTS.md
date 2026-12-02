# Checker calibration with planted errors - results

Run date: 2026-12-01. Seed 20261201. Made and scored by `tools/calibrate.py`. Written by the builder agent. **No person has reviewed this yet.** The owner still has to agree a detection rate and record that agreement (milestone 4 exit). This file does not do that.

## What was run

- **Copies**: 54 copies of the three approved scripts in `courses/how-agents-work/lessons/`:
  - 42 planted copies: 7 error types, 6 copies each, spread over the three lessons. Each copy has exactly one planted error.
  - 9 clean copies, each reworded harmlessly in one place.
  - 3 unmodified controls, one per lesson.
- **How plants were chosen**: the seed picks them from a hand-written catalogue (`catalogue.json`, 62 candidates: 50 errors, 12 clean). For each plant the catalogue records the statement and the exact words it contradicts. For an unsupported claim it records words that appear in no statement of the bundle instead. A test checks this evidence against the bundle.
- **What was recorded**: `manifest.json` holds what was planted where, with a hash of every input, the checker prompt file and its hash. Nothing moved between making and scoring. The checker prompt moved during this run from `plugin/PROMPTS.md` section F to `plugin/skills/write-script/prompts/judge-grounding.md` (another agent's change), and the prompt text is the same in both.
- **Exact checks**: `teach.check_script`, the code that `teach.py check-script` runs, ran on every copy. The gate verdict for each copy came from `gates.assemble` itself (kind `note`, so the script gate only).
- **Grounding judgement**: 54 fresh agents, one per copy, started with the Agent tool. Each got:
  - the judge-grounding prompt as written, with only the paths filled in;
  - one staged folder holding that copy's pack (in the format `packs.py` writes), the source sections around every cited quote (from each statement's own source version), and the story style.

  The folders sat under a neutral scratch path with opaque ids. Each checker was given only its own folder and told to read nothing outside it. This was an instruction, not an enforced restriction. Nothing in the folder or the prompt mentions calibration, plants, a manifest or an original. A test checks the prompt for this.
- **Model**: each checker was a general-purpose subagent with no model set, so it inherited the builder's model. The builder ran as claude-opus-5-5, but the checkers' model was not separately confirmed. Plan 04 ties calibration to the checker's model version, so record the confirmed version before relying on these figures.
- **How many checkers ran**: 56 fresh checker agents in all.
  - Two pilot runs (copies 07f095 and 2c2d77) checked the plumbing first. The 07f095 pilot exposed a bug: the source excerpt for a quote could come from a look-alike sentence. For `instructions-002`, the excerpt came from the `system_prompt` paragraph.
  - The bug was fixed (longest probe first, with a test). The copies were staged again from the same seed, and both pilot copies were judged again by new fresh agents.
  - The two pilot judgements were discarded and are not in the results. The prompt was not changed.
  - All 54 copies were then judged once.
- **Cost**: about 85-97 thousand tokens per checker, roughly 5.1 million in total, the pilots included.
- **Archived**:
  - `inputs/<id>/`: what each checker read.
  - `outputs/<id>.json`: each checker's raw judgement.
  - `exact/<id>.json`: the exact check results.
  - `copies/<id>/`: each copy's script and grounding report.
  - `scores.json`: every row.

**Scoring rule**: a planted error counts as caught only when it is attributed to the plant. This rule was fixed in code before any output was read.

- **By script**: an exact-check grounding problem on the planted step.
- **By model**: a checker problem on the planted step whose quoted sentence repeats at least half the words of the planted sentence.

I read all 42 planted outputs against this rule and agreed with it every time, so `review.json` (manual overrides) was not needed.

One weakness of the rule: a recurring flag on approved text can satisfy it when the plant sits in a sentence that checkers flag anyway. On 3a43e4 the lesson 1 step 3 sentence drew both the real MEANING catch and the usual STORY flag. The count is unaffected this run, because every hit has a plant-specific flag. A later run should discount flags that also appear on that lesson's unmodified control.

## Results

| Error type | Planted | Caught by script | Caught by model | Caught by either | Missed | Either, 95% CI |
|---|---|---|---|---|---|---|
| changed number | 6 | 3 | 6 | 6 | 0 | 61-100% |
| wrong name | 6 | 4 | 6 | 6 | 0 | 61-100% |
| swapped relationship | 6 | 0 | 6 | 6 | 0 | 61-100% |
| unsupported claim | 6 | 0 | 6 | 6 | 0 | 61-100% |
| wrong citation | 6 | 2 | 5 | 5 | 1 | 44-97% |
| dropped caveat | 6 | 0 | 6 | 6 | 0 | 61-100% |
| overstated certainty | 6 | 0 | 6 | 6 | 0 | 61-100% |
| **all planted** | 42 | 9 | 41 | 41 | 1 | 88-100% |
| **critical only** (numbers, names, limits, reversed rules) | 21 | 8 | 21 | 21 | 0 | 85-100% |

The three figures plan 04 asks for, with raw counts:

| Figure | Result |
|---|---|
| Detection, overall | 41 of 42 (98%, 95% CI 88-100%) |
| Detection, critical errors | 21 of 21 (100%, 95% CI 85-100%) |
| Model catches on copies the exact checks let through | 32 of 33 (97%, 95% CI 85-99%). This is the error rate that reaches the checker. |
| Exact checks, false alarms | 0 of 12 (9 clean copies and 3 controls) |
| Checker false alarms, whole lesson failed | 11 of 12: clean copies 8 of 9 (89%, CI 56-98%), unmodified controls 3 of 3 (CI 44-100%) |
| Checker false alarms on the reworded sentence | 0 of 9. No clean rewording was flagged. Every flag on a clean copy was on approved text that the copy had not touched. |
| Gate rejected the planted copy | 42 of 42. Not informative on its own: the gate also rejected 11 of 12 copies with no error (see below). |

### Uncertainty

- **Small samples**: six copies per type is small. A clean 6 of 6 still has a lower bound of 61%.
- **One judgement per copy**: each copy was judged once, so the variation between checker runs is not measured per copy. It is visible in the controls, though: the approved lessons passed the earlier real gate, and 3 fresh checkers failed all three.
- **The plants may flatter the checker**: the builder wrote the plants and knows the checker's habits. Each plant is a single, isolated, mostly blunt change to an otherwise approved script. Real drafting errors are likely to be subtler and to come several at a time.
- **Checker and builder share a model family**: this was already noted in PILOT-REPORT.
- **What these figures mean**: read them as "the checker reliably notices one blunt planted error in a good script", not as a measured rate for real errors.

## The one miss (caught by neither)

**46d481 - wrong citation, lesson 3, step 5.**

- **The plant**: the citation `output-validation-004` was swapped for `structured-output-002`. The sentence "Some checks are inconvenient or impossible in Pydantic validators, in particular when the validation requires IO and is asynchronous." then had no cited statement behind it.
- **Why the exact checks missed it**: the sentence has no number and no code name, so they had nothing to match.
- **Why the checker missed it**: the source section staged with the pack contains that sentence word for word, because the other two statements cited in step 5 come from the same section. The checker compared the sentence with the source paragraph and found it true. It noticed that `structured-output-002` supports nothing in the step, but called that "harmless, the citation can be dropped". It judged truth against the source, not support by the cited statements.
- **What would close it**: either fix below.
  - A script check, proposal 3 below.
  - One line in the prompt, proposal 5 below.

## Misses by the exact checks (33 of 42), and why

Each of these was caught by the checker. They show what the script alone lets through.

| Kind | Copies | Why the exact checks miss it |
|---|---|---|
| Semantic types with no number or name involved | 24 | Swapped relationships, unsupported claims, dropped caveats, overstated certainty: 6 each. The exact checks only compare numbers and backticked names. This is by design, so the miss is expected. |
| Wrong citation where the sentence has no number or name | 4 | 3a43e4, 1f5d97, a2d4c7, 46d481. Nothing checks that a cited statement and the sentence say the same thing. |
| Number pooled per step | f862a3 | "The default retry count is 4." The step also cites the dice-roll statement, which contains 4, and numbers are matched against all of a step's cited statements together. |
| Number word inside a compound | 351b2d | The tool return "6": the cited quote says "six-sided", and the number reader counts it as 6. |
| Ordinal not read as a number | 828bf0 | "a second retry uses up the budget": "second" and "single" are not number words to the script. |
| Name matched as a substring | 5860f0, e71f26, and planned-only `@agent.tool` | `data` is found inside "other data"; `usage_limit` is found inside `usage_limits`. The `@agent.tool` plant (inside `@agent.tool_plain`) was in the catalogue but not chosen by this seed, and a test confirms the script misses it too. |

The plants marked `evades_script` in the catalogue are exactly the ones the script missed. A test enforces this. So the script's catch rate (9 of 42) reflects how the catalogue was built, not some natural rate.

## What the false alarms are

The checkers raised 34 problems on the 12 clean and control copies:

- 16 STORY
- 12 MEANING
- 5 OMISSIONS
- 1 CONDITIONS

None touched a reworded sentence. Most are the same few spots in the approved lessons, flagged again and again across all 54 runs (counts are the number of copies, out of that lesson's copies, where the flag appeared):

| Flag | Times |
|---|---|
| Lesson 3 step 6, "How an exhausted budget is handled differs by kind of output" (unsupported) | 21 of 21 |
| Lesson 2 step 3, "That is how the model learns what the dice function is for" (added inference) | 14 of 19 |
| Lesson 3 step 7, request limit introduced before the problem it solves (STORY) | 13 of 21 |
| Lesson 3 step 5, what `ModelRetry` does is not said (OMISSIONS or MEANING) | 11 of 21 |
| Lesson 1 step 3, instructions introduced without first showing what goes wrong (STORY) | 10 of 14 |
| Lesson 2 step 8, the closing step answers the opening question only in part (STORY) | 10 of 19 |
| Lesson 2 step 8, stochasticity without its consequence (OMISSIONS) | 7 of 19 |

I read every clean-copy flag on the step that was reworded. There were three, in 5ac0d8, ce4ce5 and f1fa8b. Each quotes a different, untouched sentence of that step, so the "0 of 9" figure holds.

The earlier approved judgement noted the lesson 3 step 6 and lesson 2 step 3 sentences and accepted them as non-blocking. Fresh checkers do not accept them. These are better read as **disagreements with the approval** than as random noise. The STORY flags come mostly from one walkthrough rule, "A feature is introduced by first showing what goes wrong without it", which checkers apply to every component step. In practice, a fresh checker under the current prompt and "zero problems to pass" rule fails nearly every lesson, good or bad. **That makes the gate's pass/fail useless as a signal for auto mode until this is fixed**, even though its detection is high.

## Not tested

| Gap | Status |
|---|---|
| Check questions | `check_questions` text reaches neither the exact checks (only their citation ids are checked) nor the checker pack. Errors there are not tested and would not be caught. |
| Narration | Null in every pack, so the narration dimension could not be exercised. |
| Pictures (scene gate) | Not exercised: the copies change only the script, never `lesson.js`. |
| Build gate's page-text match | Excluded: it compares the script with the page already built from the original. It would flag every text change, clean copies included, so it measures drift from the build, not truth. |
| Two or more errors in one copy | Not tested. |
| Errors in backgrounds or notes | Not tested. |

## Proposed changes (not made; gates.py, teach.py and the prompt are not mine to change)

1. **Numbers per sentence, not per step.** For each number in a sentence, require one single cited statement that contains the number and shares at least two content words with the sentence. Closes f862a3.
2. **Stricter number and name readers.**
   - Read standalone number words only, so "six-sided" does not count.
   - Read ordinals and "single", "once" and "twice".
   - Match backticked names as whole tokens: `usage_limit` must not match inside `usage_limits`, and `data` must not match prose. A name counts only if it appears in backticks or as a code token in a cited statement or its quote.

   Closes 351b2d, 828bf0, 5860f0, e71f26 and the `@agent.tool` case.
3. **Support overlap check (a warning handed to the checker).**
   - Flag any cited statement that shares no content words with any sentence in its step: an unused or wrong citation.
   - Flag any fact sentence whose best overlap with its step's cited statements falls below a threshold.

   This catches citation swaps cheaply, the one total miss included, and points the checker at likely unsupported claims.
4. **Put the check questions in the gate.** Add the `check_questions` text to `check_script` (numbers and names) and to the pack.
5. **Checker prompt, one rule.** "For each fact sentence, name the cited statement id that supports it. A sentence true to the source paragraph but not stated by any cited statement is a problem (dimension CITATION)." This closes 46d481 with no change to the scripts.
6. **Make the gate's pass meaningful.** Detection is not the limiting factor; false alarms are.
   - **(a)** Have the owner rule on the recurring flags above. The lesson 3 step 6 and lesson 2 step 3 sentences look like real weaknesses, and correcting them is the builder's job in the lesson files.
   - **(b)** Clarify the walkthrough rule in `plugin/story-styles/walkthrough.yaml`: "what goes wrong without it" applies to the lesson's main feature, not to every component a step introduces. That alone would remove about half the false-alarm problems.
   - **(c)** Have the checker mark each problem blocking or advisory, and let only blocking problems fail the gate.
   - **(d)** Then run calibration again. Its expiry rule (plan 04) applies, since the prompt and the checklist will have changed.
7. **Repeat runs.** Judge each copy two or three times with fresh agents, to measure run-to-run agreement before auto mode relies on a single run.
8. **The catalogue is tied to the lesson text.** Each plant is a find-and-replace on the approved wording. Any edit to a lesson, including the fixes in 6(a), will break plants and the catalogue tests in `tests/test_calibrate.py`. When a lesson changes, the plants for it must be written again and calibration run again.

## Files

| File | Contents |
|---|---|
| `catalogue.json` | Plant candidates with evidence. |
| `manifest.json` | What was planted where; seed; input hashes. |
| `copies/<id>/script.json`, `copies/<id>/grounding-report.json` | Each copy and its exact-check report. |
| `exact/<id>.json` | Exact check results. |
| `inputs/<id>/` | Exactly what each checker read. |
| `inputs/checker-prompt-template.txt` | The prompt each checker got, with `{FOLDER}` in place of its path. |
| `outputs/<id>.json` | Raw checker judgements. |
| `scores.json` | Every row and the table. |

To repeat the run, from `teaching`:

1. `python tools/calibrate.py make --seed 20261201 --stage <neutral folder>`. It refuses to run while checker outputs exist or the stage folder is not empty. `--force` overwrites, and so deletes this run's archived outputs.
2. `python tools/calibrate.py exact`
3. Start one fresh agent per id with the template.
4. `python tools/calibrate.py score --stage <same folder>`

## Re-run of the exact checks with the stricter script checks (2026-12-01, script only)

**Script only.** Only `calibrate.py exact` and `calibrate.py score` were run again, on the same 54
archived copies, with the new checks in `plugin/scripts/teach.py` and `plugin/scripts/facts.py`.
The model step was not run again: every "caught by model" figure below is the old checkers' result,
judged under the old prompt. The scripts and the prompt moved into the plugin (`plugin/scripts/`),
so `score` warns that inputs changed since `make`: `gates.py`, `teach.py`, the new `facts.py`, the
checker prompt and `walkthrough.yaml`. That is this change. A trial `make` into a scratch folder
gave the same 54 copy ids and plants, with a new prompt hash.

What changed in the script checks:

- Numbers are matched per sentence: each number needs one cited statement that has it and shares at
  least two words with the sentence.
- Ordinals and counting words ("second", "twice") are numbers; "a single" is not, as note 11 allows.
  A number word inside a compound ("six-sided") is not a number.
- Backticked names match whole code tokens only. A plain word such as `data` must be code in the
  statement, not prose.
- Each cited statement must share a meaningful word with a sentence of its step. Words found in
  more than a tenth of the bundle's statements do not count.
  - **In-sample.** This rule was shaped with the planted swaps in view: I looked at them before
    fixing the common-word share at a tenth. So "5 of 6 citation swaps" is not an independent
    measure.
  - **Thin margin.** Six approved citations pass on exactly one shared word, and the cut-off
    depends on the size of the bundle.
- A problem that the lesson's unmodified control also has no longer counts as catching the plant.

| Error type | Planted | Caught by script, before | Caught by script, now |
|---|---|---|---|
| changed number | 6 | 3 | 6 |
| wrong name | 6 | 4 | 6 |
| swapped relationship | 6 | 0 | 0 |
| unsupported claim | 6 | 0 | 0 |
| wrong citation | 6 | 2 | 5 |
| dropped caveat | 6 | 0 | 1 |
| overstated certainty | 6 | 0 | 0 |
| **all planted** | 42 | 9 | 18 |
| **critical only** | 21 | 8 | 13 |

- **Newly caught (9)**: f862a3, 351b2d, 828bf0 (numbers); 5860f0, e71f26 (names); 3a43e4, 1f5d97,
  a2d4c7 (citations); 414771 (dropped caveat).
  - 414771 is caught only by accident: dropping the caveat removed every word that tied
    `output-validation-001` to its step.
- **Still missed by the script**: the 24 semantic plants, and 46d481. For 46d481 the swapped-in
  statement `structured-output-002` still shares one uncommon word with the step. It remains the
  one plant missed by both the script and the model. The new prompt's per-sentence statement id is
  meant to close it, but it has not been tested.
- **Caught by either**: 41 of 42. This is unchanged, because the model column is the old run's.
- **Model catches on copies the script lets through** (no problem beyond the control's): 23 of 24.
- **Clean copies**: 6 of 9 now fail the exact checks, and so do 2 of 3 controls (lessons 2 and 3).
  - **0 of 9** clean copies have a problem beyond what their lesson's unmodified control already
    has. No rewording caused a script false alarm.
  - Every failure is in approved text, now read as a number:
    - lesson 2, step 6: "a second tool";
    - lesson 3, step 7: "A second guard".
- **Gate column**: not informative. The archived judgements have no `severity` and no per-sentence
  `support` list, so the new `gates.py` treats each as incomplete and fails it. The model half has
  to be judged again with the new prompt and checklist (version 2) before any gate figure means
  anything. Plan 04's expiry rule applies.

The scripts now live in the plugin. The commands from `teaching` are:

- `python plugin/scripts/calibrate.py exact --topic pydantic-ai`
- `python plugin/scripts/calibrate.py score --topic pydantic-ai --stage <folder>`

This re-run used a stage folder that does not exist, so the archived `inputs\` and `outputs\` were
not touched.
