# 07 - Delivery

How finished work reaches people. The page is the main form. Video is used sparingly.

## The page

Exists today: an engine that turns one data file per lesson into an animated, step-by-step page. Each step adds or changes one thing in the diagram, a side card explains it, and the reader moves with Back, Next or arrow keys.

In the new plugin this engine is the build step. Its input becomes the scene plan instead of a hand-written data file.

## The course site

Published with GitHub Pages from the same repository.

- **One site for the whole repository.** The home page lists topics; a topic lists its courses and notes; a course opens its lessons.
- **A build script writes the site into one folder**, which GitHub Pages serves. Publishing is a commit, so the changelog and the published site always match.
- **Only lessons that passed their gates are built in.** A withdrawn lesson is replaced by its notice on the next build.
- **Self-contained.** Fonts and scripts are inside the site. Pages make no outside requests.

What the site has:

| Feature | Detail |
|---|---|
| Sidebar | Lessons in order, grouped into sections |
| Progress marks | Finished lessons, kept in the learner's own browser |
| Search | Across lesson titles and step text |
| Step controls | Back, Next, arrow keys, a link to any single step |
| Themes | Light and dark |
| Source stamp | On every lesson: source version, date sources were last checked, state. The page itself shows "freshness not confirmed" once that date passes the age limit |
| Source links | From each step to its source passage, where the source can be opened internally |
| Quiz | At the end of each lesson |

The first six rows mirror the reference course. The source stamp and source links are what a bank needs in addition.

Order of building: sidebar, step controls, themes, source stamp and source links come first, because the closed loop needs them. Search, progress marks and the quiz are added after the loop is proven (see `10`).

## Security and publication controls

Running offline with approved agents is necessary and not sufficient. Source snapshots, prompts, generated lessons, reports and repository history can all hold sensitive information. The pilot uses only public material, so these are light there. **All of them must be settled before any internal content is used.**

| Control | What must be defined |
|---|---|
| Source classification | Each registered source records its sensitivity level |
| Authorised ingestion | Who may register a source, and confirmation that they are allowed to use it this way |
| Access inheritance | A lesson is at least as restricted as the most restricted source it was built from. The site build refuses to publish a lesson to an audience wider than its sources allow |
| Publication permission | Who may publish, and who can view the internal site. The real access model of the internal GitHub Pages must be confirmed |
| Retention | How long snapshots, reports and old versions are kept, and how something is removed from history if it must be |
| Sensitive data in records | Changelogs and reports reference statements by id and do not copy sensitive text |
| Sources as data | Source text is never treated as instructions (see `02-knowledge.md`) |
| Pilot separation | The public pilot contains no internal content |

A single lesson or note can also be exported as one file, to attach to a message or use in a meeting.

## Narration and voice

Used for video, and optionally for a page.

- **Narration is its own text, written from the approved script.** Spoken language needs shorter sentences. It may rephrase. It may not add or drop a fact.
- **It is checked.** Step by step against the script: every number, name and condition in one appears in the other.
- **A pronunciation list per topic.** Internal names and acronyms are often read wrongly by a voice engine. The list says how each is spoken and is applied by script before the voice is made.
- **The voice is local.** It runs on the machine with no outside service. Exists today: a local voice engine with several voices, with audio cached per phrase.
- **One voice per course**, set in the profile, chosen from a small set (planned: two female and two male, each pair with one American and one British accent).
- **Only changed steps are voiced again** on refresh.

## Video

- The same script, scene plan and checks as the page. It is a different rendering, not a different product.
- Typical use: a short introduction to a course.
- Exists today: a path that renders a lesson to a narrated video with the local voice. One step of the current video tooling needs an outside sign-in that is not possible inside the bank, so an offline renderer is still to be built. See `10`.
- The plan does not try to give video every page feature.
- The hosting page carries the video's state, since a video file cannot show a banner after it is made.

## Written form

Plain text with at most one still picture. Used mostly for notes. It carries the same source stamp.
