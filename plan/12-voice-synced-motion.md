# 12 - Motion that follows the voice

Status: draft for the owner, 2026-12-02. Not built.

## The problem

In the harness engineering course, 33 of 41 steps show a still picture for the whole narration
(15 to 30 seconds). Everything that changes in a step happens in its first second. Three causes:

1. The engine only animates when a step starts. Nothing can happen partway through a step.
2. The scene check asks for a cited fact behind every moving packet, so builders removed packets
   instead of backing them.
3. The voice keeps each step on screen far longer than silent reading did.

## The goal

The picture changes when the voice says the thing, and only then. A learner should see one clear
change per idea: enough to stay lively, never so much that they must choose between watching and
listening.

## Design

### Beats

A step is split into **beats**. A beat is one visual change tied to one sentence of the step's card:

| Beat action | What the learner sees |
|---|---|
| focus | one part lights up, the rest stay calm |
| reveal | a part or a line appears |
| send | one packet travels along a line |
| note | a short note appears on a part |
| state | a part changes state (ok, failed, a count goes up) |

Rules that keep it calm (all checked by script):

- A beat starts when its sentence starts, never earlier.
- At most one beat per sentence, and at most 4 beats per step.
- At least 2.5 seconds between beats.
- Every step has at least one beat after its first second, unless the step is marked as a
  deliberate still (for example a recap), which a step may be at most once per lesson.
- A beat shows only what its own sentence says. It cites what the sentence cites, so a packet that
  shows the sentence's action is backed by that sentence. No new facts, no new words.
- The "next" and "previously" bridge lines never have beats.

### Timing comes from a script, not a model

The voice script already speaks each step. It will speak sentence by sentence and record when each
sentence starts and ends. The engine plays each beat at its sentence's start time. When the voice is
off, beats play at reading pace (the same order, spaced by sentence length). Pause holds beats and
voice together; Replay restarts both; jumping to a step shows its final picture at once if the
learner skips ahead.

### Where each piece lives

| Piece | Change |
|---|---|
| Scene plan format | each step gets optional `beats`: sentence number, action, target, label |
| `scene_to_lesson.py` | writes beats into `lesson.js`; refuses a beat whose sentence does not exist |
| Voice script (`page_voice.py`) | per-sentence timing in the manifest |
| Engine (`scene.js`, `player.js`) | a small timeline per step that plays beats at their times |
| Script rules (`rules.py plan-scenes`) | the calm rules above; "every step moves" |
| Scene checker form | one changed question: "does each beat show what its sentence says?" (blocking) |
| Visual check (`look.py`) | pictures taken at each beat's time, not only at the step's end |
| Sync check (new, script) | for every beat: its on-screen change happens within 0.3 s of its sentence start, measured in a headless browser against the audio clock |
| Plan-scenes skill and sample | how to choose beats; the sample lesson gets beats so it sets the bar |
| Video path | the intro video uses the same beats, so page and video match |

### Review of the final outcome

Sync is part of "done", not an afterthought:

1. **Script:** the sync check passes for every beat of every step (timing measured, not assumed).
2. **Script:** the calm rules pass (count, spacing, one per sentence).
3. **Checker (one Sonnet run per lesson, kept verdicts):** each beat shows what its sentence says.
4. **Person:** the owner plays two lessons with Voice on. This is the real test of "vibrant but not
   too much", and no script can replace it.

## Order of work

1. Engine timeline and per-sentence voice timing, proved on a demo lesson (no course changes yet).
2. Scene plan format, converter, script rules, sync check, with tests.
3. Sample lesson (Pydantic AI lesson 1) gets beats and becomes the bar.
4. Harness course: beats for the intro and all 5 lessons, through the plan-scenes and build gates.
5. Intro video re-rendered with beats.
6. Bundle 1.0.1 rebuilt, course page republished, repo pushed when the owner asks.

Steps 1 and 2 are engineering with no model checkers. Steps 3 to 5 use the cheap flow: scripts
first, one checker per lesson, kept verdicts.

## Cost estimate

About $10 to $18 in total: roughly $4 to $6 for the engine and scripts, $5 to $10 for re-planning
and checking six pages plus the sample, $1 to $2 for the video. The voice is local and free.

## Choices for the owner

- **Limit per step:** 4 beats at most, 2.5 seconds apart. Lower feels calmer, higher feels busier.
- **Stills:** at most one deliberately still step per lesson.
- **Scope:** harness course and the sample now; the other Pydantic AI lessons later.
