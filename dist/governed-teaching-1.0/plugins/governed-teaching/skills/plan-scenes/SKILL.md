---
name: plan-scenes
description: Plan how each step of a governed teaching lesson whose script already passed its gate is shown on screen (scene-plan.json) - the point of the step, what is on screen, connections, what changes, pictured facts with citations - and pick a component for each thing from the ranked component library, then pass exact scene rules and a fresh checker's form. Use after the script gate and before building the page; it never changes the script's words.
---

# Plan scenes: what the learner sees in each step

Read `../../RULES.md` and `../../FIELD-NOTES.md` (notes 21 to 24) first. Run every command from the
workspace folder. `L` is the lesson folder.

The scene plan serves the script and never changes its wording. A step that cannot be shown well
goes back to skill `write-script`.

- Inputs: `L/script.json` with `verify_stage.py write-script L` printing PASS; the course plan (look,
  component per recurring thing); the sample `../../samples/<style>/scene-plan.json`.
- Outputs: `L/scene-plan.json` (builder); `scene_plan_checks` in `L/grounding-report.json` (script);
  `L/checks/scene/` (script and checker).
- Gate: `../../checklists/scene.md`.

## Steps

1. **Read the sample** `../../samples/<style>/scene-plan.json`: how few parts a step shows, how every
   packet is labelled, how counts cite their statement.
2. **Write `L/scene-plan.json`** (format and rules below): one scene per script step, same order.
3. **Pick components** (below). Write in `things.<id>.reason` why the choice beats the other two of the
   top three. Use the course plan's component for a thing it names.
4. **Scene plan check.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/teach.py" check-scene-plan T --lesson L`.
   Expect `scene plan check passed: ...`.
5. **Exact rules.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/rules.py" plan-scenes L`.
   Expect `rules plan-scenes: PASS`. It checks pictured facts, every number and name shown, packet
   labels, reasons, and one component per thing across the course.
6. **Checker.** Follow RULES.md, "Starting a checker", with form `scene` and `prompts/check-scenes.md`.
   1. Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/forms.py" stage scene L`. It sends only the steps whose
      plan, words or cited statements changed since a checker passed them, and the lesson unit only
      when the plan's lesson-wide parts changed. `no checker needed` means stop here and run check.
   2. Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/forms.py" ready scene L` right before you start the
      checker. On `NOT READY`, stage again. Do not edit the plan or the script until step 4 has run.
   3. Start ONE new checker on the printed folder. Record its tokens.
   4. Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/forms.py" check scene L`.
   5. On `DISPUTE`, run `forms.py stage scene L --dispute`, start one NEW checker per printed folder,
      record their tokens, and check again: a flag blocks only when two of the three runs agree. If you
      would rather concede the flag, fix that step and stage again: the other steps are kept.
   6. Expect `form scene <id>: PASS`.
7. **Done gate.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/verify_stage.py" plan-scenes L`.
   Expect `verify_stage plan-scenes L: PASS`. You are not done until it prints PASS.

The scene gate in `gates.py` also needs `teach.py check-scene` on the built page (skill `build`).

## Picking components

Filtering and scoring are a script; you only choose among the top three.

- **With the `lesson-components` MCP server** (`../../.mcp.json`): call `rank_components` with what the
  thing is and does, the look, the level and any states it needs; then `get_component` on a chosen id.
- **Otherwise**: `python "${CLAUDE_PLUGIN_ROOT}/scripts/rank.py" "<what it is and what it does>" --look <look> --level <level> [--state <state>]`.
  Connections and packets are few: list them whole with `--kind connection` and `--kind packet`.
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
  "layout": "where each thing stands, in words; positions never change",
  "code_panel": ["@agent.tool_plain", "def roll_dice():"],
  "steps": [ { "point": "what the learner must see", "on_screen": ["agent", "roll"],
               "connections": [{"from": "agent", "to": "roll", "style": "call-and-reply"}],
               "packets": [{"from": "agent", "to": "roll", "kind": "request", "label": "roll_dice()"}],
               "change": "what moves or appears", "focus": "agent", "notes": [{"on": "agent", "text": "runs the tool"}],
               "code_lines": [1], "pictured_facts": [{"fact": "...", "cites": ["statement-id"]}] } ],
  "metrics": "what the facts table shows and when" }
```

## Rules (scripts check the ones marked *)

- * One thing, one component for the whole course. Positions never change between steps.
- * A count on screen is a fact: a tray of 50 cubes, or 2 message slots, cites a statement that says that number.
- * A pictured fact cites only statements its script step cites.
- * Show no name or number the lesson does not cite: labels, notes, packet labels, code panel, table.
- * No numbering on the page itself ("Lesson 2 of 3"); the site shows the order (note 21).
- * Every packet has a label: it is a claim that something travels. Use status and notes for a quiet step (note 24).
- When the script changes, re-read the scene plan for that step (note 23).

## When to stop for a person

The two checker rounds of rule 6 are spent (open items in `_review/<lesson>-open.md`). In review mode: after step 7 prints PASS.
