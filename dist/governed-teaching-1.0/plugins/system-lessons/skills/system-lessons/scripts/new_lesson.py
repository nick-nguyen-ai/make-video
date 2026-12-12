#!/usr/bin/env python3
"""Create a new lesson folder from the template.

    python new_lesson.py <target-dir> [--example order-flow] [--force]

The folder gets index.html, styles.css and engine/ from the template, plus a
lesson.js: a copy of the named example (with its code-runs.js and grounding.md,
when it has them), or a small starter lesson in the classic look.
Open index.html directly in a browser; no server or build is needed.

Examples: order-flow, github-actions, big-o (lessons, isometric);
journey-flat (a film for leaders: kit look, flat view, phone screens and a zoom)
and decorator-flat (a film for engineers: real code and its console).
A film starts from a flat example: the starter is not in the kit look.
"""
import argparse
import shutil
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
TEMPLATE = SKILL / "template"
EXAMPLES = SKILL / "examples"

STARTER = """/*
 * Lesson format: see references/lesson-format.md in the system-lessons skill.
 * This starter is the classic look. For the kit look add theme: 'kit' and name nodes by kit
 * component id (scripts/kit_parts.py lists them); for a film add view: 'flat' too, or start from
 * an example: new_lesson.py <dir> --example journey-flat (screens, a zoom) or decorator-flat (code).
 */
(function () {
  const seq = window.Lessons.seq;

  window.LESSON = {
    title: 'New lesson',
    eyebrow: 'Team · Lesson 1',
    summary: 'One sentence on what the reader will understand by the end.',
    minutes: 5,
    level: 'Onboarding',

    nodes: {
      client: { kind: 'client', x: 0, y: 2, label: 'Client' },
      api: { kind: 'service', x: 4.8, y: 2, label: 'API' },
      db: { kind: 'db', x: 4.8, y: 7.6, label: 'Database' },
    },
    links: [
      { from: 'client', to: 'api' },
      { from: 'api', to: 'db' },
    ],
    metrics: [{ id: 'latency', label: 'Latency', unit: 'ms' }],
    learn: [{ text: 'What the API does with a request', step: 2 }],

    steps: [
      {
        title: 'A request arrives',
        short: 'Request',
        tag: 'Problem',
        add: ['client', 'api'],
        body: '<p>Describe the starting situation in two or three sentences.</p>',
        status: { client: 'active' },
        flows: seq({ from: 'client', to: 'api', label: 'GET /items' }),
      },
      {
        title: 'The API reads the database',
        short: 'Read',
        tag: 'How it works',
        add: ['db'],
        body: '<p>Explain the one new thing this step shows.</p>',
        key: { label: 'Key idea', text: 'The single sentence to remember.' },
        status: { api: 'active' },
        metrics: { latency: 12 },
        flows: seq(
          { from: 'api', to: 'db', label: 'SELECT' },
          { from: 'db', to: 'api', kind: 'res', label: '20 rows' },
          { from: 'api', to: 'client', kind: 'res', label: '200 OK' },
        ),
      },
    ],
  };
})();
"""


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target", type=Path)
    ap.add_argument("--example", help="start from an example in examples/ (order-flow, journey-flat, decorator-flat, ...)")
    ap.add_argument("--force", action="store_true", help="overwrite engine files in an existing folder (lesson.js is kept)")
    args = ap.parse_args()

    target: Path = args.target.resolve()
    if target.exists() and any(target.iterdir()) and not args.force:
        print(f"{target} is not empty. Use --force to refresh the engine files (lesson.js is kept).", file=sys.stderr)
        return 1
    target.mkdir(parents=True, exist_ok=True)

    shutil.copy2(TEMPLATE / "index.html", target / "index.html")
    shutil.copy2(TEMPLATE / "styles.css", target / "styles.css")
    if (TEMPLATE / "kit.css").exists():   # the design-system kit, from import_kit.py; used by theme 'kit'
        shutil.copy2(TEMPLATE / "kit.css", target / "kit.css")
    shutil.copytree(TEMPLATE / "engine", target / "engine", dirs_exist_ok=True)

    lesson = target / "lesson.js"
    if not lesson.exists():
        if args.example:
            src = EXAMPLES / args.example / "lesson.js"
            if not src.exists():
                names = ", ".join(sorted(p.name for p in EXAMPLES.iterdir() if p.is_dir()))
                print(f"No example named {args.example!r}. Available: {names}", file=sys.stderr)
                return 1
            shutil.copy2(src, lesson)
            # what the example's checks need beside it: the console's real output, the grounding table
            for extra in ("code-runs.js", "grounding.md"):
                if (src.parent / extra).exists() and not (target / extra).exists():
                    shutil.copy2(src.parent / extra, target / extra)
        else:
            lesson.write_text(STARTER, encoding="utf-8")

    print(f"Lesson ready: {target / 'index.html'}")
    print(f"Edit: {lesson}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
