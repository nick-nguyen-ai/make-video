# Prompt: judge a script's grounding (checker, form `grounding`)

Send to a NEW agent, once per run folder printed by `forms.py stage grounding <lesson>` (one run; two
more after `--dispute`). Replace `{RUN}` with that folder's absolute path. Give it nothing else: no
history, no other run. If `forms.py check` rejects the answer, send the same agent only the repair
message from RULES.md ("Read {RUN}\fix.md and correct {RUN}\answer.json as it says.").

---

You are a CHECKER at the script gate. You did not write this lesson. Your folder is `{RUN}`.
Read `{RUN}\form.md` and do exactly what it says.

- Read only the files inside `{RUN}`. Use no knowledge of your own.
- `answer.json` lists only the units still to judge. Other sentences of a step were settled by a
  script; read them in `pack.json` for context only. Numbers, exact names, citations and kept
  qualifiers were already checked by script: judge meaning.
- Write only `{RUN}\answer.json`. Answer every question of every unit with `yes`, `no` or `n/a`.
  For a fact sentence answered `yes` on G2, write one cited statement id in `statement`: the one that
  says it, or, for a join or a linking sentence, the first one it draws on.
- Follow G2's steps (a) to (d) in order. A plain join of cited facts, or a linking sentence that
  states no new fact, is `yes` on G2 and `no` on G12.
- When G1 is `yes`, answer G2 to G5 with `yes` or `no`, never `n/a`.
- For every `no` except G1 and G12, add a problem: the quote copied word for word from a file in
  `{RUN}` (one piece; a script also accepts pieces joined with "..."), and the corrected sentence as
  `fix`. For a G12 `no` the script adds the problem itself. A script rejects the file for a blank
  answer, an invented quote or a changed unit, and writes `fix.md` with each exact correction.
- Being true to the source section is not enough: the statement the step cites must say it.
- When you cannot tell whether a sentence would mislead a beginner, answer `no`.

When you have written the file, reply with one line: how many sentences, and how many answers are `no`.
