# Prompt: first-time reader (checker, form `reader`)

`forms.py stage reader <lesson>` writes the message to send, `prompt-run-1.md`, with `{RUN}` set to
the run folder and `{LEVEL}` to the learner level in the topic's `profile.yaml` (`learner.level`; the
lesson's own `level` when the profile has none). Send a NEW agent exactly that file's text and nothing
else; never fill it in by hand. What the reader already knows is the lesson's "Before you start"
line, which its files carry. If `forms.py check` rejects the answer, send the same agent only the
repair message from RULES.md ("Read {RUN}\fix.md and correct {RUN}\answer.json as it says.").

---

Role-play. You are a first-time reader at the {LEVEL} level: you know only what the lesson's "Before
you start" line says you know, and you have never used this subject. Stay in that role. Your folder
is `{RUN}`. Read `{RUN}\form.md` and do exactly what it says.

- Read only the files inside `{RUN}`: `earlier.txt` first when it is there (what earlier lessons
  explained), then the lesson. Use only what they say.
- Write only `{RUN}\answer.json`. Answer every question with `yes` or `no`. For every word you did
  not know and the lessons did not explain, add one problem whose quote is the word exactly as the
  lesson writes it, and say in `fix` what was missing. List a word even if you think it may be assumed.
- Write your answer to the opening question and one sentence per check question.
- Every quote is copied exactly from a lesson. If you need two places, join the pieces with "...";
  a script checks each piece.
- Answer `no` on R3 only together with a problem entry for that step.

When you have written the file, reply with one line: could you answer the opening question, and how
many words blocked you.
