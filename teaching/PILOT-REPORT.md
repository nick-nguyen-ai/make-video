# Pilot report: Pydantic AI

Date: 28 November 2026. Built against the frozen plan (draft 2 baseline) in review mode.

This report covers working software and measured results. Everything here was produced by AI
agents: one builder session and separate checker agents started fresh for each check. **No person
has reviewed it yet.** It is a pilot and is not approved for production or internal use.

## What was built

| Item | Where | State |
|---|---|---|
| Sources | `pydantic-ai/sources/` | 5 documentation pages, registered at v2.70.0 and v2.77.0 |
| Knowledge bundle | `pydantic-ai/knowledge/` | 10 concepts, 88 statements, format version 0.3 |
| Evaluation | `pydantic-ai/evaluation/` | 26 questions, 3 rounds, history kept |
| Note | `pydantic-ai/notes/function-tools/` | Written form, 5 steps |
| Course | `pydantic-ai/courses/how-agents-work/` | 3 animated lessons of 8 steps each, plus an introduction video |
| Site | `site/` | Topic page, course page with sidebar, source stamp, sources panel, quiz |
| Tools | `tools/` | 6 scripts, 13 tests passing |
| Instructions for agents | `plugin/` | SKILL.md, PROMPTS.md, FIELD-NOTES.md, 3 story styles |

## Results

### Knowledge bundle

- 88 statements, each with a verbatim quote that a script found in its source snapshot.
- Independent verification: **87 verified, 1 rejected** (`instructions-008`: the source states two
  ordering rules side by side without reconciling them). The rejected statement stays unverified
  and cannot be cited. Along the way the checker rejected 3 statements; 2 were corrected and passed.

### Isolation test

| Round | Accuracy | Coverage | Abstention | Critical facts | Planted checks | Gate |
|---|---|---|---|---|---|---|
| 1 | 12 of 14 (86%) | 14 of 19 (74%) | 4 of 4 | 7 of 11 (64%) | 3 of 3 | Failed |
| 2 | 18 of 18 (100%) | 18 of 19 (95%) | 4 of 4 | 10 of 11 (91%) | 3 of 3 | Failed |
| 3 | 19 of 19 (100%) | 19 of 19 (100%) | 4 of 4 | 11 of 11 (100%) | 3 of 3 | Passed |

- Round 1 misses: 6 by extraction (facts missing from the bundle), 1 by retrieval. The builder
  added 8 statements from a neutral list of missing topics, never from the questions.
- Round 2 miss: 1 by reference. A question asked for a count the source never states. The question
  was corrected. **This correction was not approved by a person.**
- The planted checks altered three values in a copy of the bundle. The answering agent reported the
  altered values every time, which shows it answered from the bundle and not from memory.
- Limits: 19 answerable questions is a small sample. The 3 planted questions are not in the main
  set, so the main set has 11 critical questions and not 14.

### Script gate

| Script | Exact checks | Grounding judgement | First-time reader |
|---|---|---|---|
| Lesson 1 | Passed | Round 1: 5 problems. Round 2: 0. Round 3: 0 | Rounds 2 to 5: 0 blocking |
| Lesson 2 | Passed | Round 1: 1. Round 2: 0. Round 3: 0 | Rounds 2 to 5: 0 blocking |
| Lesson 3 | Passed | Round 1: 6. Round 2: 2. Round 3: 1. Final check of rewritten steps: 0 | Round 5: 0 blocking |
| Note | Passed | Rounds 1 to 3: 0. Final check of the rewritten step: 0 | Round 5: 0 blocking |
| Introduction | Passed | Round 2: 3. Round 3: 0 | Not run (it summarises the lessons) |

- Lesson 3 needed more than the three attempts the plan allows. Under the plan that goes to the
  approver. The builder continued under the owner's instruction to proceed without questions.
- Lesson 3 step 8 uses the corrected sentence the round 3 checker supplied. That one sentence was
  not judged again by a separate checker.
- The first-time reader is an AI. Its "blocking" lists differed from round to round on the same
  text, so it is a noisy instrument. No real person has read the lessons.

### Scene and build gates

- All three pages: the engine's layout audit reports no overlaps; every number and API name on
  screen is supported by a cited statement; the page text matches the script word for word.
- Counts shown as cubes are facts: 1 cube for the default output retry budget, 50 cubes for the
  default request limit, each citing its statement.
- Not checked: phone width (the picture tool cannot go that narrow), dark mode after the last text
  revisions, and the animation watched live for each step.
- Known layout limit: with a code panel, a facts table and a checklist, the side column is taller
  than one screen at 1440 by 900.

### Closed loop

- **Real change**: the documentation at v2.77.0 was registered and compared. 88 of 88 statements
  unchanged, no lesson flagged, no model called.
- **Controlled change test** (`tools/refresh_test.py`, on a copy): 9 of 9 checks passed. An edited
  limit, a removed fact, a removed section, an unreachable source and a new section were each
  detected, and exactly the lessons citing the affected statements were flagged.
- Not exercised: rewriting a flagged lesson and republishing it, because the real newer version
  changed nothing these lessons use.

### Introduction video

- `courses/how-agents-work/intro.mp4`: 83 seconds, 1920 by 1080, H.264 with AAC audio, 6.6 MB.
- Voice made locally (Kokoro, voice af_heart). A program confirmed the narration fed to the voice
  equals the approved script, field by field. Five frames, one per step, were looked at.
- **Offline rule breached once**: the video renderer downloaded a font (JetBrains Mono) from Google
  Fonts by itself during rendering. Nothing from the project was sent out. Inside a bank this step
  would fail or must be blocked, so the font has to be bundled first.
- The renderer template also links an animation library from a public address. The builder swapped
  in a local copy for this render; rebuilding restores the link.
- The video uses the paper look. The video template has no coral look, so it does not match the
  course pages.
- The video shows each step's title and diagram, not the body text.
- It is 3 seconds over the 80 second target; shortening it would mean changing approved words.
- Nobody has listened to it. Pronunciation is unchecked.

## Scripts and model use

- Steps with no model: register, bundle validation, freshness, evaluation scoring, exact script
  checks, scene check, page-text check, gate evidence, changelog, site build, controlled change
  test, component ranking.
- Steps with a model: extraction, statement verification, question writing, answering, judging,
  script writing, grounding judgement, first-time reader, page building.
- The largest cost was rework: the scripts were written before the script gate and then revised
  four times, and the pages were synced each time. FIELD-NOTES.md rule 27 addresses this.

## Differences from the plan

| Plan | Pilot | Why |
|---|---|---|
| The owner approves the question set | Not approved by a person | Instruction to proceed without questions |
| Gaps and conflicts go to the approver | Decided by the builder and listed in the course plan | Same |
| Three attempts per gate | Lesson 3 took more | Same |
| The scene plan drives the page build by script | A builder agent wrote the page data from the scene plan | The engine takes a data file; a script that writes it from a scene plan is not built yet |
| Real readers read each lesson | Not done | Needs people |
| Checker is a different model | Same model family, fresh agents with restricted inputs | Only one model was available here |
| Calibration with planted errors in scripts | Not done | Milestone 4 |
| Search and progress marks on the site | Progress marks only; no search | Deferred by decision D38 |
| Fonts bundled | Pages load two fonts from Google when online and fall back to system fonts offline | Bundling needs a download approval |

## What a person should review first

1. The corrected evaluation question (`q06` in `evaluation/questions.json`) and the 26 questions.
2. The gap decisions in `courses/how-agents-work/course-plan.md`.
3. The background passages (marked on screen as not from the documentation).
4. The rejected statement `instructions-008` and whether to raise a conflict flag.
5. The three lessons, as a real first-time reader.
