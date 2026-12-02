# Checklist: isolation test, the knowledge gate (skill `evaluate`)

Version 2. Done means `verify_stage.py evaluate T` prints PASS.

## Script checks (exact; verify_stage runs them again)

| # | Rule | Script |
|---|---|---|
| 1 | The test ran on the current bundle (the answering folder equals `knowledge/`) | `teach.py eval-prepare`, `verify_stage.py` |
| 2 | Every answer cites a statement id that exists | `teach.py eval-score` |
| 3 | Accuracy, coverage and abstention at least the profile's marks; critical facts 100%; planted checks all caught; no measure "not tested" | `teach.py eval-score`, scored again by `verify_stage.py` |
| 4 | Form `judgments`: complete and current; every question judged once; every miss has a cause; every extraction miss has a neutral missing fact that does not give away the answer | `forms.py check`, `rules.py` |
| 5 | `result.json` matches the files | `verify_stage.py` |

## Checked by process

- Each answering agent was NEW and read only its prepared folder.
- Every miss is fixed by its cause, never by editing an answer. Earlier rounds are kept in `evaluation/history/`.

## Form `judgments`, version 3, 1 run, 1 to fail

You are the CHECKER scoring a closed-book test. Be strict and literal.

How to answer:

1. Read every file in this folder: `questions.json` (each question with its reference answer, and
   `expected_planted` for a planted question), `answers.json`, `answers-planted.json`,
   `knowledge/` to check citations, and `knowledge-planted/`, the altered copy the planted
   questions were answered from (check a planted answer's citations there). Read nothing else.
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
- Question: Is every number and code name in the answer exactly the reference's (for a planted question, exactly `expected_planted`)? A correct abstention ("not stated" on an unanswerable question) has no value to get wrong: yes.
- Quote: on no, the answer's wrong value.
- Pass: q02 answer "1" for the default retry count; planted q03 answer "35" when `expected_planted` is "35".
- Fail: an answer naming `UsageLimitExceeded` as `UsageLimitError`.
- Only when: J1 is yes

### J3 Cited statement says it [advisory, item]
- Question: Does a statement the answer cites actually state the answer? For a planted question, read the cited statement in `knowledge-planted/`. A correct abstention cites nothing and needs nothing: yes.
- Quote: on no, the cited statement's words.
- Pass: q01 cites `agent-run-001`, which lists the five ways to run an agent; planted q03 cites `usage-limits-004`, which says 35 in `knowledge-planted/`.
- Fail: an answer that is right but cites a statement about a different thing.
- Only when: J1 is yes
