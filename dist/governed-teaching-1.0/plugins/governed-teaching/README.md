# Governed teaching

A plugin for coding agents that turns source material (documentation, code, a textbook) into
grounded notes, lessons, courses and short videos. Every fact is traced to an exact passage of a
named source version, every stage passes a gate, and the checker is never the agent that made the
work. It runs offline: local models, local voice, no outside services.

The skills are plain Markdown any capable coding agent can follow. Exact work (registering
sources, checks, scoring, evidence, changelogs, the site) is done by the scripts in this plugin's
`scripts/` folder, so the model writes only small structured data.

## Install locally

The plugin is self-contained: the skills call `python "${CLAUDE_PLUGIN_ROOT}/scripts/<script>.py"`.
Your data lives in a workspace folder outside the plugin (topics, courses, the built site). Run every
command from the workspace folder, or pass `--workspace <folder>` to any script. The scripts need
Python 3.10 or newer and PyYAML; `look.py` also needs Node.js and Chrome or Edge, as the engine's
`snapshot.py` does.

From the release bundle (one marketplace with both plugins and the kit; see its `INSTALL.md`):

```
claude plugin marketplace add <bundle folder>
claude plugin install governed-teaching@governed-teaching
claude plugin install system-lessons@governed-teaching
python <bundle folder>/plugins/governed-teaching/scripts/doctor.py --offline
```

Pages are drawn by the separate `system-lessons` plugin (the page engine). The `lesson-components`
MCP server (`.mcp.json`, run with `python`) ranks components when it is present; without it the
skills fall back to `scripts/rank.py`. `scripts/doctor.py` checks every requirement and says how to
fix what is missing.

Short films on any topic (code, an agent flow, a user journey) are made with the `system-lessons`
skill on its own: the kit look in a flat 2D view, with code, timeline and screen scenes. A film's
spoken lines are checked by its `grounding_check.py`. Start from its `journey-flat` or
`decorator-flat` example (its `references/video.md`). In a course, a scene plan can also hold code,
timeline and screen steps (`scripts/scene_to_lesson.md`).

## Stages

| Skill | Does |
|---|---|
| `teach` | Runs the whole chain from topic, size, form, level and mode, with the done gate between stages; stops only where a person must decide |
| `ingest` | Registers sources and builds the verified knowledge bundle |
| `evaluate` | Writes the question set and runs the isolation test |
| `plan-course` | Writes the course plan |
| `write-script` | Writes a script in a story style and runs the script gate |
| `plan-scenes` | Writes the scene plan and picks components |
| `build` | Builds the page, and narration and video when asked. A step that shows code is run offline by the engine's `code_runs.py`, and the done gate checks the console is the real output |
| `publish` | Checks freshness and builds the site |
| `refresh` | Finds what a source change affected and sends it back through the gates |

## How quality is kept, whatever the model

The plugin is written so that a weaker model reaches the same result as the strongest one.

- **Scripts decide everything exact.** Each checklist starts with a "Script checks" table: every rule
  that can be checked exactly, and the script that checks it.
- **One done gate per stage.** `scripts/verify_stage.py <stage> <target>` says PASS or FAIL from the
  evidence files alone: they exist, they are current against their inputs (a fingerprint, or the
  exact check run again), and every required check passed. A stage is done only when it prints PASS.
- **Judgement is a form, not an essay.** A checker answers fixed yes or no questions in a JSON
  skeleton (`scripts/forms.py`). Each question names what to quote, with a pass and a fail example
  from the pilot. A script rejects a blank answer, a changed unit or a quote that is not word for
  word in the checker's own files (pieces joined with "..." are checked one by one), and fills
  what it can itself.
- **Checkers are the cost, so they read as little as possible.** In order:
  1. Script checks run first; while one fails, no checker starts (`forms.py stage`).
  2. A script settles what it can: a sentence that is a cited statement's own words, with the same
     numbers, names and qualifiers, and a sentence about the course itself, checked against the course
     plan (`scripts/settle.py`). No checker reads them.
  3. A verdict is kept while its unit's inputs and the words of its questions are unchanged (a
     fingerprint), for every form that has units: a sentence and its cited statements (grounding), a
     step's plan, words and statements (scene), the inputs that draw a picture (visual: the step's page
     data, the engine, size and theme, never the PNG bytes). A later round sends only what changed, plus
     the whole-lesson questions when what they read changed. A reader result depends only on its lesson
     and the earlier terms that lesson uses, so an edit elsewhere in an earlier lesson leaves it current.
  4. One checker reads the rest. Only what it flags as blocking goes to two more checkers, and a
     blocking item then needs two of the three on the same unit and question. A pass by the first stands
     and is kept at once, so conceding a flag re-sends only the unit that was fixed.
  5. `forms.py ready` before a checker starts: it fails fast when an input or a run folder changed since
     staging.
  6. A rejected form is repaired by the same checker from `fix.md` in one short turn.
  7. Two checker rounds per form and target, then every open item goes to `_review/<target>-open.md`
     for a person.
  8. Every stage writes `cost.json` (rounds, checker runs, units sent, tokens, and the token split when
     known), and `verify_stage` prints its totals with a dollar figure (see "Exact cost").
- **The output is looked at by procedure.** `scripts/look.py` takes a picture of every step at fixed
  sizes in both themes and drives the built page in a headless browser (`scripts/page_checks.mjs`: Next,
  Back, Replay, Play all, the theme toggle, phone width, every part reachable). A fresh checker only
  looks at the pictures, per picture, and compares with the sample. No checker needs a browser or a server.

## Exact cost

`forms.py tokens` takes the total the agent tool reports, and the split when you have it (`--input`,
`--output`, `--cache-read`, `--cache-write`). Prices are the list prices in `RULES.md`, "Prices".
`verify_stage` prints an exact dollar figure when every run has its split, and a range otherwise.
Each staging has its own number, so `--run 1` always means the first checker of the round staged now;
a second record of the same run is refused (`--repair`, `--replace` and `--staging <n>` say what else
it is). Agents that fill no form, the question writer and the two answering agents of `evaluate`, are
recorded with `forms.py tokens <role> <topic> --tokens <n>` and counted in the evaluate `COST` line.
Claude Code's OpenTelemetry export reports the token split of every model request, so it gives the
exact figure; see Claude Code's monitoring documentation for how to turn it on and read it.

## Samples are the bar

Before writing, read the matching sample. Your output is not done until it is as good as the sample
on the checklist. Samples live in `samples/<story-style>/`, one finished lesson per style:
`script.json`, `scene-plan.json`, and `look/<size>-<theme>/step-NN.png` as `look.py` writes them.

| Stage | Read first | Compared on | By |
|---|---|---|---|
| `write-script` | `samples/<style>/script.json` | opens on a situation, one idea per step, carried example followed where something happens to it, short plain sentences, one-line background, last step answers the question | form `grounding`, G11 |
| `plan-scenes` | `samples/<style>/scene-plan.json` | parts per step, labelled packets, counts that cite a statement | the builder, before writing |
| `build` | `samples/<style>/look/` | text clear, nothing hidden, drawn right, counts match, paths and badges, card on the first screen | form `visual`, V9 |

`verify_stage.py write-script` and `build` fail while the sample for the lesson's style is missing.

## In this folder

- `RULES.md` - the rules every stage follows, how to start a checker, and the five cases that need a person.
- `FIELD-NOTES.md` - what went wrong during the pilot and the rule that prevents it. Read it first.
- `checklists/` - one checklist per gate: its script checks and its checker form.
- `story-styles/` - the story styles, one file each.
- `samples/` - the finished sample lessons that set the bar (filled separately).
- `skills/<stage>/prompts/` - the prompt for each fresh agent a stage starts.
- `scripts/` - the deterministic steps: `teach.py` (sources, bundle, freshness, evaluation, script,
  scene plan and scene checks, changelog), `rules.py` (the exact rules the older checks do not
  cover), `forms.py` (stage, validate and combine checker forms), `verify_stage.py` (the done gate),
  `look.py` (audit, pictures and page checks, with `page_checks.mjs`), `gates.py` (gate evidence), `packs.py` (what the checkers read),
  `facts.py` (the exact number and name readers), `settle.py` (which sentences a script settles, the
  qualifier and course-meta checks, unit fingerprints), `html_to_text.py` (saved web page to Markdown,
  for ingest), `rank.py` (component ranking), `site.py`,
  `scene_to_lesson.py` (scene plan to page data, see `scene_to_lesson.md`), `refresh_test.py`,
  `calibrate.py` (checker calibration), `doctor.py` (the setup check), and `tests/` (`python -m pytest scripts/tests` from this folder).
- `mcp/` - the `lesson-components` MCP server, a thin wrapper around `scripts/rank.py`.

## Workspace layout

```
<workspace>/
  <topic>/      topic.yaml, profile.yaml, CHANGELOG.md
    sources/    incoming/<version>/, snapshots/<source_id>/<version>.md, register.csv
    knowledge/  _draft/<concept>.json (builder writes), <concept>.md (script writes), index.md
    evaluation/ questions.json, planted.json, run/, history/, result.json, checks/<form>/
    notes/<slug>/script.json
    courses/<course>/ course.json, course-plan.md, CHANGELOG.md, checks/, intro/, lessons/<slug>/
      lessons/<slug>/ script.json, scene-plan.json, page/, look.json, look/, checks/<form>/run-<k>/,
                      checks/<form>.ledger.json (kept verdicts, rounds), cost.json, gates.json
  _review/      <target>-open.md: what a person must decide when a gate's two checker rounds are spent
  site/         built by scripts/site.py
```

The component kit is found through `LESSON_KIT_DIR`, else as `kit/` inside this plugin (the release
bundle ships it there), else as the nearest `lesson-kit/` folder at or above the workspace, then at or
above this plugin. The page engine (`system-lessons`) is found through `LESSON_ENGINE_DIR`, else as the
`system-lessons` plugin next to this one (the bundle, an installed copy, or the development layout),
else next to the workspace. `python scripts/doctor.py` prints the kit and engine it found.

## Status

Pilot. Built and checked by AI agents in review mode, not yet reviewed by a person, and not
approved for production or internal use.
