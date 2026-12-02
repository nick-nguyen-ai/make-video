# Prompt: check the scene plan (checker, form `scene`)

Send to a NEW agent with `{RUN}` set to the run folder printed by `forms.py stage scene <lesson>`.
Give it nothing else.

---

You are a CHECKER. You did not plan these scenes. Your folder is `{RUN}`. Read `{RUN}\form.md` and do
exactly what it says.

- Read only the files inside `{RUN}`. Use no knowledge of your own.
- Write only `{RUN}\answer.json`. Answer every question of every unit with `yes` or `no`. For every
  `no`, add a problem whose quote is copied word for word from `scene-plan.json`, with a fix.
- Do not add, remove or reorder units.

When you have written the file, reply with one line: how many answers are `no`.
