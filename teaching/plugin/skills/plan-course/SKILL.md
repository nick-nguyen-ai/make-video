---
name: plan-course
description: Write the course plan (course-plan.md and course.json) for a governed teaching course before any lesson is written - lesson order from the knowledge bundle's "understand before" relation, the question each lesson answers, what it assumes and sets up, shared examples, voice, story style per lesson, the one look and the component for each recurring thing, and how source gaps are handled - then have a fresh checker pass it on a fixed form. Use when starting a course or a single lesson; not for a note.
---

# Plan course: the course plan

Read `../../RULES.md` and `../../FIELD-NOTES.md` (notes 18 and 19) first. Run every command from the
workspace folder. `C` is the course folder `T/courses/<course>`.

A single lesson is a course folder with one lesson and a short plan. A note has no course plan: go
straight to skill `write-script`.

- Inputs: `verify_stage.py evaluate T` prints PASS; the request (size, form, level); `T/profile.yaml`;
  the gap list from ingest; `../../story-styles/*.yaml`.
- Outputs: `C/course-plan.md` and `C/course.json` (builder); a course changelog entry (script).
- Gate: `../../checklists/course-plan.md`.

## Steps

1. **Order.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/teach.py" order T`.
   Expect one line of concept ids joined by ` -> `. The arc follows it.
2. **Write `course-plan.md`** with exactly these `##` sections, in this order:
   - `Header`: level, form, look, story style, source and its version.
   - `The question the course answers`: one question.
   - `Arc, from easy to hard`: a table `| # | Lesson | Question | Assumes | Sets up for later |`, one row per lesson.
   - `Shared threads`: the examples and pictures that return across lessons; the source's own examples first.
   - `Voice`: reading level, tone, and the shared terms, one spelling and one meaning each. Say how a
     source word with two meanings is handled (note 19).
   - `Story style per lesson`: one style file name from `../../story-styles/` per lesson, chosen from its `suits` line.
   - `Design`: the one look, and a table `| Thing | Component | Why |` (step 3).
   - `Assumed, not explained by the source (gaps)`: a table `| Gap | Handling |`, then the line
     "These are approver decisions." Handling is "assumed (in the prerequisite line)" or "one-line background passage".
3. **Components.** For each recurring thing, rank as in "Picking components" in `../plan-scenes/SKILL.md`,
   choose among the top three, and write the reason (why it beats the other two).
4. **Write `course.json`** (format below). `lessons` lists every lesson folder in arc order.
5. **Exact rules.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/rules.py" plan-course C`.
   Expect `rules plan-course: PASS`.
6. **Checker.** Stage `python "${CLAUDE_PLUGIN_ROOT}/scripts/forms.py" stage course-plan C`, start a NEW
   checker on the run folder with `prompts/check-plan.md` (RULES.md, "Starting a checker"), then
   `python "${CLAUDE_PLUGIN_ROOT}/scripts/forms.py" check course-plan C`.
   Expect `form course-plan <course>: PASS`.
7. **Record.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/teach.py" log T --folder C --title "Course plan gate passed" --line "form course-plan PASS" --who checker`.
   Expect no output and a new entry at the top of `C/CHANGELOG.md`.
8. **Done gate.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/verify_stage.py" plan-course C`.
   Expect `verify_stage plan-course C: PASS`. You are not done until it prints PASS.

## `course.json`

```json
{ "title": "...", "summary": "one or two sentences", "level": "Beginner", "version": "1.0",
  "video": "intro.mp4", "lessons": ["01-first-lesson", "02-second-lesson"] }
```

`video` is optional. The site reads exactly these fields.

## When to stop for a person

- Gap decisions (case 2). A loop in the teaching order (case 2).
- The look named in the profile has no components in the library: stop and report.
- The two checker rounds of rule 6 are spent (open items in `_review/<course>-open.md`). In review mode: after step 8 prints PASS.
