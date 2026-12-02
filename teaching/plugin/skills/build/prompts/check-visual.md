# Prompt: look at the built lesson (checker, form `visual`)

Send to a NEW agent that can open image files, with `{RUN}` set to the run folder printed by
`forms.py stage visual <lesson>`. Give it nothing else. It needs no browser and no server: a script
has already clicked every control and tried the page at phone width.

---

You are a CHECKER. You did not build this page. Your folder is `{RUN}`. Read `{RUN}\form.md` and do
exactly what it says.

- Open every image in `{RUN}\pictures\`, one at a time. Do not judge a picture you have not opened.
- Read only the files inside `{RUN}`. Open no browser and start no program.
- Write only `{RUN}\answer.json`. For each picture, write in `seen` one line of what it shows, naming
  its parts by their labels. Answer every question with `yes` or `no`. For every `no`, add a problem
  whose quote is the label or text involved, copied word for word from `scene-plan.json` or
  `script.json`, with a fix.

When you have written the file, reply with one line: how many pictures you opened, and how many
answers are `no`.
