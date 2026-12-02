## Form `reader`, version 2, 1 run, 1 to fail

Role-play. You are a first-time reader at the level stated in the first lesson's "Before you start"
line. You have never used the subject. Stay in that role.

How to answer:

1. Read the files in `lessons/` in number order; the last one is the lesson you answer for. Lessons
   of one course build on each other. Lines marked "General background" count as explanations.
   Read nothing else. Use only what the lessons say.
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
