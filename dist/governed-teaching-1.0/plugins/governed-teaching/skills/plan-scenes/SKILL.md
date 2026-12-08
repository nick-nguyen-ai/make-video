---
name: plan-scenes
description: Plan how each step of a governed teaching lesson whose script already passed its gate is shown on screen (scene-plan.json) - the point of the step, what is on screen, connections, what changes, pictured facts with citations - and pick a component for each thing from the ranked component library, then pass exact scene rules and a fresh checker's form. Use after the script gate and before building the page; it never changes the script's words.
---

# Plan scenes: what the learner sees in each step

Read `../../RULES.md` and `../../FIELD-NOTES.md` (notes 21 to 24) first. Run every command from the
workspace folder. `L` is the lesson folder.

The scene plan serves the script and never changes its wording. A step that cannot be shown well
goes back to skill `write-script`.

- Inputs: `L/script.json` with `verify_stage.py write-script L` printing PASS, which includes
  `PASS storyboard approved by a person and current` (do not start this skill before a person has
  approved the storyboard; `forms.py stage scene` refuses with `script: storyboard: ...` until then);
  `L/storyboard.json` (`picture` of each step: the parts, what is new and what moves, in the story the
  person approved: plan from it); the course plan (look);
  the course cast `C/cast.json` (id, label, component and place of every recurring thing; skill
  `plan-course`); the sample `../../samples/<style>/scene-plan.json`.
- Outputs: `L/scene-plan.json` (builder); `scene_plan_checks` in `L/grounding-report.json` (script);
  `L/checks/scene/` (script and checker).
- Gate: `../../checklists/scene.md`.

## Steps

1. **Read the sample** `../../samples/<style>/scene-plan.json`: how few parts a step shows, how every
   packet is labelled, how counts cite their statement. Read `C/cast.json` and the scene plan of the
   course's lesson before this one: your lesson is the same picture, in the same places.
2. **Write `L/scene-plan.json`** (format and rules below): one scene per script step, same order.
   1. **Things from the cast.** Every thing the cast has keeps the cast's id, `label`, `component` and
      `at` exactly; copy them. To change a place, change it in `C/cast.json` (skill `plan-course`, step
      4), never in the plan; places are not fixed for good (5.5 below). Use the cast's `layout` sentence. (A `kept` or `kept_lines` entry in the
      cast is only for a lesson planned before the cast; a new lesson never uses one.) Show only the cast
      parts this lesson's story uses: a part no sentence of the lesson is about stays out (the harness
      course's lesson 5 leaves out you, your project and Bash).
   2. **No copies of a cast part.** A lesson never draws its own part for something the cast has: not a
      second agent, not a new "Instructions" beside the cast's CLAUDE.md, whatever the new label. The
      script fails a new part whose component is a cast part's component. When your sources speak of the
      cast part more generally (an instruction file, not CLAUDE.md), use the cast's part under its
      `general_label` (same id, component and place); if the cast has none, add one to `C/cast.json`.
   3. **Lesson-only things.** A thing the cast lacks gets an id no other lesson uses, a component picked
      as below, and a free place near the part it works with. Free means: no cast part stands there (not
      even one this lesson leaves out) and it is inside the spread the cast already uses on screen, where
      left to right is x - y and top to bottom is x + y (`teach.py cast C` prints that spread and the
      room left). A place outside it widens every step that shows it and shrinks all its text (the 9 px
      floor in the build). If no free place is left, leave out a cast part the story does not use. If a
      later lesson needs the same thing, add it to `C/cast.json` first.
   4. **Parts stay.** A part arrives once and stays on screen to the last step; in a step that does not
      use it, dim it (`status: {"<id>": "dim"}`). Never drop it from `on_screen`.
   5. **Lines.** A line is drawn in every step where both its ends are on screen.
      1. **Course lines first.** The cast's `lines` are the course's standard lines (the harness calls
         Claude; the harness runs Bash). A lesson that shows both ends of one draws it, in the cast's
         style, from the first step that shows both; the script fails it otherwise, and `unlinked` does
         not excuse it. A course line needs no citation in your lesson: the course backs it. The scene
         checker sees it listed under the step's `course_lines` and does not judge it, so never drop a
         cast part to avoid its line.
      2. **A lesson-only part gets a line to the part it works with** when a cited statement says they
         work together: the eval feeds the harness an input (lesson 5: `eval` to `harness`,
         `one-way-message`); a hook checks a tool call before it runs. Pick the style by what travels:
         `--kind connection --brief`. `rules.py` prints an advisory for a lesson-only part with no line.
      3. **Packets.** A packet is backed when a sentence of its step says the thing travels: the beat's
         sentence "give an AI an input" backs an `event` packet labelled "input" from the eval to the
         harness, sent by a `send` beat on that sentence (plan 12; scene form S3 and S5). Send one where such a sentence
         exists; a lesson with lines and no packet gets an advisory. Never send a packet no sentence
         says travels.
      4. **A line runs clear.** A line, and a packet's path, must not run through a part or a name tag it
         does not connect. The build's audit
         (`look.py --audit-only`, `line checks`) measures this on the path the page draws, so a part
         standing on the straight path between two linked parts fails. Keep the third part off that path,
         or give the connection `"bend": "x"` or `"y"` to turn its corner the other way. Keep packet labels
         short: the audit prints an ADVISORY with the label's width and the line's length when a label is
         longer than its line. It does not fail, but read it and look at that step's picture.
      5. **Two parts a cited statement joins, or the storyboard moves something between, and no clear
         path.** If the straight path and both bends (`"bend": "x"`, `"bend": "y"`) all run through a
         third part, the places are wrong for this lesson. Do not leave the two unlinked for that
         reason, do not drop a part, and never drop an approved move. Move one of the two in
         `C/cast.json` (skill `plan-course`, step 4) so they share a row or a column with nothing
         between them, run `teach.py cast C`, match every scene plan, and run again the checks the
         gates call stale. If no free place gives a clear path, stop and tell the person which two
         parts and why. Two parts that no cited statement joins need no line.
      6. **`unlinked` is rare.** A step where two or more parts are lit (status `active`, `ok` or
         `error`) needs a line among its parts; if none may be drawn (nothing cited joins them), say why
         in that step's `"unlinked"`. The plan-level `"unlinked"` (no line in the whole lesson) is only
         for a lesson that shows no two parts any cited statement joins; it cannot stand beside a line.
      7. **Every approved move is drawn.** A step whose storyboard `picture.moves` is not empty shows it:
         a packet along the line it names, or a state change (a `state` beat, or a part turning `ok` or
         `error` in this step; a status kept from the step before shows no change). `rules.py plan-scenes` fails a step that draws neither; the way out is to draw it, or
         to change the storyboard and get it approved again (skill `write-script`, steps 3 and 4).
   6. **Notes are labels.** At most 2 notes a step, each at most 2 lines and 10 words (`\n` breaks the
      line). Most steps need one. The card and the voice say the sentence; the note points at a part.
      A lit part (status `active`, `ok` or `error`) has less room around it, because its highlight
      and its name tag take space: give a lit part at most one note, on one line. A note takes only
      `on`, `text`, `tone` and `side`; there is no `dx` or `dy` in a scene plan. A step with nothing
      short to point at may have no note and a `focus` beat instead.
   7. **Summary table and learn list.** A course lesson shows both: `page.table` (one row per idea, each
      step lights its `row` with short `values`) and `page.learn` (one entry per check question). A
      note or intro needs neither. A `code_panel` is optional: only when the cited statements show code.
3. **Pick components** (below) for each lesson-only thing. Write in `things.<id>.reason` why the choice
   beats the other two of the top three. A cast thing keeps the cast's component (its reason may say
   so). When neither the cast nor the course plan names a component for a thing, rank it and choose
   among the top three as for any other.
4. **Choose beats** (so the picture follows the voice). A beat holds back one thing the step already
   shows until the sentence that says it begins. Format: "Beats" in `../../scripts/scene_to_lesson.md`.
   A course lesson has beats (its page is voiced; `rules.py` prints an advisory when a course lesson has
   none); a free-standing note may go without.
   1. Number the step card's body sentences from 1 (not the title, not the background line):
      `python -c "import sys, json; sys.path.insert(0, r'${CLAUDE_PLUGIN_ROOT}/scripts'); import page_voice; [print(i, n, x) for i, st in enumerate(json.load(open('L/script.json', encoding='utf-8'))['steps'], 1) for n, x in enumerate(page_voice.body_sentences(st), 1)]"`.
   2. For each step, find the sentences that name something on screen: a part arriving (`reveal`: only
      a part new in this step, not on screen in the step before), a part doing the work (`focus`: a part
      the step lights), something travelling (`send`, one of the step's own packets), a note's words
      (`note`), a part passing or failing or a count changing (`state`). `label` is optional; give it only
      to say which note or packet a beat means when the step has several: then it is that note's whole
      `text` (both lines of a two-line note) or that packet's `label`, the same words.
   3. Pick the one to three that carry the step's point. Each beat shows what its own sentence says,
      nothing more; a sentence with nothing to show gets no beat. A packet a beat sends must be one the
      sentence's step cites as travelling (the scene form asks this, S5).
   4. Keep it calm: one beat per sentence, at most 4 per step, at least 2.5 s apart (two short
      sentences in a row: keep one). Give every step a beat after its first second.
   5. **Still steps are rare.** `"still": true` (at most one a lesson) is for a step whose sentences name
      nothing on screen at all. A recap is not still: it moves by naming again what the lesson built.
      Light (`focus`) each part as its sentence names it, or show the step's note on the sentence that
      holds its words: lesson 5's last step "Start simple" puts "start with simple prompts" on the
      harness on sentence 1. None of the harness course's six plans has a still step.
   6. Leave in the opening picture what the title already says; hold back what comes later.
5. **Scene plan check.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/teach.py" check-scene-plan T --lesson L`.
   Expect `scene plan check passed: ...`.
6. **Exact rules.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/rules.py" plan-scenes L`.
   Expect `rules plan-scenes: PASS`. It checks pictured facts, every number and name shown, packet
   labels, reasons, one component per thing across the course, the cast (ids, labels, components and
   places), the summary table and learn list, lines, parts that stay, and short notes. An `advisory`
   line does not fail the stage: look at that step again. A spread advisory ("will likely fail") means
   the build's 9 px label check will probably fail on that step: fix the places now, before the scene
   form is staged. For a plan with beats, the calm
   rules: beats the page can show, one a sentence, at most 4 a step, 2.5 s apart, every step moving
   after its first second but one still. Spacing uses the voice's sentence times (`page/voice/voice.json`)
   once the voice is made, and reading pace before: the build stage runs these rules again on the
   real times. If they fail there, move or drop a beat and convert again.
7. **Settle the layout before any checker.** Scaffold the page once (`python <engine>/scripts/new_lesson.py
   L/page`, skipped when `L/page` exists), then run
   `python "${CLAUDE_PLUGIN_ROOT}/scripts/scene_to_lesson.py" L -o L/page/lesson.js --replace-page --look kit`
   and `python "${CLAUDE_PLUGIN_ROOT}/scripts/look.py" L --audit-only` (under a second). Expect
   `audit L: PASS`, with `line checks: PASS`. Fix what it names in the scene plan (skill `build`, step 4.1,
   says how to read each line), then run both commands again, and steps 5 and 6. A line
   `the parts "A" and "B" stand on each other` comes most often after a cast part moved: move one of the
   two a grid step away (a cast part in `cast.json`, then `teach.py cast` and the stale checks). `forms.py stage scene`
   refuses while the page data is not the plan's or the audit fails, so a layout fix never sends a step
   back to a checker after it passed.
8. **Checker.** Follow RULES.md, "Starting a checker", with form `scene` and `prompts/check-scenes.md`.
   1. Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/forms.py" stage scene L`. It sends only the steps whose
      plan, words or cited statements changed since a checker passed them, and the lesson unit only
      when the plan's lesson-wide parts changed. `no checker needed` means stop here and run check.
   2. Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/forms.py" ready scene L` right before you start the
      checker. On `NOT READY`, stage again. Do not edit the plan or the script until step 4 has run.
   3. Start ONE new checker and send it exactly the text of the message file `stage` and `ready` print
      (`checks/scene/prompt-run-1.md`: `prompts/check-scenes.md` with the run folder's absolute path
      filled in). Record its tokens with the command `stage` printed,
      `forms.py tokens scene L --run 1 --tokens <n>` (the same `--run 1` in every round).
   4. Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/forms.py" check scene L`.
   5. On `DISPUTE`, run `forms.py stage scene L --dispute`, start one NEW checker per printed folder,
      record their tokens, and check again: a flag blocks only when two of the three runs agree. If you
      would rather concede the flag, fix that step and stage again: the other steps are kept.
   6. Expect `form scene <id>: PASS`.
9. **Done gate.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/verify_stage.py" plan-scenes L`.
   Expect `verify_stage plan-scenes L: PASS`. You are not done until it prints PASS.

The scene gate in `gates.py` also needs `teach.py check-scene` on the built page (skill `build`).

## Picking components

Filtering and scoring are a script; you only choose among the top three.

- **With the `lesson-components` MCP server** (`../../.mcp.json`): call `rank_components` with what the
  thing is and does, the look, the level and any states it needs; then `get_component` on a chosen id.
- **Otherwise**: `python "${CLAUDE_PLUGIN_ROOT}/scripts/rank.py" "<what it is and what it does>" --look kit --level <level> --brief [--state <state>]`.
  `--brief` prints each hit's id, summary, what it is not for and, against the other hits, when to
  choose it. Connections and packets are few: list them whole with `--kind connection --brief` and
  `--kind packet --brief`.
- Choose by each hit's one-line summary first; read `confused_with` only to break a tie. If nothing
  fits the look, stop and report; do not draw a new component here.

## `scene-plan.json`

The build fields (positions, link styles, packets, states, the facts table) are in
`../../scripts/scene_to_lesson.md`. Component, connection style and packet kind are kit ids; build
with `--look kit` until the course look and the engine's `kit` look are reconciled.

```json
{ "lesson": "02-using-tools", "look": "kit",
  "things": { "agent": {"what": "The agent. It runs tools.", "component": "agent", "label": "Agent",
                        "reason": "beats service: it acts and loops", "at": [6, 0]} },
  "layout": "the cast's layout sentence, plus where each lesson-only thing stands",
  "code_panel": ["@agent.tool_plain", "def roll_dice():"],
  "page": {"eyebrow": "Pydantic AI", "code_title": "Dice game",
           "table": {"title": "Parts of a run", "rows": [{"id": "tools", "label": "Tools"}]},
           "learn": [{"question": 1, "step": 3}]},
  "steps": [ { "point": "what the learner must see", "on_screen": ["agent", "roll"],
               "connections": [{"from": "agent", "to": "roll", "style": "call-and-reply"}],
               "packets": [{"from": "agent", "to": "roll", "kind": "request", "label": "roll_dice()"}],
               "change": "what moves or appears", "focus": "agent", "notes": [{"on": "agent", "text": "runs the tool"}],
               "code_lines": [1], "row": "tools", "values": {"tools": "a function"},
               "pictured_facts": [{"fact": "...", "cites": ["statement-id"]}] } ],
  "metrics": "what the facts table shows and when" }
```

## Rules (scripts check the ones marked *)

- * One thing, one component for the whole course. Positions never change between steps.
- * The cast: a thing in `C/cast.json` has its id, component and place in every lesson, and its label
  (or the cast's `general_label`); a lesson-only thing has its own id and is never a copy of a cast part
  (no new part with a cast part's component). A lesson that shows both ends of a course line draws it.
- * A part stays on screen from the step it arrives in to the last step (dimmed when not in use).
- * A lesson draws at least one line; a step with two or more lit parts has a line among its parts,
  or says why not in its `unlinked`; a plan-level `unlinked` never stands beside a line.
- * Notes: at most 2 a step, each at most 2 lines and 10 words.
- * A course lesson has `page.table` and `page.learn`.
- * A count on screen is a fact: a tray of 50 cubes, or 2 message slots, cites a statement that says that number.
- * A pictured fact cites only statements its script step cites.
- * Show no name or number the lesson does not cite: labels, notes, packet labels, code panel, table.
- * No numbering on the page itself ("Lesson 2 of 3"); the site shows the order (note 21).
- * Every packet has a label: it is a claim that something travels. Use status and notes for a quiet step (note 24).
- When the script changes, re-read the scene plan for that step (note 23), and its beats: a beat names
  its sentence by number.
- * Beats: one a sentence, at most 4 a step, 2.5 s apart, a change after every step's first second
  (one still step a lesson at most), none on a bridge line; a `reveal` is of a part new in its step; a
  beat label (optional) is the whole `text` of the note, or the `label` of the packet, it means.

## When to stop for a person

The two checker rounds of step 8 are spent (open items in `_review/<lesson>-open.md`). In review mode: after step 9 prints PASS.
