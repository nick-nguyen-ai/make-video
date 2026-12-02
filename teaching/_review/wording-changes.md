# Wording changes after the relaxed joined-facts rule (2026-12-01)

The owner decided on 2026-12-01: "Relax rule, fix real ones." Every change below was flagged as blocking
by at least 2 of 3 fresh Sonnet checkers (or by the first-time reader) under grounding form version 4,
and was approved by the owner on 2026-12-01. This file replaces `wording-proposals.md`.

## The rule change

- Form `grounding` is now version 4 (`plugin/checklists/script.md`). G2 lists four steps: split the
  sentence into facts; find a cited statement for each fact; check that the joining words add no cause,
  order or time, condition, comparison or generalisation, or new fact; otherwise answer yes.
- New advisory question G12 ("One statement") records a plain join of two cited statements, or a
  linking sentence that states no new fact. It never fails a lesson.
- G2's pass example is the owner-approved sentence "The default retry count is 1, but it can be changed
  for the whole agent or for a specific tool." "It does not answer yet." is a pass example for a linking
  sentence. "The model can only write a reply." is the fail example.
- Also updated: `skills/write-script/SKILL.md`, `prompts/judge-grounding.md`, `prompts/first-time-reader.md`
  (one-piece quotes), `scripts/forms.py` (message), and 5 new tests in `scripts/tests/test_quality.py`.

## Blocking items, before and after the relaxed rule

| Lesson | Form v3 (earlier run) | Form v4, first run (before fixes) | Now |
|---|---|---|---|
| Lesson 1 | 3 | 1 | PASS (0) |
| Lesson 2 | 13 | 18 | only G8 open (3 of 3 runs) |
| Lesson 3 | 11 | 6 | 4 open (stopped after 3 attempts) |
| Introduction | 10 | 8 | PASS (0) |

Counts are rows in each lesson's `result.json` (the earlier total is 37, not 43). Lesson 2 rose
because the v4 checkers named added causes and comparisons ("so", "as before", "as in the last
lesson", "Now") that the v3 checkers had passed. In lesson 3, each round blocked different story
sentences.

## Lesson 1 (done: grounding PASS, reader PASS)

| Where | Before | After |
|---|---|---|
| Step 3 | They go in the `instructions` parameter of the `Agent` constructor. | They can be defined via the `instructions` parameter of the `Agent` constructor. |
| Step 6 background (new, reader word "datatype", "structured output type") | (none) | A datatype is the kind of a value, such as text, a number or a list. Structured data is data with named fields, as opposed to free text. |

## Lesson 2 (grounding blocks only on G8: needs your decision)

| Where | Before | After |
|---|---|---|
| Step 1 | The model can only write a reply. If it wrote a roll itself, nothing would really have been rolled. | (deleted; the background line already says a language model produces text) |
| Step 3 | The dice function does not need access to the agent context, so it is registered with the `@agent.tool_plain` decorator. | The `@agent.tool_plain` decorator registers tools that do not need access to the agent context. |
| Step 3 background (added sentence, reader word "agent context") | A docstring is ... | ... In programming, a context is information about the current situation that a piece of code can be given. |
| Step 4 | The run starts as before: the agent sends the prompts to the LLM, including the user's message. | At the start of the dice game run, the agent sends the prompts to the LLM, including the user's message. |
| Step 4 key idea | The model decides, and the agent does the work. | The LLM decides to use a tool and asks the agent to call it. |
| Step 5 | In the dice game the tool return is "4". Now the model knows a real roll. | In the dice game the tool return is "4". |
| Step 7 | The dice game reads it as the output of the run, as in the last lesson. | Output is the final value returned from running an agent. |
| Step 8 | The model can ask with bad arguments. | (deleted; the next sentence carries the fact) |

**Open, for you: G8.** All three runs say the last step (step 8, errors) does not answer "How does an
agent get something done that a model cannot do by itself?". I tried "The agent runs the tools the LLM
asks for." at the end of step 8, but you removed an equivalent sentence on 2026-12-01, so I took it out
again. Options:
1. Add that sentence back to step 8 (step 8 is then exactly 60 words, the limit), citing tool-call-loop-002.
2. Swap steps 7 and 8, so the lesson ends on "The final response" and the player's reply.
3. Accept G8 as is (needs a rule exception).

## Lesson 3 (stopped after the third failed attempt)

| Where | Before | After |
|---|---|---|
| Step 2 | So give the support agent a shape to fill, called an output type. | The support agent is given an output type: the structured datatype the LLM must return at the end of a run. (cites agent-004) |
| Step 2 | The support agent uses a Pydantic model named `SupportOutput`. | The support agent's output type is `SupportOutput`. |
| Step 5 background (added sentence, reader words "IO", "asynchronous", "Pydantic validators") | To raise an exception is ... | ... A validator is code that checks data, IO means reading or writing outside the program, such as files or a network, and asynchronous code can wait for such work without stopping everything else. |
| Step 6 | So with the default, a single retry uses up the budget. | (deleted: added cause) |
| Step 6 | How an exhausted budget is handled differs by kind of output; this course leaves that to the documentation. | This course does not cover what happens when the output retry budget runs out. |
| Step 7 | Another guard covers the support agent's whole run. (your earlier approved wording) | By default, the support agent's run has a request limit. |

**Still blocking (proposals, not applied):**
- 4.5 "So the support program can rely on the shape." (3 of 3): delete it, or "The support program can
  rely on the shape." needs a statement that says it; none does.
- 8.2 "The support program now gets a `SupportOutput`, not text it must guess at." (2 of 3): "The support
  program now gets a `SupportOutput`."
- Reader (last valid run): step 2 "dataclasses", "simple scalar types", "type unions"; step 3 "output
  function", "parameters schema", "special output tool". Proposal: cut step 2's list of supported types to
  "It supports Pydantic models, among other types." and step 3's second paragraph to the
  structured-output-005 sentence, or add one background line for each step. That is a wording choice.
- The reader result is stale (earlier lessons changed after it ran).

## Introduction (grounding PASS; reader stopped)

| Where | Before | After |
|---|---|---|
| Step 2 text | In Pydantic AI that is an agent. Agents are the primary interface for interacting with LLMs. | Agents are Pydantic AI's primary interface for interacting with LLMs. |
| Step 2 narration | In Pydantic AI, that something is an agent. Agents are the primary interface for interacting with language models. ... The first lesson follows a run from start to finish. | Agents are Pydantic AI's primary interface for interacting with language models. ... (last sentence deleted) |
| Step 3 title | Tools do the real work | Tools let the model act |
| Step 3 narration | ... The second lesson shows this loop turning. | (that sentence deleted) |
| Step 4 narration | ... The last lesson shows how these guards work, and what they cost. | (that sentence deleted) |
| Step 4 background (new, reader words) | (none) | A constructor is the function that creates an object, and an argument is a value passed to a function. Validation means checking that data has the expected form, and to raise an error is how code signals a problem. |
| Step 5 text and narration | (ended on "... and lists its sources.") | added: This course teaches how an agent carries a question to a model, how it uses tools, and how it returns an answer your program can rely on. |

**Note:** the approved intro video no longer matches the narration. If you would rather keep the video,
the alternative is to put the three "The ... lesson ..." sentences back in the narration and add them to
the step text too.

**Reader, open (third failed attempt):** step 2 "interface", step 4 "class", `output_type`,
`UsageLimitExceeded`. These block only because the intro's prerequisite ("simple Python functions")
is lower than lesson 1's. Proposal: use lesson 1's prerequisite line in the intro, and in step 4 use
the narration's plain words ("You can give the agent an output type." / "raises an error").

## Not done

- `verify_stage write-script` fails on every script for the missing `plugin/samples/` (expected).
  Lesson 1 fails on nothing else.
- Test `test_scene_to_lesson.py::test_lesson_01_round_trips` fails until lesson 1's page is rebuilt,
  because the page still shows the old step 3 and step 6 text. Pages were not built (a later step does it).
- Checker log: `...\scratchpad\gates3\checkers.md`. Backups: `...\scratchpad\gates3\backup\`.
