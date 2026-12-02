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
