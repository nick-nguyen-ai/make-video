---
name: publish
description: Release governed teaching lessons - run the required freshness check, write the course changelog entry by script, build the static teaching site (only lessons with complete gate evidence, each stamped with its source version and state), and pass the release done gate. Use when asked to publish, release or rebuild the teaching site after lessons have passed their gates.
---

# Publish: build the site

Read `../../RULES.md` and `../../FIELD-NOTES.md` first. Run every command from the workspace folder.

- Inputs: every lesson's `verify_stage.py build` prints PASS (a note: `verify_stage.py write-script`);
  `course.json`; `T/topic.yaml`; `T/profile.yaml`.
- Outputs: `T/evaluation/freshness.json` and changelog entries (script); `site/` (script).
- Gate: `../../checklists/release.md`.

## Steps

1. **Sources allowed.** Read the `sensitivity` column of `T/sources/register.csv`. If any value is not
   `public`, stop and ask a person who may see the lessons (no script decides this yet).
2. **Freshness.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/teach.py" freshness T --version V` with the
   newest registered version. Expect a counts line ending `| flagged lessons: 0`. A flagged lesson
   goes to skill `refresh`; it is published with its state shown, never as current.
3. **Changelog.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/teach.py" log T --folder T/courses/<course> --title "Version <x> published" --line "<lessons>" --line "<gate results and isolation test scores>" --line "profile: <mode, level, look>" --who "<role or person>"`.
   Expect one line, `logged in <course folder>/CHANGELOG.md: <date> - Version <x> published (...)`, and
   run it once (`not logged again` means the same entry is already the newest).
4. **Site.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/site.py" .`. Expect `site built: N topics -> ...`.
   A `left out of ...` line names a lesson with missing evidence or page: report it, never force it in.
5. **Done gate.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/verify_stage.py" publish T`.
   Expect `verify_stage publish T: PASS`. You are not done until it prints PASS. It runs the build
   gate of every lesson again and checks that no site page loads anything from another host.
6. **Look.** Open `site/index.html` and each course page: sidebar order, source stamp (version, last
   checked date, state), source links, quiz. Report anything that does not match.
7. **Commit** (in review mode, only after a person's yes). The message starts with the topic and
   course name and repeats the changelog line. Pushing to the hosting branch is left to a person.

## Quarantine and withdrawal

- A lesson whose statements changed materially shows as quarantined on the next build, with no
  approval needed. Report it as "quarantine pending" until the live page shows the notice.
- Permanent withdrawal needs the approver (case 4). No script sets `state` in `gates.json` yet: ask
  and report; never edit `gates.json` by hand.

## When to stop for a person

Step 1 when a source is not public; withdrawal (case 4); a video nobody has listened to (note 32);
in review mode, after step 5 prints PASS and before the commit.
