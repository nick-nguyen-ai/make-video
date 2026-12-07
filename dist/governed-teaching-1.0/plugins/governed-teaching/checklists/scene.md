# Checklist: scene gate (skills `plan-scenes` and `build`)

Version 4. Done means `verify_stage.py plan-scenes <lesson>` prints PASS.

## Script checks (exact; verify_stage runs them again)

| # | Rule | Script |
|---|---|---|
| 1 | One scene per script step; every component, link style and packet kind is a kit id; every thing has a position; every packet travels on a link that carries its kind | `teach.py check-scene-plan` |
| 2 | Every pictured fact cites statements its script step cites, and shows only their numbers | `rules.py` |
| 3 | Every number and code name shown (labels, notes, packet labels, code panel, counts, table) is in the lesson's cited statements; no lesson numbering on screen | `rules.py` |
| 4 | Every packet has a label (note 24); every thing has a reason for its component | `rules.py` |
| 5 | One thing, one component across the course's lessons | `rules.py` |
| 5a | The course cast (`cast.json`): a cast thing has the cast's id, component and place, and its label or `general_label`; a thing two lessons use is in the cast; no copy of a cast part (a lesson-only thing with the component of a cast thing the lesson leaves out); a lesson that shows both ends of a course line draws it in the cast's style | `rules.py`, `teach.py cast` |
| 5b | A course lesson has `page.table` and `page.learn` | `rules.py` |
| 5c | Lines: the lesson draws at least one line (or says why not in `unlinked`); a step with two or more lit parts has a line among its parts (or a step `unlinked` reason). A lesson with lines and no packet gets an advisory line | `rules.py` |
| 5f | Every move the person approved (a storyboard step's `picture.moves`, not empty) is drawn in that step: a packet, a `state` beat, or a part turning `ok` or `error` (RULES.md rule 11a) | `rules.py` |
| 5g | The layout is settled before the scene form is staged: `L/page/lesson.js` is what `scene_to_lesson.py` writes from the plan as it stands, and `look.py L --audit-only` passes (engine audit and line checks) | `forms.py stage scene` |
| 5d | A part stays on screen from the step it arrives in to the last step | `rules.py` |
| 5e | Notes: at most 2 a step, each at most 2 lines and 10 words | `rules.py` |
| 6 | Form `scene`: one checker reads only the steps whose plan, words or cited statements changed since a checker passed them (a kept verdict); a blocking flag goes to two more checkers on that step only and blocks when two of three agree; complete, current, no blocking no | `forms.py stage`, `ready`, `check` |
| 7 | Every number and code name on the built page is supported | `teach.py check-scene` (in `build`) |
| 8 | Beats (a plan that uses them): each names a body sentence the card has, an action (focus, reveal, send, note, state) and a thing or packet the step already shows; a label is words of the script or the rest of the plan | `scene_to_lesson.py` (run by `rules.py`) |
| 9 | Calm rules, for a plan with beats: at most one beat per sentence and 4 per step; at least 2.5 s between beats (the voice manifest's sentence times; reading pace before the voice is made); every step has a beat after its first second unless marked `"still": true`, at most one still step per lesson; no beat on a bridge line | `rules.py` |
| 10 | Beats follow the voice: on the built page, every beat's change appears within 0.3 s of its sentence's start, measured against the audio clock in headless Chrome | `look.py` (beat_sync.mjs, in `build`) |

A packet a beat sends shows its own sentence's action, so it is backed by the citations of that
sentence's step: the same statements S3 asks for. A beat adds no new fact and no new words; it only
times a thing the step already shows.

## Form `scene`, version 4, 3 runs, 2 to fail

You are a CHECKER. You did not plan these scenes. Check that the pictures say what the words say.

How to answer:

1. Read every file in this folder: `scene-plan.json`, `script.json` and `statements.json` (the
   statements the lesson cites). Read nothing else.
2. Open `answer.json`. There is one unit per step and one for the lesson. Set every answer to `yes`
   or `no`; for the lesson unit, write in `quotes` what each question asks for. A step with beats
   lists them in `beats`: the sentence each lands on, word for word, and what it shows.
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

### S5 Beats show their sentences [blocking, step]
- Question: Does each beat show what its own sentence says, and nothing its sentence does not say?
- Quote: on no, the beat's line from `beats`.
- Pass: `sentence 2: "The agent sends the prompts to the LLM, including the user's message." -> send agent>model "prompts + user message"`: the packet travels as the sentence says, backed by `tool-call-loop-001`.
- Fail: `sentence 1: "Pydantic AI is the Python AI SDK this course is about." -> send agent>model`: the sentence says nothing travels, so the packet shows an action its sentence does not state.
- Only when: the step has beats

### S4 Component choice [advisory, once]
- Question: For each thing, does its `reason` show the chosen component fits better than the other top-three hits?
- Quote: the reason you checked hardest.
- Pass: "confused_with language-model says choose agent when the part acts and loops, which it does".
- Fail: a retry budget drawn with `retry`, which draws one attempt, not a budget.

## Person

In review mode, a person passes this checklist before the page is built.
