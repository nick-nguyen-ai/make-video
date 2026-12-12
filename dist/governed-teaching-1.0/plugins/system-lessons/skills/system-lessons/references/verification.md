# Verification checklist

A lesson is not done when it builds. It is done when every item below is checked, in this order:
the machine gates first (they are cheap and exact), then your own eyes on every step, then the
content. Report what you checked and what you could not; never report a lesson as verified from
the build output alone.

## Gate 1 - the build check (must print "lesson OK ... no overlaps")

```bash
python <skill>/scripts/build.py <lesson-dir> --check-only
```

It fails the build on:

| What | Message looks like |
|---|---|
| Unknown node ids, kinds, statuses, sides, tones, packet kinds, misspelled step fields | `step 3: unknown field "notez"` |
| A node used before a step adds it; flows without `seq()`; undeclared metrics | `step 4: packet uses "cache", which is not on screen yet` |
| **A name that overlaps another node** | `layout: the name of "Event bus" overlaps "Order service"` |
| **A note over a node, a name, another note or a label** | `step 6: the note "..." on "..." overlaps "..."` |
| **A packet label with no free spot beside its path** | `step 6: the label "..." (a -> b) has no free spot ...` |
| **A node in front covering the name written on a node behind** | `step 2: "A" covers the name on "B"` |
| **Two nodes on the same ground** | `layout: "A" and "B" stand on the same ground` |

and warns on: a packet path that passes through an unrelated node, bodies over 90 words, long notes,
long `short` labels and metric labels over 17 characters.

The overlap audit is geometry, not a screenshot: it runs the same placement code the page draws
with (`engine/layout.js`), on every step, with a 4 px clearance. **Fix every error in `lesson.js`.
Never bypass it with `--no-check`** (that flag exists only for machines without Node.js).

How to fix an overlap, in the order to try:

1. Remove the note's `side` (and `dx` / `dy`) so the layout picks the first free side.
2. Shorten the text: a label of 2-3 words, a note of 1-3 short lines.
3. Move the nodes apart. Linked neighbours want **4 to 5 units** between them; a node that carries
   notes on two sides wants more.
4. Drop a label that only repeats what the step card already says.

## Gate 2 - look at every step (screenshots)

For a lesson with trays or cubes, also check on every step: each name on a left face is whole (no
tray in front cuts into it), the dimmed trays are pale but still solid, the lit code lines are in
view inside the code panel, and the lit table row is the one the step is about.

```bash
python <skill>/scripts/snapshot.py <lesson-dir>            # every step, 1440x900, reduced motion
python <skill>/scripts/snapshot.py <lesson-dir> --dark     # every step again in the dark theme
```

Open **every** frame (not a sample). Reduced motion draws every packet and label of the step at
once, so a frame shows the worst case. For each frame, check all of:

**Reading**
- [ ] Every node's name is fully readable: on the node, or in a tag that touches nothing.
- [ ] Every note and every packet label sits in free space; nothing touches a node or other text.
- [ ] No text is cut off by the edge of the diagram frame.
- [ ] The smallest text is readable without zooming (if a step is too wide, `remove` or dim nodes,
      or split the lesson).

**The picture**
- [ ] The step's new thing is obvious within two seconds: it is the active part (green pad under
      it), the badge, or the one moving packet.
- [ ] Each leader line (note to node, label to path) is short and points at the right thing. The
      check warns about labels pushed far from their path: a finished lesson has no warnings.
- [ ] Arrows follow the grid without long detours; linked nodes share a grid line where they can.
- [ ] No packet path crosses an unrelated node; no link runs under a note.
- [ ] Status colours mean what they should: red only on the failure, green only on success,
      dimmed nodes really are not part of this step.
- [ ] Nothing important sits half outside the camera when the step first appears.

**The card**
- [ ] The title says what happens; the body is two short paragraphs; the key idea is one sentence.
- [ ] Numbers in the card, the notes and the metrics strip agree with each other.
- [ ] The metrics strip changed only where the story changed it.

**Both themes and small screens**
- [ ] The dark frames pass the same list (names on blocks, tags, notes, dimmed nodes).
- [ ] At phone width (a real 375 px mobile viewport, not `snapshot.py`): the page does not scroll
      sideways, the diagram does not either and shows what the step is about whole, its text is
      no smaller than 6 px where the step allows (the frame zooms out to 6 px, then keeps the
      step's focus in view), the play dock sits under the diagram, no metric label is cut off.

## Gate 3 - watch it move

```bash
python <skill>/scripts/serve.py <lessons-dir> --port 4321
```

Open `http://localhost:4321/<lesson>/index.html#step-1` and step through with the arrow keys.

- [ ] Packets leave in the order the card describes; the label of the travelling packet lights up.
- [ ] A failure bursts where it happens; the fix step visibly resolves it.
- [ ] The camera never jumps: each step's parts stay in view while it moves.
- [ ] Back, Next, the step rail, R (replay), Space (pause) and `#step-N` links all work.
- [ ] The browser console is clean.

## Gate 4 - is it true, and can a newcomer follow it

- [ ] Every component, name and number traces to the source (code, config, docs, or the person).
      Numbers you made up for the example are marked as illustrative in the summary.
- [ ] Nothing confidential that the audience should not see (hostnames, keys, customer data).
- [ ] Read only the step titles in order: they tell the whole story.
- [ ] Every failure step is followed by its fix.
- [ ] Hand the built file to a fresh reader (a subagent with no context works): can they answer the
      lesson's one question afterwards? Fix what they got wrong.

## For a narrated video of the lesson

The video renderer uses the same `shapes.js` and `layout.js`, and its build runs the same audit at
the video's text size. In addition:

- [ ] `node scripts/build.mjs` ends with `no overlaps` (it refuses to write `index.html` otherwise)
      and no `cut by the frame edge` warning.
- [ ] No note, label, key line or title is cut by the frame or hidden under the title fade. Nodes
      outside a shot's focus may be cut by the frame; a node the shot is about may not.
- [ ] One frame per scene taken near the scene's end, and one mid-scene, passes Gate 2's list.
- [ ] Every line of text stays on screen long enough to read (about 0.5 s + 0.3 s per word).
- [ ] Nothing changes for more than 3 seconds only where that is deliberate.
- [ ] The narration says what the script says (listen once, or transcribe it back and compare).
- [ ] Loudness about -16 to -14 LUFS, true peak under -1 dB, measured on the rendered file (the
      `loudness:` line `hf.mjs render` prints, with no `OUT OF TARGET`).
- [ ] Every spoken line rests on something: `scripts/grounding_check.py <lesson> --docs <folder>`
      ends `grounding check PASS` (`grounding.md`, `video.md` "Grounding the spoken words").
- [ ] A lesson with code steps: `scripts/code_runs.py <lesson> --check` passes (the console is the
      program's real output).
- [ ] Frames pulled from the rendered MP4 (not the preview) match the snapshots: fonts, mask, sizes.

## What to write in the hand-off

- which gates passed, with the exact command output for Gate 1;
- which frames you looked at (all steps, both themes, phone);
- anything you could not check (for example: "audio measured, not heard");
- any warning you kept, and why.
