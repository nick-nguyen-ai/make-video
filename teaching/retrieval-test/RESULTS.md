# Metadata test - first run (2026-11-30)

Kit tested: `D:\Project\make-video\lesson-kit` (164 entries: 152 components, 7 connections, 5 packets). `merge.py` reports no rule problems. The kit was not changed; proposed additions live in `metadata-additions.json` here.

## Cases

- 24 from the three existing lessons (`cases-lessons.json`), 50 written by an agent that never saw the catalogue (`cases-blind.json`). 73 have an answer; 1 has none (see gaps).
- Alternate cases form a tuning group (37) and a held-out group (36). Metadata was edited only from tuning misses; held-out was measured once, at the end.
- Answers are my proposal. They need a person's check: `answers-for-review.md`.

## Scores (right component first / in the top three)

| | Tuning | Held-out | All |
|---|---|---|---|
| Kit as delivered | 62% / 78% | 67% / 86% | 64% / 82% |
| Kit + proposed additions + phrase match | 84% / 95% | 75% / 94% | 80% / 95% |

## Independent check of the answers (same day)

Two clean-context labellers saw only the catalogue and the 74 need sentences, never my answers (`check/`). Their first pick matched mine on 70 of 74. The four differences were settled like this:

- l15 output type: schema accepted as equally right (it defines the shape; structured-output is the filled reply).
- b08 model server: language-model or service; model-provider is defined as an outside host, so it is no longer a right answer.
- b25 deploy waiting for a person: human-approval-step is the right answer, approval also right.
- b40 "depends on": still no match in the catalogue (the labeller's nearest was call-and-reply).

Both labellers named the same gaps as below, without being told them.

Scores after the settled answers:

| | Tuning | Held-out | All |
|---|---|---|---|
| Kit as delivered | 65% / 81% | 69% / 86% | 67% / 84% |
| Kit + proposed additions + phrase match | 84% / 97% | 75% / 94% | 79% / 96% |

One addition was corrected after the check and after held-out had been seen: vLLM and "model server" moved from model-provider to language-model. Without that correction held-out is 72% / 94%. The first table below is the run before the check.

## Choice step: an agent picks from the top three (same day)

A Haiku agent (the weaker kind that would run inside the bank) picked one candidate per need, never seeing the answers (`check/choice-*.json`, scored by `score_choice.py`).

| Cards the agent saw | Right |
|---|---|
| Summary, not_for and versus lines | 67/74 (91%) |
| One-line summary only | 70/74 (95%) |
| Connections and packets: all 7 and all 5 shown, no ranking | 20/21 (95%) |

- The not_for and versus fields did not help the choice. With them the agent turned more cautious: it refused human-approval-step for "the deploy waits for a person" and chose function over guardrail for the validator. The gap is three cases, which is within noise at this size, so the honest reading is "no measurable gain", not "harmful".
- Every miss shared by both runs was a search miss: the right connection was not in the top three (b41, b42, b44). The 7 connections and 5 packets are too few to rank; showing all of them fixed every case except b41, which is a real gap (no nightly-copy line).

## Lesson 2 rebuilt from the new kit (picks only)

`rebuild-l02.md`: 17 needs (7 things, 3 lines, 7 packets).

- Better than today: agent, language-model and both tools now get their own components; today they are a generic service, external block and worker.
- Lines and packets: all 10 right once all of them are shown. Ranked, the search missed call-and-reply for the agent-to-tool line and failure for the retry packet.
- Weak or missing: the dice program (service, a stand-in), the retry count (retry, which draws one attempt, not a budget), and the message history (no fitting component; the agent refused context-window).
- Not done: drawing it. The engine still draws the old 12 shapes; it cannot draw the kit's base shapes and glyphs until the design system is connected to the engine.

## Which fields matter for finding a component

Held-out group, removing one field at a time from the improved kit:

| Field | Effect when removed | Verdict |
|---|---|---|
| aliases | -11 top-1, -6 top-3 | biggest single field, keep |
| represents | -3 / -3 | keep |
| id + name | top-3 -3 | keep |
| summary | top-3 -3 | keep |
| known_as (new) | 0 held, -3 tuning | add: no product names exist in the kit (Redis, Kafka, Postgres, S3, GitHub, Kubernetes all 0 hits) |
| suits | 0 held, -3 tuning | keep, small |
| description, example_scene, tags | 0 or slightly worse | not needed for ranking; keep description and example_scene for the agent and drawing |
| not_for | slightly worse as a penalty | not useful as a ranking signal; useful for the agent's final pick |

Enough for ranking: id, name, represents, aliases, known_as, suits, summary. Every other field is for choosing between the top three, drawing, or people, not for finding.

## Catalogue gaps (send back to Claude Design)

- No "depends on" connection (API cannot start without the database).
- No "copy / replicate" connection (nightly copy to the warehouse, primary to replica).
- No "your program / application" component for the reader's own code.
- No "message history of a run" component; context-window is the nearest.
- No "retry budget" counter; retry-loop and token-budget are the nearest.

## Remaining misses after the fixes

Mostly the sentence names a neighbour: "the worker that pulls jobs off the queue" ranks queue first, "the dashboard with request rate graphs" ranks metric first. The agent picks from the top three, and the right one was there in 94% of held-out cases.

## Limits of this run

- 73 cases: one case is about 3 points in each group.
- The ranker was also improved (whole-phrase match), so the gain is metadata plus ranker together; the table separates them in `python evaluate.py ... --compare`.
- I saw the held-out wording once when listing the cases before labelling, but made no edit from a held-out miss.
- Not done yet: the agent's choice step (reading confused_with among the top three) and rebuilding one lesson from ranked picks only.

Run: `python evaluate.py cases-lessons.json cases-blind.json [--split tune|held] [--show] [--compare]`
