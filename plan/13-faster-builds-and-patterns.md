# 13 - Faster builds and reusable patterns

Status: draft for the owner, 2026-12-03. Not built.

## The problem

One lesson with a two minute video ("how the plugin works", built 2026-12-02 and 03 by a Sonnet
builder with Opus checkers) took most of a working day and about $10 to $18 in logged checker cost
at the list prices in `RULES.md`. A clean run should take under an hour. Where the time and money
went:

1. **Layout mistakes that no script caught.** A line ran through a part, then through name tags.
   `look.py` passed both. Only the visual check saw them, and each visual run costs about 190,000
   tokens. The build stage needed 4 visual runs (748,057 tokens).
2. **The visual check re-sends everything.** Each round sends all 50 pictures again, even when one
   picture changed.
3. **Every checker start has a fixed cost.** About 75,000 tokens before it reads its first unit
   (1 unit cost 77,925 tokens; 57 units cost 91,198).
4. **The builder writes every scene from single parts.** Each line, packet and beat is written by
   hand for every step, though most steps have one of a few shapes.
5. **Small faults in the plugin wasted rounds.** They are listed under "Faults to fix first".

## What the three examples show

Counted by script over the nine lessons built so far (harness engineering, Pydantic AI, how the
plugin works): 68 steps, 19 lines.

| Finding | Count |
|---|---|
| Lines between parts on the same row or column | 18 of 19 |
| Line kinds | call and reply 10, outside call 5, one-way message 4 |
| Steps with no packet (one part in focus, a note) | 42 of 68 |
| Steps with one hop | 9 |
| Steps with a relay or a round trip | 12 |
| Steps with ask and reply | 2 |
| Steps with a failure burst | 3 |
| Steps with exactly one note | 59 of 68 |
| Lessons that open with "Problem" and close with "Recap" | 8 of 9 |
| Kit components used | 21 of 170 |

Limits of this evidence: nine lessons, one subject area (software agents), and one builder style.
The patterns below are the ones strong enough to act on. Anything rarer waits for more lessons.

## The goal

A clean run of one lesson with video takes under an hour and under $8 of checker cost, at the same
quality bar as the samples. Both figures are targets to measure in the proof run, not promises.

## Design

### Rule: what is reused and what is not

Reuse **patterns** (a shape with its layout, line, packets and beats) and **checked explanations**
(statements that already passed). Do not reuse finished frames or finished steps from another
lesson. A copied frame carries the other lesson's words and facts, and every word still needs its
own source here, so the checks would cost the same and the risk of a wrong fact would be higher.

### Part A - Script rules (no design work)

Added to the `look.py` audit, so they run in under a second and before any checker:

- **Linked parts share a row or column.** A line between two parts that share neither fails,
  unless the scene plan marks it as a deliberate diagonal with a reason.
- **A line clears every part and every name tag** it does not connect. This is the check the audit
  lacked in the last run.
- **A packet label fits its line.** A label longer than its line prints an advisory. It does not
  fail: the engine places a label beside its line, and four example lessons with such a label
  passed the visual check (owner's decision, 2026-12-03).

### Part B - Checker cost

- **Visual check sends only what changed.** A picture whose file hash is unchanged since a run
  that passed it keeps its answer. The form records which answers were carried over, and from
  which run, so the record stays complete. A change to the cast or the look re-sends everything.
- **Leaner checker start.** Measure what the 75,000 tokens are made of before changing anything.
  If most of it is outside the plugin's control, record that and leave it.

### Part C - Relationship units

A new level between a single component and a whole scene. A unit is two or three parts, the line
between them, and the motion along it, written as one item in the scene plan:

| Unit | What it draws |
|---|---|
| call and reply | A and B on one row or column, one line, a packet out and a packet back |
| outside call | the same, with B drawn as outside the system |
| hand-over | A to B, one packet, one direction |
| relay | a packet through three or four parts in order, optionally back to the start |

The builder names the unit and the parts; a script expands it into the lines, packets and beats the
engine already draws. The expanded result is what the checks see, so no check is weakened. Beats
still follow the rules in note 12: one per sentence, each backed by its sentence.

How each unit looks and moves is a design task. It needs a short design brief, made the same way
the kit's components were made. Everything else in this part is engineering.

### Part D - Step templates and a layout helper

- **Spotlight step.** One part in focus, the rest dimmed, one note. This is 42 of 68 steps today.
  A template fills in everything except the part, the note and the words.
- **Lesson arc.** A starting outline of problem, steps, recap, offered by `plan-scenes`. It is a
  starting point; the builder may change it.
- **Cast layout helper.** Given the cast and its lines, a script proposes places that satisfy the
  rules in Part A. The builder accepts or adjusts in `cast.json` (plan-course, step 4).

## Faults to fix first

Found in the last run. Each is small and separate from the design above.

- A staging command that crashes still uses one of the two rounds.
- The reader prompt keeps the literal text `{LEVEL}`.
- No way to record the tokens of the question writer or the answering agents, so cost is
  under-reported by about $2 to $3 a lesson.
- `teach.py log` prints nothing on success, which led to a duplicate entry.
- `teach.py cast --from-lessons` writes no parts for a course with one lesson.
- `forms.py tokens --run 1` is reused across rounds.

## Order of work

1. Faults to fix first.
2. Part A. Cheapest, and it removes the cause of three of the four visual runs.
3. Part B.
4. Part C, with the design brief written at its start.
5. Part D.
6. Skill text, `RULES.md` and samples updated for each part as it lands.

Parts A and B need no design decision. My estimate, not a measurement: they alone would cut a run
like the last one by about a third.

## Proof

Each part is done only when:

- the plugin tests pass (`python -m pytest teaching/plugin/scripts/tests -q`), with new tests for
  each new rule, including one that fails on the two layouts the audit missed;
- a Sonnet builder rebuilds the "how the plugin works" lesson from the skill text alone and every
  gate prints PASS;
- time and checker cost of that run are recorded next to the last run's figures.

## Decisions for the owner

1. Was the kit drawn in Claude Design? The repo does not say. The answer decides how the Part C
   brief is delivered.
2. May a carried-over visual answer (Part B) count as evidence for the build gate, or must a
   person approve that rule first? It changes what the gate accepts.
3. Is a marked diagonal line allowed at all (Part A), or should it always fail?

## Not in this note

- A searchable gallery of past frames. Set aside for the reason under "what is reused".
- Patterns for subjects other than software systems. Wait for lessons in a second subject.

## Decisions taken 2026-12-06

Taken by an Opus delegate standing in for the owner, at the owner's request. The owner may overrule
any of them.

- **Carried-over visual answers (Part B):** yes, for answers about a single picture, recorded with
  the run they came from. Everything is sent again when the cast, the look, the engine, the form or
  the checker prompt changes.
- **Diagonal lines (Part A):** a line between parts that share no row or column fails, unless the
  scene plan marks it as deliberate with a reason.
- **Cut:** the lesson arc template of Part D; the story styles of note 14 decide how a lesson opens
  and closes.
- **Postponed until Parts A and B are measured:** Part C (relationship units and their design
  brief) and the cast layout helper.
- **Still the owner's:** whether the kit was drawn in Claude Design.
