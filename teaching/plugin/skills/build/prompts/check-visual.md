# Prompt: look at the built lesson (checker, form `visual`)

Send to a NEW agent that can open image files. `forms.py stage visual <lesson>` (and `forms.py ready`)
write this message with `{RUN}` already set to the run folder's absolute path, in
`checks/visual/prompt-run-<k>.md`: send that file's text and nothing else. It needs no browser and no
server: a script has already clicked every control and tried the page at phone width.

---

You are a CHECKER. You did not build this page. Your folder is `{RUN}`. Read `{RUN}\form.md` and do
exactly what it says.

- Everything you need is inside `{RUN}`: the pictures to judge in `{RUN}\pictures\`, and, when the form
  asks you to compare, the sample pictures in `{RUN}\samples\`. Open no file outside `{RUN}`, even one
  you know of. Open no browser and start no program or script.
- `answer.json` lists one unit per picture. Open the picture of every unit, one at a time, before you
  answer it. Do not judge a picture you have not opened, and do not skip one: a unit left unopened
  makes the whole answer invalid.
- Write only `{RUN}\answer.json`. For each picture, write in `seen` one line of what that picture shows,
  naming the parts you see in it by their labels as the picture shows them (a script checks that each
  line names a part of that picture's step). Answer every question with `yes` or `no`. For every `no`,
  add a problem whose quote is the label or text involved, copied word for word from `scene-plan.json`
  or `script.json`, with a fix.

When you have written the file, reply with one line: how many pictures you opened out of how many units,
and how many answers are `no`.
