# Changelog

Written by script. Newest first. Do not edit by hand.

## 2026-12-02 - Correction: beat count

- The entry below says 74 beats; the course has 73 (intro 9, lessons 14, 13, 13, 15, 9) after lesson 5 step 5 kept one beat
- By: builder under owner delegation, 2026-12-02

## 2026-12-02 - Voice-synced beats: intro and lessons 01 to 05 rebuilt

- 74 beats over 41 steps (1 to 3 a step, no still step): each part, note, packet or status change lands as the voice starts the sentence that says it
- New voice for all six (am_puck, speed 0.92) with per-sentence times; bridges kept
- verify_stage plan-scenes PASS and verify_stage build PASS for intro, 01, 02, 03, 04, 05; look.py 'beats follow the voice' worst offset 0.065 s
- Scene changes from checker flags: intro step 3 link removed, intro step 4 harness no longer green, lesson 2 step 3 results packet and step 7 loop removed, lesson 2 step 2 npm test packet restored, lesson 5 step 5 input on sentence 1
- Engine fix (scene.js): a part held by two beats carries the later beat; video template plays the lesson's beats; intro video re-rendered offline (82.0 s, 0 network requests)
- Decisions 42 to 51 in _review/harness-decisions.md (delegated: builder under owner delegation, 2026-12-02; not a person's review)
- By: builder under owner delegation, 2026-12-02

## 2026-12-02 - Spoken bridges between steps in the page voice

- Each step's voice now opens with a line that recalls the previous step and ends with a line that says what the next step covers (owner approved, 2026-12-01); the cards on screen are unchanged
- 76 bridge lines in page/voice/bridges.json for the intro and lessons 01 to 05, written by one writer agent; 1 line rewritten by the builder (a code-shaped name)
- Voice made again offline (Kokoro am_puck, speed 0.92); page_voice check PASS on all six; verify_stage build PASS on all six; visual verdicts kept, no checker run
- By: builder under owner approval, 2026-12-01

## 2026-12-01 - Owner review, 2026-12-01

- The owner read the five lessons and watched the intro video on the published course page and found them fine.
- By: owner

## 2026-12-01 - Correction: voice step count

- The voice text check covered 41 steps (intro 5, lessons 8, 7, 7, 8 and 6), not 39 as the entry below says
- By: builder under owner delegation

## 2026-12-01 - Voice button on every page

- Intro and lessons 01 to 05: a Voice button in the dock (off by default, remembered) reads each step's title and body paragraphs aloud; local Kokoro am_puck at 0.92, mono MP3 48 kbps, inlined in the page
- page_voice.py check: spoken text equals every step card word for word (39 steps); verify_stage build adds the line 'voice says the step cards'
- Visual form re-run for all six (pictures now show the Voice button); verify_stage build PASS for all six
- Play all keeps its own timing, so a step's voice is cut when Play all moves on (by up to 10.8 s)
- By: builder under owner delegation

## 2026-12-01 - Version 1.0 published

- Intro (note, narrated video) and lessons 01-what-a-harness-is, 02-tools-and-tool-calls, 03-memory-and-context, 04-guardrails-and-hooks, 05-a-good-harness
- Gates: write-script, plan-scenes and build PASS for all six; isolation test 19 of 19 accuracy and coverage, critical 10 of 10, planted 3 of 3
- Profile: review mode under owner delegation, beginner, kit look; video measured not heard, held for one listen
- By: builder under owner delegation, 2026-12-01

## 2026-12-01 - Open: 01-what-a-harness-is and intro

- 01-what-a-harness-is: grounding sentence 8.4 flagged in the one post-reset round, fixed after it, not re-checked; intro: no note sample, so verify_stage fails
- By: builder under owner delegation

## 2026-12-01 - Checker budgets reset under owner delegation

- grounding 01-what-a-harness-is, grounding 04-guardrails-and-hooks, grounding 05-a-good-harness, reader 03-memory-and-context: smallest fix, budget reset once, one more round (builder under owner delegation, 2026-12-01)
- By: builder under owner delegation

## 2026-12-01 - Script gate passed: 05-a-good-harness

- verify_stage write-script PASS (grounding and reader forms)
- By: checker

## 2026-12-01 - Script gate passed: 04-guardrails-and-hooks

- verify_stage write-script PASS (grounding and reader forms)
- By: checker

## 2026-12-01 - Script gate passed: 03-memory-and-context

- verify_stage write-script PASS (grounding and reader forms)
- By: checker

## 2026-12-01 - Script gate passed: 02-tools-and-tool-calls

- verify_stage write-script PASS (grounding and reader forms)
- By: checker

## 2026-12-01 - Course plan and gap decisions approved

- Gap handling and lesson arc approved (delegated: builder under owner delegation, 2026-12-01; not a person's review)
- By: approved by builder under owner delegation, 2026-12-01

## 2026-12-01 - Course plan gate passed

- form course-plan PASS
- By: checker
