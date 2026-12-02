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
