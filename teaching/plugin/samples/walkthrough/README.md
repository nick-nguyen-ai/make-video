# Sample: walkthrough

The bar for every lesson in the `walkthrough` story style. Your lesson is not done until it is at
least as good as this one on each point below. Copy the qualities, never the words. The sample is
lesson 1, "What happens when you run an agent", of the pilot course on Pydantic AI. Unless your topic
is that same source, its facts are not in your bundle and must not appear in your lesson.

## Files

| File | Read it at | What it is |
|---|---|---|
| `script.json` | `write-script` (form `grounding`, G11) | the approved words: 8 steps, question, answer, cites |
| `scene-plan.json` | `plan-scenes` | the parts, links, packets and counts of each step |
| `look/<size>-<theme>/step-NN[-dark].png` | `build` (form `visual`, V9) | `look.py` pictures: 8 steps, 1440x900 and 1280x720, light and dark |
| `page/page.html` | `build`, when you want to click through | the built page, one file, opens offline |

## The script (`script.json`)

Check your script against each point. Each point names the place in the sample to look at.

1. **Opens on a situation, not a definition.** Step 1 starts with a program running a dice game and a
   player waiting for an answer. The problem comes first ("Something has to carry that question to
   the model"); the tool that solves it comes in step 2.
2. **One new idea per step.** Agent (2), instructions (3), model (4), run (5), output (6), result (7),
   run length (8). Each step title names that one idea in at most six words.
3. **The carried example in every step.** "dice game" is named in all 8 steps, and it does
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
5. **Notes that point.** Each step has a single short note, on the part it is about.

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
- Below the step card, the side column (code panel, parts table, You'll learn) does not fit the
  first screen; at 1440x900 a strip of the code panel shows under the buttons on step 6.
