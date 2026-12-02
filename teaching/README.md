# Teaching library

Notes, lessons and courses built from source material, with every fact traced to an exact passage
of a named source version. This folder is the pilot workspace of the governed teaching plugin.

- `plugin/` - the installable plugin, self-contained. Start with `plugin/README.md`; the entry skill is `plugin/skills/teach/SKILL.md`, and each stage skill keeps its own prompts.
- `plugin/scripts/` - the deterministic steps the skills call. `python -m pytest plugin/scripts/tests` runs their tests.
- `plugin/FIELD-NOTES.md` - what went wrong during the pilot and the rule that prevents it.
- `tools/` - only the pilot's one-off fix scripts (`_pilot_fix*.py`), kept for the record.
- `components/` - the component library metadata used to pick drawings.
- `pydantic-ai/` - the pilot topic: sources, knowledge bundle, evaluation, a note and a course.
- `site/` - the built static site. Open `site/index.html`, or serve the folder with GitHub Pages.

## Common commands

Run from this folder (the workspace), or pass `--workspace <this folder>` from anywhere.

```
python plugin/scripts/teach.py register <topic> --version <v> --from <topic>/sources/incoming/<v>
python plugin/scripts/teach.py bundle <topic> --version <v>
python plugin/scripts/teach.py eval-prepare <topic>
python plugin/scripts/teach.py eval-score <topic>
python plugin/scripts/teach.py check-script <topic> --lesson <lesson-dir>
python plugin/scripts/teach.py check-scene-plan <topic> --lesson <lesson-dir>
python plugin/scripts/teach.py check-scene <topic> --lesson <lesson-dir>
python plugin/scripts/packs.py <topic> <lesson-dir> ...
python plugin/scripts/gates.py <topic> <lesson-dir> --reader-file <name>
python plugin/scripts/teach.py freshness <topic> --version <new-v>
python plugin/scripts/site.py .
```

The lesson pages are drawn by the `system-lessons` engine (kept outside this folder for the
pilot). Its `build.py` turns a lesson's `page/lesson.js` into one HTML file.

## Status

Pilot. Built and checked by AI agents in review mode. It has not been reviewed by a person, and it
is not approved for production or for internal use.
