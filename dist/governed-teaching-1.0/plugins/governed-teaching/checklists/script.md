# Checklist: script gate (skill `write-script`)

Version 4. Done means `verify_stage.py write-script <lesson>` prints PASS.

## Script checks (exact; all run before any checker starts)

`forms.py stage` runs rows 1 to 11 first and starts no checker while one fails. `verify_stage` reads
the result `check-script` recorded while its inputs (script, cited statements, style, course plan,
qualifiers, check code) have the same fingerprints, and runs the checks again otherwise.

| # | Rule | Script |
|---|---|---|
| 1 | Step count, words per step, at most two paragraphs, title length fit the story style | `teach.py check-script` |
| 2 | Every cited statement is Verified and Current | `teach.py check-script` |
| 3 | Every number sits in one cited statement that shares two of the sentence's words; counting words count, ordinals and "a single" do not; every backticked name is a whole code token of a cited statement | `teach.py check-script` |
| 4 | Every cited statement shares a meaningful word with a sentence of its step | `teach.py check-script` |
| 5 | Narration has the same numbers as its step and no extra names | `teach.py check-script` |
| 6 | No term is used before the step that explains it; every `terms` step exists | `teach.py check-script`, `rules.py` |
| 7 | Background and illustration lines carry no number and no exact name | `teach.py check-script` |
| 8 | The carried example is named in every step (note 20) | `rules.py` |
| 9 | Every assumed term is in the prerequisite line or in an earlier lesson of the course (note 18) | `rules.py` |
| 10 | Check questions exist (lessons in a course), cite Verified and Current statements, and their numbers and names are in those statements | `rules.py` |
| 11 | House style: no long dash in our own text; the key idea is one sentence; the script id is the folder name | `rules.py` |
| 11a | Qualifiers kept: a sentence drawn from one clause of a cited statement keeps that clause's "by default", "can"/"may", "if specified", "optional", "if"/"unless", "only", "virtually", "usually", and the topic's scope phrases (`profile.yaml` `grounding.qualifiers`) | `settle.py`, inside `teach.py check-script` |
| 11b | Course-meta sentences ("The first lesson ...", "This course does not cover ...") name a lesson that exists and share words with what the course plan says of it; a "does not cover" names a gap the plan lists. No checker reads them | `settle.py`, inside `teach.py check-script` |
| 11c | Settled sentences: a near-verbatim clause of a cited statement (90% of its words in order, at most two added words, only filler words added, same numbers and names, qualifiers kept). No checker reads them; the script traces them to that statement | `settle.py`, `forms.py stage` |
| 12 | `built_from` matches the cited statements (check-script ran on this text) | `verify_stage.py` |
| 13 | Form `grounding`: one checker reads the sentences no script settled (and the step and lesson questions whose inputs changed); a sentence it flags as blocking goes to two more checkers, and fails only when two of the three flag the same sentence and question; a pass by the first stands; every fact sentence is traced to a statement its step cites; a plain join of cited facts, or a linking sentence that states no new fact, is advisory (G12), and a join that adds a cause, an order or time, a condition, a comparison or generalisation, or a new fact is blocking (G2); a verdict is kept while its sentence and cited statements are unchanged | `forms.py check`, then `gates.py` rules |
| 14 | Form `reader`: complete and current against what the reader read (its lesson, and the earlier terms that lesson uses with the words that explained them); it answered the opening question; every blocking term is declared assumed | `forms.py check`, then `gates.py` rules |
| 14a | At most two checker rounds per form; after them every open item is in `_review/<id>-open.md` | `forms.py stage`, `forms.py check` |
| 15 | `gates.json` says `script: passed`, and the evidence still says so | `gates.py`, `verify_stage.py` |
| 16 | A sample script for the style is in `plugin/samples/<style>/script.json`, so G11 can compare | `verify_stage.py` |

## Form `grounding`, version 4, 3 runs, 2 to fail

You are a CHECKER. You did not write this lesson. Check that every sentence says only what the
source statements say. `answer.json` holds only the units a script could not settle: numbers, exact
names, citations, kept qualifiers and sentences about the course itself were checked by script.

How to answer:

1. Read every file in this folder: `pack.json` (each step's text and the statements it cites, with
   their quotes), `sources/` (the source section around each quote), `style.yaml`, and
   `course-plan.md` and `samples/script.json` if present. Read nothing else. Use no knowledge of
   your own. The sample is another subject: use it only for G11.
2. Open `answer.json`. Each unit is a sentence (id `3.2` is step 3, sentence 2), a step, or the
   lesson. Set every answer to `yes`, `no` or `n/a`. `n/a` is allowed only where a question says
   "Only when" and that is false.
3. For every `no` except G1 and G12, add to that unit's `problems`:
   `{"q": "G3", "quote": "<words copied exactly from a file here>", "fix": "<the corrected sentence>"}`.
   For G12 the script adds it (quoting the sentence) when you leave it out.
4. For a sentence where G2 is `yes`, write one statement id in `statement`: the statement that says it,
   or, for a join or a linking sentence, the first cited statement it draws on.
5. For the lesson unit, write in `quotes` the words each question asks you to quote, copied exactly.
6. Do not add, remove or reorder units, or change an id or a text. A script rejects the whole file.
7. When you cannot tell whether a sentence would mislead a beginner, answer `no`.

### G1 Fact [sort, sentence]
- Question: Does this sentence state something about the subject (not only about the lesson's own example or the story)?
- Quote: nothing.
- Pass: "The default retry count is 1." is yes: it states a fact about the subject.
- Fail: "A player has made a guess, and you want a language model to tell them how it went." is no: it only sets up the dice game.

### G2 Cited [blocking, sentence]
- Question: Is every fact in the sentence said by a statement this step cites, with no joining word that adds something none of them says? Being true to the source section is not enough.
- How to decide, in order:
  (a) Split the sentence into its facts.
  (b) For each fact, find a statement this step cites that says it. If any fact has none, answer no.
  (c) Look at the words that join the facts, or that link the sentence to the rest of the step.
      Answer no if they add something that no cited statement says: a cause ("so", "because"), an
      order or time ("then", "when it arrives"), a condition ("if", "unless"), a comparison or
      generalisation ("more", "only", "every", "always"), or a new fact. A joining word whose
      relation a cited statement itself states adds nothing.
  (d) Otherwise answer yes. This includes a sentence that joins two cited statements with "and" or
      "but", and a short linking sentence that states no fact beyond what the step's cited
      statements show. Answer G12 no for those two kinds.
- Quote: on no, the sentence's words that no cited statement says.
- Pass: "The default retry count is 1, but it can be changed for the whole agent or for a specific tool." is yes when the step cites `tool-retries-003` and `tool-retries-004`: "but" adds nothing, statement `tool-retries-003`, and G12 is no. "It does not answer yet." is yes in a step that cites `tool-call-loop-002` (the LLM decides to use a tool and asks the agent to call it): it states no fact beyond that statement, and G12 is no. "The output is wrapped in a result so that you can access other data about the run as well." is yes, statement `agent-run-011`.
- Fail: "The model can only write a reply." is no in a step that cites nothing: it states a fact that no cited statement says. "The default retry count is 1, so a tool is never called more than twice." is no: "so" adds a cause and a new fact. "Some checks are inconvenient or impossible in Pydantic validators, in particular when the validation requires IO and is asynchronous." is no when the step cites `structured-output-002` instead of `output-validation-004`: the source section says it, the cited statement does not.
- Only when: G1 is yes

### G3 Meaning [blocking, sentence]
- Question: Does the sentence say only what its statements say, with no added cause, purpose, consequence or generalisation, and every relation in the same direction? Judge joining and linking words as G2 does: a plain join, or a linking sentence that G2 passes, is not an addition.
- Quote: on no, the sentence's words that go beyond or reverse the statement.
- Pass: "A tool's docstring is passed to the LLM as the tool's description." says what `function-tools-007` says in other words.
- Fail: "The LLM sends the prompts to the agent, including the user's message." reverses `tool-call-loop-001` ("the agent sends the prompts to the LLM"). Also: "The string is checked when the agent is created, so a typo fails at once." (no statement says it).
- Only when: G1 is yes

### G4 Conditions [blocking, sentence]
- Question: Does the sentence keep every qualifier and the scope of the statements it draws on ("may", "optional", "by default", "virtually", "in the example", "if specified")?
- Quote: on no, the statement's qualifier that the sentence dropped.
- Pass: "An agent can have an optional default LLM model." keeps "optional" from `agent-005`.
- Fail: "An agent has a default LLM model." drops "optional". "Every model and provider can be used" drops "Virtually" from `agent-006`.
- Only when: G1 is yes

### G5 Not misleading [blocking, sentence]
- Question: Read with the source section, does a beginner who trusts this sentence believe only true things (no case of the source left out in a way that misleads)?
- Quote: on no, the source words that show what the sentence leaves out.
- Pass: "There is no limit to how many messages can be exchanged in a single run." is followed by "A separate guard does exist by default: a limit on requests to the model." so the run is not shown as unbounded.
- Fail: a step that says what happens when the retry budget runs out for text output, while the lesson's example uses structured output, where the source says something else (field note 17).
- Only when: G1 is yes

### G12 One statement [advisory, sentence]
- Question: Does a single cited statement say the whole sentence (it is not a join of two statements and not a linking sentence)?
- Quote: on no, the words that join the statements, or the whole linking sentence.
- Pass: "The default retry count is 1." is yes: `tool-retries-003` says all of it.
- Fail: "The default retry count is 1, but it can be changed for the whole agent or for a specific tool." is no: it joins `tool-retries-003` and `tool-retries-004`. This is advisory: the person reads it, and it does not fail the lesson.
- Only when: G2 is yes

### G6 Background [blocking, step]
- Question: Is the background line general knowledge, correct, and in agreement with every statement the step cites?
- Quote: on no, the words of the background line that are wrong or that state the subject's own behaviour.
- Pass: "A synchronous function finishes its work before your program moves on to the next line."
- Fail: "Every tool call is logged, so you can replay it later." as background: it states the subject's behaviour, which only a cited statement may do, and no statement says it.
- Only when: the step has background

### G7 Narration [blocking, step]
- Question: Does the narration carry the same facts as the step's text, no more and no fewer? Shorter spoken wording is fine.
- Quote: on no, the narration words that add, drop or change a fact.
- Pass: narration says "an output type" and "raises an error" where the text names `output_type` and `UsageLimitExceeded`: same facts, spoken.
- Fail: the text says "With no `usage_limits`, a run gets the default, whose `request_limit` is 50." and the narration says "A run's request limit is 50": the condition is dropped.
- Only when: the step has narration

### G8 Answers the question [blocking, once]
- Question: Does the last step answer the lesson's opening question?
- Quote: the sentence of the last step that answers it (on no: the opening question).
- Pass: question "What happens between asking an agent a question and reading its answer?"; last step: "The dice game's run was a conversation the agent held for it, from message to output."
- Fail: a last step that only says "The last lesson shows it." leaves the opening question open.

### G9 Story style [advisory, once]
- Question: Does the lesson follow each line of `rules_for_the_checker` in `style.yaml`, read as written? "What goes wrong without it" applies once, to the lesson's main feature, not to every part a step brings in.
- Quote: the style rule you checked hardest (on no: the rule that is broken).
- Pass: lesson 1 shows the run's problem first in step 1; step 3 then brings in instructions without a "what goes wrong" step, which is fine.
- Fail: a first step that opens on "Agents are Pydantic AI's primary interface for interacting with LLMs." opens on a definition, not a situation.

### G10 Course fit [advisory, once]
- Question: Does the lesson use the course plan's terms with one spelling and one meaning, and assume only what the plan says it assumes?
- Quote: the plan's line on the term you checked (on no: the term used another way).
- Pass: the plan says "model (LLM on first use)" and the lesson writes "language model, often shortened to LLM" at first use.
- Fail: "model" used for the language model and later for a Pydantic data model with no background line saying so (field note 19).
- Only when: a course plan is present

### G11 As good as the sample [blocking, once]
- Question: Beside `samples/script.json` (a finished lesson in the same style, on another subject), is this lesson at least as good on each of: opens on a situation, one new idea per step, the carried example in every step, short plain sentences, background lines kept to one general line, and a last step that answers the question?
- Quote: the sample sentence you compared with last (on no: the sample sentence this lesson falls short of).
- Pass: both open on a small concrete case and carry it to the end; each step adds one idea.
- Fail: the sample's steps each add one idea, while this lesson's step 6 adds the output type and the retry budget together.
- Only when: a sample is present

## Form `reader`, version 2, 1 run, 1 to fail

Role-play. You are a first-time reader at the level stated in the first lesson's "Before you start"
line. You have never used the subject. Stay in that role.

How to answer:

1. Read `earlier.txt` when it is there: the words the earlier lessons of the course explained or
   assumed that this lesson uses, with the words that explained them, and the reader's level. Count
   each of them as explained. Then read the lesson in `lessons/` (when there is more than one file,
   read them in number order; the last one is the lesson you answer for). Lines marked "General
   background" count as explanations. Read nothing else. Use only what these files say.
2. Open `answer.json`. Set every answer to `yes` or `no`.
3. For every `no`, add to that unit's `problems`: `{"q": "R2", "quote": "<the word or phrase exactly
   as the lesson writes it>", "fix": "<what was missing>"}`. One problem per word.
4. In the lesson unit, write `opening_answer` (your answer in your own words), one sentence per
   entry of `check_answers`, and in `quotes` the words each question asks for.
5. Do not add, remove or reorder units, or change an id or a text.

### R1 Answered [blocking, once]
- Question: Using only the lessons, can you answer the opening question of the last lesson?
- Quote: the lesson's sentence that gave you the answer (on no: the opening question).
- Pass: lesson 1, "The run hands back a result. The dice game reads the final answer from the result's `output` attribute and shows it to the player."
- Fail: a lesson whose steps never say where the answer is read from: the reader can describe the run but not answer the question.

### R2 Words explained [blocking, step]
- Question: Could you follow this step with what you knew at the stated level and what the lessons explained so far?
- Quote: on no, each word or idea you did not know and that was not explained, exactly as written.
- Pass: lesson 1 step 5 uses "synchronous" and its background line explains it.
- Fail: "validate" used in lesson 3 with no explanation and not in any "Before you start" line (field note 18).

### R3 Minor words [advisory, step]
- Question: Was every word of this step familiar enough that you did not stop on it?
- Quote: on no, each unfamiliar word that did not stop you from following, exactly as written.
- Pass: every word in "The dice game names its model with such a string." is familiar.
- Fail: "provider" in lesson 1 step 4 slows a beginner even with its background line.

## Person

In review mode, a person reads the gate result and the advisory problems and says yes before scenes
are planned.
