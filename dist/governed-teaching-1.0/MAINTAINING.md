# Governed teaching - how to run, debug and extend it

For the engineers who look after this bundle. `INSTALL.md` covers installing it. This file covers what
comes after: how the pieces fit, how to find out why something failed, and how to add a feature so it
fits the framework instead of working around it.

## 1. Where to keep it

Unzip the bundle into an internal git repository and treat that repository as the source from then on.
Edit the files under `plugins/`, commit, and install from your repository. Do not edit an installed
copy under the Claude Code plugin folder: the next install overwrites it.

```
.claude-plugin/marketplace.json     one marketplace, two plugins
plugins/governed-teaching/          the teaching plugin
  skills/<stage>/SKILL.md           one skill per stage, plus `teach` that runs them all
  skills/<stage>/prompts/           what a writer or checker agent is told
  checklists/                       every gate: its script checks and its checker form
  scripts/                          every exact step (Python, standard library + PyYAML)
  scripts/tests/                    the tests
  mcp/rank_server.py                the MCP server that ranks kit components
  kit/                              the design kit (components.json, drawings, fonts)
  samples/                          the quality bar: one sample per story style
  story-styles/                     how each kind of lesson is told
  RULES.md                          the rules every stage follows
  FIELD-NOTES.md                    numbered lessons learned; each became a rule
plugins/system-lessons/             the page engine: draws pages, builds videos
```

## 2. The ideas you must keep

Every change has to keep these true. If a change needs to break one, stop and ask the owner.

1. **Every fact has a source.** A sentence on a page or in a voice cites a verified statement, or it is
   course talk that a script can check ("Next, we see..."). Nothing else reaches a learner.
2. **Scripts first.** Anything that can be decided exactly (numbers, names, citations, overlaps,
   offline, word counts) is a script with a test. A model is used only for judgement.
3. **The checker is never the author.** Judgement checks are fixed yes or no forms, filled by fresh
   agents that see only their own folder. The author never fills its own form.
4. **Done means PASS.** A stage is finished only when `verify_stage.py` prints PASS. A model saying
   "done" counts for nothing.
5. **Cost is a quality.** Kept verdicts, one checker first, disputes only on flags, two rounds at most.
   Never add a check that re-sends unchanged work.
6. **Offline.** Nothing fetches from the internet at run time: no web fonts, no CDN scripts, no npx.
   `doctor.py --offline` proves it.
7. **Records are written by script.** Changelogs only through `teach.py log`. Never edit a
   `CHANGELOG.md` or a generated file (`kit.js`, `kit.css`, `look.json`, `cost.json`, `storyboard.md`) by hand.
8. **Plain and simple.** Short plain English, no long dashes, no internal company names in shared
   files, and the simplest change that works.

## 3. Daily commands

Run from the workspace (the folder that holds your topics), or pass `--workspace <folder>`.

| Want to | Run |
|---|---|
| check a laptop | `python <plugin>/scripts/doctor.py` and `doctor.py --offline` |
| know if a stage is done | `python <plugin>/scripts/verify_stage.py <stage> <target>` |
| see what a checker form found | `python <plugin>/scripts/forms.py show <form> <target>` |
| see why a run stopped | read `_review/<target>-open.md` |
| see what a stage cost | the `COST` line of `verify_stage`, or `<target>/cost.json` |
| record a checker's cost | `python <plugin>/scripts/forms.py tokens <form> <target> --run <k> --tokens <n>` (the round staged now; `stage` prints it) |
| record an agent that fills no form | `python <plugin>/scripts/forms.py tokens <question-writer\|answerer\|planted-answerer> <topic> --tokens <n>` |
| check a lesson's layout in under a second | `python <plugin>/scripts/look.py <lesson> --audit-only` (engine audit and line checks) |
| test the scripts | `python -m pytest <plugin>/scripts/tests -q` |
| check a page by itself | `python <engine>/scripts/build.py <page-dir> --check-only` |
| refresh a page after an engine change | `python <engine>/scripts/new_lesson.py <page-dir> --force` (keeps `lesson.js`) |
| take a lesson's pictures and page checks | `python <plugin>/scripts/look.py <lesson>` |
| validate the plugins | `claude plugin validate <bundle>` |

Stages, in order: `ingest`, `evaluate`, `plan-course`, `write-script`, `plan-scenes`, `build`,
`publish`, and `refresh` when a source changes.

## 4. Debugging

Work from the outside in, and reproduce the problem the way a user met it before changing anything.

1. **Run `doctor.py`.** Most failures on a new laptop are a missing tool or a wrong path. The fix hint
   on each FAIL line is the fix.
2. **Run `verify_stage.py` for the stage that failed.** Each FAIL line names one check. Fix that check's
   cause, never the check.
3. **A checker form failed.** `forms.py show` lists each blocking item with the quoted evidence and a
   proposed fix. Decide whether the item is real:
   - real: fix the work (the script, scene plan or page), then stage again;
   - noise: the checker form or its examples are unclear. Fix the form in its checklist, bump the
     form's version and add a test, so the next run does not repeat it.
   A staging that stops partway prints `NOT STAGED (the staging stopped: ...)` and restores the ledger,
   `cost.json` and the form's folder: no round is used. Fix the cause (write a failing test first, as
   in step 6) and stage again.
4. **A form keeps coming back with new flags each round.** Stop after two rounds (the budget does this
   for you). The open items go to a person; do not loop.
5. **A page looks wrong.** The audit already ran before the scene form was staged (skill `plan-scenes`,
   step 7; `forms.py stage scene` refuses while it fails). Run `look.py <lesson> --audit-only` first: the engine audit and the line
   checks (`line_checks.mjs`: lines and packet paths clear of other parts and name tags, and an
   advisory for a packet label longer than its line) name the step. A fault the visual checker found and the audit missed is a
   missing script rule: add it to the audit, with a test that fails on that layout. Then open the
   pictures in `<lesson>/look/`, then the page in a browser. If the cause is in the engine, fix the
   engine and refresh every page with `new_lesson.py --force`; never patch one page's copy of the
   engine.
6. **A script crashed.** Write a failing test that reproduces it, then fix it, then run all tests.
7. **Write down what you learned.** If the failure could happen again, add a numbered entry to
   `FIELD-NOTES.md` (what happened, why, the rule) and make the rule a script check where possible.

## 5. Adding a feature

Before writing code, answer these in a short note (a pull request description is fine). If an answer
is "no" or "not sure", ask the owner first.

1. **Which stage does it belong to?** Every feature lives in one stage's skill, script and checklist.
   A feature that needs a new stage is a plan change, not a feature.
2. **Can a script do it?** If yes, it is a script with tests. If it needs judgement, it is a question
   on a checker form, with a pass example, a fail example and "blocking" or "advisory".
3. **What can reach the learner?** Any new text a learner sees or hears must either cite verified
   statements or be course talk that a script checks. Show which.
4. **What does it cost per course?** Count the extra agents. Each fresh agent costs about 70K tokens.
   A feature that adds agents to every lesson needs the owner's agreement. Every new agent's tokens
   must be recordable: a checker through its form, any other agent as a role in `forms.py`
   `AGENT_ROLES`, so the stage's `COST` line counts it.
5. **Does it work offline?** No downloads at run time, no web addresses in generated pages.

Then build it in this order:

1. **Script first, with tests** in `scripts/tests/`. Keep existing command lines working.
2. **Wire it into the stage.** Add its command and the line it prints to the stage's `SKILL.md` as a
   numbered step. Add its check to the stage's checklist and to `verify_stage.py`, so done still means
   PASS.
3. **If it is a judgement:** add the question to the form in the checklist, bump the form version, add a
   pass and a fail example, and make sure a script fills every part of the answer it can. Make sure
   verdicts are kept by fingerprint, so unchanged work is never re-checked.
4. **If it changes pages or video:** change the engine template, never a single page. Run the engine
   check on every example and existing lesson, and confirm pages without the feature are unchanged.
5. **If it changes the kit:** never edit `kit.js` or `kit.css`. Change the kit, then run
   `<engine>/scripts/import_kit.py <kit>`. The kit's own `merge.py` must pass.
6. **Update the sample** in `samples/` if the feature changes what good output looks like.
7. **Prove it end to end** on a real lesson: run the stage, then `verify_stage.py` until PASS, and look
   at the output yourself. Note the cost from the `COST` line.
8. **Record it:** the course changelog through `teach.py log` if a course changed; a `FIELD-NOTES.md`
   entry if you learned a rule; the version in both `plugin.json` files and `marketplace.json`
   (patch for fixes, minor for features).
9. **Before release:** all tests pass, `claude plugin validate` passes, `doctor.py --offline` passes, a
   search finds no long dashes in new text and no internal company names.

## 6. A worked example

The voice feature was added this way. Use it as a pattern.

- **Stage:** build. **Script:** `scripts/page_voice.py` makes the sound offline with a local voice and
  writes a manifest. **Check:** a script compares the spoken words with the step card word for word,
  and `verify_stage build` reports "voice says the step cards". No checker agent was needed.
- **Engine:** one button in the player, off by default; pages without voice are unchanged.
- **Later addition (spoken "next" and "previously" lines):** one writer agent for the whole course,
  then a script check that each line adds no new facts. Cost: about 76K tokens for a five-lesson course.

## 7. Never

- Never let a model mark its own work as passed.
- Never edit a changelog, `kit.js`, `kit.css`, `look.json`, `cost.json` or `storyboard.md` by hand.
- Never add a run-time download or a web address to generated pages.
- Never fix a failing gate by weakening the check without the owner's agreement.
- Never publish a lesson whose gates fail; `site.py` leaves it out on purpose.
