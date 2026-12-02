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
