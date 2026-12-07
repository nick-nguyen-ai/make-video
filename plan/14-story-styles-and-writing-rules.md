# 14 - Story styles and writing rules

Status: draft for the owner, 2026-12-04. Not built. Nothing here is in the plugin yet.

## The problem

The lessons built so far are correct and readable, but the owner finds them hard to follow and not
natural from one step to the next. Three causes:

1. **Only one story style is used.** The plugin has three style files (`walkthrough`, `guideline`,
   `note`), but every lesson so far is a walkthrough, whatever its subject.
2. **Nothing ties one step to the next.** The only link is an optional spoken bridge line, written
   after the script. The grounding rules forbid the words that normally link ideas ("so",
   "because", "then") unless the source says them.
3. **Nothing says why the learner should care.** A lesson opens with a question, but not with a
   reason, and not with what the learner will be able to do afterwards.

## What stays fixed and what varies

| Fixed for every style | Varies by style |
|---|---|
| Every fact comes from a cited statement (said in plain words or the source's own; its meaning, numbers, names, limits and qualifiers never change) | How the lesson opens |
| One new idea per step | The order ideas arrive in |
| Each step leads into the next | How the picture grows |
| The reason the learner should care | How the lesson closes |
| One word, one meaning per course | |

The left column is what makes a lesson safe for a bank. No style may loosen it.

## Part A - Writing rules for every style

### A1. The reason line

Every lesson states, before step 1:

- **why**: one sentence on why this learner needs this, from the topic's profile;
- **after this you can**: one thing the learner can do or explain afterwards.

Both are shown on the page. A step that serves neither is a candidate for cutting.

Borrowed from the "mission" idea in Matt Pocock's `teach` skill (version 1.3.1): a lesson not tied
to a reason "will feel too abstract".

### A2. The cutting rule

While a lesson is explaining, difficulty is the enemy: it uses up the little working memory a
learner has. A sentence stays only if the "after this you can" line needs it. Everything else goes,
even when it is true and cited. Also borrowed from that skill.

### A3. Each step leads into the next

- **Hand-over.** Every step but the last ends with one short question that the next step answers,
  for example "What happens when the tool fails?". A question states no fact, so it needs no
  citation. Script-checked: the last sentence of the body ends in a question mark, has no digits
  and no exact name that the step does not cite.
- **Pick-up.** Every step but the first opens by naming, in words already used, the thing the last
  step ended on. Checker-judged.
- **The example moves.** Where a step names the carried example, it is in a different state:
  something has happened to it since it last appeared. A step where it only stands by is a list
  item, not a story step. A step whose cited statements do not touch it leaves it out (decided
  2026-12-07, below). Checker-judged.

The hand-over question replaces the optional spoken bridge line.

### A4. The "without and with" pattern

A pattern, not a style. Any style may use it to show why a new term, rule or part matters.

- Two steps on the same picture and the same example. **Without**: the part is missing or dimmed
  and something visibly goes wrong. **With**: the part appears, the example runs again, and the
  problem does not happen.
- Use it for a new term or approach whose purpose is not obvious. **At most twice a lesson**
  (script-checked by a `pattern` field on the step). Overused, it makes a course read strangely.
- The "without" step must be backed in one of two ways:
  1. the source states the problem: an ordinary cited step;
  2. the source does not: an `illustration`, marked on screen as not from the source, with no
     number and no real name. This field exists today and a topic can switch it off
     (`grounding.illustrations: off` in the profile).
- If neither is possible, the pattern is not used. No invented failure is ever stated as fact.

### A5. A recall question inside the lesson

At most one a lesson, before a step that reveals an answer: the learner is asked to predict what
happens next. Answers are the same length, and the right one is not always in the same position
(script-checked). Optional in this draft; it needs a small engine change, so it comes last.

### A6. The story check becomes blocking

Form question G9 (follows the story style) is advisory today. It becomes blocking, so a lesson
that is a correct list of facts no longer passes.

## Part B - Story styles

A style is one small file plus one sample lesson. The sample is the quality bar.

| Style | Suits | Shape |
|---|---|---|
| `walkthrough` (exists) | How one thing works: a request path, a run | Open on a concrete case, follow it through a finished system, close on the result and its limit |
| `build-up` (new) | Architecture, anything with many parts | Start with the smallest thing that works; meet a problem; add one part to solve it; repeat until the whole picture stands |
| `task` (new) | How to use a software package | State the goal; do the steps in order; show the result; show the usual mistake and its fix |
| `guideline` (exists, unused) | Rules and standards | State the rule; why it exists; a right and a wrong case; the exceptions; a check to apply |
| `note` (exists) | One concept, quickly | What it is; why it exists; how it is used; the limit that matters |

### Draft: `build-up`

```yaml
name: build-up
suits: An architecture or a system with many parts - why each part is there.
shape:
  - Open with the smallest version that works, on one concrete example.
  - Each later step meets one problem that version cannot handle.
  - Add exactly one part to solve it. The picture keeps every earlier part.
  - Close on the whole picture, and name what it costs or where its limit is.
rules_for_the_checker:
  - The first step shows something that works, not a definition and not the full system.
  - Every part added after the first step is introduced by the problem it solves.
  - No step adds more than one part.
  - No part is removed or replaced once shown.
  - The last step shows every part and answers the opening question.
checks:
  steps: [5, 9]
  max_words: 60
  max_title_words: 6
```

The page engine already keeps parts on screen and adds them step by step, so this style needs no
engine change. It can also run across a course: each lesson adds parts to the same cast.

Each "problem" must be backed as in A4: stated by the source, or shown as a marked illustration.

### Draft: `task`

```yaml
name: task
suits: How to do one thing with a software package - a goal the learner can reach today.
shape:
  - Open on the goal and what the finished result looks like.
  - Say what must be in place first.
  - One action per step, in the order the learner does them, with the exact names.
  - Show the result.
  - Close on the most common mistake and how to see and fix it.
rules_for_the_checker:
  - The first step shows the result the learner is working towards.
  - Each step is one action the learner takes, stated as an instruction.
  - The steps are in the order the source gives.
  - The last step names a mistake and its fix, both from the source.
checks:
  steps: [4, 8]
  max_words: 60
  max_title_words: 6
```

## Part C - Choosing a style

- The style is chosen per lesson, in the course plan (skill `plan-course`), with a one-line reason.
- A course may mix styles across lessons. One lesson has one style.
- `rank`-style help: a script lists each style's `suits` line next to the lesson's question, so the
  builder chooses from the list.
- The course plan checker judges whether each choice fits its material.

## Part D - A person reviews the storyboard before anything is built

Owner's requirement, 2026-12-04: the content and the way the story is told must be reviewed by a
person before the lesson is built, so that an hour or two of building is never spent on content that
then changes.

Today a person sees the script only after its checkers have run, and sees the pictures only after
the build. The review moves to the cheapest point: before any checker starts.

- **The storyboard.** One file per lesson, `storyboard.json`, written before `script.json`, and a
  readable copy `storyboard.md` made from it by script. It holds:
  - the lesson's question, its style and the reason for the style;
  - the reason line (A1): why, and "after this you can";
  - for each step, in one line each: the title, the one new idea, what the picture shows (which
    parts are on screen, what is new, what moves), what has happened to the carried example, the
    hand-over question, any pattern used (A4), and the statements it will cite.
- **It is short.** One screen for a lesson. No full sentences of the script, no layout coordinates.
  A person should read it in two or three minutes.
- **Script checks first**, before the person is asked: every step cites a Verified and Current
  statement, the step count fits the style, the hand-over questions are present, the pattern limit
  holds, every part named is in the cast.
- **A person approves it.** Recorded with `teach.py log` as a "Storyboard approved" entry, the same
  way the question set is approved today. An entry by an agent does not count. In a test run the
  owner may name a delegate.
- **The gate.** `write-script` does not start its checkers, and `plan-scenes` does not start at
  all, until the storyboard is approved. If the storyboard changes after approval, the approval is
  stale and the gate says so.
- **The script must match it.** A script check compares `script.json` with the approved
  storyboard: same steps in the same order, same titles, same cited statements, same hand-over
  questions. A difference fails, with the choice of changing the script or getting the storyboard
  approved again.
- **For a course:** the course plan is reviewed first (it exists today), then each lesson's
  storyboard. All storyboards of a course can be written and reviewed in one sitting, before any
  lesson is built.

What a person is asked to judge: is this the right story, in the right order, with the right
picture per step? What a person is not asked: whether each fact is true. The checkers do that
afterwards, on the full script.

## Order of work

0. Part D, the storyboard and its review. It comes first: every later step is cheaper with it.
1. A1, A2, A3 and A6 for the existing walkthrough style. These address the owner's main complaint
   and need no new style.
2. A4, the "without and with" pattern.
3. `build-up`: the style file, then one sample lesson made with care and reviewed by the owner.
4. `task`: the same.
5. Part C.
6. A5, the recall question.

## Proof

- Plugin tests pass, with a test for each new script rule.
- For step 1: the "how the plugin works" lesson rewritten under the new rules by a Sonnet builder
  from the skill text alone, all gates PASS, and the owner reads both versions side by side. The
  owner's judgement is the test here; no script can tell whether a lesson flows.
- For each new style: a Sonnet builder makes a second lesson in that style from the skill text.

## Risks

- **Hand-over questions become a tic.** Seven steps that each end in a question may read as
  mechanical. If the owner finds this in the proof lesson, the rule changes to "most steps".
- **Illustrations carry invented failure stories.** They are marked and carry no numbers or names,
  but a reader may still take one as fact. A topic can switch them off.
- **Each style is a sample to maintain.** Two new styles now, no more until both are in use.
- **A blocking story check costs rounds.** G9 as blocking will fail scripts that pass today.

## Decisions for the owner

1. May a marked illustration back a "without" step or a build-up "problem" when the source does not
   state it? Recommended: yes by default, with the existing profile switch to turn it off per
   topic. Until decided, this draft assumes yes.
2. Should the hand-over question be shown on the page, spoken only, or both? Recommended: both.
3. Is G9 as a blocking question accepted, knowing it will cost some checker rounds?

## Not in this note

- A learner record and "just enough challenge" per person, from the `teach` skill. They need a live
  conversation with one learner and do not fit a recorded lesson for many staff.

## Decisions taken 2026-12-06

Taken by an Opus delegate standing in for the owner, at the owner's request, on the owner's stated
principles (simple, common bank practice, no over-engineering, widest agreement between
stakeholders). The owner may overrule any of them. They replace the text above where they differ.

- **Audience (the owner's own words):** mostly non-technical users and leadership, sometimes
  engineers. The topic profile carries the learner and the goal; the reason line (A1) is written
  from it, never guessed.
- **Hand-over questions (A3):** most steps, not every step. At least half of the steps before the
  last end on one; a step without one is linked by the next step's pick-up. Shown and spoken.
- **Story check G9 (A6):** stays blocking. A closing step need not name a limit or cost when the
  cited source names none; no limit is ever invented.
- **Illustrations (A4, build-up):** allowed, on by default, marked on screen, switch per topic. The
  storyboard review names every step that uses one.
- **The review (Part D):** what the person sees is a short plain message, not a table: who the
  lesson is for, what they will be able to do, one plain sentence per step, a "to check" line for
  each invented example, and "Reply Approve, or give the step number and what to change". Part
  names, statement ids, the fingerprint and the hand-over column stay in `storyboard.json` for the
  scripts.
- **Recording the approval:** the agent records the person's reply word for word with their name,
  the date and the fingerprint. For the pilot the owner signs alone. Who else signs inside the bank
  is the owner's to say.
- **Script matches storyboard:** same steps, same order, same cited statements. A reworded title or
  question does not need a new approval.
- **Postponed:** A5 (recall question), the `task` style, the style-listing script of Part C (one
  line in the `plan-course` skill instead). `build-up` is the next style.

## Decision taken by the owner 2026-12-06

Asked: "May a lesson restate a source fact in plain words for non-technical readers, with a checker
confirming the meaning is unchanged?" The owner answered: "Yes, allow it".

- **Why:** the pilot script read as engineer language ("a stage is done only when its gate prints
  `: PASS` on its last line") because the rules forced the source's own wording, while the storyboard
  was plain. The audience is mostly non-technical staff and leadership.
- **The rule (RULES.md rule 13):** a lesson sentence may say its cited statement in plain words for
  the learner named in the profile. It says the same thing, no more and no stronger. Numbers, units,
  exact names, limits and the qualifiers that narrow or weaken a claim never change; no cause,
  consequence, scope or certainty is added.
- **Who checks:** scripts check the numbers, names and qualifiers as before, and warn on added
  certainty words; form question G3 (grounding version 7) asks whether the sentence says the same as
  its statement, no more and no stronger.
- **Technical words:** one the learner does not need is replaced by plain words; one the learner
  needs stays and is explained in a body sentence that cites it (rule 12).
- **Per topic:** `grounding.wording` in `profile.yaml`, `plain` by default; `source` keeps the
  source's wording, for policy or regulation text.

## Decisions taken by the owner's delegate 2026-12-07

After the Sonnet re-run of the pilot lesson. The owner: "Yes, fix them." Taken by an Opus delegate on
the owner's principles; the owner may overrule any of them.

- **Approved moves are drawn.** Every non-empty `picture.moves` of an approved storyboard is drawn in
  that step of the page (a packet or a state change), or the storyboard is changed and approved
  again. `moves` names only what the cited statements say travels; a word they do not back is an
  advisory before the person sees the message. A cast place may change, in `cast.json` only.
- **The layout is settled before the scene check.** `forms.py stage scene` refuses while the page
  data is not the plan's or `look.py --audit-only` fails.
- **The carried example may be named short.** In full in step 1, then by a short form; never bolted
  onto a sentence to pass a check. *Superseded the same day (below): no rule asks for it in every step.*
- **The example is named only where something happens to it (later the same day, option C).** The
  pilot stopped at grounding: the script rule asked for a name of the example in every step, step 5's
  cited statements never mention the reader's documents, and the sentence written to carry it ("That
  holds for the work on your documents too.") was flagged G2/G3 in both rounds. Decision: drop the
  every-step rule and let form question G14 alone judge whether the example moves. The script keeps the
  full name in step 1 and a carried example for a walkthrough; a storyboard step after the first may
  have an empty `example` line. G14 and G11 (grounding form version 8, both marked relaxed) ask, where
  the example appears, that something happened to it since it last appeared, and let a step whose
  cited statements do not touch it leave it out. The walkthrough style says the same; its former text
  is kept in `story-styles/past/` so a result checked against it, which asked more, still stands. The
  one rule everywhere: "Name the example where something happens to it, and only where the step's sources let you. Never add it to a sentence only to carry it."
- **Titles belong to the approver.** A title kept as approved is the person's label for the step: kept
  as written, not fact-checked. The storyboard message says so, and names any title with an absolute
  word ("nothing", "never", "every", "always", "all", "only") as a "To check" line (RULES.md rule 11a).
