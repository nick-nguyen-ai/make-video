# Checklist: course plan (skill `plan-course`)

Version 2. Done means `verify_stage.py plan-course <course>` prints PASS.

## Script checks (exact)

| # | Rule | Script |
|---|---|---|
| 1 | `course.json` has title, summary, level, version and lessons; lesson folders are unique, lower-case words joined by hyphens | `rules.py` |
| 2 | `course-plan.md` has the sections: header, question the course answers, arc, shared threads, voice, story style, design, assumed (gaps) | `rules.py` |
| 3 | The arc table has one row per lesson of `course.json`; no long dash | `rules.py` |
| 4 | Form `course-plan`: complete, current, no blocking no | `forms.py check` |
| 5 | A "Course plan gate passed" entry is in the course changelog | `teach.py log`, `verify_stage.py` |

## Form `course-plan`, version 2, 1 run, 1 to fail

You are a CHECKER. You did not write this plan.

How to answer:

1. Read every file in this folder: `course-plan.md`, `course.json`, `knowledge-index.md`,
   `teaching-order.txt` and `story-styles/`. Read nothing else.
2. Open `answer.json`. Set every answer to `yes` or `no`, and write in `quotes` the words each
   question asks you to quote, copied exactly from a file here.
3. For every `no`, add to `problems`: `{"q": "C3", "quote": "<words copied exactly>", "fix": "<what the plan should say>"}`.
4. Do not change the unit's id.

### C1 One question [blocking, once]
- Question: Does the plan state one question the course answers?
- Quote: the question.
- Pass: "How does a program get a reliable answer out of a language model by using a Pydantic AI agent?"
- Fail: a heading followed by a list of topics and no question.

### C2 Arc rows [blocking, once]
- Question: Does every lesson in the arc have a question, what it assumes and what it sets up for later, in the order of `teaching-order.txt`?
- Quote: the row you checked last.
- Pass: "| 2 | How an agent uses a tool | How does an agent get something done that a model cannot do by itself? | Lesson 1: agent, instructions, run, output | The loop ... |"
- Fail: a row whose "Sets up for later" cell is empty, or lesson 2 placed before the concept it needs.

### C3 Assumptions [blocking, once]
- Question: Does each lesson assume only terms the level allows or an earlier lesson teaches?
- Quote: the "Assumes" cell you checked hardest.
- Pass: lesson 3 assumes "Lessons 1 and 2: run, output, tool, retry", all taught earlier.
- Fail: lesson 1 assuming "tool return", which only lesson 2 explains.

### C4 Shared threads [advisory, once]
- Question: Are the examples and pictures that return across lessons named, using the source's own examples where it has them?
- Quote: the thread line.
- Pass: "The dice game (from the documentation's own example) is the carried example of lessons 1 and 2".
- Fail: an invented example while the source has its own.

### C5 Voice [blocking, once]
- Question: Does every shared term have one spelling and one meaning, and is every source word with two meanings handled?
- Quote: the line that lists the terms.
- Pass: "One spelling per term: agent, model (LLM on first use), instructions, run, output, tool ..."
- Fail: "model" for a language model and for a Pydantic data model, with nothing saying how lessons keep them apart (field note 19).

### C6 Story styles [blocking, once]
- Question: Is one style from `story-styles/` named for every lesson?
- Quote: the line naming the styles.
- Pass: "Lessons 1 to 3: walkthrough".
- Fail: no style named, or a style with no file in `story-styles/`.

### C7 Components [blocking, once]
- Question: Does each recurring thing have one component, chosen from the ranked list, with a reason?
- Quote: the row of the thing you checked last.
- Pass: "agent: in the top three for 'the agent: it holds a conversation with the language model'; confused_with language-model says choose agent when the part acts and loops".
- Fail: a component named with no ranking and no reason.

### C8 Gaps for the approver [blocking, once]
- Question: Does every term the lessons need and the sources do not explain have a decision, marked for the approver?
- Quote: the gap row you checked last.
- Pass: "| What Pydantic and a Pydantic model are | Stated as a prerequisite; not explained |", under "These are approver decisions".
- Fail: a gap handled silently in a lesson, with no row in the plan.

## Person (case 2)

Every gap decision is the approver's. In review mode, a person passes this checklist.
