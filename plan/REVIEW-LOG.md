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
