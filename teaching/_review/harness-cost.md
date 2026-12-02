# Harness engineering course - token cost

Tracked for the owner's budget estimate. Builder totals are the subagent token counts reported by the
system when each builder finished. Checker tokens are inside each builder's total and broken out in
`harness-run-log.md`.

| Stage | Builder | Tokens | Checker runs | Notes |
|---|---|---|---|---|
| Source search (before the build) | researcher | 102,858 | 0 | found and opened 9 pages |
| Source download | coordinator | small | 0 | script download |
| Topic setup | coordinator | small | 0 | topic.yaml, profile.yaml |
| Ingest: checkers | sonnet checkers | 679,627 | 6 | 250 statements checked; one discarded screen (170,414) included |
| Ingest: extractor | sonnet agent | 206,702 | - | 383 drafts, cut to 250 |
| Evaluate: judges | sonnet checkers | 178,497 | 2 | |
| Evaluate: question writers and answerers | sonnet agents | 811,224 | 6 | 2 writers (first set rejected), 4 answerers |
| Ingest and evaluate: builder | opus builder | 229,652 | - | own context, reported by the system |
| **Subtotal: sources and evaluation** | | **about 2.1M** | 14 | the builder estimates a clean run at about 1M |
| Course plan: checkers | sonnet checkers | 155,426 | 2 | |
| Scripts, intro + 5 lessons: checkers | sonnet checkers | 2,630,565 | 32 | grounding and reader; 2 repair turns |
| Plan and scripts: builder | opus builder | 375,299 | - | own context |
| **Subtotal: plan and scripts** | | **about 3.2M** | 34 | per lesson about 330K-590K; concessions and reader staleness wasted runs |
| **Running total** | | **about 5.3M** | 48 | |
| Scenes, pages, video, site: checkers | sonnet checkers | 3,869,026 | 37 | about 1.9M avoidable (first visual round, scene re-rounds) |
| Scenes, pages, video, site: builder | opus builder | 530,842 | - | own context; video and publish were scripts only |
| **Course total** | | **about 9.7M** | 85 | about $30 to $40 at API list prices; roughly a third was avoidable |
| Voice-synced beats (plan 12 phase 2): checkers | sonnet checkers | 3,012,447 | 23 | 14 scene and 9 visual runs plus 5 repair turns (repair totals double count); about 1.3M avoidable as reported (visual runs before the engine fix, intro dispute and reset, JSON-quote repairs) |
| Voice-synced beats: builder | opus builder | 424,841 | - | own context; voice, video, site and bundle were scripts only |
| **Course total after beats** | | **about 13.1M** | 108 | |
| Script-carried quality (cast, picture rules, messages): checkers | sonnet checkers | 257,560 | 2 | lesson 4 re-layout only: scene 81,670, visual 175,890; no repair turn |
| Script-carried quality: builder | opus builder | not measured | - | own context; rules, tests and messages are scripts |
| **Course total after script-carried quality** | | **about 13.4M** | 110 | |
| Script-carried quality, round two: checkers | none | 0 | 0 | no lesson changed; no checker ran |
| Script-carried quality, round three: checkers | none | 0 | 0 | no lesson changed; no checker ran |
