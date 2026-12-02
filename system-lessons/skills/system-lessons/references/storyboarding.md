# Storyboarding a lesson

Write this outline before touching `lesson.js`. It is the part that decides whether the lesson teaches.

## 1. One question, one reader

- **Question:** the single thing the lesson answers. "What happens after a customer taps Place order?"
  Not "Our checkout architecture".
- **Reader:** who clicks through it and what they already know. New joiner? Another team? On-call?
- **Example record:** one concrete thing to follow the whole way: order `#4821` for `$42.00`, user
  `ana@example.com`, file `report.pdf`, job `nightly-export`. Readers follow a thing more easily than a
  concept.

## 2. Inventory

List the components (5-10), the hops between them, and which hops are synchronous (the caller waits)
vs asynchronous (events, queues, jobs). Mark the stores and the third parties. Note the real numbers:
latencies, timeouts, retry counts, batch sizes, sizes, costs. Pick 3-5 of them as metrics.

## 3. Step arc

A dependable shape, 8-12 steps:

1. **Problem**: the symptom or question that makes the reader care. Show the first hop only.
2. **Happy path**, one hop or decision per step, adding components as they become relevant.
3. **The key technique**: the non-obvious design choice that makes it work (outbox, cache-aside,
   two-phase commit, backpressure, leader election...). Give it its own step and a key-idea box.
4. **What breaks**: a realistic failure, shown with a red packet and a burst.
5. **The fix**: how the system survives it (retry with idempotency, circuit breaker, DLQ, failover).
6. Repeat 4-5 for one or two more failure modes if they matter.
7. **Recap**: everything on screen, the whole path replayed quickly, the numbers that matter in notes.

## 4. Per step, write

| field | rule |
|---|---|
| title | says what happens, as a sentence fragment: "The gateway checks who is asking" |
| short | 1-2 words for the rail: "Gateway" |
| appears | which components `add` here (only the ones this step needs) |
| moves | the packets, in order, with labels taken from the real system (`POST /orders`, `COMMIT`) |
| notes | at most two, 1-3 short lines each, pinned to the component they describe |
| body | ~70 words: what happens, then why it matters |
| key idea | optional, one sentence the reader should remember |
| metrics | which numbers change |

## 5. Check the outline

- Can someone who reads only the titles retell the process? If not, rewrite the titles.
- Does every step add exactly one new idea?
- Does every failure step have a fix step after it?
- Are the labels in the reader's vocabulary (their service names, their fields)?
- Is anything on screen that no step talks about? Remove it or dim it.

## Topics that fit well

Request lifecycles, event-driven pipelines, auth flows (OAuth, SSO, token refresh), deploy pipelines,
cache strategies, database replication and failover, rate limiting, payment flows, data pipelines and
ETL, incident timelines (what failed, in which order), algorithms on data structures (use `service`
boxes as array cells or tree nodes and packets as comparisons).
