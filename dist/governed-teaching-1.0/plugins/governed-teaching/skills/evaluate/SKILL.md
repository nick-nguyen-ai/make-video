---
name: evaluate
description: Measure how faithfully a governed teaching topic's knowledge bundle represents its sources - a fresh checker writes an independent question set from the raw sources, then a closed-book isolation test is answered from the bundle alone and judged on a fixed form, and scripts score accuracy, coverage, abstention, critical facts and planted checks. Use after ingest, after a source change, or when asked to score or re-test a knowledge bundle.
---

# Evaluate: the question set and the isolation test

Read `../../RULES.md` and `../../FIELD-NOTES.md` (notes 7 to 10) first. Run every command from the
workspace folder. `T` is the topic folder, `V` the newest registered source version.

- Inputs: a bundle whose `verify_stage.py ingest T` prints PASS; the source snapshots;
  `T/profile.yaml` (pass marks under `evaluation`); the scope paragraph.
- Outputs: `T/evaluation/questions.json` (checker), `planted.json` (builder), `run/` (script and
  agents), `result.json` and a topic changelog entry (script).
- Gates: `../../checklists/question-set.md`, then `../../checklists/isolation-test.md`.

## Steps

1. **Questions.** Send `prompts/write-questions.md` to a NEW checker. It must not open `T/knowledge`.
   Expect its report: counts per kind and `quote self-check: 0 problems`. Record its tokens from the
   agent tool's report: `python "${CLAUDE_PLUGIN_ROOT}/scripts/forms.py" tokens question-writer T --tokens <n>`
   (add `--model opus` when it was not `sonnet`). Expect `question-writer: agent 1 of the evaluate
   stage, <n> tokens recorded in ...`. Every NEW writer you send (step 3) is recorded the same way; each
   call adds one.
2. **Planted checks.** Write `T/evaluation/planted.json` for the planted ids the writer listed
   (format below). Each `find` text must be in that concept file and in no other concept file (note 10).
3. **Exact rules.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/rules.py" evaluate T`.
   Before step 7 it prints `rules evaluate: FAIL` because `judgments.json` has no entries yet: lines
   starting `judgments.json:` are expected now. Every line starting with a question id or `planted`
   must be gone. Send question failures back to a NEW question writer; fix `planted.json` yourself.
4. **Approval (person, case 1).** Show the approver the questions. When they say yes, run
   `python "${CLAUDE_PLUGIN_ROOT}/scripts/teach.py" log T --title "Question set approved" --line "<n> questions, source version V" --who "<approver name>"`.
   Expect one line, `logged in T/CHANGELOG.md: <date> - Question set approved (...)`; run it once
   (`not logged again` means the entry is already there). Never write `script`, `checker` or `builder`
   as the approver. The set is then frozen for this version.
5. **Prepare.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/teach.py" eval-prepare T`.
   Expect `prepared N questions and K planted checks`. On `question proofs do not resolve`, go to step 1.
6. **Answer.** Send `prompts/answer.md` to a NEW agent for `run/agent/`, then to another NEW agent for
   `run/agent-planted/`. Expect each to report how many it answered and abstained. Record each one's
   tokens: `forms.py tokens answerer T --tokens <n>` for `run/agent/` and
   `forms.py tokens planted-answerer T --tokens <n>` for `run/agent-planted/`.
7. **Judge.** Stage: `python "${CLAUDE_PLUGIN_ROOT}/scripts/forms.py" stage judgments T`. Start a NEW
   checker on the run folder with `prompts/judge.md` (RULES.md, "Starting a checker") and record its
   tokens with the command `stage` prints (`forms.py tokens judgments T --run 1 --tokens <n>`). Then run
   `python "${CLAUDE_PLUGIN_ROOT}/scripts/forms.py" check judgments T`.
   Expect `form judgments <topic>: PASS`. It writes `run/judgments.json`, `run/judgments-planted.json`
   and `run/missing-facts.json`. A miss is a `no`, not a form failure.
8. **Score.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/teach.py" eval-score T --who checker`.
   Expect the last line `Gate: passed`. It exits 0 even on `Gate: FAILED`, so read the line.
9. **Done gate.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/verify_stage.py" evaluate T`.
   Expect `verify_stage evaluate T: PASS`. You are not done until it prints PASS. Its `COST` line
   counts the judge runs and, as `other agent(s)`, the writers and answering agents you recorded; it
   says `other agents: none recorded` when you recorded none. Copy it into your report.

Before a new round, copy `T/evaluation/run/` and `result.json` into `T/evaluation/history/<round>/`.

### Pass marks

Set in `T/profile.yaml` under `evaluation`: accuracy, coverage and abstention at least 0.95, critical
facts 1.0, reference validity 1.0, planted checks all caught. A measure with no questions prints
"not tested" and fails. Report raw counts beside every percentage ("19 of 19").

### `planted.json`

```json
[ {"question_id": "q03", "concept": "usage-limits", "action": "alter", "statement_id": "usage-limits-004",
   "find": "50", "replace": "35", "expected": "35"},
  {"question_id": "q12", "concept": "agent", "action": "remove", "statement_id": "agent-007", "expected": "not stated"} ]
```

`alter` replaces every `find` in that concept file of the planted copy; `remove` drops the statement.
Planted questions are asked only of the second answering agent.

## Fixing a failed isolation test

Fix by the cause on the form, never by editing an answer or a judgement.

| Cause | Fix |
|---|---|
| extraction | Send `run/missing-facts.json` (never the questions) to the builder agent, then skill `ingest` from step 2 |
| retrieval | Check the answering agent read every file; improve the concept's description |
| reasoning | No bundle change. Note it |
| reference | Correct the question, record why in it, and get the set approved again (step 4) |
| scoring | Stage the judgments form again and use a NEW judge |

Then run again from step 5.

## When to stop for a person

- Step 4, always, in both modes (case 1). Also whenever a reference answer is corrected.
- A gap or conflict found while fixing misses (case 2).
- The gate still fails after the two checker rounds of rule 6 (open items in `_review/<topic>-open.md`). In review mode: after step 9 prints PASS.

## Report

The `verify_stage` PASS line and its `COST` line; each measure with raw counts; misses as id:cause; what was fixed;
who approved the question set.
