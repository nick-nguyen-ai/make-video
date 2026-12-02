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
