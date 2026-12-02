# Glossary

**Lesson**
The unit of teaching: one story told in steps, with scenes, that answers one question. A lesson can be delivered as a page or as a video.
_Avoid_: lecture, module, animation (an animation is how a lesson is shown, not the lesson itself)

**Note**
A quick explanation of one concept, made for use in a meeting, a brainstorm or planning. It is defined by its size and purpose, not its form: it can be delivered as written text, a page or a short video. It belongs to a topic, not to a course, and is grounded like a lesson.
_Avoid_: summary, cheat sheet, memo

**Course**
An ordered set of lessons that build on each other and share one story arc, one writing style and one design. A course is planned as a whole before its lessons are written.
_Avoid_: playlist, collection (these suggest unconnected lessons)

**Course plan**
The agreed design of a course, written and approved before any lesson is drafted: the order of lessons from easy to hard, what each lesson assumes and sets up, the examples that return across lessons, the writing voice, the shared terms, and the one design the course uses. Every lesson is checked against it.
_Avoid_: outline (an outline is only the lesson order), syllabus

**Script**
The complete written content of a lesson, step by step, before any scene is designed. The script is finished and checked first; scenes are then chosen to serve it.
_Avoid_: storyboard (a storyboard already includes pictures), copy

**Scene plan**
The plan, made after the script is approved, of how each step is shown: the point the learner must see, what is on screen, how things connect, what changes, and which component draws each thing and why. It never changes the script's wording.
_Avoid_: storyboard, scene direction

**Component**
A reusable drawing of one kind of thing, such as a database or an agent, described by metadata so the most suitable one can be ranked and chosen for a step. Within a course, one thing is always drawn by the same component.
_Avoid_: part, icon, asset

**Grammar**
The rules of a look that every component must obey, existing or newly made, such as sizes, colours, where a name sits, and that text never overlaps a component.
_Avoid_: style guide

**Knowledge bundle**
The standard form every source is turned into before any teaching is written: one file per concept, each statement tied to the exact place in the source it came from, with typed relations between concepts. The plugin's only input.
_Avoid_: knowledge graph (the graph is one view of the bundle), database, wiki

**Level**
Who a course or lesson is written for: beginner, intermediate or advanced. Chosen when the work starts. It decides which terms may be assumed and how much is explained, never which facts are true.
_Avoid_: difficulty, audience

**Story style**
A named way of telling a lesson, suited to one kind of knowledge, with its own shape and rules. A lesson follows exactly one story style; a course may mix them.
_Avoid_: style on its own (ambiguous with look), template, format

**Look**
The visual design a course uses: its type, colours, shapes and motion. One look per course.
_Avoid_: style, theme, skin

**Topic**
One subject taught from one body of source material, such as an internal framework. A topic owns its sources, its knowledge bundle, its question set and every course built from them, and keeps its own history of changes.
_Avoid_: project, domain

**Statement**
A single fact in the knowledge bundle, tied to the exact place in a specific source version it came from. The smallest thing that can be verified, cited by a lesson, or go out of date. Each statement has its own lasting identity, which is never reused for a different fact, and a revision that goes up when it changes.
_Avoid_: claim, fact (a fact is what the source says; a statement is our record of it)

**Question set**
A fixed, person-approved list of questions with their answers and the place in the source that proves each one. It is written from the raw source, independently of the knowledge bundle, and includes questions whose correct answer is "not stated".
_Avoid_: ground truth (the source is the ground truth), test data

**Isolation test**
Answering the question set using only the knowledge bundle, with no access to the raw source, to measure how accurate and how complete the bundle is and whether anything invents facts. It is run again for every source version.
_Avoid_: benchmark, quiz (a quiz tests the learner, not the bundle)

**Knowledge contract**
What the teaching side relies on from any knowledge bundle, whoever built it: identified statements with labels, source references that resolve, typed relations and evaluation evidence. A bundle that does not meet it is not used.
_Avoid_: schema, interface

**Calibration**
Measuring how reliably the checker catches errors, by planting known errors and by a person sampling work it passed, before auto mode is switched on.
_Avoid_: validation, tuning

**Quarantine**
Hiding a published lesson behind a notice at once, when a change makes it materially wrong, while a person decides whether to refresh or withdraw it.
_Avoid_: takedown, withdrawal (a withdrawal is the permanent decision)

**Ingest**
Building a knowledge bundle from raw source material (a textbook, a codebase, documentation) when no bundle exists yet.
_Avoid_: extraction, import

**Refresh**
Bringing a lesson back in line after the knowledge it was built from has changed. Only the affected steps are redone.
_Avoid_: rebuild, regenerate

**Grounded**
A lesson is grounded when every fact it states or shows, in text, picture or voice, cites a verified statement in the knowledge bundle and matches it exactly: numbers, names, relationships, meaning and conditions, for a stated source version. Grounded means faithful to that source, not that the source itself is right.
_Avoid_: accurate, fact-checked (these do not say against what)

**Grounding report**
The generated record, per lesson, of what each fact rests on and the result of each grounding check. Never written by hand.
_Avoid_: claim ledger

**Gate**
A fixed point in the work where a stage's output must pass its checklist before the next stage starts. Every gate always runs its checklist. Who gives the final pass depends on the mode.
_Avoid_: checkpoint, milestone

**Role**
A job in the pipeline that some agent performs, such as writer or reviewer. Which agent fills each role is a setting, so the writer and the reviewer can be different agents.
_Avoid_: agent (an agent is who does the job; the role is the job)

**Builder**
The role that creates: it builds the knowledge bundle, writes the course plan and scripts, and designs the scenes.

**Checker**
The role that checks what the builder made and never checks its own work. It starts each check with no memory of how the work was made and sees only what that check allows.
_Avoid_: reviewer (used loosely for both people and agents)

**Approver**
The person who decides the few cases that are never settled automatically: the question set, a gap or conflict in the source, a grounding failure that retries could not fix, and a withdrawal.

**Profile**
The one place, per topic, where behaviour is configured: the mode, who fills each role, the pass marks, the learner level, the look and the voice. A course may override it. Safety rules are not part of it and cannot be switched off.
_Avoid_: config, settings

**Auto mode**
The plugin passes each gate on its own when the gate's checklist passes, and keeps going without waiting for a person.

**Review mode**
The plugin runs the same checklist at each gate, then stops and waits for a person to approve.
_Avoid_: manual mode (the checks are still automatic; only the approval is human)
