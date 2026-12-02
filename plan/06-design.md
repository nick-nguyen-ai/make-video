# 06 - Design

The aim: lessons that look rich and varied from course to course, consistent within a course, and never odd. Reusing the same few drawings for every lesson is boring; generating freely risks drawings that do not belong together. The answer is a rich library governed by rules.

## Looks

A look is the visual design a course uses: type, colours, shapes and motion. One look per course.

Exists today: two looks, each modelled on a public reference explainer site (our own code and drawings in that style, not copies of their files).

- **Paper**: warm paper background, one monospaced typeface, rounded blocks with an ink outline.
- **Coral**: sans-serif type, a coral accent, trays carrying cubes, a code panel and a facts table.

Both are isometric: things are drawn as 3D-style blocks on a grid.

## Grammar

Each look has one grammar file: the rules every component must obey, whether it came with the library or was made yesterday.

- the grid and the projection;
- the standard sizes a component may take;
- the colours it may use, in light and dark themes;
- where a name sits;
- how a component shows its states (active, dimmed, failed);
- how it moves;
- that it stays readable when small;
- **that text never overlaps a component.**

Rules that can be measured are checked by script. "Does this fit our design?" becomes a check, not an opinion.

## The component library

A component is a reusable drawing of one kind of thing: a computer, a database, a queue, a person, an agent, a tool, a guardrail, a document. The library holds several variants of each (a computer drawn five ways), so two courses need not look alike.

The same idea is already used in the owner's organisation for another design library: every component carries metadata, and a server ranks components against a request.

### Metadata, one small file per component

| Field | Meaning |
|---|---|
| Represents | What it is, with other names it goes by |
| Suits | The kinds of idea it shows well: storing, waiting, deciding, failing, flowing |
| Look | Which look it belongs to |
| Variant | Which drawing of that thing it is, and its character: plain, detailed, playful, formal |
| Size | The space it takes on the grid, and where its name sits |
| States and motion | Which states it can show and which movements it supports |
| Level fit | Simple enough for a beginner lesson, or carrying more detail |
| Status | Approved, or new and awaiting checks |

### Ranking

Ranking is a plain function over the local metadata files, run as an ordinary command. That is what the pilot uses.

A ranking server (an MCP server, the standard way for agents to call a tool, as the owner's other design library already has) is a thin wrapper around the same function. It is added when the library is large enough, or has enough separate users, to need it. The library stays a separate piece from the start, so adding the server later changes nothing else.

1. **Filter.** The request describes what a step needs, for example "a store that fills up, beginner, coral look". Everything that cannot fit is removed: wrong look, wrong size, a missing state.
2. **Score.** The rest are scored on how well their metadata matches. The same request always returns the same list.
3. **Choose.** The builder picks from the top few, using the story. The choice and its reason are written into the scene plan.

### Consistency rule

**One thing, one component per course.** Once "database" is drawn a certain way in lesson 1, it is drawn that way in every lesson. The mapping is recorded in the course plan.

## The design skill for new components

When the content needs something the library lacks:

- the skill draws it by following the grammar of the course's look;
- it must pass the same script checks as every library component;
- once it passes, it is added to the library with its metadata, for reuse.

So the library grows through use, and a new component cannot look out of place.

Timing: the pilot uses the components that exist today. The design skill is built when real content first needs a component the library lacks.

## Scene planning: the link between content and design

A separate skill, run only after the script has passed its gate. It is the director's job. Its output is the scene plan.

1. **Read the approved script.** The skill never changes the wording. If a step cannot be shown well, the script goes back to the script gate.
2. **Plan each step in plain words:**
   - **The point**: the one thing the learner must see happen.
   - **What is on screen**: the things involved, each described by what it is and what it does in the story.
   - **The connections**: what links to what, and in which direction.
   - **The change**: what appears, moves, fills, fails or leaves compared with the step before.
   - **The focus**: what is highlighted and what is dimmed.
3. **Check continuity.** The same thing stays in the same place across steps, and the carried example stays visible.
4. **Ask the ranking function for components.** For each thing on screen, give its description, the look and the level. Receive ranked candidates with metadata.
5. **Choose and record.** One component per thing, with the reason. If nothing fits well enough, call the design skill.
6. **Pass the scene gate.**

## The scene gate

- Every step's picture serves its point.
- Everything pictured that states a fact (a count, an arrow, a limit) cites its statement in the knowledge bundle. This is grounding dimension 7.
- The layout passes the no-overlap check.
- Components match the course plan's mapping.

Only after this gate is the lesson built.

## The build gate

- The built page matches the scene plan step by step.
- An automatic overlap audit runs on every step, in both themes and at phone width.
- Narration, when present, matches the script (grounding dimension 8).

Exists today: an overlap audit and a per-step snapshot tool in the current lesson engine.
