# Field notes: what went wrong during the pilot, and the rule that prevents it

Written while building the first topic. Every entry is a real failure or near miss. The rules are
copied into the skill files so that any agent, including a less capable one, keeps the same quality.
Read this file before running any skill.

Format: what happened -> why -> the rule.

## Knowledge (ingest)

1. **A fact sat above the first heading of a page and was dropped.** The locator rule required a
   heading. -> Rule: text above the first heading is cited with the heading `(page introduction)`.
   Never drop a fact because the locator rule is awkward; report it.
2. **A statement turned one example into a general rule** ("the function is called just after
   `run_sync`"). The source only showed it in one example. -> Rule: if the source shows a fact only
   inside an example, the statement must start with "In the example".
3. **A statement added a reason the source did not give** ("when it has what it needs, the model
   ..."). It read naturally and was wrong to add. -> Rule: never add a cause, a purpose or a
   condition the quote does not contain. If the sentence sounds smoother with an extra clause,
   that clause is probably invented.
4. **A statement was verbatim and still misleading**, because the next sentence of the source
   qualified it. -> Rule: read the whole paragraph around a quote. If a nearby sentence limits or
   contradicts the fact, put both in the statement or flag a conflict. Do not pick one.
5. **The first bundle missed a quarter of what an independent test asked** (coverage 74%). The
   builder had extracted what seemed important. -> Rule: for every section in scope, extract every
   default, limit, count, exact name, "considered the default" remark and "is just a wrapper
   around" remark. Short side remarks are where the testable facts are.
6. **Quotes copied from the source contain characters the house style forbids** (long dashes).
   -> Rule: quotes are verbatim, always. Style rules apply to our own text only.

## Evaluation

7. **A reference answer needed a count the source never states** (three docstring styles were
   listed, never counted). -> Rule for question writers: the answer must appear in the quote. If
   you had to count, add or infer to get the answer, do not ask that question.
8. **The test-taker counted items to answer a "how many" question.** -> Rule for the answering
   agent: do not derive a count by counting statements. Abstain unless a statement gives the count.
9. **A first answering agent stopped reading early and abstained on facts that were present.**
   -> Rule: read every knowledge file fully before answering the first question.
10. **Planted checks must change every occurrence**, including the quote, or the agent sees two
    values. -> The script replaces all occurrences in the concept file. Check with a search.

## Scripts (lessons)

11. **The word "one" in a step title failed the number check**, because number words count as
    numbers. -> Rule: do not write number words (one to ten) or digits unless the cited statement
    contains that number. Use "a", "a single", "another".
12. **A term was used in step 1 and explained in step 2.** -> Rule: list every new term with the
    step that explains it, and run the check before asking for review.
13. **A lesson step cited a statement that the checker later rejected.** The exact check caught it
    because only Verified and Current statements may be cited. -> Rule: never work around this
    check by citing a different statement that "also sort of says it". Fix the statement first.

16. **The first scripts failed the grounding judgement 12 times across 3 lessons.** Typical causes:
    a friendly consequence added to a fact ("the dice game does not change when the model does");
    a "key idea" that overstated ("a run is a conversation, not a single reply"); a guarantee the
    source gives for one example presented as general; a fact cited to a statement about a
    different thing (a tool rule cited for an output validator). -> Rule: after writing a step,
    read each sentence and point to the words in the cited statement that say it. If you cannot
    point, delete the sentence or find the statement. (Since 2026-12-06 the sentence may say them in
    plain words, RULES.md rule 13: point to the words that mean the same, no more and no stronger.)
17. **A step left out a case and became misleading.** It said what happens when the retry budget
    runs out for text output, while the lesson's own example used structured output, where the
    source says something else. -> Rule: when the source splits a fact by case, find which case
    the lesson's example is in and state that case first.
18. **The first-time reader could answer every question and still could not follow some steps.**
    Unexplained words: Pydantic, validate, schema, docstring, provider, synchronous, stochastic.
    -> Rule: before the reader test, list every technical word in the script and mark each as
    assumed (stated in the prerequisite line), explained in a step, or explained in a one-line
    background passage. A word in none of the three is a defect.
19. **A word changed meaning without warning** ("model" for a language model, then for a Pydantic
    data model). -> Rule: one word, one meaning per course. When the source reuses a word, say so
    in a background line.
20. **The carried example vanished from two steps.** -> Rule (changed 2026-12-07, after a sentence
    added only to carry the example failed grounding twice): name it in full in step 1. Name the example where something happens to it, and only where the step's sources let you. Never add it to a sentence only to carry it.

## Scenes and pages

21. **"Lesson 2 of 3" on screen failed the scene check**, because every number on screen is
    treated as a claim. -> Rule: no numbering on the page itself. The site shows the order.
22. **A code panel line used a name the lesson never cites** (`run_sync` in a lesson about
    output). -> Rule: code shown on screen is a claim. Use only names cited in that lesson.
23. **A scene showed an exception for a case the text did not cover.** -> Rule: when the script
    changes, re-read the scene plan for that step. A picture can keep saying what the text
    stopped saying.
24. **A builder added an unlabelled packet "to keep the step alive".** -> Rule: every packet is a
    claim that something travels. Use status and notes to give a quiet step life.
25. **Side column taller than the screen** when code panel, table and checklist are all present.
    Known limit of the current engine; check the first screen of every step.
26. **The snapshot tool cannot take phone-width pictures** (browser minimum width). Phone layout
    must be checked in a real mobile viewport. Do not report it as checked.

33. **The owner tapped Replay and saw nothing happen.** Replay only restarted packets that were
    already looping, and there was no way to play a lesson from start to end. The agent had tested
    Next and Back and never tapped the other buttons. -> Rule: tap every control on the page once
    and check that each gives a visible result. The engine now has "Play all" (walks the steps by
    itself, stops at the last step or on any tap) and Replay re-enters the step.

34. **Every kit shape rendered solid black.** The kit's face colours had been scoped under the page
    root, but the faces live inside SVG `<use>` copies, where a selector cannot see the page root.
    -> Rule: rules for the kit's own `pl-` classes stay unscoped; only shared state names
    (`is-active`, `is-dim`...) get the root. Look at one rendered node before checking the rest.

35. **Importing the kit broke three classic lessons.** Kit ids `service`, `queue` and `crowd` had
    replaced the classic kinds of the same name. -> Rule: after any engine change, refresh and
    check every existing lesson and example, not only the one being built. The kit now has its own
    table of kinds, chosen by `theme: 'kit'`.

36. **A line ran through a part, then through name tags, and the audit passed both** (2026-12-03).
    The engine places text clear of lines, but nothing checked a line against the parts and name
    tags it passes, and its "path passes through" warning could never fire (a 3 px path is never
    4 px deep in a part). Only the visual checker saw them, at about 190,000 tokens a run. -> Rule:
    `look.py` runs `line_checks.mjs` in the audit, also with `--audit-only`: every line and packet
    path, as the page's own engine draws it, clears every part and name tag it does not connect. A
    packet label longer than its line is an ADVISORY only: a label sits beside its line, and pages
    with one have passed the visual check.
38. **A moved cast part stood on another and the audit passed it** (2026-12-07). The checker moved a
    grid step in `cast.json` and the gate, not moved, stood on it (6.7 px). The engine audit checks
    names, notes and lines, not one part's outline against another's; the visual checker saw it a
    round later. -> Rule: `line_checks.mjs` also keeps parts apart: in every step no two parts on screen
    overlap by more than 1.5 px, and no part in front covers another's name tag. Every finished lesson
    measured 0 px.

## Video

30. **The video renderer downloaded a font from the internet by itself**, although the task said
    offline. The page and the video template both name web fonts. -> Rule: before rendering inside
    a restricted network, bundle the fonts and the animation library locally and render with the
    network switched off. If a render needs the network, stop and report; do not let it through.
31. **The video template has only one look**, so a coral course got a paper video. -> Known gap.
    Say so in the report; do not present the video as matching.
32. **Nobody can hear the result.** An agent can measure loudness and compare text, not judge
    pronunciation. -> Rule: a person listens once before a video is published.
40. **Films in a flat 2D view, for any topic (1.1.0, 2026-12-12; plan note 15).** The owner wanted
    short films on code, agent flows, user journeys and durable workflows. The lesson video drew
    only the isometric diagram of one lesson, and a borrowed film skill drew its own parts in every
    film (about 500 lines for one code editor) with no grounding check. -> What changed: the kit
    look has a flat view (`view: 'flat'`); a step can be a code, timeline or screen scene; a film
    can zoom into a device and cut or fade between steps. New gates: `code_runs.py` runs the code on
    screen offline and writes its real output (the build gate runs `code_runs.py --check`), the
    scene check, `grounding_check.py` (every spoken line rests on a saved documentation page, the
    code, its output, or is talk) and the part-cut check. `kit_parts.py` lists the kit parts. Two
    flat examples: `journey-flat` and `decorator-flat`. `hf.mjs` sets the film's loudness after the
    render, and `hf.mjs pin` keeps one HyperFrames CLI per machine outside the npx cache. Rule: a
    film draws only kit parts and scene parts; a part it lacks goes into the engine, never into one
    film.
    Two faults found on the way, both in films built with 1.0.6:
    - `build.mjs` registered an empty root timeline, so the HyperFrames runtime moved the film
      between timelines and `hf check` sampled contrast on the wrong frames. -> Rule: the root
      timeline is padded to the film's length. Build 1.0.6 films again.
    - Two scenes in different places cross-faded into a doubled picture. -> Rule: they fade out,
      then in; a cross-fade only between steps in the same place.

    Proven, and how: the tests; `build.py --check-only` on every example and on the ten existing
    lesson pages (isometric pages still pass); `code_runs.py --check` and `grounding_check.py` on
    `decorator-flat`, against the Python documentation saved on the laptop. Two rounds of Sonnet
    runs made four films from the skill text, and every gate passed; every friction they reported
    was fixed.

    Not proven:
    - Nobody has listened to the voice in any film.
    - The timeline scene has stills only, no film, because there is no local documentation of a durable
      workflow engine to ground it in.
    - The page shows a zoom as a fade; only a film draws the zoom.
    - The timer ring and backoff dots are left out.
    - Decided by the owner (2026-12-13), not an open question: in the flat view a part "outside
      our control" keeps its yellow fill, while "now" is the yellow pad under a part.
    - The fixes from the second Sonnet round have not been re-run by a fresh Sonnet model.
    - The `journey-flat` example has no `grounding.md`, so `grounding_check.py` fails on it.

## Working method

14. **Regular expressions written inside a shell heredoc were silently corrupted** (backslashes
    eaten twice). -> Rule: edit source files with the file editing tool, never by generating code
    through a shell string. Run the tests after every change.
15. **Run the script checks before any model check.** They are free and catch most problems.
27. **Text written before a check was copied into a page, then the text changed.** Three pages had
    to be synced again. -> Rule: do not start the page build until the script gate has passed.
28. **Shell here-documents broke on apostrophes and backslashes.** -> Rule: write files with the
    file tool, then run them. Do not pass long text through the shell.
29. **A checker agent that is given its earlier verdicts tends to repeat them.** -> Rule: a new
    round of checking is a new agent, with the same prompt and no history.
37. **Small faults in the plugin wasted rounds and hid cost** (2026-12-03). A staging that stopped
    partway still used one of the two rounds; the reader prompt kept the literal `{LEVEL}`; the
    question writer and the answering agents had no place in `cost.json`; `teach.py log` printed
    nothing, so it was run twice; the same `--run 1` in every round left it unclear which round a
    record went to. -> Rule: a staging is all or nothing; `forms.py` fills every placeholder of a
    prompt or refuses; every agent's tokens are recorded (`forms.py tokens <role>`); each staging has
    its own number and a second record of the same run is refused; every script that writes a
    record prints one line saying what it wrote.
39. **Three budget resets, one reason on record, and a stale report passed** (2026-12-07). The ledger
    kept who and when, not why; only one reset had a hand-written changelog entry. A build report left
    from an earlier round passed the build gate. -> Rule: `forms.py budget --reset` needs `--reason`,
    stores it and logs it in the course changelog by script; `verify_stage` prints every reset of the
    stage's forms (older ones as "no reason recorded (before 1.0.6)"). `build-report.json` names the
    visual result it describes (`visual_result`, printed in the visual PASS line) and its `steps` and
    `snapshots_reviewed` must be this build's, or the build gate fails.
