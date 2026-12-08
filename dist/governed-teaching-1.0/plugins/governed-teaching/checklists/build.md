# Checklist: build gate (skill `build`)

Version 3. Done means `verify_stage.py build <lesson>` prints PASS.

## Script checks (exact; all run before the visual checker starts)

| # | Rule | Script |
|---|---|---|
| 1 | The engine's audit ends `lesson OK ... no overlaps` with no warning, and the page makes no outside request | `look.py` (engine `build.py --check-only`) |
| 1a | Lines clear: every line and every packet path, as the engine draws it (with its `bend`), runs through no part and no name tag (within 4 px of the tag) other than its own two parts'. `line checks: PASS`. A packet label longer than its line is an ADVISORY and does not fail | `look.py` (`line_checks.mjs`, the page's own engine; also in `--audit-only`) |
| 2 | The built page and the pictures come from the current `page/lesson.js` | `look.py`, `verify_stage.py` |
| 3 | A picture of every step at 1440x900 and 1280x720, light and dark, each at its size | `look.py`, `verify_stage.py` |
| 3a | Controls work: a real click on Next, Back, Replay and Play all gives a visible result (Play all walks on by itself and stops at the last step); the theme toggle changes the colours | `look.py` (`page_checks.mjs`, headless browser, no server) |
| 3b | Phone width (advisory, as V8 was): in a real 375 px mobile viewport the page has no sideways scroll, and every part of every step can be reached in the diagram frame | `look.py` (recorded and printed; does not block) |
| 3c | Every part of every step can be reached at 1280x720: inside the diagram frame and its scroll area | `look.py` |
| 3f | Labels readable: at 1280x720 every step's smallest diagram text (part names, notes, packet labels) is at least 9 px on screen | `look.py` (`page_checks.mjs`) |
| 3d | A lesson with beats: a picture of each step with beats at each beat (1280x720, light), and "beats follow the voice": every beat's change appears on screen within 0.3 s of its sentence's start, measured against the audio clock with the Voice on in headless Chrome | `look.py` (`beat_sync.mjs`), `verify_stage.py` |
| 3e | A lesson with beats meets the calm rules on the voice's real sentence times | `rules.py plan-scenes` (run again by `verify_stage.py build` through the plan-scenes stage) |
| 4 | Every number and code name on the page is in the lesson's cited statements | `teach.py check-scene` records it with fingerprints of the page, the cited statements and the check code; `forms.py stage visual` and `verify_stage.py` read the record while they are unchanged, and run it again otherwise |
| 5 | The page text matches the script word for word | `gates.py`, worked out once per `verify_stage.py` run |
| 6 | Form `visual`: one checker looks only at the pictures whose inputs changed (step page data, engine, size, theme; a new capture of the same page sends none); a blocking flag goes to two more checkers on those pictures only and blocks when two of three agree; complete, current, no blocking no; every picture described, its `seen` line naming a part of that picture's step by its label | `forms.py stage`, `ready`, `check` |
| 7 | A sample lesson is in `plugin/samples/` and the lesson was compared with it (V9) | `verify_stage.py` |
| 8 | `build-report.json` lists what could not be done, and is of this build (names the current visual result, the script's steps and the pictures `look.py` took) | `verify_stage.py` |
| 9 | `gates.json` says script, scene and build passed, and the evidence still says so | `gates.py`, `verify_stage.py` |

## Form `visual`, version 3, 3 runs, 2 to fail

You are a CHECKER. You did not build this page. Look at every picture; do not judge from the plan.
A script has already clicked every control and tried the page at phone width; you only look at pictures.

How to answer:

1. Open every image in `pictures/` (one folder per size and theme). Read `scene-plan.json`,
   `script.json` and, when present, `samples/`. Read nothing else. Open no browser.
2. Open `answer.json`. There is one unit per picture and one for the lesson. For each picture, write
   in `seen` one line (at least six words) of what the picture shows, naming its parts by their
   labels. Then set every answer to `yes` or `no`.
3. For every `no`, add to that unit's `problems`: `{"q": "V1", "quote": "<the label or text involved,
   copied exactly from scene-plan.json or script.json>", "fix": "<what must change>"}`.
4. For the lesson unit, write in `quotes` what each question asks for, copied exactly from a file here.
5. Do not add, remove or reorder units, or change an id or a text.

### V1 Text clear [blocking, picture]
- Question: Is every name, note and label fully readable, with a clear gap to every part and to other text?
- Quote: on no, the label that touches or overlaps.
- Pass: the "Instructions" name shows as a tag above its cube, clear of the agent block.
- Fail: lesson 1 step 3, the "Instructions" name tag touches the agent block.

### V2 Nothing hidden [blocking, picture]
- Question: Is nothing cut by the frame edge or hidden under another part (play bar, tag, note)?
- Quote: on no, the label of the hidden or cut part.
- Pass: every part of the step sits inside the diagram frame with its label whole.
- Fail: the play bar sits over the top of the diagram and covers a part's name.

### V3 Drawn right [blocking, picture]
- Question: Is every part drawn with its faces and colours (none solid black, empty or missing), in this theme?
- Quote: on no, the label of the badly drawn part.
- Pass: the agent block shows its faces and colour in the light and the dark pictures.
- Fail: every kit shape rendered solid black (field note 34).

### V4 Counts match [blocking, picture]
- Question: Do the slots, cubes and numbers on screen equal what the scene plan gives for this step?
- Quote: on no, the plan's words for that count.
- Pass: lesson 1 step 5, the message history shows the slots its `counts` give.
- Fail: a lane filled with 99 messages that the kit prints as a number the plan never states.

### V5 Paths and badges [advisory, picture]
- Question: Does every path avoid unrelated parts, and does every badge and tag sit on its own part?
- Quote: on no, the label of the part concerned.
- Pass: the request path runs from the agent to the model and crosses nothing else.
- Fail: lesson 1 step 7, the green ok badge of "Dice game" floats above the laptop screen, away from the part.

### V6 Card on the first screen [advisory, picture]
- Question: Are the step's title, body and key idea readable without scrolling?
- Quote: on no, the step title.
- Pass: the card's title, both paragraphs and the key idea are on screen.
- Fail: code panel, facts table and "You'll learn" list push the card's end below the first screen (field note 25).

### V9 As good as the sample [blocking, once]
- Question: Put each picture beside the sample's picture of the same kind of step. On V1 to V6, is this lesson at least as good as the sample?
- Quote: the sample file you compared with, as named in `samples/`.
- Pass: the step pictures are as clear and as uncluttered as the sample's, item by item.
- Fail: the sample's labels sit clear of every block, and this lesson's step 3 tag touches the agent block.
- Only when: a sample is present

## Video only (person)

- Narration is the approved script text; the voice is local; rendered with the network off (note 30).
- A person listens once before the video is published (note 32).
