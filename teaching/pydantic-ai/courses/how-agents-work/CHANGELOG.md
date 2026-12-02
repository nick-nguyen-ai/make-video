# Changelog

Written by script. Newest first. Do not edit by hand.

## 2026-12-02 - Lesson 1 moves with its voice

- Lesson 1 "What happens when you run an agent" has a voice with bridges, and 15 beats: each change in the diagram appears as the sentence that names it begins (sync measured within 0.04 s).
- Lesson 1 is the new walkthrough sample, so lessons compared with it are checked against it again (visual form, V9).
- By: builder

## 2026-12-01 - Site: video swapped in place, site.py output not used

- site.py, run on a scratch copy holding only this topic, now leaves out 02-using-tools and 03-reliable-answers (incomplete gate evidence), so its output was not published. The live site was changed only by the video: the course page's file name and the mp4. The published lesson pages are kept as they were. Open for the owner.
- By: agent

## 2026-12-01 - Intro video re-recorded to match the intro script

- Owner approved re-recording the intro video on 2026-12-01.
- Intro page refreshed: engine (new_lesson.py --force), lesson.js regenerated from the scene plan (scene_to_lesson.py --replace-page --look kit), built (no overlaps), scene check passed.
- New video project intro/video-kit2 from the intro page: Kokoro am_puck, speed 0.92, kit look, fully offline (offline.log: 20 runs, 0 network requests each). Every phrase sent to the voice equals the intro/script.json narration, step by step (checked by script).
- Render: 92.3 s (was 84.4 s), 1920x1080, 4.7 MB, -15.2 LUFS, true peak -1.5 dBFS. Saved as intro/video-kit/renders/intro-kit.mp4 (old one backed up) and intro-kit.mp4 next to course.json.
- Swapped in: course.json video intro-male-player.mp4 -> intro-kit.mp4; site course page and its video file; course-site.zip (same 13 entries, the video swapped); _artifacts/intro-video/intro.mp4 and its duration (1:24 -> 1:32).
- Sound measured, not heard: ask the owner to listen once.
- By: agent

## 2026-12-01 - Lesson 1 and the walkthrough sample pass the plugin's own rules

- Scene plan: step 8 packets labelled request and response; message counts 2, 3 and 7 removed (no cited statement states them), the message history shows no count; code line 1 wrapped in two; step 8 point reworded
- Engine audit counts body words only: background paragraphs carry class background (scene_to_lesson.py, engine build.py, lesson-format.md)
- teach.py: the scene-check fingerprint uses the cited statements in id order (was set order, so it changed between runs); test added
- Lesson 1 rebuilt (look.py PASS, 32 pictures, 0 warnings) and copied to plugin/samples/walkthrough; Known flaws keeps 2 advisory items
- Forms: grounding PASS (1 unit, 1 checker), visual PASS (1 Sonnet checker, 1 repair), scene FAIL after 2 rounds on step 5 S3 (player's message packet): open for the owner
- By: agent

## 2026-12-01 - Intro narration and video: remaining differences

- After the restore, two narration differences from the approved intro video remain, both owner-approved wording changes of the previous round: step 2 opens 'Agents are Pydantic AI's primary interface ...' (the video says 'In Pydantic AI, that something is an agent. Agents are the primary interface ...'), and step 5 adds 'This course teaches how an agent carries a question to a model, how it uses tools, and how it returns an answer your program can rely on.' The owner decides: re-record the video or revert these two.
- Correction: the earlier entry named _review/intro-open.md for these; that list holds only form results, so they are recorded here.
- By: script

## 2026-12-01 - Intro narration restored

- Restored three course-meta narration sentences from the backup, word for word: step 2 'The first lesson follows a run from start to finish.', step 3 'The second lesson shows this loop turning.', step 4 'The last lesson shows how these guards work, and what they cost.'
- Course-meta sentences are now checked by script against the course plan and are never sent to a checker.
- Steps 3 and 4 narration now match the approved video. Step 2 narration opening and the added step 5 sentence still differ from the video: listed in _review/intro-open.md for the owner.
- By: script

## 2026-12-01 - Introduction wording fixes (grounding form v4)

- Owner approved these wording fixes on 2026-12-01 (relax G2, fix the real ones).
- Step 2: 'In Pydantic AI that is an agent. Agents are the primary interface for interacting with LLMs.' -> 'Agents are Pydantic AI's primary interface for interacting with LLMs.' (agent-001 wording); narration changed the same way
- Step 3 title: 'Tools do the real work' -> 'Tools let the model act'
- Narration: deleted 'The first lesson follows a run from start to finish.' (step 2), 'The second lesson shows this loop turning.' (step 3), 'The last lesson shows how these guards work, and what they cost.' (step 4). The approved intro video no longer matches the script
- Step 5: added 'This course teaches how an agent carries a question to a model, how it uses tools, and how it returns an answer your program can rely on.' to the text and the narration (answers the opening question, G8)
- Step 4 background added: 'A constructor is the function that creates an object, and an argument is a value passed to a function. Validation means checking that data has the expected form, and to raise an error is how code signals a problem.'
- Result: grounding v4 PASS (0 blocking, 0 advisory); reader FAIL on 'interface', 'class', `output_type`, `UsageLimitExceeded` (third reader attempt, stopped for the owner)
- By: builder

## 2026-12-01 - Lesson 3 wording fixes (grounding form v4)

- Owner approved these wording fixes on 2026-12-01 (relax G2, fix the real ones).
- Step 2: 'So give the support agent a shape to fill, called an output type.' -> 'The support agent is given an output type: the structured datatype the LLM must return at the end of a run.' (agent-004 now cited in step 2)
- Step 2: 'The support agent uses a Pydantic model named `SupportOutput`.' -> 'The support agent's output type is `SupportOutput`.' (output-validation-001)
- Step 5 background extended for the reader's blocking words: 'A validator is code that checks data, IO means reading or writing outside the program, such as files or a network, and asynchronous code can wait for such work without stopping everything else.'
- Step 6: deleted 'So with the default, a single retry uses up the budget.' (added cause, no cited statement)
- Step 6: 'How an exhausted budget is handled differs by kind of output; this course leaves that to the documentation.' -> 'This course does not cover what happens when the output retry budget runs out.'
- Step 7: 'Another guard covers the support agent's whole run.' -> 'By default, the support agent's run has a request limit.' (replaces the earlier owner-approved 'Another guard' wording; usage-limits-004)
- Open: grounding still blocks 4.5 'So the support program can rely on the shape.' and 8.2 'not text it must guess at'; reader blocks 6 words in steps 2 and 3. Third attempt: stopped for the owner
- By: builder

## 2026-12-01 - Lesson 2 wording fixes (grounding form v4)

- Owner approved these wording fixes on 2026-12-01 (relax G2, fix the real ones).
- Step 1: deleted 'The model can only write a reply.' and 'If it wrote a roll itself, nothing would really have been rolled.' (no cited statement; the background line already says a language model produces text)
- Step 3: 'The dice function does not need access to the agent context, so it is registered with the `@agent.tool_plain` decorator.' -> 'The `@agent.tool_plain` decorator registers tools that do not need access to the agent context.' (drops the added cause; function-tools-003 wording)
- Step 3 background added for the reader's blocking word 'agent context': 'In programming, a context is information about the current situation that a piece of code can be given.'
- Step 4: 'The run starts as before: the agent sends the prompts to the LLM, including the user's message.' -> 'At the start of the dice game run, the agent sends the prompts to the LLM, including the user's message.' (tool-call-loop-001 wording)
- Step 4 key idea: 'The model decides, and the agent does the work.' -> 'The LLM decides to use a tool and asks the agent to call it.' (tool-call-loop-002)
- Step 5: deleted 'Now the model knows a real roll.' (no cited statement)
- Step 7: 'The dice game reads it as the output of the run, as in the last lesson.' -> 'Output is the final value returned from running an agent.' (agent-run-009 wording)
- Step 8: deleted 'The model can ask with bad arguments.' (no cited statement)
- Open: G8, the last step does not answer the opening question (3 of 3 runs). Not fixed: the owner removed an equivalent closing sentence on 2026-12-01; the wording is the owner's choice
- Result: grounding v4 FAIL only on G8 (third attempt, stopped); reader PASS (0 blocking)
- By: builder

## 2026-12-01 - Lesson 1 wording fixes (grounding form v4)

- Owner approved these wording fixes on 2026-12-01 (relax G2, fix the real ones).
- Step 3: 'They go in the `instructions` parameter of the `Agent` constructor.' -> 'They can be defined via the `instructions` parameter of the `Agent` constructor.' (restores 'can be defined via', instructions-002)
- Step 6 background added for the reader's blocking words: 'A datatype is the kind of a value, such as text, a number or a list. Structured data is data with named fields, as opposed to free text.'
- Result: grounding v4 PASS (0 blocking, 7 advisory); reader PASS (0 blocking)
- By: builder

## 2026-12-01 - Gates re-run under the new rules

- Course plan rewritten with Header and Story style sections, kit look, ranked components; form course-plan PASS
- Mechanical script edits only: lesson 1 prerequisite names constructors, parameters, attributes; lesson 2 key idea joined into one sentence; lesson 2 step 8 title 'When a dice call goes wrong' (carried example); intro prerequisite line added
- Grounding (3 Sonnet runs each) blocks all four scripts: lesson 1 3, lesson 2 13, lesson 3 11, intro 10 blocking items; wording is for the owner. Reader: lesson 1 PASS, lesson 2 and intro 1 blocking unit, lesson 3 stopped after 3 rejected runs
- Samples for walkthrough and note do not exist yet; write-script cannot pass until they do
- By: builder

## 2026-12-01 - Course plan gate passed

- form course-plan PASS
- By: checker

## 2026-12-01 - Owner decisions, 2026-12-01

- Lesson 2 step 8: removed 'So the dice game gets a real roll: the model asks, the agent runs the tool.' (repeats steps 5 and 6; brings the step to 58 words). Its only support, tool-call-loop-002, is no longer cited in that step.
- Script rules accepted: any page audit warning fails the build; the key idea is one sentence; a course plan needs Header and Story style sections; every extracted statement carries a critical mark.
- Ordinals ('first', 'second') are no longer read as numbers by the exact checks; order is judged by the grounding checkers.
- The kit-look intro video with the male voice (intro/video-kit/renders/intro-kit.mp4) was listened to and approved for the course.
- By: owner

## 2026-12-01 - Kit look finished, introduction video in the kit look

- All four pages refreshed to the current engine and rebuilt. Layout check without overlaps on all four; scene plan check and scene check passed on all four.
- Lesson 3 scene plan: the SupportOutput schema moved to [2.0, -7.0] so step 4's 'validation failed' note no longer touches the Agent's pad and the packet label 'SupportOutput' stands clear of the schema's name tag; step 3's note on the model moved below it, clear of the 'structured data' label.
- Every step of the four pages looked at in light and dark at 1440x900 and at 375 px wide. Site, course-site.zip and the three lesson share pages rebuilt.
- New introduction video intro/video-kit/renders/intro-kit.mp4 (1:24, kit look, voice am_puck, approved narration unchanged), rendered offline: 0 network requests on every run. Not yet listened to by a person; the course page still plays intro-male-player.mp4.
- By: builder (AI)

## 2026-12-01 - Owner-approved wording changes

- The owner approved four wording changes on 2026-12-01. Lesson 2 step 3: 'So the model gets the dice function's docstring as the tool's description.' Lesson 2 step 6: 'another tool the game has'. Lesson 2 step 8: 'The default retry count is 1, but it can be changed for the whole agent or for a specific tool.' (step 8 now also cites tool-retries-004, which states it). Lesson 3 step 7: 'Another guard'.
- Exact script check: lesson 3 passed; lesson 2 fails on length only (step 8 has 73 words, limit 60) after the approved addition. Scene check passed for both. Pages rebuilt from their scene plans; page text matches the new script.
- Model grounding checks not re-run and gates.json not rewritten; the gates are to be re-run with the new checker forms.
- By: builder (AI)

## 2026-12-01 - Design changed to the kit look

- All three lessons and the course introduction page rebuilt in the kit look (profile look: kit) from rewritten scene plans with build fields; kit parts: your-program, agent, language-model, instructions, tool, message-history, retry-budget, schema, guardrail, token-budget.
- Lessons 1 and 2 show the message history filling again, as slots, never as a written number. Retry budgets show one slot of one allowed. Lesson 3's request limit reads 0/50, then 50/50.
- Scene plan fixes: lesson 2's retries are now a thing of the plan; lesson 3's retry budget is used up in step 7, as on the published page; lesson 3's code line naming run_sync removed; lesson 3 step 5 no longer cites a statement the lesson does not cite.
- Checks: scene plan check passed for all three lessons and the introduction; layout check without overlaps; scene check passed for lesson 1 and the introduction. Lessons 2 and 3 fail it only on the ordinal 'second' in approved script text (pending owner decision); the published pages failed the same check.
- gates.json not rewritten: a dry run of gates.py fails the script gate of all three lessons (the grounding judgement has no per-sentence support list) and the scene gate of lessons 2 and 3. The site was built on the 2026-11-28 gate evidence. Scene checklist items 1 to 7 not yet run by a checker.
- The introduction video was made from the earlier pages and does not match the kit look. Lesson text unchanged.
- By: builder (AI)

## 2026-11-30 - Layout fixes for narrower screens

- Engine: between 981 and 1279 px wide the step list and explanation panel narrow, so the diagram gets about half the width (step 1 of lesson 2 at 1024 px: 0.43 to 0.64 px per unit).
- Engine: the diagram fills the canvas and the legend sits on its own row above the play bar, so it never slides under it.
- Course page: lesson tabs share the top bar and shorten with an ellipsis (full title on hover); no scrollbar.
- Lesson text and scene data unchanged; layout check passed again for all three lessons.
- By: builder (AI)

## 2026-11-29 - Design changed to the player look

- All three lessons rebuilt with theme 'player' (same scripts, same scene data; layout check and scene check passed again).
- Course introduction video replaced by intro-male-player.mp4 (same approved script, voice am_puck, player look).
- No person has reviewed the new look. Colours are an approximation, not official brand tokens.
- By: builder (AI)

## 2026-11-28 - Course version 1.0 passed its gates

- Lessons: 01-running-an-agent, 02-using-tools, 03-reliable-answers; built from source version v2.70.0
- Script gate: exact checks passed; grounding judgement 0 problems after 3 rounds (round 1: 12 problems, round 2: 2, round 3: 1) plus a final check of the rewritten steps; first-time reader: opening questions answered, 0 blocking items on round 5
- Scene gate: every number and API name on screen is supported. Build gate: no overlaps; page text matches the script word for word
- Profile: mode review, look coral, level beginner, story style walkthrough
- Not owner-reviewed: question set, gap decisions and background passages were taken by the builder under the instruction to proceed without questions
- By: builder (main session); checks by fresh checker agents
