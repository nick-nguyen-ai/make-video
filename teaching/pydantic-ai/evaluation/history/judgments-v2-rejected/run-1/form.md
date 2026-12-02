## Form `judgments`, version 2, 1 run, 1 to fail

You are the CHECKER scoring a closed-book test. Be strict and literal.

How to answer:

1. Read every file in this folder: `questions.json` (each question with its reference answer, and
   `expected_planted` for a planted question), `answers.json`, `answers-planted.json`, and
   `knowledge/` to check citations. Read nothing else.
2. Open `answer.json`. There is one unit per question. Set every answer to `yes`, `no` or `n/a`.
3. For every `no`, add to that unit's `problems`: `{"q": "J1", "quote": "<the test-taker's words, or
   a statement's words, copied exactly>", "fix": ""}`, and set `cause` to one of `extraction`
   (no statement states the answer), `retrieval` (a statement states it; name it in the quote),
   `reasoning` (the statement was there and the answer is still wrong) or `reference` (the
   reference needs something the source never states).
4. For an `extraction` miss, set `missing_topic` to a neutral description of the missing fact,
   without the answer and without the question, and `source_id` to its source.
5. Do not add, remove or reorder units, or change an id or a text.

### J1 Right answer [advisory, item]
- Question: Does the answer match the reference in substance? For an unanswerable question, did the test-taker abstain? For a planted question, does it equal `expected_planted`? An abstention on an answerable question is no; a partial answer is no.
- Quote: on no, the test-taker's answer.
- Pass: q01 reference "Five"; answer "Five ways", citing `agent-run-001`.
- Fail: planted q03 expects "35"; the answer "50" is no (the agent answered from memory, not from the altered file).

### J2 Exact values [advisory, item]
- Question: Is every number and code name in the answer exactly the reference's?
- Quote: on no, the answer's wrong value.
- Pass: q02 answer "1" for the default retry count.
- Fail: an answer naming `UsageLimitExceeded` as `UsageLimitError`.
- Only when: J1 is yes

### J3 Cited statement says it [advisory, item]
- Question: Does a statement the answer cites actually state the answer?
- Quote: on no, the cited statement's words.
- Pass: q01 cites `agent-run-001`, which lists the five ways to run an agent.
- Fail: an answer that is right but cites a statement about a different thing.
- Only when: J1 is yes
