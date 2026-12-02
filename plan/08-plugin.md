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
