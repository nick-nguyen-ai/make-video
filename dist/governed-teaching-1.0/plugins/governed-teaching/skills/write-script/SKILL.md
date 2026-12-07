---
name: write-script
description: Write and gate the script.json of one governed teaching note or lesson in a story style, citing only Verified and Current statements - first a short storyboard that a person approves, then the script that tells that story, then the script gate - exact number, name, qualifier, storyboard and story checks by script, sentences the script settles kept from the checkers, a grounding form filled by one fresh checker (two more only on a dispute, combined by vote), and a first-time reader form. Use when planning, drafting, revising or re-checking the story and words of a lesson or note (and its narration when a video is wanted), before any scene is planned.
---

# Write script: the words of a lesson, and the script gate

Read `../../RULES.md` and `../../FIELD-NOTES.md` (notes 11 to 13, 16 to 20, 27) first. Run every
command from the workspace folder.

`L` is the lesson folder: `T/courses/<course>/lessons/<slug>/`, a course introduction
`T/courses/<course>/intro/`, or a note `T/notes/<slug>/`. The script is finished and passes its gate
before any scene is planned or page built (note 27).

- Inputs: Verified statements in `T/knowledge/`; for a course lesson, the course plan (its
  `verify_stage.py plan-course` prints PASS) and the course cast `C/cast.json`; the style file
  `../../story-styles/<style>.yaml`; the samples `../../samples/<style>/storyboard.md` and
  `../../samples/<style>/script.json`; `learner` in `T/profile.yaml` (`who` and `goal`).
- Outputs: `L/storyboard.json` (builder), `L/storyboard.md` (script; never edit it by hand: the
  message you send the person), the approval entry in the course `CHANGELOG.md` (`teach.py log`, with
  the person's reply word for word and their name),
  `L/script.json` (builder; the script adds `built_from`), `L/grounding-report.json`,
  `L/checks/grounding/` and `L/checks/reader/` (scripts and checkers), `L/gates.json` (script).
- Gate: `../../checklists/script.md`.

## Steps

Part A is the storyboard: the story in one line per step, which a person approves before a single
sentence of the script is written. The person reads a short plain message (`L/storyboard.md`); part
names, statement ids and hand-over questions stay in `L/storyboard.json`, for the scripts. Part B is the script that tells exactly that story, and its gate.
`C` below is the folder the approval is logged in: the course folder for a lesson or the course
introduction, the topic folder `T` for a note.

### Part A: the storyboard

1. **Read the samples and the profile.** Read `../../samples/<style>/storyboard.json` and
   `storyboard.md` (the story of the sample lesson, and the message a person approved; a style with no
   storyboard sample, such as `note`, uses `../../samples/walkthrough/`'s) and
   `../../samples/<style>/script.json` (the words of that lesson). Read `learner` in `T/profile.yaml`:
   `who` (who the learner is, in plain words) and `goal` (what they need the topic for). When either
   is empty, STOP and ask the person; write their answer into `T/profile.yaml`. Never guess them: the
   reason line is written from them, and step 3 fails without them. Your script is not
   done until it is as good as the sample on: opening on a situation, one new idea per step, the
   carried example followed where something happens to it, short plain sentences, one-line background, a last step that answers
   the question (form question G11 compares them). If a sample is missing, `verify_stage` fails:
   report it.
2. **Write `L/storyboard.json`** (format below). Every field is one line: no sentence of the script,
   no layout. Plan the steps in story order, one new idea each, and for each step the statements it
   will cite. Then apply the rules below, in this order:
   1. **Reason line.** Write both lines from `learner` in `T/profile.yaml`, never from a guess.
      `why`: one sentence on why this learner (`who`) needs the lesson for their `goal`, using the
      course plan. `after_this_you_can`: the one thing the learner can do or explain at the end, in
      words they would use (the person reads it as "They will be able to: ..."). Neither states a fact
      about the subject, a number or an exact name: they are shown to the learner and cite nothing.
   2. **Cutting rule.** For every step, ask: does the `after_this_you_can` line need this step? If
      not, delete the step, even when it is true and cited. Then do the same for every statement a step
      plans to cite: keep only what that line needs. Difficulty uses up a learner's working memory;
      a true fact the lesson does not need is still a cost.
   3. **Hand-over.** Most steps end on a `handover`: one short question (at most 15 words) that the
      next step answers, such as "What happens when the tool fails?". At least half of the steps before
      the last must have one (rounded up: 4 of 7, 2 of 4); give one wherever the next step answers a
      question. A step without one has `"handover": ""`, and the next step links to it by its pick-up
      alone. A question states no fact: no number, no number word ("one", "once"), no exact name its
      own step does not cite, and no capitalised word that is not in its step's title, idea or example
      or in its cited statements. The last step has none; it answers the opening question.
   4. **The example moves.** In step 1's `example` line, name the carried example in full. In a later
      step's `example` line, write what has happened to it since it last appeared. When the step's
      cited statements do not touch it, write `""`: nothing happens to it in that step. Name the example where something happens to it, and only where the step's sources let you. Never add it to a sentence only to carry it.
   5. **Picture.** For a course lesson or introduction, `picture` lists the parts on screen (ids from
      `C/cast.json` `things`, or from `own_parts` for a part only this lesson shows), the parts new in
      this step, and what moves. A part stays on screen to the end once it arrives. Write in `moves` only
      what the step's cited statements say travels, between which parts, or `""`: the page must draw
      every move the person approves (a packet or a state change; `rules.py plan-scenes` fails a step
      that does not), and the scene checker passes a packet only when a cited statement says it travels.
      `check-storyboard` prints an `advisory:` line for a word of `moves` that neither the cited
      statements nor a part's label say: reword the move, or cite the statement that says it.
      `L/storyboard.md` shows the person each move after the step's plain line, as `On screen: <moves>.`
      (nothing for `""`), so write `moves` in plain words: no backticks, no ids, no code.
   6. **Plain line.** Every step gets `plain`: one sentence (at most 25 words) for the person, on
      what the learner sees and hears in that step, in words a non-technical reader knows. No
      backticks, no statement id, no part id with a hyphen or an underscore, no code (`run_sync()`).
   7. **Invented examples.** Set `"illustration": true` on a step that will use an invented example
      (an illustration, marked on screen); otherwise `false`. The person is asked to check each one.
   8. **No pattern yet.** Do not add a `pattern` field: the without-and-with pattern is not built.
3. **Storyboard checks.** Run
   `python "${CLAUDE_PLUGIN_ROOT}/scripts/teach.py" check-storyboard T --lesson L`.
   Expect `storyboard checks passed: <n> steps, <m> statements cited; wrote L/storyboard.md`. On
   `storyboard checks failed`, fix every line it printed and run it again. A `warning: step <n> cites
   nothing` line: that step must state no fact about the subject. A `warning: step <n>: may hold more
   than one idea (it draws on <k> topics: ...)` line: the step (not the last) cites statements from more
   than one topic of the knowledge base. Split the step if it does hold two ideas; if you keep it,
   `L/storyboard.md` shows it to the person as one `To check:` line, and their approval settles it. The
   storyboard decides the steps (RULES.md rule 11).
4. **STOP: a person approves the storyboard.** The command of step 3 then prints
   `storyboard approval: not yet. STOP: send the person the text of L/storyboard.md as your message,
   word for word, and wait for their reply.` and the exact `teach.py log` line, with the lesson and the
   storyboard's fingerprint filled in. Stop here. Open `L/storyboard.md` and paste its whole text into
   the conversation as your message to the person, word for word, with nothing added before or after
   it. Do not point them at the file, and do not summarise it. It starts `Please approve the story
   for ...` and ends `Reply "Approve", or give the step number and what to change.` and a small line
   with the fingerprint. Do not write `script.json` before they reply.
   - When they give a step number and a change: change `L/storyboard.json`, run step 3 again, and
     send them the new text of `L/storyboard.md` the same way.
   - When they reply "Approve": run the printed line, with `<the person's reply, word for word>`
     replaced by their reply exactly as they wrote it, and `<the person's name>` by their name. Expect
     one line, `logged in C/CHANGELOG.md: <date> - Storyboard approved: <slug> (3 lines, by <name>)`
     (the reply, the fingerprint of `storyboard.json` and the fingerprint of the message they read).
     Record it only after they replied, and only with their own words: never write the entry on your
     own judgement, never for a reply that does not say Approve, and never with `script`, `checker`,
     `builder` or an agent's name as the person. Run step 3 again and expect
     `storyboard approval: current (approved by <name> on <date> (reply: "<their reply>"), fingerprint <fp>)`.
   - A reworded title or hand-over question in the script needs no new approval. Any change to
     `L/storyboard.json`, or to the message itself (a new `To check:` line, another `learner.who`),
     makes the approval stale: `forms.py stage` and `verify_stage` refuse it until
     the person approves the new storyboard (steps 3 and 4 again).
   - For a course: write and check the storyboard of every lesson first, then send the person the
     text of every `storyboard.md` of the course in one message, one after the other, and record each
     lesson's approval from their reply.

### Part B: the script and its gate

5. **Write `L/script.json`** from the approved storyboard (format and writing rules below). Copy from
   `L/storyboard.json` exactly: `story_style`, `why`, `after_this_you_can`, the carried example (in
   `carried_example`), and for every step its `cites`, in the same order; use its `question` and
   titles. Keep each step title exactly as the storyboard has it: the person approved it as their label
   for the step, so it is not fact-checked (RULES.md rule 11a); a reworded title is checked as a
   sentence. A step marked `"illustration": true` carries an `illustration`; no
   other step does. End the last paragraph of a step that has a `handover` with that question as its
   last sentence (you may reword it; the question rules still apply), and end no other step on a
   question. Open every step but the first by naming, in words the lesson has already used, what the
   step before it ended on. For every other sentence, find the cited statement that says it; if you
   cannot, delete the sentence (note 16). Then say it in plain words for the learner named in
   `learner.who` (RULES.md rule 13): the same thing, nothing added, nothing stronger. Never change its
   numbers, units, exact names, limits, or the qualifiers that narrow or weaken it ("can", "may",
   "only", "by default", "at most"); add no cause, consequence, scope or certainty. When
   `T/profile.yaml` sets `grounding.wording: source` (policy or regulation text), use the statement's
   own words instead. A technical word of the source that the learner does not need is replaced by
   plain words ("prints `: PASS` on its last line" becomes "reports a pass"); one the learner does need
   stays, and has its place below. Every technical word has one place (note 18, RULES.md rule 12):
   - a word of the subject itself (one its sources define, such as "gate" or "grounded"): explain it in
     a body sentence of the step that first uses it, a sentence drawn from the cited statement that
     defines it, and list it in `terms` with that step. When no statement the step cites defines it,
     cite one that does (a changed citation is a storyboard change: steps 3 and 4 again), move the word
     to a step that cites one, or leave the word out;
   - a general word (one any reader of the level could look up, such as "function" or "folder"):
     explain it in that step's `background` line, or declare it in `assumed_terms` and the
     `prerequisite` line. Never list it in `terms`;
   - never explain a word of the subject in a `background` line or in the `prerequisite` line.
6. **Exact checks.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/teach.py" check-script T --lesson L`.
   Expect `exact checks passed: ...`. Fix what every `warning:` line names. The checks include the
   qualifier rule: a sentence drawn from one clause of a cited statement keeps that clause's
   qualifiers ("by default", "can", "if specified", and the topic's scope phrases in `profile.yaml`
   `grounding.qualifiers`). A course-meta sentence ("The first lesson shows ...") must name a lesson
   that exists and say what the course plan says of it. A line starting `storyboard:` means the script
   does not tell the approved story (other steps, order, citations or illustrations), or too few of
   its steps end on a hand-over question. Either change `script.json` to match `L/storyboard.json`, or
   change `L/storyboard.json`, run step 3 and get it approved again (step 4).
7. **Exact rules.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/rules.py" write-script L`.
   Expect `rules write-script: PASS`. After any fix, go back to step 6.
8. **See what goes to the checker.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/settle.py" L`. Each
   sentence is `settled` (a cited statement's own words, no checker reads it), `course-meta` (checked
   against the course plan, no checker reads it), `hand-over` (the question a step before the last ends on,
   checked by script, no checker reads it as a fact) or `judge`. Expect the last line to end in `PASS`.
9. **Packs.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/packs.py" T <lesson folder> [<lesson folder> ...]`
   with every lesson of the course in reading order, in one call. Each argument after `T` is the path of a
   lesson folder (such as `T/courses/C/lessons/01-first`), not a lesson id. Expect `packs written for N lessons`.
10. **Read it once yourself, before any checker.** Read `L/script.json` once against the blocking
   questions of form `grounding` and form `reader` in `checklists/script.md`, fix what you find, and run
   steps 6 to 9 again. Start no checker for this. These faults each cost a whole checker round in the
   proof run (2026-12-06); look for each one:
   1. a consequence added after "so" (or "because", "then") that no cited statement says (G2, G3);
   2. an answer word such as "Yes" or "No" that asserts more than the statement says (G2);
   3. a background line that explains a word of the subject (G6; `check-script` fails one listed in
      `terms`);
   4. a title that drops a qualifier its cited statement has, such as "can" or "only" (G4;
      `check-script` warns);
   5. a step that names the carried example where it only stands by and nothing happens to it (G14);
   6. a word the reader was never told: in no `assumed_terms`, `terms` step, background line or earlier
      lesson (R2);
   7. a sentence a manager outside the field would not understand on first reading: say it in plain
      words (rule 13), keeping its numbers, names, limits and qualifiers; `check-script` warns when a
      sentence adds certainty ("always", "never", "must", "only") no cited statement has (G3).
11. **Grounding (one checker, two more on a dispute).** Follow RULES.md "Starting a checker" with form
   `grounding`, target L and `prompts/judge-grounding.md`:
   1. `forms.py stage grounding L`. Only the `judge` sentences, and the step and lesson questions
      whose inputs changed, go to the checker. A line `script: storyboard: ...` means the storyboard is
      missing, fails its checks, or has no current approval by a person: go back to step 3.
   2. `forms.py ready grounding L` right before the checker starts. On `NOT READY`, stage again. Edit
      nothing the form reads until step 4 has run.
   3. One NEW checker on the run folder; when it finishes, record its tokens with the command `stage`
      printed: `forms.py tokens grounding L --run 1 --tokens <n>` (`--model opus` when it was not
      `sonnet`). Type `--run 1` in every round: the record goes to the round staged now. Dispute
      checkers are `--run 2` and `--run 3`.
   4. `forms.py check grounding L`. On `INCOMPLETE`, the same checker repairs from `fix.md`. On
      `DISPUTE`, either run `forms.py stage grounding L --dispute`, start two NEW checkers and check
      again, or concede: fix the flagged sentence and stage again. Every sentence run 1 did not flag is
      kept either way, so only the changed sentence goes back.
   5. Expect `form grounding <id>: PASS`. A blocking line needs two of three runs on the same sentence
      and question; fix that sentence. In a lesson with a storyboard, G11 does not judge the number,
      order or content of the steps (a person approved them): never split, merge or move a step because
      a checker line asks for it (RULES.md rule 11). Fix the sentences; if a line can only be met by
      changing the steps, change the storyboard and get it approved again (steps 3 and 4), or stop and
      show the line to the person. A blocking G13 or G14 on a step (it does not follow from the step
      before) or G9 on the lesson (it does not follow the story style): fix the story in the script;
      when the fix changes the steps, their order, a citation or an illustration, change the storyboard
      and get it approved again first (steps 3 and 4); a reworded title or question needs no new
      approval. Advisory lines (G12 joins, single-run flags): improve the
      lesson when it is cheap.
12. **First-time reader.** The same procedure with form `reader` and `prompts/first-time-reader.md`.
   `stage` fills `{LEVEL}` in `prompt-run-1.md` from `learner.level` in `T/profile.yaml`; send that
   file's text as it is.
   1. The reader reads this lesson and `earlier.txt`: the words earlier lessons explained or assumed
      that this lesson uses, with the words that explained them. Its result goes stale only when one of
      those changes, not on any other edit to an earlier lesson.
   2. `forms.py stage reader L` says `no checker needed: the recorded result stands` while the result is
      current; start no checker then.
   3. A blocking word gets its one place (step 5): a word of the subject is explained in a body
      sentence of a step that cites the statement defining it, and listed in `terms`; a general word is
      explained in a background line, or declared in `assumed_terms` and the `prerequisite` when the
      level allows it. Then go back to step 6.
13. **Evidence.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/gates.py" T L --reader-file <n>-<id>.txt`
   (add `--kind note` for a note; the file name is in `T/evaluation/reader/`). Expect `script: passed`.
   For a lesson, `scene` and `build` show `NOT passed` until skills `plan-scenes` and `build` have run.
14. **Done gate.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/verify_stage.py" write-script L`.
    Expect `verify_stage write-script L: PASS`, with the line
    `PASS storyboard approved by a person and current: approved by <name> on <date> (reply: "<their reply>"), fingerprint <fp>`.
    You are not done until it prints PASS. Its `COST` line is the stage's checker runs, units sent and
    tokens: copy it into your report.

When the form itself has a newer version than the lesson's last staging, `forms.py stage` prints
`form grounding <id>: form changed (version X to Y); the round budget starts again` and the round is
round 1 of 2: a budget spent under the older form does not carry over, and no person needs to reset it.

When `forms.py stage` replaces a staging that no checker answered and no tokens were recorded for
(you staged, then changed the script before starting the checker), it prints `staging <n> (round <k>)
was replaced before any checker answered or any tokens were recorded, so it does not count as a round`.
If a checker did run on it, record its tokens with the `--staging <n>` the line names; then it counts.

When a form fails, fix the script, then run steps 6 to 14 again. The second round re-checks only the
sentences that changed (a kept verdict stays while its sentence and cited statements are the same),
the steps whose words changed and the step after each (G13 and G14 read the step before), plus the
lesson questions (G8 to G11, G15) if the step order, the last step or the reason line changed. After
two rounds, `forms.py check` writes `_review/<id>-open.md` and you stop for the person (RULES.md rule
6).

## `storyboard.json`

```json
{ "id": "01-running-an-agent", "title": "the lesson's title", "question": "the lesson's one question",
  "story_style": "walkthrough", "style_reason": "one line: why this style fits the material",
  "why": "one sentence, from the profile: why this learner needs it",
  "after_this_you_can": "one thing the learner can do after",
  "carried_example": "dice game", "own_parts": ["instructions"],
  "steps": [{ "title": "at most six words", "idea": "the one new idea",
              "plain": "one plain sentence for the person: what the learner sees and hears",
              "picture": {"on_screen": ["program", "agent", "model"], "new": ["agent"], "moves": "what travels"},
              "example": "what has happened to the carried example", "handover": "a short question?",
              "illustration": false, "cites": ["statement-id"] }] }
```

`id` is the folder name. Each line is at most: `title` 10 words, `question` and `style_reason` 25,
`why` 30, `after_this_you_can` 20, `idea` 15, `plain` 25, `example` 20, `moves` 20, `handover` 15.
`own_parts` lists the parts only this lesson shows (never a cast part). `picture` is required for a
course lesson or introduction and optional for a note. `handover` is `""` on a step without one; the
last step has none. A step may cite nothing only when it states no fact (the sample's step 1). No
other fields.

`L/storyboard.md`, the message to the person, is written by step 3 from `storyboard.json` and the
profile: the first line `Please approve the story for "<title>" before it is built. It takes about 2
minutes.`, then `Who it is for:` (`learner.who`), `They will be able to:` (`after_this_you_can`),
`The story:` with one numbered line per step (its title, a hyphen, its `plain` line), a `To check:`
line for each step with `"illustration": true`, `Reply "Approve", or give the step number and what
to change.`, and a small last line with the fingerprint.

## `script.json`

```json
{ "id": "02-using-tools", "title": "...", "question": "one question the lesson answers",
  "answer": "the answer in one sentence", "level": "beginner", "story_style": "walkthrough",
  "why": "copied from storyboard.json", "after_this_you_can": "copied from storyboard.json",
  "prerequisite": "shown to the reader; names every assumed term", "assumed_terms": ["Python", "function"],
  "carried_example": ["dice game"],
  "terms": [{"term": "tool return", "step": 5}],
  "steps": [{ "title": "at most six words", "body": ["paragraph", "paragraph"],
              "note": {"title": "Key idea", "text": "one sentence"},
              "background": "general knowledge, marked on screen as not from the source; no numbers, no API names",
              "narration": "only when a video is wanted: the spoken text of this step",
              "cites": ["statement-id"] }],
  "check_questions": [{"q": "...", "a": "...", "cites": ["statement-id"]}] }
```

`id` is the folder name. `note`, `background`, `narration` and `assumed_terms` are optional. A step may
carry an `illustration` (an invented example, marked to the learner, with no real number or name)
unless the profile sets `grounding.illustrations: off`, and only when its storyboard step has
`"illustration": true`. `why` and `after_this_you_can` are the reason
line: a written note shows them under its question (`site.py`); the page does not show them yet.

## Writing rules (scripts check the ones marked *)

- * The script tells the approved storyboard: the same steps in the same order, the same cited
  statements, an illustration on the same steps, and the same style, reason line and carried example.
  Titles and questions may be reworded.
- * The reason line: `why` and `after_this_you_can`, one sentence each, no number, no exact name.
- The cutting rule: a sentence stays only if the `after_this_you_can` line needs it. Everything else
  goes, even when it is true and cited.
- * At least half of the steps before the last (rounded up) end on a hand-over question, the last
  sentence of the last paragraph; the last step does not end on a question. It counts in the step's
  60 words. A step without one is linked by the next step's pick-up.
- Every step but the first opens by naming, in words the lesson has already used, what the step
  before ended on (the pick-up, form G13).
- Where a step names the carried example, it is in a different state: something has happened to it
  since it last appeared (form G14). A step whose cited statements do not touch it leaves it out.

- * The style's step range (a note: 3 to 5); at most 60 words and two paragraphs per step body; a title of at most six words.
- One new idea per step.
- * Say a cited fact in plain words for the learner (RULES.md rule 13): the same meaning, no more and
  no stronger; the same numbers, units, exact names, limits and qualifiers. Added certainty is a
  warning (script); the meaning is form G3. With `grounding.wording: source` in the profile, a
  sentence drawn from a statement keeps its words (script).
- * Exact API names in backticks, and only names found in the step's cited statements.
- * No digits, number words (one to ten) or counting words ("once", "twice") unless one cited
  statement has that number and the same subject. Use "a", "a single", "another" (note 11).
  Ordinals ("first", "second") are not checked by script, so the grounding checkers must judge any
  order or count they imply.
- * Keep every qualifier: "by default", "can", "if specified", the topic's scope phrases (script);
  "in the example", "on the text output path" (checker, G4).
- * A sentence about the course itself ("The second lesson shows ...") names a lesson that exists and
  says what the course plan says of it. No checker reads it.
- Never add a reason, a consequence or a generalisation the statement does not contain.
- Two cited facts may share a sentence, and a short linking sentence may restate what the step
  shows, when the joining words add nothing: no cause ("so", "because"), no order or time ("then",
  "when it arrives"), no condition, no comparison or generalisation and no new fact (form G2; the
  join itself is only advisory, G12). A sentence that states a fact no cited statement says is
  always blocking.
- When the source splits a fact by case, state the case the lesson's example is in first (note 17).
- * A term is explained in the step listed for it, never used earlier. One word, one meaning per course (note 19).
- * A word of the subject is explained in a body sentence that cites the statement defining it, never
  in a `background` line (RULES.md rule 12).
- * The carried example is named in full in step 1 (the first entry of `carried_example`, the
  storyboard's name). After that, any entry of the list may name it; add the short forms a reader would
  use ("your documents" after "your source documents"). Name the example where something happens to it, and only where the step's sources let you. Never add it to a sentence only to carry it. (G14 asks what happens to it where
  it appears; no script asks for it in every step.) The last step answers the opening question.
- The last step names a limit or cost only when a statement the lesson cites states one (form G9).
  Never invent one to satisfy a style's "names a limit or cost": with no cited limit, close on the
  result.
- * General knowledge goes in `background`, one line, never in `body`; a word listed in `terms` never
  appears in a `background` line.
- * The key idea (`note.text`) is one sentence. No long dash anywhere in our own text.
- * Every assumed term is in the `prerequisite` line, or in an earlier lesson of the course.
- * Check questions cite Verified statements, and their numbers and names are in them.
- Never cite a different statement that "also sort of says it" to get past a rejected one (note 13).
- * Narration has the same numbers as the body; it says the same facts, no more and no fewer.

## Calibration and auto mode

Auto mode is switched on per topic only after the checker has been measured against planted errors
(detection overall, for critical errors, and the false alarm rate) and the owner has agreed.
`python "${CLAUDE_PLUGIN_ROOT}/scripts/calibrate.py" make|exact|score --topic T ...` plants and scores.
Calibration from before form `grounding` version 3 does not count (version 4 only relaxed joined facts), and `calibrate.py` does not yet
stage the form (its checker prompt and folders predate it). Until calibration of the form flow is
scripted and run, stay in review mode.

## When to stop for a person

- When `T/profile.yaml` has no `learner.who` or `learner.goal` (step 1 and step 3): ask the person;
  never guess.
- After step 3 prints `storyboard checks passed`, in both modes: send the person the text of
  `L/storyboard.md` as your message and wait for their reply before you write the script (step 4,
  case 5). Again whenever the storyboard changes after their approval.
- A grounding or reader failure after the two checker rounds (case 3, rule 6), in both modes: the
  open items are in `_review/<id>-open.md`.
- A gap the course plan does not settle (case 2).
- In review mode: after step 14 prints PASS, before scenes are planned.

## Lessons from before the storyboard

A lesson whose grounding form was staged before storyboards existed (its `checks/grounding/stage.json`
has no `storyboard` record) and that has no `storyboard.json` keeps its recorded gate: `verify_stage`
prints `PASS storyboard approved by a person and current: not required: ...`. It is asked for a
storyboard the next time its script is staged: `forms.py stage grounding` and `forms.py stage reader`
always need an approved, current storyboard. Then start at step 1.
