# Sample: note style (a course introduction)

The Pydantic AI course introduction, 5 steps, narrated for a short video. Compare a new note with it on:
- each step says one thing, in short plain sentences that say what the cited statements say (in
  plain words or theirs, RULES.md rule 13);
- the narration says the same facts as the body, no more and no fewer;
- sentences about the course itself ("The first lesson shows ...") match the course plan;
- the last step tells the learner what the course will give them.

`look/` holds `look.py` pictures of the pilot intro page (kit look, 1440x900 and 1280x720, light and
dark), taken 2026-12-01 from a copy of `pydantic-ai/courses/how-agents-work/intro/page` so the build gate
and form question V9 have a bar for a note page. Known flaws, do not copy: some packets carry no label
(field note 24), and the page text predates the current `script.json`.

It passes every script check and the grounding form; its approved video is in the pilot course
(`pydantic-ai/courses/how-agents-work/intro/video-kit/renders/intro-kit.mp4`).
