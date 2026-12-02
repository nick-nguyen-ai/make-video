# Checklist: scene gate (skills `plan-scenes` and `build`)

Version 3. Done means `verify_stage.py plan-scenes <lesson>` prints PASS.

## Script checks (exact; verify_stage runs them again)

| # | Rule | Script |
|---|---|---|
| 1 | One scene per script step; every component, link style and packet kind is a kit id; every thing has a position; every packet travels on a link that carries its kind | `teach.py check-scene-plan` |
| 2 | Every pictured fact cites statements its script step cites, and shows only their numbers | `rules.py` |
| 3 | Every number and code name shown (labels, notes, packet labels, code panel, counts, table) is in the lesson's cited statements; no lesson numbering on screen | `rules.py` |
| 4 | Every packet has a label (note 24); every thing has a reason for its component | `rules.py` |
| 5 | One thing, one component across the course's lessons | `rules.py` |
| 6 | Form `scene`: one checker reads only the steps whose plan, words or cited statements changed since a checker passed them (a kept verdict); a blocking flag goes to two more checkers on that step only and blocks when two of three agree; complete, current, no blocking no | `forms.py stage`, `ready`, `check` |
| 7 | Every number and code name on the built page is supported | `teach.py check-scene` (in `build`) |

## Form `scene`, version 3, 3 runs, 2 to fail

You are a CHECKER. You did not plan these scenes. Check that the pictures say what the words say.

How to answer:

1. Read every file in this folder: `scene-plan.json`, `script.json` and `statements.json` (the
   statements the lesson cites). Read nothing else.
2. Open `answer.json`. There is one unit per step and one for the lesson. Set every answer to `yes`
   or `no`; for the lesson unit, write in `quotes` what each question asks for.
3. For every `no`, add to that unit's `problems`: `{"q": "S1", "quote": "<words copied exactly from
   scene-plan.json>", "fix": "<what the scene should show>"}`.
4. Do not add, remove or reorder units, or change an id or a text.

### S1 Picture agrees [blocking, step]
- Question: Does the scene show only what the step's text and its cited statements say (no extra case, exception, count or link)?
- Quote: on no, the scene plan words that go beyond the step.
- Pass: step 5 sends "prompts + user message" from the agent to the model, which `tool-call-loop-001` says.
- Fail: a scene that keeps showing an exception for a case the text no longer covers (field note 23).

### S2 Point visible [advisory, step]
- Question: Does the step's change make its point visible within two seconds?
- Quote: on no, the step's point.
- Pass: point "Running starts a conversation: the prompts travel to the model." with a request packet moving to the model.
- Fail: a step whose point is a new part, where nothing appears, moves or lights up.

### S3 Packets are real [blocking, step]
- Question: Is every packet of the step something the cited statements say travels, between those two parts?
- Quote: on no, the packet's label.
- Pass: "prompts + user message" from agent to model (`tool-call-loop-001`).
- Fail: a packet added "to keep the step alive" with nothing in the statements behind it (field note 24).

### S4 Component choice [advisory, once]
- Question: For each thing, does its `reason` show the chosen component fits better than the other top-three hits?
- Quote: the reason you checked hardest.
- Pass: "confused_with language-model says choose agent when the part acts and loops, which it does".
- Fail: a retry budget drawn with `retry`, which draws one attempt, not a budget.

## Person

In review mode, a person passes this checklist before the page is built.
