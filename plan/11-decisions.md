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
