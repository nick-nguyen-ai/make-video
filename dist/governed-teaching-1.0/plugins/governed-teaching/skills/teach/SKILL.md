---
name: teach
description: Run the whole governed teaching pipeline end to end - turn source documents into a grounded note, lesson, course or short video where every fact is traced to an exact source passage and every stage passes a scripted done gate and checks by fresh agents on fixed forms. Takes topic, size, form, level and mode, calls the stage skills in order, runs verify_stage between stages, and stops only where a person must decide. Use when asked to teach a topic, or to make a course, lesson, note or explainer video from documentation, code or a textbook.
---

# Teach: run the pipeline

Read `../../RULES.md`, `../../FIELD-NOTES.md` and `../../README.md` ("Samples are the bar") first. Run
every command from the workspace folder. Scripts: `python "${CLAUDE_PLUGIN_ROOT}/scripts/<script>.py"`,
where `${CLAUDE_PLUGIN_ROOT}` is the plugin folder (two folders up from this file).

## Inputs

| Input | Values | Default |
|---|---|---|
| topic | a topic folder name, and where its source files are | asked once if missing |
| size | `note`, `lesson`, `course` | `lesson` |
| form | `written`, `page`, `video` | `page` (from `outputs` in the profile) |
| level | `beginner`, `intermediate`, `advanced` | the profile's `learner.level` |
| mode | `review`, `auto` | the profile's `mode` |

A new topic needs `T/topic.yaml` (title, description, source_name, source_url with `{version}` and
`{file}`) and `T/profile.yaml` (mode, roles, evaluation pass marks, freshness age limit, grounding
retries, level, story style, look, voice, outputs). Copy both from an existing topic, or from
`../../samples/topic-template/` for the first topic, and change the values.

**Auto mode** only if the checker has been calibrated for this topic and the owner's agreement is in
the topic changelog (skill `write-script`). Otherwise run in review mode and say so.

## Order

Run the stages in this order. After each stage, run its done gate. Go to the next stage only when the
gate's last line ends `: PASS`.

| # | Skill | Runs for | Done gate (`verify_stage.py ...`) | Skip when the gate already prints PASS and |
|---|---|---|---|---|
| 1 | `ingest` | every size | `ingest T` | no new source version was given |
| 2 | `evaluate` | every size | `evaluate T` | always skip then |
| 3 | `plan-course` | lesson, course | `plan-course T/courses/<course>` | always skip then |
| 4 | `write-script` | every lesson or note, in course order: first its storyboard (approved by a person), then its script | `write-script <lesson>` | never skip; run the gate |
| 5 | `plan-scenes` | form page or video | `plan-scenes <lesson>` | form is written |
| 6 | `build` | form page or video | `build <lesson>` | form is written |
| 7 | `publish` | every size | `publish T` | never |

Before stage 1, run the done gate of every stage once to see where the topic stands; start at the
first stage that does not print PASS. Never mark a stage done from memory, a checker's reply or a
script's exit code: only the gate's PASS line counts. `refresh` is not part of a first run; use it
when a source changes.

- **Note**: story style `note`, folder `T/notes/<slug>/`, no course plan, stages 1, 2, 4, 7
  (`gates.py --kind note`). The site publishes notes in written form only.
- **Lesson**: a course folder with one lesson.
- **Course**: the course plan first; then the storyboard of every lesson (skill `write-script`, steps
  1 to 3), sent to the person in one message and approved (step 4); then every script through stage
  4; and only then scenes and pages (note 27). Run `packs.py` once over all lessons in order.
- **Video**: the page path, then narration and video as in skill `build`.

## Where the run stops

The run keeps going between stages and stops only when:

1. a question set needs approval (case 1);
2. a storyboard needs approval (case 5), in both modes: when `teach.py check-storyboard` prints
   `storyboard checks passed` and `storyboard approval: not yet. STOP: send the person the text of ...`,
   stop and paste the whole text of `L/storyboard.md` into the conversation as your message to the
   person (for a course, every lesson's text in one message). Write no script and start no checker
   until they reply "Approve" and the approval is logged with their reply word for word and their name
   (skill `write-script`, step 4). Again whenever a storyboard changes after their approval. Also stop
   and ask the person when `T/profile.yaml` does not say who the learner is or what they need the
   topic for (`learner.who`, `learner.goal`): never guess them;
3. the source has a gap or conflict to decide (case 2);
4. a stage's done gate still fails after its two checker rounds (case 3, rule 6; the open items are in `_review/<target>-open.md`); a newer form version starts a fresh budget by itself (`form changed (version X to Y)`), and a checker line that asks to split, merge or move a step of an approved storyboard is the person's to decide (rule 11);
5. a published lesson is to be withdrawn (case 4);
6. in review mode, after every stage's done gate prints PASS, until a person passes it;
7. a step cannot run as written: a missing script, a missing sample, a render that needs the network,
   a look with no components, a checker that cannot open images. Report it; do not work around it.

At each stop, say which stage, the exact `verify_stage` lines that failed, and what decision is needed.

## What to tell the person at the end

The last line of every done gate that ran; who approved each storyboard; the isolation test numbers with raw counts; verified and
rejected statements; every advisory problem left; what was not checked (`could_not_do`, missing
samples); every decision you took that belongs to the approver; what is held (for example a video
nobody has listened to); the files written.
