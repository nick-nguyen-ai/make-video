---
name: plan-course
description: Write the course plan (course-plan.md and course.json) for a governed teaching course before any lesson is written - lesson order from the knowledge bundle's "understand before" relation, the question each lesson answers, what it assumes and sets up, shared examples, voice, story style per lesson, the one look and the shared cast (id, label, component and place of each recurring thing), and how source gaps are handled - then have a fresh checker pass it on a fixed form. Use when starting a course or a single lesson; not for a note.
---

# Plan course: the course plan

Read `../../RULES.md` and `../../FIELD-NOTES.md` (notes 18 and 19) first. Run every command from the
workspace folder. `C` is the course folder `T/courses/<course>`.

A single lesson is a course folder with one lesson and a short plan. A note has no course plan: go
straight to skill `write-script`.

- Inputs: `verify_stage.py evaluate T` prints PASS; the request (size, form, level); `T/profile.yaml`;
  the gap list from ingest; `../../story-styles/*.yaml`.
- Outputs: `C/course-plan.md`, `C/course.json` and `C/cast.json` (builder); a course changelog entry (script).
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
4. **The cast** (`C/cast.json`, format below): the one picture every lesson draws from. For each thing of
   the Design table give an id, the label shown on screen, the component, and its place `at: [x, y]`
   (grid units). Lay them out once for the whole course: the main line of parts on `y = 0`, about 6
   apart; parts behind at `y = -6`, parts in front at `y = 6`; each thing its own place. On screen,
   left to right is x - y and top to bottom is x + y, and a step keeps 9 px labels at 1280x720 only
   within about 18 by 30 grid units of those (`look.py` measures it). Leave free places inside that room
   for the parts each lesson adds (about three): a cast spread of at most 12 left to right and 24 top to
   bottom. Add a `layout` sentence saying where each stands.
   - `general_label` (optional): a wider name for the same part, for a lesson whose sources speak of the
     kind ("Instruction file" for `CLAUDE.md`). That lesson uses the cast's part under it, never a copy.
   - `lines` (optional): the course's standard lines, `{"from", "to", "style"}` between two cast parts
     (the harness calls the model). Every lesson that shows both ends draws them. For a course with
     lessons, `teach.py cast C --lines-from-lessons` adds the pairs two or more lessons already join.
   Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/teach.py" cast C`. Expect `cast <course>: PASS`, and read
   its `advisory` line about the spread if it prints one.
5. **Write `course.json`** (format below). `lessons` lists every lesson folder in arc order.
6. **Exact rules.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/rules.py" plan-course C`.
   Expect `rules plan-course: PASS`.
7. **Checker.** Stage `python "${CLAUDE_PLUGIN_ROOT}/scripts/forms.py" stage course-plan C`, start a NEW
   checker with the message file it prints (`prompts/check-plan.md` with the run folder filled in; RULES.md,
   "Starting a checker"), then `python "${CLAUDE_PLUGIN_ROOT}/scripts/forms.py" check course-plan C`.
   Expect `form course-plan <course>: PASS`.
8. **Record.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/teach.py" log T --folder C --title "Course plan gate passed" --line "form course-plan PASS" --who checker`.
   Expect one line, `logged in C/CHANGELOG.md: <date> - Course plan gate passed (1 line, by checker)`,
   and run it once (`not logged again` means the same entry is already the newest).
9. **Done gate.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/verify_stage.py" plan-course C`.
   Expect `verify_stage plan-course C: PASS`. You are not done until it prints PASS.

## `course.json`

```json
{ "title": "...", "summary": "one or two sentences", "level": "Beginner", "version": "1.0",
  "video": "intro.mp4", "lessons": ["01-first-lesson", "02-second-lesson"] }
```

`video` is optional. The site reads exactly these fields.

## `cast.json`

```json
{ "layout": "You, the agent and the model stand in one line; the tools behind the agent.",
  "things": { "developer": {"label": "You", "component": "developer", "at": [0, 0]},
              "agent": {"label": "Agent", "component": "agent", "at": [6, 0]},
              "model": {"label": "Claude", "component": "language-model", "at": [12, 0]},
              "tools": {"label": "Tools", "component": "tool", "at": [6, -6]},
              "rules": {"label": "CLAUDE.md", "general_label": "Instruction file", "component": "instructions", "at": [0, -6]} },
  "lines": [ {"from": "agent", "to": "model", "style": "external-call"},
             {"from": "agent", "to": "tools", "style": "call-and-reply"} ] }
```

Every lesson's scene plan uses these ids, components and places exactly, and the label or the
`general_label` (`rules.py plan-scenes` fails a difference), and draws each course line whose two ends
it shows. A lesson may add a lesson-only thing (skill `plan-scenes`); a thing a second lesson
needs goes into the cast first. A course whose lessons were planned before the cast existed gets one with
`teach.py cast C --from-lessons`: it takes each thing as most lessons draw it and records, under `kept`,
the differences of lessons whose scene form had already passed (`kept_lines` for course lines they do not
draw). Never write `kept` or `kept_lines` by hand; a new lesson never has one. It takes only a thing two
or more scene plans draw (a cast part recurs), so for a course with one planned lesson it writes nothing
and says so (`cast: wrote nothing ...`): write `cast.json` yourself as in step 4.

## When to stop for a person

- Gap decisions (case 2). A loop in the teaching order (case 2).
- The look named in the profile has no components in the library: stop and report.
- The two checker rounds of rule 6 are spent (open items in `_review/<course>-open.md`). In review mode: after step 8 prints PASS.
