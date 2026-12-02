# Master plan: governed teaching plugin

Draft 2, frozen as the architectural baseline on 2026-11-28 after two external review rounds. This single file is the plan files, the glossary and the review log joined in reading order.


---

# 00 - Overview

Status: draft 2, frozen as the architectural baseline on 28 November 2026 after two external review rounds (see `REVIEW-LOG.md`). Approved by the reviewer for pilot implementation only. This is not approval for production or for internal bank deployment. Nothing described here is built yet, except where a file says "exists today".

## Purpose

A plugin for AI coding agents that turns source material (documentation, a codebase, a textbook) into teaching material that is easy to follow and is source-grounded, version-aware and independently evaluated.

## What the plugin does and does not establish

Three different questions sit behind "is this lesson right?":

| Question | Who answers it |
|---|---|
| Is the source itself correct and applicable? | The owner of the source. The plugin does not judge this |
| Does the knowledge bundle represent the source faithfully? | The plugin: verification labels and the isolation test |
| Does the lesson represent the knowledge bundle faithfully? | The plugin: the grounding checks |

So the plugin establishes fidelity to a named version of a source, with recorded evidence. It does not establish truth beyond that. "Zero unsupported facts" is the standard a lesson must meet to be released. It is not a mathematical guarantee, because some checks rely on judgement.

It is designed to run inside a bank, so it is built as a governed framework, not only as a content tool. For anything a learner sees or hears, the owner must be able to answer four questions:

1. Where did this come from?
2. Is it still true?
3. Who checked it, and how?
4. What happens when the source changes?

## What it produces

Two independent choices, plus a level.

| Size | What it is |
|---|---|
| Note | One concept, made quickly for a meeting, a brainstorm or planning |
| Lesson | One question, told as a full story in steps |
| Course | An ordered set of lessons planned as a whole |

| Form | What it is |
|---|---|
| Written | Plain text, with at most one still picture |
| Page | Animated steps the reader clicks through (the main form) |
| Video | The same steps with narration (used sparingly, for example a course introduction) |

Any size can take any form. The level is beginner, intermediate or advanced.

## Five principles

Every rule in this plan traces back to one of these.

1. **The source is the only authority.** Nothing is taught that the source does not say.
2. **Every fact has a trace.** Anything shown or spoken can be followed back to an exact place in a specific source version.
3. **The checker is never the author.** Whoever makes a thing does not approve it.
4. **Change upstream always reaches downstream.** Once a source change is detected, no lesson built on it can stay presented as current. Between checks, every lesson states the date its sources were last checked, so it never claims more than is known.
5. **Failures are visible.** When something is uncertain or out of date, the material says so. It never guesses and never hides it.

## The lifecycle: a closed loop

```
   raw sources
       |
       v
 1. Intake  ----->  2. Knowledge  ----->  3. Design  ----->  4. Production
 (register,         (statements with      (course plan,      (scene plan, page,
  version,           labels, evaluated     scripts)           narration, video)
  snapshot)          by isolation test)                             |
       ^                                                            v
       |                                                      5. Release
 7. Change  <-----  6. Monitoring  <------------------------  (published site
 (refresh, warn      (detect source                            with source stamp)
  or withdraw)        changes, compute
                      freshness)
```

Each stage is described by the same six fields: input, output, control, evidence, owner, fallback. See `01-lifecycle.md`.

## The same system seen as four layers

The lifecycle is the workflow. For system boundaries, the plugin has four layers.

| Layer | Holds |
|---|---|
| 1. Knowledge foundation | Source register, snapshots, knowledge bundle, statement identity, evaluation |
| 2. Teaching intelligence | Course plan, story styles, scripts, grounding checks |
| 3. Presentation engine | Scene plan, component library, page build, narration, video |
| 4. Governance and lifecycle | Approval, evidence, versions, freshness and change, across the other three |

The critical boundary is between layers 1 and 2. Layer 2 consumes a defined, versioned **knowledge contract** (see `02-knowledge.md`) and does not need to know how the knowledge was built. When a compatible bundle already exists, the plugin reads it and never copies or writes to it. When none exists, the plugin's own ingest produces one under the same contract.

## Five things that run across all stages

| Cross-cutting part | One-line meaning | File |
|---|---|---|
| Traceability chain | picture or spoken word -> script sentence -> statement -> source location and version | `02`, `03` |
| Labels | verification, freshness and provenance on every statement | `02` |
| Evaluation | a measured accuracy score for the knowledge bundle | `03` |
| Roles and separation of duties | builder, checker, approver | `04` |
| Risk register | each risk mapped to a control and a fallback | `09` |

## How much the owner is involved

The plugin runs in **auto mode** (passes its own gates when the checklist passes) or **review mode** (same checklists, then waits for a person). In both modes a person is always needed for exactly four cases:

1. Approving the question set, once per source.
2. Deciding on a gap or a conflict in the source.
3. Deciding on a grounding failure that three retries could not fix.
4. Confirming the permanent withdrawal of a published lesson.

Auto mode is the target, not the starting point. The pilot runs in review mode, and auto mode is switched on only after the checker has been measured against planted errors and the owner agrees (see `04-change-and-records.md`).

## Design constraints

- **Runs offline inside a bank.** No outside service for models, voice, fonts or media. Models are the agents the bank already approves.
- **Agent-neutral.** Process is plain Markdown; exact logic is scripts. It must run under more than one coding agent.
- **Scripts first.** Whatever can be done by a script is done by a script, so results are repeatable and model use stays small. The model is used only where reasoning is needed. See `08-plugin.md`.
- **Not over-engineered.** Plain files in one repository. No database, no scheduler, no background service. Nothing is added unless it answers a question a reviewer would actually ask.
- **Content first.** The script is finished and checked before any picture is planned.

## Not in the first version

- An interactive playground where the learner connects blocks and changes a setup (planned as a later phase, see `10`).
- Courses that draw on more than one topic.
- Video parity with every page feature.

## Reading order

`01` lifecycle, `02` knowledge, `03` grounding and evaluation, `04` change and records, `05` teaching, `06` design, `07` delivery, `08` plugin, `09` risks, `10` pilot and phases, `11` decisions. Terms are defined in `GLOSSARY.md` and used with exactly those meanings.


---

# 01 - Lifecycle

Seven stages in a closed loop. Each has the same six fields so that any question about the system has one place to look.

- **Input**: what the stage receives.
- **Output**: what it produces.
- **Control**: the gate it must pass.
- **Evidence**: the record it leaves.
- **Owner**: the role accountable.
- **Fallback**: what happens when it fails.

## Stage 1 - Intake

| Field | Content |
|---|---|
| Input | Raw sources: Markdown, Word, HTML, a codebase, code documentation, a textbook |
| Output | Each source registered with an id, a version, a content fingerprint and a stored snapshot |
| Control | Script check: every source has an id, a version and a snapshot; nothing is used unregistered |
| Evidence | The source register and a topic changelog entry |
| Owner | Builder |
| Fallback | A source that cannot be read or versioned is rejected and reported; it is not partly used |

## Stage 2 - Knowledge

| Field | Content |
|---|---|
| Input | Registered sources |
| Output | The knowledge bundle: one file per concept, made of statements, each with its three labels, plus typed relations between concepts |
| Control | Knowledge gate: the isolation test meets its pass marks (see `03`) and every statement has a valid source reference |
| Evidence | The question set, the isolation test result, and a topic changelog entry |
| Owner | Builder makes it; checker evaluates it; approver signs off the question set |
| Fallback | Misses are traced to the statement at fault and fixed; gaps and conflicts in the source go to the approver; no lesson is written from a bundle below the pass marks |

When a topic's knowledge already exists in an existing knowledge base of the same format, the plugin reads it and never writes to it. Stages 1 and 2 are replaced by an **acceptance check**, done by script before anything is consumed:

- the bundle matches the knowledge contract (format and required fields);
- every statement has an id, a revision and a source reference that resolves;
- verification and freshness labels are present;
- evaluation evidence exists for **exactly this version of the bundle** (not an earlier one), and was produced under criteria at least as strict as this plan's: an independent question set, the same measures and pass marks.

The isolation test is run by the plugin only when that evidence is missing or unsuitable.

## Stage 3 - Design

| Field | Content |
|---|---|
| Input | The knowledge bundle, plus the request: size, form, level |
| Output | For a course, a course plan. For every lesson or note, a script |
| Control | Course plan gate, then script gate: story rules, grounding checks, first-time reader test |
| Evidence | The grounding report per script and a course changelog entry |
| Owner | Builder writes; checker checks |
| Fallback | Up to three retries with the exact failure fed back; then the approver decides |

## Stage 4 - Production

| Field | Content |
|---|---|
| Input | Approved scripts |
| Output | A scene plan, then the built page, and narration and video when asked |
| Control | Scene gate (pictures serve the point, pictured facts are cited, layout does not overlap), then build gate (the built result matches the scene plan; narration matches the script) |
| Evidence | The scene plan with the reason for each component choice; check results in the grounding report |
| Owner | Builder builds; checker checks |
| Fallback | A step that cannot be shown well goes back to the script gate; the script is never rewritten during production |

## Stage 5 - Release

| Field | Content |
|---|---|
| Input | Lessons that passed every gate |
| Output | The published site, each lesson carrying its source stamp and state |
| Control | Script check: only passed lessons are built into the site; each has a "built from" record |
| Evidence | A course changelog entry with the course version, and the repository commit |
| Owner | Builder; the approver in review mode |
| Fallback | A lesson missing any gate result is left out of the build and reported |

## Stage 6 - Monitoring

| Field | Content |
|---|---|
| Input | Published lessons and the current upstream sources |
| Output | Recomputed freshness for every statement and a state for every lesson |
| Control | Script only: compare each source with its last snapshot. Runs when a new source version is registered, or on one command |
| Evidence | A topic changelog entry listing what changed |
| Owner | Scripts, started by the builder or the owner |
| Fallback | If a source cannot be reached, its statements become "unchecked" and lessons show "under review"; they never stay "current" by default |

## Stage 7 - Change

| Field | Content |
|---|---|
| Input | The list of changed statements and affected lessons |
| Output | Refreshed steps, or a visible warning, or a withdrawal notice |
| Control | Refreshed steps pass the same gates as new work; the isolation test runs again |
| Evidence | Course changelog entries; old versions stay in repository history |
| Owner | Builder refreshes; checker checks; approver confirms a withdrawal |
| Fallback | As soon as a change is detected, the affected steps are marked on the published page by the next build, with a link to the source passage. This needs no approval. Only permanent withdrawal waits for the approver. Known wrong content is never left presented as current while a decision is pending |

The loop closes here: a refresh starts again at stage 1 (the new version is registered) and runs forward.

## Gates in one list

| Gate | After stage | Checked by |
|---|---|---|
| Knowledge gate | 2 | Scripts plus isolation test |
| Course plan gate | 3 | Checker |
| Script gate | 3 | Scripts plus checker |
| Scene gate | 4 | Scripts plus checker |
| Build gate | 4 | Scripts plus checker |
| Release check | 5 | Scripts |

A note takes the shortest path: script gate, then (if it has pictures) scene gate and build gate. It has no course plan.

## Common gate rules

- The checklist always runs, in both modes. The mode only decides who gives the final pass.
- The checker did not make the work, starts with no memory of how it was made, and receives only the output, the source or bundle that the check allows, and the checklist.
- Anything that can be measured is checked by a script, not by judgement.
- Every checklist item records its evidence, together with which agent and model version acted as checker and which version of the checklist was used.
- The builder cannot approve its own output, and gate evidence is written only by the gate scripts.
- Up to three retries, then stop and go to the approver.
- A grounding failure (a contradiction or unsupported content) that retries cannot fix always goes to a person, even in auto mode.


---

# 02 - Knowledge

Everything downstream is only as accurate as this layer. It is the plugin's only input for teaching.

## The format

The knowledge bundle follows the Open Knowledge Format (OKF), an open specification published by a Google Cloud team in 2026. As we understand it (to be verified against the specification before building):

- One Markdown file per concept, with front matter.
- The file path is the concept's identity.
- Relations are links between files.
- It is "just files": no database and no special software.
- It is still before version 1.0, so breaking changes are possible. The plan pins one version and records it.

We extend it the way an existing internal knowledge base already does, with a small set of prefixed front matter fields, so that the plugin and that knowledge base share one format:

- typed relations between concepts, each with its own status and sources,
- a status on each statement,
- flags for problems (conflict, possibly stale, disputed, needs refresh),
- a source register and stored snapshots.

The plugin adds exactly one relation of its own: **"must be understood before"**. It gives the teaching order.

## Sources

- **Any source is accepted**: Markdown, Word, HTML, a codebase, code documentation, a textbook.
- Each source gets an id, a version, a content fingerprint and a stored snapshot of the text as read.
- Statements point to an exact place in a snapshot, so the trace still works if the original moves or changes.

## Statements

A statement is one fact, tied to the exact place in a specific source version it came from. It is the smallest thing that can be verified, cited by a lesson, or go out of date.

Written form: a sentence in a concept file ending in a footnote whose label is a source id. This is why no separate "claim ledger" exists: the lesson files and the concept files already hold the links, and reports are generated from them.

### Statement identity

A source id says where a fact came from. It does not identify the fact. So every statement also has its own stable id and a revision number. Refresh, dependency tracking and caching all depend on this.

Illustrative record (the exact encoding is chosen after verifying the format specification and the existing internal conventions; it will use the existing Markdown conventions or a small companion file, not a new system):

```yaml
statement_id: agent-tool-001
revision: 3
source_id: example-docs
source_version: example-version
source_locator: tools.md#registration, lines 40-46
verification: verified
freshness: current
last_checked: 2026-11-28
checked_by: checker
```

Rules:

- **The id never changes** while the statement is about the same fact.
- **The revision goes up** whenever the wording or the meaning changes.
- **A new source version with the fact unchanged does not raise the revision.** The script confirms the located passage is the same, then updates only the statement's source version and last-checked date. Lessons that cite it are not flagged and nothing is sent to a model. If the passage has moved but reads the same, only the locator is updated as well.
- **An id is never reused for a different fact.**
- **Split**: when one statement becomes two, the old id is retired and points to the two new ids.
- **Merge**: when two become one, both old ids are retired and point to the new one.
- **Withdrawn**: the id stays, marked withdrawn, so anything that cited it can be found.
- **Locator**: the place in the snapshot is recorded as precisely as the source allows: a heading plus a line range for documents, a file plus a symbol name for code (line numbers alone move between versions).

Lessons cite a statement by id and record the revision they were built from. The list of "which lessons use this statement" is generated from those citations by script. Nobody maintains it by hand.

## The knowledge contract

This is what the teaching side relies on, whoever built the bundle:

1. One file per concept in the agreed format, at a pinned format version.
2. Every statement has an id, a revision, a source reference with a locator, and the three labels.
3. Every source reference resolves to a stored snapshot.
4. Typed relations between concepts, including "must be understood before".
5. Evaluation evidence for the bundle version: the question set and the isolation test result.

A bundle that does not meet the contract is not consumed (see the acceptance check in `01-lifecycle.md`).

## Three labels on every statement

They are separate because they answer different audit questions and fail in different ways.

| Label | Question | Values | Set by |
|---|---|---|---|
| Verification | Is this true to the source? | Verified, Needs verification, Under decision, Open question | The checker or a person. Never whoever wrote the statement |
| Freshness | Is the source still the latest? | Current, Unchecked, Outdated, Withdrawn | A script, by comparing the recorded source version and content with upstream |
| Provenance | Where exactly did it come from, and who checked it? | Source id, version, location, date last checked, checked by (person or role) | Recorded automatically at each check |

Freshness values:

- **Current**: the source had not changed at the last check. "Current" always means "as of the last check date", which is recorded and shown. If that date is older than the age limit set in the profile, the statement is treated as Unchecked.
- **Unchecked**: a newer source version exists and this statement has not been compared with it.
- **Outdated**: the newer source says something different.
- **Withdrawn**: the source no longer contains it.

Two rules follow:

1. **Lessons teach only statements that are Verified and Current.**
2. **A lesson's own state is computed** as the worst label among the statements it uses. Nobody can mark a lesson as fine by hand.

## When the source is thin or wrong

- **A gap** (the source assumes an idea a learner needs): the plugin never fills it silently from its own knowledge. It stops, lists the missing ideas and offers three choices, in order of preference:
  1. **Register a supplementary source** that covers it (for example the public documentation of an underlying library). It is then ingested and grounded like any other source. This is the preferred route.
  2. **Leave it out** and state the prerequisite at the start of the lesson.
  3. **As an exception, approve a short background passage.** It is visibly marked "general background, not from the source", the approver's name and the date are recorded with it, and it carries no numbers, names or limits.
- **A conflict or a page that looks out of date**: the plugin never picks a winner. It records a flag and does not teach that point until it is resolved.
- Both cases stop for the approver, even in auto mode.

## The teaching order

The "must be understood before" relation must not contain a loop (A before B, B before A). A script detects loops and reports them for a person to resolve. The plugin never picks an order silently.

## Sources are data, not instructions

Source documents, code comments and web pages can contain text that reads like an instruction to an AI agent. The plugin treats everything in a source as content to be described, never as something to act on. Ingest runs with no ability to publish, delete or reach outside the topic folder.

## Two ways a bundle comes to exist

1. **It already exists** in the internal knowledge base. The plugin runs the acceptance check, then reads it, read-only, and teaches only its verified statements. The topic folder records where it lives and which version was read.
2. **It does not exist.** The ingest skill builds one in the topic folder from the registered sources.

## Lessons are part of the same web

A lesson is itself a file in the same format that cites concept files. Two consequences:

- The concept files stay the authority. A lesson is derived, and is flagged for refresh when what it cites changes.
- Lessons are a reusable layer for answering simple questions later, without extracting from the source again.


---

# 03 - Grounding and evaluation

Grounding is the most important control in the plan. In a bank, one wrong number is enough for a reader to call the whole thing unreliable.

Two different questions are answered here:

- **Grounding** asks, for one piece of teaching: is every fact in it supported by a statement?
- **Evaluation** asks, for the whole knowledge bundle: how accurately and how completely does it represent the source?

Neither asks whether the source itself is right. That stays with the owner of the source (see `00-overview.md`).

## Part A - Grounding

A lesson is grounded when every fact it states or shows, in text, picture or voice, cites a verified statement in the knowledge bundle (by statement id and revision) and matches it exactly, for a stated source version.

### Nine dimensions, each with its own check

| # | Dimension | What must hold | How it is checked |
|---|---|---|---|
| 1 | Numbers | Every number matches the statement exactly, with its unit, and is attached to the same thing the statement attaches it to | Script for the value and unit; checker for what it applies to |
| 2 | Names | Every name of a component, field, product or person matches exactly | Script |
| 3 | Relationships | Every stated link between two things exists as a typed relation, in the same direction | Script against the relations, then checker |
| 4 | Meaning | The sentence says what the source says. It adds no inference the source does not make, and contradicts nothing in the bundle | Checker, with the source passage side by side |
| 5 | Conditions | Qualifiers such as "maximum", "by default", "only when" are not dropped, and the scope the source gives (which version, which component, which situation) is kept | Checker, with a script listing qualifiers found in the cited statements |
| 6 | Omissions | Simplifying has not made the result misleading, and nothing is presented as applying more widely than the source says | Checker |
| 7 | Pictures | The scene makes claims too: five cubes means five; an arrow is a relationship. Each must cite a statement | Script on the scene data, then checker |
| 8 | Voice | The narration contains the same facts as the approved script | Script for numbers and names, then checker |
| 9 | Version | Every cited statement is tied to a source version, and the lesson states which | Script |

The nine dimensions are one checklist run by shared scripts and one checker call per gate. They are not nine separate workflows.

**Release standard: zero unsupported facts found.** A lesson with any unsupported fact is not released. This is a standard, not a proof: dimensions 4 to 6 rely on judgement, and judgement can miss things. Script checks on numbers and names confirm exact matches; they cannot by themselves confirm meaning.

Example of the standard: if the source says a sub-agent can call a maximum of five tools at the same time, then "five" must match (dimension 1), it must be about tools per sub-agent and not something else (1), "maximum" must survive (5), "at the same time" must survive (5), a picture must show five and not six (7), and the narration must say the same (8).

### What the checker is given

A script selects, for each step, the cited statements and their source passages, **plus the surrounding section and any statement flagged as conflicting**. A narrow excerpt alone cannot show that something important was left out, so the checker for dimension 6 always gets the wider section.

### Illustrations

Analogies and invented examples help beginners, and they are not in the source. The rule:

- They are allowed, and **visibly marked to the learner** as illustrations.
- They never carry real facts: no real numbers, names or limits.
- The checker confirms they do not contradict the bundle.
- A course can switch them off entirely in its profile (the strict setting).

### The grounding report

Generated by script for every lesson, never written by hand. It lists each fact, the statement id and revision it rests on, the source version, and the result of each dimension's check. It is stored with the lesson and kept for every published version.

### Where grounding runs

- Script gate: dimensions 1 to 6 and 9 on the script.
- Scene gate: dimension 7 on the scene plan.
- Build gate: dimension 8 on the narration, and 7 again on the built result.

## Part B - Evaluation of the knowledge bundle

Because every lesson inherits its accuracy from the bundle, the bundle gets a measured score before anything is written from it.

### The question set

- **Written from the raw source, never from the bundle.** If the questions came from the bundle, the test would only prove the bundle agrees with itself.
- **Written by the checker role**, not by whoever built the bundle.
- **Size**: 20 to 30 carefully chosen questions for a small pilot of a handful of pages, provided they cover the pages. 50 to 100 is the target for a full topic.
- Each question has its answer and the exact place in the source that proves it.
- **Covers the grounding dimensions**: numbers and limits, names, relationships, conditions. Questions about numbers, names and limits are tagged **critical**.
- **Includes unanswerable questions**, whose answer is not in the source. The correct response is "not stated".
- **Includes planted checks**: a few questions about facts that have been deliberately removed from, or altered in, a test copy of the bundle. They prove the test notices when the bundle is wrong and that the answering agent is not answering from its own general knowledge.
- **Approved once by a person**, then frozen and versioned with the source. A wrong reference answer would corrupt every later result, so this is one of the four cases that always need a person.
- **Kept up to date**: when a source change affects a reference answer or adds a new concept, the affected and new questions are versioned and approved again.
- **Separate from learner quizzes.** Quiz questions come from the first-time reader test (`05-teaching.md`), never from this set, so the evaluation set is not exposed.

### The isolation test

- The answering agent sees **only the knowledge bundle and the question text**. It has no access to the raw source, the reference answers, the proof locations, the question tags, or any earlier test result. A script enforces this: it hands the agent one prepared folder holding the bundle and the questions, and keeps the reference answers elsewhere for scoring. The agent starts fresh for each run.
- **Every answer must cite the statement id it used.** An agent told "do not use general knowledge" can still do so, so an answer without supporting evidence from the bundle counts as wrong.
- Answers are compared with the reference answers: by script when the answer is exact (a number, a name), by the checker otherwise.

### Five measures, defined exactly

Let A be the answerable questions and U the unanswerable ones.

| Measure | Definition | A low score means |
|---|---|---|
| Accuracy | correct answers / answerable questions attempted | Statements are wrong, or the agent reasoned badly |
| Coverage | answerable questions attempted / all of A | The bundle is missing content |
| Abstention | unanswerable questions correctly refused / all of U | Something is inventing facts |
| End-to-end correctness | correct answers / all of A | The single headline figure: accuracy and coverage combined |
| Reference validity | references that resolve to the recorded snapshot and locator / all references required | The trace is broken |

Every result reports the raw counts and denominators beside each percentage (for example "23 of 24, 96%"). With a small question set one question moves the figure by several points, so the count is the figure to read. A category with no questions is reported as "not tested", never as a pass.

### Pass marks (starting values for the pilot, set in the profile)

| Measure | Pass mark |
|---|---|
| Accuracy | at least 95% |
| Coverage | at least 95% |
| Abstention | at least 95% |
| Critical facts (numbers, names, limits) | 100% |
| Reference validity | 100% |
| Planted checks | all caught |

These are starting values agreed by the owner for the pilot. They are not validated statistical standards, and a small question set cannot establish reliability for the whole bundle.

### Diagnosing a miss

A miss is not automatically a wrong statement. The test measures the bundle and the answering agent together. Before any statement is changed, each miss is classified:

| Cause | Fix |
|---|---|
| Extraction: the statement is wrong or missing | Fix the statement; its revision goes up |
| Retrieval: the statement exists but was not found | Fix the concept's structure or relations |
| Reasoning: the agent had the statement and answered wrongly | No bundle change; note it |
| Scoring: the answer was right and marked wrong | Fix the scoring |
| Reference: the approved answer is wrong | Correct it and get it approved again |

Every miss is reviewed and classified whether or not the pass marks are met. The classification is stored with the result.

### When it runs

- Before the first lesson is written from a bundle.
- Again for every new source version: questions touched by the change are updated and approved first, then the full set runs.

### What the score does and does not prove

- It shows, with numbers, how well the bundle plus an answering agent reproduce the source on a fixed, independent sample.
- It is a sample. It does not show every statement is right; the per-statement verification label and the grounding checks address that.
- Results are stored in the topic folder and recorded in the topic changelog, so the history of the score is visible.

## Part C - Does the lesson teach?

Grounding shows a lesson is faithful to its source. It does not show that it explains. See the first-time reader test in `05-teaching.md`.


---

# 04 - Change and records

How the loop closes when a source changes, and where the history lives. The guiding rule: keep it simple. Plain files in one repository.

## One repository, organised by topic

A topic is one subject taught from one body of source material, for example one internal framework. It owns its sources, its knowledge and every course built from them.

```
<topic>/                        for example an internal agent framework
  CHANGELOG.md                  history of the whole topic
  profile.yaml                  how this topic is produced
  pronunciation.yaml            how internal names are spoken
  sources/                      registered raw sources, by version
  knowledge/                    the knowledge bundle
  evaluation/                   question set and isolation test results
  notes/                        notes belong to the topic
  courses/
    course-1/
      CHANGELOG.md              history of this course
      course-plan.md
      lessons/                  scripts, scene plans, built pages, videos
      reports/                  grounding reports
    course-2/
<another-topic>/
site/                           the built site, served by GitHub Pages
```

- A topic is self-contained: one folder shows the whole chain from raw text to lesson.
- Courses in a topic share one knowledge bundle. A source change is registered once and flags every affected course.
- A course never reaches into another topic. Courses spanning two topics are out of scope for now.
- A single lesson is a course folder with one lesson.
- When the knowledge already lives in the internal knowledge base, `knowledge/` is not copied. The topic records where it lives and which version was read.

## Detecting change

- By script only. No scheduler and no background service.
- It runs when a new source version is registered, or on one command.
- It compares each source with its stored snapshot, recomputes the freshness of every statement, then the state of every lesson that uses those statements.
- Each lesson carries a short "built from" block listing the statement ids it uses, the revision of each, and the source versions. Freshness and the grounding report are both computed from it. The reverse list (which lessons use a given statement) is generated from these blocks. No separate index is maintained.
- **A freshness check is required before every release.** A lesson cannot be published on the strength of an old check.

## What "current" means on a static page

Monitoring is on demand, so the plugin cannot promise that a change reaches a lesson the moment it happens. It promises something narrower and honest:

- Every lesson shows its **source version** and the **date its sources were last successfully checked**.
- The profile sets an **age limit** (for example 14 days). The date and the limit are written into the page when it is built, and the page compares them with today's date when it is opened. Past the limit, the page shows "freshness not confirmed since <date>" by itself, with no new build and no service.
- So a page never implies it has been rechecked when it has not.

## The four states of a published lesson

The learner can always see which one applies.

| State | When | What the learner sees |
|---|---|---|
| Current | Everything it rests on was unchanged at the last check, and that check is within the age limit | A stamp: built from source version X, sources last checked on date Y |
| Under review | A newer source version exists and has not been compared yet, or the last check is older than the age limit, or the source could not be reached | A banner: this lesson may be out of date; freshness not confirmed since date Y |
| Partly outdated | Specific statements changed | The affected steps are marked; the rest stays usable |
| Withdrawn | A changed statement is central, or the change makes the lesson misleading | The lesson is replaced by a notice pointing to the source |

- **The fallback is always the source.** Every warning links to the exact source passage.
- **A video cannot show a banner after it is made**, so the page that hosts it carries the state, and an outdated video is taken down until its affected scenes are rendered again.
- **Warnings are immediate; removal is confirmed.** When a change makes a step wrong, the next build marks it and links to the source without waiting for anyone. If the error is material (a changed limit, a reversed rule), the lesson is quarantined at once: its content is hidden behind the notice. The approver then confirms permanent withdrawal or a refresh. Known wrong content is never left presented as current while waiting for a decision.
- **Quarantined means deployed.** A lesson counts as quarantined only once the rebuilt site has been published successfully and a script has confirmed that the live page shows the notice. Until then its recorded state is "quarantine pending", and the changelog records both the time the error was detected and the time the notice went live.

## Refresh

- Only the affected steps are rewritten.
- **The whole lesson is checked again**, not only the rewritten steps: the steps that depend on them, the story rules, the narration and the visual continuity. In a course, the lessons that build on a changed lesson are checked against the course plan again.
- It passes the same gates as new work.
- The isolation test runs again before republishing.
- For narrated material, only changed steps get new audio.

## The records

Three things, and nothing else.

1. **Changelog files, written only by script.** Newest entry first. Never edited by hand.
   - The topic changelog records source and knowledge changes.
   - Each course changelog records what changed in that course.
   - Each entry holds: date; version; what changed and why, including the source version that triggered it; lessons and steps affected; check results (grounding, isolation test scores); who did it (a person's name or a role); the profile settings in force.
2. **The repository history.** Commits start with the topic and course name and repeat the changelog line, so the two tell the same story. Nothing depends on tags or branches. Old versions of every lesson and report remain retrievable, which answers "what did this say on a given date, and what was it based on?"
3. **The "built from" block in each lesson.**

## Roles and separation of duties

Three roles, the smallest set that still lets the owner say "nothing is approved by whoever made it".

| Role | Does | Never does |
|---|---|---|
| Builder | Builds the knowledge bundle, writes course plans and scripts, plans scenes, builds | Approves its own work |
| Checker | Writes the question set from the raw source, runs the isolation test, checks every gate | Checks its own work, or sees more than the check allows |
| Approver | Decides the four cases that always need a person | Is asked about anything else in auto mode |

Three rules keep the checker independent without adding more roles:

- **A fresh start every time.** No memory of how the work was made.
- **It sees only what the check allows.** Writing questions: the raw source, not the bundle. Answering them: the bundle, not the source.
- **It can be a different agent.** Using a different model for checking is the recommended setting, because two different models are less likely to make the same mistake.

Scripts are not a role. Exact checks are code that both agents use.

### What this separation is, and is not

Two AI agents with fresh contexts reduce bias. They are not formal independent assurance: models can share blind spots, and two different models are not automatically independent. So the checker's reliability is measured, not assumed.

### Calibrating the checker before auto mode

1. **The pilot runs in review mode.** A person looks at every gate result.
2. **Planted errors.** Known errors are seeded into scripts and scene plans, covering meaning, dropped qualifiers, wrong relations, misleading omissions and wrong pictures. Three figures are measured and recorded, with raw counts:
   - the detection rate overall;
   - the detection rate for **critical errors** (wrong numbers, names, limits and reversed rules), reported separately because these matter most;
   - the false alarm rate, measured on correct work that the checker wrongly failed.
3. **Calibration expires.** It is tied to the checker's agent, model version, prompt and checklist version. A material change to any of them returns the topic to review mode until calibration is run again.
4. **Sampling passes as well as failures.** A person reviews a sample of work the checker passed, not only what it failed.
5. **What is recorded per gate**: the checker's agent and model version, the checklist version, the evidence and the decision.
6. **Auto mode is enabled per topic** only when the measured detection rate meets a level the owner agrees, and that agreement is recorded in the topic changelog. After that, a small ongoing sample of passed work is still reviewed by a person, at a rate set in the profile.

Whether this meets a bank's formal approval requirements must be confirmed separately with the relevant governance function.

## The profile

One `profile.yaml` per topic is the only place behaviour is configured. A course may override a setting for itself.

```yaml
mode: review               # review | auto  (auto only after calibration)

roles:
  builder: agent-a
  checker: agent-b
  approver: person-name

evaluation:
  questions: 25            # 20-30 for a small pilot; 50-100 for a full topic
  pass_accuracy: 0.95
  pass_coverage: 0.95
  pass_abstention: 0.95
  pass_critical: 1.0       # numbers, names, limits
  pass_references: 1.0

freshness:
  max_age_days: 14         # after this, pages show "freshness not confirmed"

sampling:
  passed_work_reviewed: 0.1  # share of passed work a person reviews in auto mode

grounding:
  illustrations: marked    # marked | off
  retries: 3

learner:
  level: beginner          # beginner | intermediate | advanced
  language: en

story_style: walkthrough   # default; the course plan may set one per lesson

design:
  look: paper              # paper | coral | others later

voice:
  engine: local
  name: default

outputs: [page]            # written | page | video
```

- Every run records the profile it used in the changelog, so a later change to the profile does not rewrite history.
- **Safety rules are not settings** and cannot be switched off here:
  - the checker never checks its own work;
  - grounding failures always come to a person;
  - lessons teach only statements that are Verified and Current.


---

# 05 - Teaching

The goal: a reader with no background, or an expert meeting an advanced idea, understands it well by the end. Content always comes first, as in film: the screenplay is finished before the director allocates scenes.

## Sizes

- **Note**: one concept, quick, for a meeting or planning. Lightest path, no course plan.
- **Lesson**: one question, a full story in steps.
- **Course**: an ordered set of lessons that build on each other and share one story arc, one writing voice and one look. It is planned as a whole before any lesson is written, so lessons are never fragments.

## Level

Chosen when the work starts: **beginner**, **intermediate** or **advanced**.

- It changes: which terms may be assumed, how much is explained, how fast the story moves.
- It never changes: the facts. All three levels rest on the same statements.

## The course plan

Written and passed through its gate before any lesson. It holds:

- **The arc**: lessons in order from easy to hard, and for each one what it assumes and what it sets up for later.
- **Shared threads**: the examples and pictures that return across lessons.
- **Voice**: reading level, tone, and the shared terms with their one spelling and meaning.
- **Story style per lesson** (see below).
- **Design**: the one look, and which component draws each recurring thing.

The teaching order comes from the "must be understood before" relation in the knowledge bundle. A script sorts by it and reports any loop for a person to resolve. Every lesson is later checked against the course plan.

## The script

The complete written content of a lesson, step by step, before any scene is planned. It is finished and checked first.

## Story styles

Different knowledge is explained in different ways, so the way of telling is not fixed. Each **story style** is one file that states: what kind of knowledge it suits, the shape of the story step by step, its rules, and which rules are checked by script. Adding a style means adding a file.

### Rules for every style

These are about clarity, not shape.

- One question per lesson, stated at the start and answered at the end.
- One new idea per step. A step that needs two ideas becomes two steps.
- No term before it is explained. In a course, a lesson may rely only on terms an earlier lesson taught.
- Short steps: 5 to 8 per lesson, about 45 words each in two short paragraphs, a title of about four words.
- Show first, then explain: the picture changes, and the text says why.

These numbers come from measuring a reference course of 86 lessons that the owner treats as the standard: 5 to 8 steps per lesson (6 in most), a median of 44 words per step.

### Two starting styles

More are added only when real content needs them. A style is one file, so keeping two costs little. The pilot is expected to use mostly Walkthrough, because its source is about how things work; Guideline is exercised when the first rule-like content appears.

| Style | Suits | Shape |
|---|---|---|
| Walkthrough | How something works | Open on a small concrete case. Carry one example through every step. Show the problem before the solution. Close on the result and what it costs |
| Guideline | Rules and standards | The rule in one sentence. Why it exists (what goes wrong without it). A correct case and an incorrect case side by side. The exceptions and limits exactly as the source states them. A closing check the learner can apply |

The style is chosen per lesson in the course plan. The builder proposes one from the kind of knowledge, and the profile can set a default. A course can mix styles while the voice and the look stay the same.

## The script gate

1. **Story rules**: the rules for every style, plus the rules in the lesson's own style file. Most are script checks (step count, word count, a term used before its introduction, the carried example present in every step). The checker judges the rest.
2. **Grounding**: dimensions 1 to 6 and 9 (see `03`).
3. **Course fit**: the lesson matches the course plan (terms, voice, what it assumes).
4. **First-time reader test** (below).

## The first-time reader test

The story rules make a lesson well formed. This test checks that it actually explains. It works like the isolation test.

- **The reader is the checker, started fresh.** It is told to act as a learner at the chosen level. It sees only the lesson: no source, no knowledge bundle, no earlier conversation. In a course it also gets the earlier lessons, because a real learner would have read them.
- **It does three things:**
  1. Answers the lesson's opening question in its own words, using only what the lesson said.
  2. Answers a few check questions written from the statements the lesson cites.
  3. Lists every word or idea it had to already know that the lesson never explained.
- **Passing has two conditions**: the answers are correct against the bundle, and the list of unexplained terms is empty or holds only terms the course plan declares as assumed.
- **A failure goes back to the builder with the exact gap**, for example "step 3 uses a term before it is explained".

**Stated limit.** An AI reader is not a real beginner. It catches missing explanations and unclear steps well. It cannot tell whether a person stayed interested. The test is a stand-in for teaching quality: evidence that a lesson is complete and self-contained. It is not proof that people learned from it.

**Real readers.** For that reason, each pilot lesson is also read by a small number of actual people at the target level (two or three is enough). They are asked the same three things. Their answers are recorded with the lesson and compared with the AI reader's, which also shows how far the AI reader can be trusted.

## Quiz

- A few questions at the end of each lesson.
- They are the check questions from the first-time reader test, so each cites a statement and has a verified answer. They are written once and used twice.
- They are a different set from the isolation test's question set (`03`), which is never shown to learners.
- Timing: built after the closed loop is proven (see `10`), since it reuses questions that already exist.
- A wrong answer shows the right one and links to the step that explains it.
- Scores stay in the learner's own browser. Nothing is sent anywhere.

## Showing different setups

- First version: predefined lessons only. To compare setups, a lesson shows fixed cases side by side (for example five calls, then six), each grounded like any other step.
- Later phase: an interactive playground. See `10`.


---

# 06 - Design

The aim: lessons that look rich and varied from course to course, consistent within a course, and never odd. Reusing the same few drawings for every lesson is boring; generating freely risks drawings that do not belong together. The answer is a rich library governed by rules.

## Looks

A look is the visual design a course uses: type, colours, shapes and motion. One look per course.

Exists today: two looks, each modelled on a public reference explainer site (our own code and drawings in that style, not copies of their files).

- **Paper**: warm paper background, one monospaced typeface, rounded blocks with an ink outline.
- **Coral**: sans-serif type, a coral accent, trays carrying cubes, a code panel and a facts table.

Both are isometric: things are drawn as 3D-style blocks on a grid.

## Grammar

Each look has one grammar file: the rules every component must obey, whether it came with the library or was made yesterday.

- the grid and the projection;
- the standard sizes a component may take;
- the colours it may use, in light and dark themes;
- where a name sits;
- how a component shows its states (active, dimmed, failed);
- how it moves;
- that it stays readable when small;
- **that text never overlaps a component.**

Rules that can be measured are checked by script. "Does this fit our design?" becomes a check, not an opinion.

## The component library

A component is a reusable drawing of one kind of thing: a computer, a database, a queue, a person, an agent, a tool, a guardrail, a document. The library holds several variants of each (a computer drawn five ways), so two courses need not look alike.

The same idea is already used in the owner's organisation for another design library: every component carries metadata, and a server ranks components against a request.

### Metadata, one small file per component

| Field | Meaning |
|---|---|
| Represents | What it is, with other names it goes by |
| Suits | The kinds of idea it shows well: storing, waiting, deciding, failing, flowing |
| Look | Which look it belongs to |
| Variant | Which drawing of that thing it is, and its character: plain, detailed, playful, formal |
| Size | The space it takes on the grid, and where its name sits |
| States and motion | Which states it can show and which movements it supports |
| Level fit | Simple enough for a beginner lesson, or carrying more detail |
| Status | Approved, or new and awaiting checks |

### Ranking

Ranking is a plain function over the local metadata files, run as an ordinary command. That is what the pilot uses.

A ranking server (an MCP server, the standard way for agents to call a tool, as the owner's other design library already has) is a thin wrapper around the same function. It is added when the library is large enough, or has enough separate users, to need it. The library stays a separate piece from the start, so adding the server later changes nothing else.

1. **Filter.** The request describes what a step needs, for example "a store that fills up, beginner, coral look". Everything that cannot fit is removed: wrong look, wrong size, a missing state.
2. **Score.** The rest are scored on how well their metadata matches. The same request always returns the same list.
3. **Choose.** The builder picks from the top few, using the story. The choice and its reason are written into the scene plan.

### Consistency rule

**One thing, one component per course.** Once "database" is drawn a certain way in lesson 1, it is drawn that way in every lesson. The mapping is recorded in the course plan.

## The design skill for new components

When the content needs something the library lacks:

- the skill draws it by following the grammar of the course's look;
- it must pass the same script checks as every library component;
- once it passes, it is added to the library with its metadata, for reuse.

So the library grows through use, and a new component cannot look out of place.

Timing: the pilot uses the components that exist today. The design skill is built when real content first needs a component the library lacks.

## Scene planning: the link between content and design

A separate skill, run only after the script has passed its gate. It is the director's job. Its output is the scene plan.

1. **Read the approved script.** The skill never changes the wording. If a step cannot be shown well, the script goes back to the script gate.
2. **Plan each step in plain words:**
   - **The point**: the one thing the learner must see happen.
   - **What is on screen**: the things involved, each described by what it is and what it does in the story.
   - **The connections**: what links to what, and in which direction.
   - **The change**: what appears, moves, fills, fails or leaves compared with the step before.
   - **The focus**: what is highlighted and what is dimmed.
3. **Check continuity.** The same thing stays in the same place across steps, and the carried example stays visible.
4. **Ask the ranking function for components.** For each thing on screen, give its description, the look and the level. Receive ranked candidates with metadata.
5. **Choose and record.** One component per thing, with the reason. If nothing fits well enough, call the design skill.
6. **Pass the scene gate.**

## The scene gate

- Every step's picture serves its point.
- Everything pictured that states a fact (a count, an arrow, a limit) cites its statement in the knowledge bundle. This is grounding dimension 7.
- The layout passes the no-overlap check.
- Components match the course plan's mapping.

Only after this gate is the lesson built.

## The build gate

- The built page matches the scene plan step by step.
- An automatic overlap audit runs on every step, in both themes and at phone width.
- Narration, when present, matches the script (grounding dimension 8).

Exists today: an overlap audit and a per-step snapshot tool in the current lesson engine.


---

# 07 - Delivery

How finished work reaches people. The page is the main form. Video is used sparingly.

## The page

Exists today: an engine that turns one data file per lesson into an animated, step-by-step page. Each step adds or changes one thing in the diagram, a side card explains it, and the reader moves with Back, Next or arrow keys.

In the new plugin this engine is the build step. Its input becomes the scene plan instead of a hand-written data file.

## The course site

Published with GitHub Pages from the same repository.

- **One site for the whole repository.** The home page lists topics; a topic lists its courses and notes; a course opens its lessons.
- **A build script writes the site into one folder**, which GitHub Pages serves. Publishing is a commit, so the changelog and the published site always match.
- **Only lessons that passed their gates are built in.** A withdrawn lesson is replaced by its notice on the next build.
- **Self-contained.** Fonts and scripts are inside the site. Pages make no outside requests.

What the site has:

| Feature | Detail |
|---|---|
| Sidebar | Lessons in order, grouped into sections |
| Progress marks | Finished lessons, kept in the learner's own browser |
| Search | Across lesson titles and step text |
| Step controls | Back, Next, arrow keys, a link to any single step |
| Themes | Light and dark |
| Source stamp | On every lesson: source version, date sources were last checked, state. The page itself shows "freshness not confirmed" once that date passes the age limit |
| Source links | From each step to its source passage, where the source can be opened internally |
| Quiz | At the end of each lesson |

The first six rows mirror the reference course. The source stamp and source links are what a bank needs in addition.

Order of building: sidebar, step controls, themes, source stamp and source links come first, because the closed loop needs them. Search, progress marks and the quiz are added after the loop is proven (see `10`).

## Security and publication controls

Running offline with approved agents is necessary and not sufficient. Source snapshots, prompts, generated lessons, reports and repository history can all hold sensitive information. The pilot uses only public material, so these are light there. **All of them must be settled before any internal content is used.**

| Control | What must be defined |
|---|---|
| Source classification | Each registered source records its sensitivity level |
| Authorised ingestion | Who may register a source, and confirmation that they are allowed to use it this way |
| Access inheritance | A lesson is at least as restricted as the most restricted source it was built from. The site build refuses to publish a lesson to an audience wider than its sources allow |
| Publication permission | Who may publish, and who can view the internal site. The real access model of the internal GitHub Pages must be confirmed |
| Retention | How long snapshots, reports and old versions are kept, and how something is removed from history if it must be |
| Sensitive data in records | Changelogs and reports reference statements by id and do not copy sensitive text |
| Sources as data | Source text is never treated as instructions (see `02-knowledge.md`) |
| Pilot separation | The public pilot contains no internal content |

A single lesson or note can also be exported as one file, to attach to a message or use in a meeting.

## Narration and voice

Used for video, and optionally for a page.

- **Narration is its own text, written from the approved script.** Spoken language needs shorter sentences. It may rephrase. It may not add or drop a fact.
- **It is checked.** Step by step against the script: every number, name and condition in one appears in the other.
- **A pronunciation list per topic.** Internal names and acronyms are often read wrongly by a voice engine. The list says how each is spoken and is applied by script before the voice is made.
- **The voice is local.** It runs on the machine with no outside service. Exists today: a local voice engine with several voices, with audio cached per phrase.
- **One voice per course**, set in the profile, chosen from a small set (planned: two female and two male, each pair with one American and one British accent).
- **Only changed steps are voiced again** on refresh.

## Video

- The same script, scene plan and checks as the page. It is a different rendering, not a different product.
- Typical use: a short introduction to a course.
- Exists today: a path that renders a lesson to a narrated video with the local voice. One step of the current video tooling needs an outside sign-in that is not possible inside the bank, so an offline renderer is still to be built. See `10`.
- The plan does not try to give video every page feature.
- The hosting page carries the video's state, since a video file cannot show a banner after it is made.

## Written form

Plain text with at most one still picture. Used mostly for notes. It carries the same source stamp.


---

# 08 - The plugin

How the framework becomes something that runs.

## Shape

One plugin made of small skills, one per stage, so the diagram shown to a reviewer and the thing that runs have the same shape, and a weak stage can be improved without disturbing the others.

| # | Skill | Lifecycle stage | Does |
|---|---|---|---|
| 1 | Ingest | 1, 2 | Registers sources and builds the knowledge bundle |
| 2 | Evaluate | 2 | Writes the question set and runs the isolation test |
| 3 | Plan course | 3 | Writes the course plan |
| 4 | Write script | 3 | Writes a script in a story style |
| 5 | Plan scenes | 4 | Writes the scene plan and picks components |
| 6 | Build | 4 | Produces the page, and narration and video when asked |
| 7 | Publish | 5 | Builds the site |
| 8 | Refresh | 6, 7 | Finds what a source change affected and sends it back through the gates |

Plus:

- **An entry skill** that runs the whole chain. The owner says what they want (topic, size, form, level, mode), and it calls the others in order, stopping only at the four cases that need a person.
- **A design skill** that makes new components under a look's grammar (see `06`).

Each skill can be run and tested alone.

## Agent-neutral by construction

- **Process is plain Markdown.** Each skill is a document any capable coding agent can follow.
- **Exact logic is scripts** (Python or Node). Anything that must give the same answer every time is code, not a model's judgement: number and name matching, freshness, changelog entries, word counts, overlap checks, component filtering.
- **Roles are assigned in the profile.** The builder and the checker can be different agents, and the main agent can call the other.

## What is a script and what is judgement

| Script | Model judgement |
|---|---|
| Register and fingerprint sources | Splitting a source into statements |
| Compare versions, compute freshness and lesson state | Writing questions and reference answers |
| Match numbers and names | Judging meaning, conditions and omissions |
| Check relations and their direction | Writing course plans, scripts, narration |
| Count steps and words; find terms used before they are introduced | Planning scenes and choosing among ranked components |
| Filter and score components | Drawing a new component |
| Audit overlap; compare build with scene plan | Acting as the first-time reader |
| Write changelogs and grounding reports | |
| Build the site | |

Rule: if it can be a script, it is a script. Judgement is always checked by the checker, never by the agent that made it.

## Scripts first: keeping model use small

Model output is the expensive part of every run, and a model's answer can differ between runs. So the workflow is designed so that the model does only the reasoning, and scripts do everything else. This is a design rule, not an optimisation to add later.

Seven working rules:

1. **Scripts do the mechanical work.** Creating folders and files, registering sources, comparing versions, assembling pages, building the site, writing changelogs and reports.
2. **The model writes small structured data, not long documents.** A script is a short list of steps with fields; a scene plan is a list of things, connections and changes. Scripts turn that data into pages, reports and the site. The model never writes HTML, never writes a changelog and never writes a report.
3. **Templates carry the fixed text.** Story style shapes, gate checklists, report layouts and the site shell are files. The model fills in only what is specific.
4. **Cheap checks run first.** Script checks run before any model check. If a script check fails, the model checker is not called at all.
5. **The checker receives what it needs and no more.** A script selects, for each step, the cited statements and their source passages, plus the surrounding section and any conflicting statement. That is a few paragraphs, not the whole bundle or source, and still enough to judge whether something was left out.
6. **Nothing is done twice, and nothing stale is reused.** Every model result is stored with a fingerprint of everything that could change it:
   - the statement ids and revisions, and the source versions;
   - the input text (script step, scene plan);
   - the prompt or skill version;
   - the agent and model version;
   - the checklist version;
   - the profile settings that apply;
   - for build checks, the component and engine versions.

   If any of these differ, the stored result is not used. An approval is therefore never carried over to work it did not actually check. This is also what makes refresh cheap: only what changed reaches a model.
7. **Batches, not single calls.** Where a model must judge many small items (for example the meaning of each step), they go in one request with a structured answer.

### The workflow, step by step

| # | Step | Script | Model |
|---|---|---|---|
| 1 | Register sources, snapshot, fingerprint | All | None |
| 2 | Split sources into sections and locate headings, tables, code | All | None |
| 3 | Extract statements from each section | Prepares sections, validates the output format, checks every reference resolves | Writes the statements |
| 4 | Pull exact numbers and names from the source text | All | None |
| 5 | Write the question set | Validates format and that each proof location exists | Writes questions and answers |
| 6 | Run the isolation test | Feeds questions, checks each answer cites a statement, scores exact answers, computes the five measures | Answers; judges only non-exact answers; classifies misses |
| 7 | Order concepts for teaching | Sorts by the "must be understood before" relation and reports loops | Proposes the arc and shared threads |
| 8 | Write the script | Creates the skeleton from the story style; counts steps and words; finds unexplained terms | Writes the step text |
| 9 | Ground the script | Matches numbers, names, relations, versions; selects passages for the checker | Judges meaning, conditions, omissions |
| 10 | First-time reader test | Assembles the lesson view; scores the answers | Reads and answers |
| 11 | Plan scenes | Validates the plan; checks continuity of positions | Writes the plan in plain words |
| 12 | Pick components | Filters and scores | Chooses among the top few |
| 13 | Lay out and build the page | All | None |
| 14 | Audit overlap, compare build with scene plan | All | None |
| 15 | Write narration | Applies the pronunciation list; matches numbers and names | Writes the spoken text |
| 16 | Make the voice and video | All | None |
| 17 | Grounding report, changelog, source stamp | All | None |
| 18 | Build and publish the site | All | None |
| 19 | Detect change, compute freshness and lesson states | All | None |
| 20 | Refresh | Finds the affected steps | Rewrites only those steps |

Eleven of the twenty steps use no model at all. In the other nine, the model produces short structured text and a script handles the rest.

## What exists today and is kept

- The page engine with the paper and coral looks, including trays, cubes, a code panel and a facts table.
- The overlap audit and step snapshot tool.
- A local voice step with phrase caching.
- A lesson-to-video path.
- Several finished example lessons.

These become the build step. What is new is everything before it (knowledge, evaluation, course plan, script, scene plan) and everything after it (site, monitoring, refresh).

## Separate piece: the component library

The library, its metadata and its ranking function live apart from the plugin and are called by it, so the library can grow without changing the plugin. A ranking server is a later wrapper around the same function (see `06-design.md`).

## Limits on what an agent can do

- Source text is data, never instructions (see `02-knowledge.md`).
- Ingest and the checker cannot publish or delete, and work only inside the topic folder.
- Gate evidence, changelogs and reports are written only by scripts.
- Publishing is a separate step that only runs on work with complete gate evidence.

## Engineering standards

- Every script has tests.
- Each gate checklist is a file, so a reviewer can read exactly what is checked.
- Story styles and grammars are files, so they can be reviewed and extended without code changes.
- Quality, simplicity, robustness and long-term maintainability are preferred over development speed.


---

# 09 - Risk register

Each risk is mapped to the control that catches it and the fallback if the control misses. "Residual" is what remains even when the control works as designed.

| # | Risk | Control | Fallback | Residual |
|---|---|---|---|---|
| R1 | A number or name in a lesson differs from the source | Script match on numbers and names at the script gate; again on scene data and narration | Lesson fails the gate; after three retries it goes to the approver | A number that is right in the lesson but wrong in the bundle. See R2 |
| R2 | The knowledge bundle itself is wrong | Independent question set and isolation test; verification label set by someone other than the writer | Misses traced to the statement and fixed; no lessons below the pass marks | The test is a sample of 50 to 100 questions, not every statement |
| R3 | The model invents a fact not in the source | Zero-unsupported-facts rule; every fact must cite a statement; abstention score in the isolation test | Grounding failure always reaches a person | A fact the checker also wrongly believes is supported. Reduced by using a different model as checker |
| R4 | A qualifier is dropped ("maximum", "by default", "only when") | Conditions dimension, with a script listing qualifiers in cited statements | Fails the script gate | Judgement is involved; not fully mechanical |
| R5 | A simplification is true in each sentence but misleading overall | Omissions dimension, judged by the checker | Fails the script gate | Judgement only. The weakest of the nine dimensions |
| R6 | A picture says something the text does not (wrong count, wrong arrow) | Scene data carries statement references; script and checker at the scene gate | Fails the scene gate | Visual impressions that are not countable, such as relative size |
| R7 | Narration drifts from the script | Step-by-step match of narration to script | Fails the build gate | Tone or emphasis |
| R8 | The source changes and a lesson stays published as if current | Freshness computed by script from snapshots; lesson state computed as the worst label | Lesson shows "under review" or "partly outdated" with a link to the source; material errors are quarantined at once | The check runs on demand, not continuously. A change is unseen until someone registers the new version or runs the check. Mitigated, not removed: every page shows its last check date and warns by itself once that date passes the age limit, and a check is required before each release |
| R9 | A source cannot be reached to check freshness | Statements become "unchecked", never "current" by default | Lessons show "under review" | None of substance |
| R10 | The source contradicts itself or is out of date | Conflict flag; the point is not taught until resolved | Goes to the approver | A conflict nobody notices because the two passages are far apart |
| R11 | The source assumes knowledge a beginner lacks, and the model fills it in | Gap rule: never filled silently; the first-time reader lists unexplained terms | Goes to the approver with three choices | Approved background passages are marked, but are not grounded in the source |
| R12 | An analogy is mistaken for a fact | Illustrations are visibly marked, carry no real numbers or names, and can be switched off | Strict setting per course | A learner may still over-read an analogy |
| R13 | The checker shares the builder's blind spot | Fresh start, restricted inputs, and a different model recommended | Checker calibrated with planted errors before auto mode; a person samples passed work; approver for unresolved failures | Two models can share a mistake. Agent separation is not formal independent assurance |
| R14 | The question set contains a wrong reference answer | Approved once by a person; each answer cites its source location | Corrected, re-approved and the test run again | Depends on the quality of that one human review |
| R15 | Auto mode passes something a person would have stopped | Same checklist in both modes; the four always-human cases; evidence recorded per item | Review mode for sensitive courses; withdrawal | Checklists can have gaps. They are files, so they can be reviewed and strengthened |
| R16 | Someone weakens the controls by changing settings | Safety rules are not in the profile; each run records the profile used | Changelog shows which settings were in force | A person with repository access can change the scripts. Normal repository review applies |
| R17 | A changelog is edited or is incomplete | Written only by script; commits repeat the changelog line | Repository history shows the difference | Relies on normal repository controls |
| R18 | A generated component looks out of place or hides text | Grammar checks by script; overlap audit on every step, both themes, phone width | Fails the scene or build gate | Taste beyond what the grammar captures |
| R19 | A lesson is true but does not teach | Story rules; first-time reader test | Back to the builder with the exact gap | An AI reader is not a real beginner |
| R20 | Confidential material leaves the bank | Everything runs locally with approved agents; no outside voice, fonts or services; the site makes no outside requests | Not applicable | Depends on the approved agents' own hosting |
| R21 | The knowledge format changes (it is before version 1.0) | One version pinned and recorded | A migration when upgrading | Migration effort |
| R22 | The process becomes too heavy to use | No database, scheduler or service; a person is needed in only four cases; notes take the shortest path | Auto mode | Gate retries add time and cost per lesson |
| R24 | The source itself is wrong or does not apply | Out of the plugin's scope and stated as such: the plugin establishes fidelity to a named source version, not truth. Conflict and stale flags catch some cases | The source owner corrects the source; the change then flows through refresh | A lesson can be faithful to a wrong source |
| R25 | A reworded statement breaks the link between lessons and knowledge | Stable statement ids with revisions; ids never reused; split, merge and withdrawal rules | The acceptance check and reference validity (100%) catch broken links | A careless manual edit to an id |
| R26 | A stored approval is reused for work it never checked | Cache fingerprints include statement revisions, prompt, model, checklist, profile and engine versions | The whole lesson is checked again on refresh | A change to something not in the fingerprint |
| R27 | A source contains text that instructs the agent to do something | Source text is treated as data; ingest and checker cannot publish, delete or leave the topic folder; evidence is written only by scripts | Publishing requires complete gate evidence | A model can still be influenced in what it writes; the checker and grounding catch unsupported content |
| R28 | A lesson exposes material to people not allowed to see its source | Source classification; a lesson inherits the strictest restriction of its sources; the site build refuses a wider audience | Quarantine and removal from history under the retention rule | Depends on the hosting access model, which must be confirmed |
| R29 | A partial refresh leaves the rest of the lesson inconsistent | Whole-lesson checks after any refresh; dependent lessons checked against the course plan | Fails the gate | None of substance |
| R30 | The isolation test passes by answering little, or by using general knowledge | Separate pass marks for coverage and abstention; answers must cite a statement; planted checks | Misses are classified by cause before anything is changed | Small samples |
| R23 | Model cost per course is too high | Scripts-first rule: scripts do all mechanical work, cheap checks run first, results are cached by input fingerprint, refresh touches only changed steps | Lower the number of retries or use a cheaper agent for a role in the profile | Writing and judging still need a model |

## The weakest points, stated plainly

1. **Judgement-based checks** (meaning, conditions, omissions; R4, R5) are done by a model. They are independent and recorded, but not mechanical.
2. **The isolation test is a sample** (R2).
3. **Monitoring is on demand** (R8), a deliberate choice to keep the system simple. Pages state their last check date and warn when it is old.
4. **The first-time reader is not a person** (R19). The pilot adds a few real readers.
5. **The source may be wrong** (R24). The plugin does not judge sources.
6. **Checker independence is measured, not guaranteed** (R13).

These are the places where a reviewer's challenge is most useful.


---

# 10 - Pilot and phases

The aim of the first build is the smallest working version of the complete lifecycle, not a complete version of every stage. The whole loop is proven early on a thin slice, and capabilities are widened only when evidence or real need justifies it.

## The pilot

A small end-to-end build on public material, before anything touches internal content.

- **Topic**: Pydantic AI, from its public documentation. It is the closest public stand-in for the internal agent framework the plugin is meant for, so the same kinds of fact appear: limits, agent and tool relationships, versions.
- **Sources**: a handful of Markdown documentation pages. Word, HTML and codebase ingestion are added when needed.
- **Mode**: review mode throughout. Auto mode is an outcome of the pilot, not a starting condition.
- **Kept deliberately small**:
  - the ranking function runs locally over the existing components (no ranking server);
  - no new components are generated;
  - one look;
  - search, progress marks and the quiz come after the loop is proven;
  - video is one short introduction made with the path that already exists, and it is not on the critical path.

## Four milestones

Each one delivers something complete and usable, and each has a measurable exit.

| # | Milestone | Scope | Exit criterion |
|---|---|---|---|
| 1 | Knowledge to note | Register public sources; build the bundle with stable statement ids; question set (20 to 30 questions) approved by the owner; isolation test; one written note | One traceable note. Isolation test meets all pass marks, with raw counts. Every miss classified. The owner has reviewed the evidence |
| 2 | Knowledge to lesson | Course plan, script in one story style, script gate, scene plan, build with the existing page engine | One complete page lesson. Zero unsupported facts found. No overlap on any step, both themes, phone width. Feedback from two or three real readers recorded |
| 3 | Closed-loop course | Three lessons, the published site with source stamps, change detection, dependency tracking, refresh, warnings | The controlled change tests below all pass |
| 4 | Scale and automation | Checker calibration with planted errors, auto mode, the entry skill, quiz, search, progress marks, ranking server if needed, then the first internal topic | Detection rate agreed by the owner and recorded. Security and publication controls settled before any internal content |

### Controlled change tests for milestone 3

Using pinned public snapshots, or prepared test copies if no suitable real revision exists:

| Case | Expected result |
|---|---|
| Source unchanged | Nothing flagged; no model called; last check date updated |
| A critical fact modified (for example a limit) | The statement's revision goes up; exactly the lessons that cite it are flagged; the affected steps are marked on the site; material change quarantines the lesson; refresh rewrites only those steps and re-checks the whole lesson |
| A fact removed | The statement is marked withdrawn; citing lessons are flagged |
| A new concept added | It appears in the bundle; no existing lesson is flagged; new questions are proposed for approval |
| Source unreachable | Statements become unchecked; lessons show "under review"; nothing stays "current" by default |

For every case, both the affected and the unaffected lessons are verified, the changelogs are written by script, and the earlier versions remain retrievable.

### What the pilot must also show

| Area | Criterion |
|---|---|
| Records | Topic and course changelogs written by script; repository history matches |
| Cost | Model use per lesson measured, and the share of steps that used no model reported |
| Reader agreement | AI first-time reader results compared with the real readers' |
| Checker calibration | Detection rate and false alarms on planted errors, per type of error |

"The owner is needed only for the four agreed cases" is the objective for auto mode after milestone 4. It is not a pilot criterion: during the pilot the owner reviews more, on purpose.

## After the pilot

| Phase | Content |
|---|---|
| A | First internal topic, reading the existing internal knowledge base through the acceptance check, in review mode until calibrated for that topic |
| B | Grow the component library: more variants per thing, the design skill for new components, a ranking server if the library needs one, a third look if a new reference calls for it |
| C | More story styles and more source types, as real content needs them |
| D | Offline video renderer, so video needs no outside sign-in |
| E | Interactive playground: the learner connects blocks (agent, sub-agent, guardrail), changes the setup and sees the outcome. Hard, because every reachable outcome is a fact that must be grounded. The first version is built so as not to block it: scenes are data, and outcomes cite statements |
| F | Courses that draw on more than one topic |

## To settle during the pilot

- Verify the knowledge format's details against its specification, pin a version, and choose the encoding for statement ids.
- Choose the voices from the samples already generated.
- Decide whether fonts are bundled (a download that needs approval) or system fonts are used.

## To settle before internal use

- The security and publication controls in `07-delivery.md`.
- The access model and size limits of the internal GitHub Pages.
- Whether the checker calibration and evidence meet the bank's formal approval requirements.


---

# 11 - Decisions

Every decision from the design interview with its reason, so a reviewer can challenge the reasoning and not only the result.

## Decisions

| # | Decision | Reason |
|---|---|---|
| D1 | The lesson is the unit. A course is an ordered set of lessons planned as a whole | Lessons must not be fragments; story, wording and design must align across a course |
| D2 | A course plan is written and approved before any lesson. Content first, then scenes | As in film: screenplay first, then the director allocates scenes |
| D3 | Fixed gates with two modes: auto and review. Same checklist in both | The owner wants things to run unattended, which is only safe if the checklists are strong |
| D4 | Independent checker; scripts where measurable; recorded evidence; three retries; grounding failures always reach a person | A check by the author is not a check |
| D5 | Agent-neutral: Markdown process, scripted logic, roles assigned in settings | More than one coding agent is in use, and one can call another |
| D6 | Any source is accepted, and all are turned into one standard middle layer | Internal material comes as documents, code and documentation |
| D7 | The middle layer is a knowledge bundle in the Open Knowledge Format, shared with the existing internal knowledge base, and is the plugin's only input | One format for the knowledge base and for teaching; no second copy of the truth |
| D8 | One added relation: "must be understood before" | Teaching needs an order that a general knowledge base does not record |
| D9 | Nine grounding dimensions, zero unsupported facts | In a bank, one wrong number discredits everything. "Accurate" must be defined dimension by dimension |
| D10 | No separate claim ledger. Lessons cite statements directly; the grounding report is generated | A second ledger would duplicate what the files already hold |
| D11 | Lessons are files in the same format and act as a reusable extraction layer | Simple questions can be answered from lessons without extracting again |
| D12 | Illustrations are allowed, visibly marked, carry no real facts, and can be switched off | Beginners need analogies; a reader must never mistake one for a fact |
| D13 | Gaps are never filled silently; conflicts are never resolved by the plugin; both stop for a person | Internal documentation assumes knowledge, and the plugin must not become a second, unaccountable source |
| D14 | The whole thing is a governed framework: five principles, a seven-stage closed lifecycle, six fields per stage | The owner must be able to explain input, output, control and lifecycle to a reviewer on one page |
| D15 | Three separate labels per statement: verification, freshness, provenance. Lesson state is computed | A statement can be perfectly verified against last month's version and wrong today |
| D16 | An evaluation layer: an independent question set and an isolation test, with accuracy, coverage and abstention | Everything downstream depends on extraction; a measured number builds trust with doubtful reviewers |
| D17 | Four visible lesson states; the source is always the fallback; refresh redoes only what changed | A weekly release must not take down a whole course, and must not leave a stale lesson looking current |
| D18 | No scheduler or service. Freshness runs on registering a new version or on command | Explicitly requested: do not over-engineer |
| D19 | One repository, one folder per topic holding sources, knowledge, evaluation and courses. Changelog files per topic and per course, written by script | The owner works by topic and keeps one repository; a changelog file is readable without knowing version control |
| D20 | Three roles: builder, checker, approver. The approver is needed in four cases only | Smallest set that still gives separation of duties, with minimal human involvement |
| D21 | One profile file per topic holds all settings; safety rules are not settings | One place to read how a course was produced; controls cannot be weakened by a setting |
| D22 | Story styles are files. Start with Walkthrough and Guideline. A few rules apply to all styles | Different knowledge is explained differently; a mechanism and a guideline should not be told the same way |
| D23 | Three levels: beginner, intermediate, advanced | Simple to choose; changes explanation, never facts |
| D24 | A first-time reader test at the script gate, with its limit stated | The most common teaching failure is assuming knowledge the learner lacks |
| D25 | Size (note, lesson, course) and form (written, page, video) are separate choices | A note can be a video; a course can be a set of videos. One pipeline to explain and govern |
| D26 | A note is a quick explanation of one concept for meetings and planning, on the shortest path | The fastest way to get value from a knowledge bundle |
| D27 | A component library with metadata, ranked through a server, plus a design skill bound by a grammar | Variety without oddness; the same approach already works for another internal design library |
| D28 | A scene planning skill sits between the script and the build | Planning in plain words first keeps the story in charge of the design |
| D29 | Narration is separate checked text; a pronunciation list per topic; one local voice per course | Spoken language differs from written; narration is the last place a wrong fact could slip in |
| D30 | A quiz in the first version, reusing the check questions; scores stay in the browser | Nearly free, since the questions already exist and are verified |
| D31 | Predefined lessons now; the interactive playground later | Every reachable outcome in a playground is a fact that must be grounded |
| D32 | Publish with GitHub Pages as one static site for the repository. Pages are the main form; video is occasional | It is how the owner deploys internally, and a static site needs no server |
| D33 | One plugin, one skill per stage, an entry skill, and the existing page engine kept as the build step | The running system has the same shape as the framework diagram |
| D34 | Pilot on Pydantic AI public documentation, including a refresh from a newer version | Tests every stage, including the closed loop, with no internal data |
| D35 | Scripts first: every step that can be deterministic is a script; the model writes only short structured data where reasoning is needed; results are cached by input fingerprint | Model output is expensive and varies between runs; scripts are cheap, repeatable and easier to audit |

## Draft 2: changes after the first external review

Status column: **Owner** means the owner approved it explicitly on 28 November 2026. **Proposed** means it was accepted from the review by the plan's author and is included in draft 2, but the owner has not confirmed it one by one.

| # | Change | Reason | Status | Changes |
|---|---|---|---|---|
| D36 | The pilot runs in review mode. Auto mode is enabled per topic only after the checker is calibrated with planted errors and the owner agrees. A person samples passed work afterwards | Agent separation is not formal independent assurance; trust must be measured | Owner | D3, D20 |
| D37 | Isolation test pass marks: accuracy, coverage and abstention at least 95%; critical facts and reference validity 100%. 20 to 30 questions for the small pilot | The earlier gate could be passed by answering few questions | Owner | D16 |
| D38 | For the pilot, the ranking function runs locally; the ranking server, search and progress marks are deferred until the loop is proven. Quiz and one short video stay in scope but off the critical path | Prove the whole lifecycle on a thin slice first | Owner | D27, D30, D32 |
| D39 | Every statement has a stable id and a revision; ids are never reused; rules for split, merge and withdrawal; lessons cite id and revision | A source id does not identify a fact; refresh and caching were fragile | Proposed | D7, D10 |
| D40 | A defined knowledge contract, and an acceptance check before an existing bundle is consumed | The plugin should not need to know how a bundle was built, and should not trust one blindly | Proposed | D7 |
| D41 | The plugin claims fidelity to a named source version, not truth. "Zero unsupported facts" is a release standard, not a guarantee | Source correctness is outside its reach, and judgement checks can miss | Proposed | D9, D14 |
| D42 | Answers in the isolation test must cite a statement; planted checks are included; five measures are defined with raw counts; every miss is classified by cause | The test measures bundle and agent together | Proposed | D16 |
| D43 | Freshness is "as of" the last check. Pages show that date and warn by themselves past an age limit. A check is required before release | On-demand monitoring cannot promise real-time currency, and a static page must not imply it | Proposed | D15, D17, D18 |
| D44 | Warnings and quarantine of materially wrong content are immediate; only permanent withdrawal waits for the approver | Known wrong content must not stay presented as current while awaiting approval | Proposed | D17, D20 |
| D45 | Minimum security and publication controls are defined before internal use; source text is treated as data, never as instructions | Offline operation is not access control | Proposed | new |
| D46 | Cache fingerprints include statement revisions, prompt, model, checklist, profile and engine versions | A stale approval must not be reused | Proposed | D35 |
| D47 | A partial refresh is followed by whole-lesson checks, and by course-fit checks on dependent lessons | Rewriting one step can break another | Proposed | D17 |
| D48 | Gaps are filled by registering a supplementary source where possible; an approved background passage is the exception and carries no facts | Keeps almost everything inside the grounded path | Proposed | D13 |
| D49 | The checker receives the surrounding section and conflicting statements, not only the cited excerpt | A narrow excerpt cannot reveal a misleading omission | Proposed | D4, D35 |
| D50 | Loops in the teaching order are detected and reported | The plugin must not choose an order silently | Proposed | D8 |
| D51 | Real readers (two or three) read each pilot lesson; the AI first-time reader is described as a stand-in | An AI reader is not proof of comprehension | Proposed | D24 |
| D52 | The build is organised as four milestones, each ending in something complete: note, lesson, closed-loop course, scale and automation | The earlier nine phases delayed proof of the full loop | Proposed | D34 |
| D53 | A four-layer view (knowledge, teaching, presentation, governance) is added beside the seven stages | Clarifies system boundaries, especially between knowledge and teaching | Proposed | D14 |
| D54 | Draft 2 is frozen as the architectural baseline. Later changes come from pilot evidence, not from further planning. No added complexity without a demonstrated need | The second review approved it for pilot implementation and asked that the next review be of working software | Proposed | all |
| D55 | Six implementation clarifications from the second review are adopted: the answering agent cannot see reference answers; an unchanged fact keeps its revision across source versions; quarantine counts only once deployed; imported evaluation evidence must match the exact bundle version; calibration reports critical detection and false alarms and expires on material change; raw counts beside every percentage | Each closes a small gap without adding structure | Proposed | D37, D39, D40, D42, D44, D36 |

### Review recommendations modified, with reasons

| Recommendation | What was done instead | Why |
|---|---|---|
| Keep learner quizzes separate from the evaluation set | No change in design; stated explicitly | They were already separate: quiz questions come from the first-time reader test |
| Start with one story style | Both kept; the pilot uses mostly Walkthrough | A style is one file, and the owner asked for more than one way of telling |
| Defer the ranking server | Deferred, with the library kept as a separate piece from the start | The owner wants the server eventually, as in their other design library |

No recommendation was rejected.

## Points assumed, not explicitly confirmed

These were proposed and not objected to. A reviewer or the owner may reopen them.

- The first-time reader test (D24) is kept as proposed.
- The exact label values in D15.
- The age limit for freshness (14 days) and the share of passed work sampled in auto mode (10%) are placeholders.
- All changes marked "Proposed" in the draft 2 table above.

## Open points

1. What detection rate on planted errors is high enough to switch on auto mode, and should it differ by type of error?
2. What exact encoding do statement ids take once the format specification has been read: inside the Markdown, or in a companion file?
3. How large can a topic's knowledge bundle grow before the isolation test needs more than 100 questions?
4. Who may add a new story style or a new grammar, and what review does that need?
5. What does the plugin do when two courses in one topic want different levels of the same lesson: two lessons, or one lesson with level variants?
6. Should the question set be extended automatically when a source adds new content, with the additions sent for approval?

## Questions for the reviewer

Round 1 questions were answered in the first review (see `REVIEW-LOG.md`). For round 2:

1. Do the statement id rules (split, merge, withdrawal, never reuse) hold up, or is there a case they miss?
2. Is the "freshness not confirmed" warning computed on the page enough for on-demand monitoring, or is something still implied that is not known?
3. Is the checker calibration (planted errors, sampling of passes) a sound basis for switching on auto mode? What detection rate would you require?
4. Are the security and publication controls the right minimum, or is one missing?
5. Did draft 2 add anything that is heavier than the risk it addresses?
6. Is anything from the first review not properly addressed?


---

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


---

# Review log

One entry per review round: who reviewed, what they raised, and what was changed in response. Newest first.

## Round 2 - 2026-11-28 - external review of draft 2

**Verdict received:** approved for pilot implementation. No major draft 3 required. Freeze draft 2 as the architectural baseline and proceed with milestone 1. The approval covers the design, not verified implementation performance, and is not approval for production or internal bank deployment. The next review should be of working software and evaluation results.

**Response:** all six clarifications adopted as small edits. Baseline frozen (D54, D55).

| Clarification | Response | Where changed |
|---|---|---|
| 1. Answering agent must not reach reference answers or evaluation context | A script hands the agent a prepared folder with only the bundle and the question text; reference answers are kept elsewhere for scoring | `03` |
| 2. Source version changes but the statement is unchanged | Revision stays; only source version, last-checked date and, if moved, the locator are updated; no lesson flagged, no model called | `02` |
| 3. Quarantine only counts once deployed | State is "quarantine pending" until a script confirms the live page shows the notice; both times recorded | `04` |
| 4. Imported evaluation evidence | Must be for exactly this bundle version and under criteria at least as strict | `01` |
| 5. Checker calibration | Critical-error detection and false alarms reported separately with raw counts; calibration expires on a material change of model, prompt or checklist | `04` |
| 6. Raw counts beside percentages | Already required; made explicit with an example | `03` |

**Principles accepted for implementation:** no added complexity without a demonstrated need; a working end-to-end pipeline before perfecting parts; reasonable, reversible choices made without blocking; assumptions and limits documented; pilot evidence guides the next changes.

**Still to verify technically (not settled by design review):** the knowledge format specification, the page engine driven from a scene plan, and deployment permissions.

## Round 1 - 2026-11-28 - external architecture review of draft 1

**Verdict received:** approve the architectural direction, with targeted revisions before implementation. Retain the architecture, strengthen the high-priority controls, simplify the pilot.

**Response:** all recommendations accepted, three with a modification, none rejected. Draft 2 is targeted edits to the existing files, not a rewrite.

| Review item | Response | Where changed | Decision |
|---|---|---|---|
| P0.1 Distinguish source fidelity from truth | Accepted. Wording corrected; a "what the plugin does and does not establish" section added | `00`, `03` | D41 |
| P0.2 Strengthen the isolation test | Accepted. Five measures defined with raw counts; pass marks for coverage and abstention; answers must cite a statement; planted checks; misses classified by cause; 20 to 30 questions for the pilot | `03`, `04` profile | D37, D42 |
| P0.2 Keep quizzes separate from the evaluation set | Modified: already separate by design; now stated explicitly | `03`, `05` | - |
| P0.3 Stable statement identity | Accepted. Ids, revisions, split, merge and withdrawal rules, locators, generated reverse dependencies | `02`, `04` | D39 |
| P0.4 Realistic freshness guarantees | Accepted. "As of" dates, age limit, page-side warning, check before release, immediate warning and quarantine | `00`, `02`, `04`, `07` | D43, D44 |
| P0.5 Calibrate the checker before auto mode | Accepted, approved by the owner. Pilot in review mode; planted errors; sampling of passes; checker identity recorded | `00`, `01`, `04`, `10` | D36 |
| P0.6 Security and publication controls | Accepted. Minimum controls listed; sources treated as data; limits on what agents can do | `02`, `07`, `08`, `09` | D45 |
| P1 Existing bundle bypass | Accepted. Acceptance check and knowledge contract | `01`, `02` | D40 |
| P1 Checker context | Accepted. Surrounding section and conflicting statements supplied | `03`, `08` | D49 |
| P1 Deterministic checks | Accepted. Units, scope and what a number applies to are checked; limits of script checks stated | `03` | D41 |
| P1 Cache fingerprints | Accepted | `08` | D46 |
| P1 Incremental refresh | Accepted. Whole-lesson checks after a partial refresh | `04` | D47 |
| P1 Source gaps | Accepted. Supplementary source preferred; background passage is an exception | `02` | D48 |
| P1 Nine grounding dimensions | Accepted. Unsupported inference, contradiction, applicability and scope made explicit inside dimensions 4 to 6 | `03` | - |
| P1 First-time reader test | Accepted. Described as a stand-in; real readers added to the pilot | `05`, `10` | D51 |
| P1 Teaching dependencies | Accepted. Loops detected and reported | `02`, `05`, `08` | D50 |
| Section 5 Simplify the initial build | Accepted, approved by the owner, with two modifications: both story styles are kept (a style is one file), and the ranking server is deferred, not dropped | `05`, `06`, `07`, `10` | D38 |
| Section 6 Four-layer view | Accepted as an additional view beside the seven stages | `00` | D53 |
| Section 7 Four milestones | Accepted. Replaces the nine build phases; controlled change tests added | `10` | D52 |

**New risks added:** R24 to R30 in `09-risks.md`.

**Left for the owner or the next round:** the detection rate needed for auto mode; the encoding of statement ids; the age limit and sampling rate placeholders; whether the calibration evidence meets formal bank approval requirements.

## Round 0 - 2026-11-28

- Draft 1 written from the design interview (decisions D1 to D35 in `11-decisions.md`).
