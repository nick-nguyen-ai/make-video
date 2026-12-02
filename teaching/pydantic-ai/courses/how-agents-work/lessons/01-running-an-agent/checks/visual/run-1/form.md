## Form `visual`, version 2, 1 run, 1 to fail

You are a CHECKER. You did not build this page. Look at every picture; do not judge from the plan.

How to answer:

1. Open every image in `pictures/` (one folder per size and theme). Read `scene-plan.json`,
   `script.json`, `controls.txt` and, when present, `samples/`. Read nothing else.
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

### V7 Controls work [blocking, once]
- Question: Opening the built page named in `controls.txt` in a browser, does each control (Next, Back, Replay, Play all) give a visible result?
- Quote: the control you tried last (on no: the control that did nothing), as written in `controls.txt`.
- Pass: "Play all" walks the steps by itself and stops at the last one.
- Fail: "Replay" restarts only packets that were already looping, so nothing visible happens (field note 33).

### V8 Phone width [advisory, once]
- Question: In a real 375 px wide mobile viewport, does the page avoid sideways scrolling, with the diagram scrolling inside its frame?
- Quote: the line of `controls.txt` about phone width.
- Pass: at 375 px the page has no sideways scroll and every part can be reached in the frame.
- Fail: the diagram is drawn 520 px wide in a 321 px box and the play bar covers its top.

### V9 As good as the sample [blocking, once]
- Question: Put each picture beside the sample's picture of the same kind of step. On V1 to V6, is this lesson at least as good as the sample?
- Quote: the sample file you compared with, as named in `samples/`.
- Pass: the step pictures are as clear and as uncluttered as the sample's, item by item.
- Fail: the sample's labels sit clear of every block, and this lesson's step 3 tag touches the agent block.
- Only when: a sample is present
