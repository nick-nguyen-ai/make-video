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
