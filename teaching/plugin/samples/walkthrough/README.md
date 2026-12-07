# Sample: walkthrough

The bar for every lesson in the `walkthrough` story style. Your lesson is not done until it is at
least as good as this one on each point below. Copy the qualities, never the words. The sample is
lesson 1, "What happens when you run an agent", of the pilot course on Pydantic AI. Unless your topic
is that same source, its facts are not in your bundle and must not appear in your lesson.

## Files

| File | Read it at | What it is |
|---|---|---|
| `storyboard.json`, `storyboard.md` | `write-script`, steps 1 to 4 | the story in one line per step (`storyboard.json`, for the scripts) and the plain message a person approves before the script is written (`storyboard.md`, made from it by script) |
| `script.json` | `write-script` (form `grounding`, G11) | the approved words: 8 steps, question, answer, cites |
| `scene-plan.json` | `plan-scenes` | the parts, links, packets and counts of each step |
| `look/<size>-<theme>/step-NN[-dark].png` | `build` (form `visual`, V9) | `look.py` pictures: 8 steps, 1440x900 and 1280x720, light and dark |
| `look/beats-1280x720-light/step-NN-beat-K.png` | `build` | each step after K of its beats (K = 0: its opening picture) |
| `page/page.html` | `build`, when you want to click through | the built page, one file, opens offline, with its voice (turn on Voice) |

## The storyboard (`storyboard.json`)

1. **One line per field.** No sentence of the script, no layout.
2. **A plain message for the person.** `storyboard.md` says who the lesson is for, what they will be
   able to do, and one plain sentence per step (`plain`) on what the learner sees and hears, ending
   "On screen: ..." with the step's move (`picture.moves`) when it has one (steps 5 to 8), then asks
   for "Approve" or a step number and a change. No part id, statement id, hand-over question or code
   reaches it; a person reads it in two minutes. The sample's "Who it is for" line was given to
   `storyboard.py md --who`, since the sample has no topic; a real lesson takes it from `learner.who`.
3. **A reason before step 1.** `why` says why the learner needs the lesson; `after_this_you_can` says
   what they can do at the end. Neither states a fact, a number or a name.
4. **Most steps hand over.** Six of the seven steps before the last end on a short question the next
   step answers ("When does the conversation stop?" after step 5; step 6 is the run ending). Step 6
   has none (`"handover": ""`): step 7 picks up the reply that ended the run. The questions name
   nothing their step does not cite.
5. **The example moves.** Each `example` line says what has happened to the dice game since the step
   before.
6. **The picture grows.** Parts arrive one or two at a time, are listed in `new` when they arrive, and
   stay to the end; the cast's parts keep their ids, and `instructions` is the lesson's own part.
7. **What the person is asked to check.** No step has an invented example (`"illustration": false`).
   Steps 5 and 6 cite statements from more than one topic of the knowledge base (step 5: agent run and
   tool call loop; step 6: agent, agent run and structured output), so the message asks the person to
   look at each, one `To check:` line per step; the person kept both as one step. The last step is
   never asked about. The storyboard decides the steps; the checkers decide the sentences.
   (`storyboard.md` was written with `storyboard.py md --topic` on the pilot topic, as `check-storyboard`
   writes it for a real lesson.)

The sample's `script.json` tells this storyboard: it carries `why` and `after_this_you_can`, and steps
1 to 5 and 7 end on their hand-over questions (step 6, already at the 60-word limit, has none). Those
were added on 2026-12-06 and nothing else changed: every other sentence, fact and citation is as it
was. The sample as it was before is kept byte for byte in `past/`: a lesson whose grounding result was
compared with that copy keeps its result, and every lesson staged from now on is compared with this one.
The built page (`page/page.html`), its voice and the `look/` pictures were made from the sample before
the questions were added and were not built again: their cards end without the hand-over questions.

## The script (`script.json`)

Check your script against each point. Each point names the place in the sample to look at.

1. **Opens on a situation, not a definition.** Step 1 starts with a program running a dice game and a
   player waiting for an answer. The problem comes first ("Something has to carry that question to
   the model"); the tool that solves it comes in step 2.
2. **One new idea per step.** Agent (2), instructions (3), model (4), run (5), output (6), result (7),
   run length (8). Each step title names that one idea in at most six words.
3. **The carried example where something happens to it.** Here every step's sources let "dice game"
   be named, so it is named in all 8 steps (a step whose sources do not touch it may leave it out), and it does
   something in each one: it fills the agent, is judged by the instructions, calls `run_sync`, reads
   `output`.
4. **Plain short sentences.** All but a few sentences are under 20 words, and none passes 24. No
   joining word adds a cause or a consequence the cited statement lacks. API names are in backticks
   and appear only where a cited statement has them.
5. **One background line, kept apart.** Steps 1, 2, 4, 5 and 6 each carry one `background` line of
   general knowledge (LLM, SDK, provider, synchronous function, datatype). It has no numbers and no
   API names, and never sits in `body`.
6. **The end answers the question.** The question is "What happens between asking an agent a
   question and reading its answer?". Step 7 reads the answer from the result's `output`; step 8
   sums up the run as a conversation and names the lesson that shows its limit. `answer` says the
   same in one sentence.
7. **Grounded.** Steps 2 to 8 each cite two to four statements, and every sentence is the cited
   words or a short join of them. Step 1 cites nothing because it states no fact about the subject.

## The scene plan (`scene-plan.json`)

1. **Few parts.** Five things in all (program, agent, model, instructions, messages). They arrive
   one or two at a time (the program and the model it must reach in step 1, agent in 2, instructions in 3,
   messages in 5), and every step names one `focus`.
2. **Links only when they teach.** Step 2 draws the two links of the whole lesson; later steps
   reuse them.
3. **Labelled packets.** Steps 5 to 8 move packets, each with a short label that names what travels
   ("prompts + user message", "plain text", "result", and "request" and "response" in step 8).
4. **No count without a cite.** No cited statement gives a number of messages, so the message history
   is drawn with no count. A count you draw must be a number a cited statement states, with a
   `pictured_facts` entry that cites it.
5. **Notes that point.** Each step has a single short note, on the part it is about: a label of at
   most 2 lines and 10 words, not a sentence of the voice.
6. **Parts stay.** A part that arrives stays on screen to the end; a part no longer in play is dimmed,
   never removed.
7. **A summary table and a learn list.** `page.table` and `page.learn` are filled; a course lesson
   must have both.
8. **One cast.** In a course, every part that more than one lesson shows (here the program, agent,
   model and messages) comes from the course's `cast.json` with the same id, label, component and
   place in every lesson (`teach.py cast`); only a part used by this lesson alone (here the
   instructions) is the lesson's own. Its two lines (program to agent, agent to model) are the kind a
   course keeps as `lines` in the cast: every lesson that shows both ends draws them.
9. **Checked by script.** `rules.py plan-scenes` passes the picture rules on this plan (table and learn
   list, lines between lit parts, parts that stay, short notes) with no advisory.
10. **No still step.** Every step has a beat after its first second; none is marked `still`.

## The beats (`beats` in `scene-plan.json`)

The picture changes when the voice says the thing, and only then. Turn on Voice in `page/page.html`
and play steps 1, 5 and 7 to see it.

1. **One change per idea, tied to its sentence.** Step 5: sentence 1 ("calls `agent.run_sync()` ...
   and passes the player's message") sends the `run_sync()` packet; sentence 2 ("The agent sends the
   prompts to the LLM") sends "prompts + user message"; sentence 3 ("conducting a conversation")
   brings in the message history with its note. Each beat shows its own sentence's words, nothing more.
2. **Few, calm beats.** 15 beats over 8 steps: one to three a step, never two on one sentence, at
   least 2.5 s apart on the real voice. Step 7's first two sentences start 1.8 s apart, so it keeps
   one beat (the result travels back on "The run hands back a result.").
3. **Sentences with nothing to show get no beat.** Step 2's "Pydantic AI is the Python AI SDK this
   course is about." changes nothing; the agent arrives on sentence 2, where it is named as the
   interface.
4. **The opening picture already makes sense.** What the title says stays in it (step 6, "The run
   ends", opens with the "run ends" note; the "plain text" response travels on sentence 4).
5. **Sent packets travel once.** A packet a beat sends crosses once and rests with its label; only
   step 8's round trips, which have no beat, loop.
6. **Checked by script.** `rules.py plan-scenes` passes the calm rules on the voice's sentence times;
   `look.py` measured every beat within 0.04 s of its sentence's start ("beats follow the voice").

## The look (`look/`)

Open every picture. Compare each of yours with the sample picture of the same kind of step.

1. **Text clear.** Every label sits clear of every block and line, in both themes. See
   `1440x900-light/step-03.png`: the "written by the developer" note sits above the instructions.
2. **Nothing hidden.** No label or packet in the diagram is cut by the edge or covered by the play bar.
3. **Drawn right.** Parts not yet in play are faded (`step-03.png`: the dice game and the model); the
   focus part is bright.
4. **Counts match.** What a part shows matches the step's count; the message history shows none,
   because the plan gives none.
5. **Paths and notes.** A packet travels along a drawn link (`1280x720-dark/step-07-dark.png`: the
   result goes back to the dice game); a note sits on a short stalk above its part (step 6: "run ends").
6. **Card on the first screen.** At both sizes the step title, body and the Back and Next buttons are
   visible without scrolling, even on step 6, the longest card (`1280x720-light/step-06.png`).

## Known flaws: do not copy

The sample passes the script checks and rules of every gate, and the engine audit with no warning.
The flaws below are advisory items of the visual form. Do better here.

- Step 7: the green ok badge floats above the laptop screen, a little away from its part.
- Steps 6 and 7 show their outcome before the voice says it: the "run ends" note (step 6) and the ok
  badge with "reads result.output" (step 7) are in the opening picture, seconds before their
  sentences. Step 7's sentences start too close for a second beat (1.8 s), and step 6 keeps its beat
  for the response. In your lesson, hold back the outcome to its own sentence where the spacing allows.
- Below the step card, the side column (code panel, parts table, You'll learn) does not fit the
  first screen; at 1440x900 a strip of the code panel shows under the buttons on step 6.
