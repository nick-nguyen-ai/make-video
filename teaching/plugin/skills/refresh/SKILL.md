---
name: refresh
description: Close the loop when the sources of a governed teaching topic change - register the new source version, recompute the freshness of every statement and the state of every lesson by script, then send only the affected statements, questions and lesson steps back through the same gates, each ending with its done gate. Use when documentation behind an existing topic has a new version, a source may have gone stale or unreachable, or to run the controlled change test.
---

# Refresh: from a source change back to current lessons

Read `../../RULES.md` and `../../FIELD-NOTES.md` (note 23) first. Run every command from the workspace
folder. `V2` is the new source version.

- Inputs: all sources of the topic as `*.md` in `T/sources/incoming/V2/`; the lessons and their `built_from`.
- Outputs: `T/evaluation/freshness.json` and a changelog entry (script); refreshed statements,
  questions and lesson steps through the normal skills.
- Gate: `../../checklists/refresh.md`, then the done gate of every stage it re-enters.

## Steps

1. **Register.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/teach.py" register T --version V2 --from T/sources/incoming/V2`.
   Expect `registered N sources at V2`.
2. **Detect.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/teach.py" freshness T --version V2`.
   Expect `{"current": a, "outdated": b, "withdrawn": c, "unchecked": d} | flagged lessons: n`.
   If `n` is 0 and `b`, `c`, `d` are 0, nothing changed: no model is called. Rebuild the site (skill
   `publish`, steps 4 and 5) to move the "sources last checked" date, and stop.
3. **Warn.** If any lesson is flagged, run skill `publish` at once. The site marks the state without
   waiting for anyone, so known wrong content is never shown as current.
4. **Fix knowledge.** Run skill `ingest` from step 2 for the affected sections only, `bundle` with
   `--version V2`, and stage the statements form with `--ids T/evaluation/to-verify.json`.
   Expect `verify_stage.py ingest T` to print PASS.
5. **Re-test.** Update the questions the change touched, get them approved again (case 1), then run
   skill `evaluate` in full. Expect `verify_stage.py evaluate T` to print PASS.
6. **Refresh lessons.** For each flagged lesson, rewrite only the steps that cite a changed statement
   (skill `write-script`), then check the whole lesson again; re-read the scene plan for those steps
   (skills `plan-scenes`, `build`). In a course, lessons that build on a changed lesson are checked
   against the course plan again. Only changed steps get new audio. Expect `verify_stage.py build L`
   (a note: `write-script`) to print PASS for each.
7. **Publish.** Run skill `publish`. Expect `verify_stage.py publish T` to print PASS and each
   refreshed lesson shown as `current`.

Lesson states come from the worst label among the statements a lesson cites: `current`,
`under-review` (a source could not be reached: its statements are `unchecked`), `partly-outdated`, or
`quarantine-pending` (a changed statement is critical).

## Controlled change test

`python "${CLAUDE_PLUGIN_ROOT}/scripts/refresh_test.py" T <real-newer-version-dir> <work-dir>` works on
a copy and never touches the real topic. It plants an edited limit, a removed fact, a removed
section, an unreachable source and a new section. Expect every line to say `PASS`.

## When to stop for a person

Re-approving changed questions (case 1); a gap or conflict in the new version (case 2); permanent
withdrawal (case 4); a gate whose two checker rounds are spent (rule 6, `_review/<target>-open.md`). In review mode: at every done gate.
