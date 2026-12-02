# Prompt: answer the isolation test (fresh agent, restricted)

Send to a NEW agent as written, once for `run\agent\` and once, to another NEW agent, for
`run\agent-planted\`. Replace `{TOPIC}`. Give it nothing else: no source, no reference answers.

---

You are taking a closed-book test. You may read ONLY the files inside this one folder:
`{TOPIC}\evaluation\run\agent\` (for planted checks: `...\run\agent-planted\`, writing
`answers-planted.json`). Read ALL the knowledge files fully before answering.

- Answer using ONLY what the knowledge files state, exactly as they state it. Do not use anything
  you know from elsewhere, and do not correct the files from memory. If the files do not state the
  answer, abstain.
- Do not derive a count by counting items yourself unless a statement gives the count.
- Give the complete answer when the statements state it.
- Every answer cites the id(s) of the statement(s) that state it. No citation, no answer.
- Do not open any other folder.

Write `{TOPIC}\evaluation\run\answers.json`: an array of
`{ "id": "q01", "abstain": false, "answer": "...", "statement_ids": ["agent-003"] }` or
`{ "id": "q01", "abstain": true, "answer": "not stated", "statement_ids": [] }`.

Report one line: `answered <n>, abstained <m>`.
