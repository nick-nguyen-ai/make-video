# Review - From Push to Production (video)

## What this is

A 1:45 narrated MP4 (1920x1080, 30 fps) of the system lesson `lessons/github-actions`, for Slack.
Same 11 steps, same example (one cart bug fix travelling from `git push` to production).

## How it is built

- `assets/lesson/lesson.js` - the lesson data, copied unchanged from the lesson.
- `assets/lesson/shapes.js` - the lesson engine's shape code only (iso projection, node kinds, seq).
  The interactive `Scene` class is left out because it runs its own animation-frame loop.
- `scripts/make_voice.py` - narration with local Kokoro (`af_heart`, speed 0.92), one clip per phrase,
  joined per scene; writes `assets/voice/<scene>.wav` and `timing.js` (phrase cue times).
- `assets/beats.js` - the choreography: which phrase (or which packet's arrival) each change lands on.
- `assets/schedule.js` - turns narration + lesson + beats into absolute times for everything.
- `assets/film.js` - draws the isometric world once and builds one seekable GSAP timeline from that plan.
- `scripts/build.mjs` - writes `index.html` (scene host, 11 voice clips, 13 effects) from the same plan.

After changing the script: `python scripts/make_voice.py`, then `node scripts/build.mjs`.
After changing beats or the lesson: `node scripts/build.mjs`. Both need FFmpeg on PATH.

## Creative calls

- Followed the lesson as the storyboard instead of writing new storylines; the device is "one diagram
  that grows", the form one continuous camera over one world (no cuts).
- The camera frames only the parts each step is about, then pulls back for the recap; in the production
  step it follows the action (approve -> deploy -> wide, where "you" fades as the voice says
  "continuous deployment").
- Dropped the lesson's metric strip (a HUD in a video); its numbers moved into notes
  (`pipeline 4m 10s` -> `pipeline 1m 05s`, `v1.4.2 live`).
- The PR's red X / green check note sits on the GitHub repo (where a PR lives), not the laptop.
- Key-idea lines are shortened for reading at video speed (`keyText` in beats.js).
- No music bed: no free music source on this machine (HeyGen's catalog needs a paid plan or the
  HeyGen CLI). Effects are the bundled pop / error / ping / whoosh, only on visible events.

## Measured vs looked at

- `hyperframes check`: lint, runtime, layout, motion, contrast and audio pass. Craft: one warning kept
  (below).
- Looked at: snapshots of every scene, the motion of the red X scene at 8 frames, the review beat
  sheet and the phone sheet (360 px).
- Render: 1:45.0, 1920x1080 H.264 + AAC, 19.1 MB. Loudness -14.5 LUFS integrated, true peak -1.1 dB
  (voice clips loudness-normalised to -17.5 LUFS in `make_voice.py`; effects sit under them).
- Sound was measured (`hyperframes audio`, ffmpeg ebur128), not heard. The voice is Kokoro, which can mispronounce
  rare words; listen once before posting.

## Warning kept on purpose

- `text_below_floor`: diagram labels in the three widest shots (red X, green check, recap) render at
  21-24 px, under the 28 px floor. Zooming further would crop the parts the step is about. Titles and
  key lines (68 px / 32 px) carry the reading; labels are 28-40 px in the other scenes.

## Weakest shot, and what I'd change with more time

- The recap is a wide, small-text frame. With more time: a slow pan along the pipeline at a closer
  zoom, following the final packet chain, instead of one wide framing.
- Parts outside a step's focus sometimes sit half-faded at the frame edges (laptop under the title band
  in scenes 3-5 and 8). A per-step "far" fade for out-of-focus parts would clean that up.
