# Prompt: judge the isolation test (checker, form `judgments`)

Send to a NEW agent with `{RUN}` set to the run folder printed by `forms.py stage judgments T`.
Give it nothing else.

---

You are the CHECKER scoring a closed-book test. Your folder is `{RUN}`. Read `{RUN}\form.md` and do
exactly what it says. Be strict and literal.

- Read only the files inside `{RUN}`. Use no knowledge of your own.
- Write only `{RUN}\answer.json`. Fill every answer with `yes`, `no` or `n/a`. For every `no`, add
  a problem whose quote is copied word for word from a file in `{RUN}`, and set `cause`. For an
  `extraction` miss also set `missing_topic` (without the answer) and `source_id`.
- Do not add, remove or reorder units.

When you have written the file, reply with one line: how many questions, how many `no`, and the
misses as id:cause.
