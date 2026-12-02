# system-lessons

Animated, step-by-step lessons that explain how a system or process works. The reader clicks through
an isometric diagram: each step adds one component or one idea, packets travel between components,
a side card explains the step, and a strip of metrics changes as the story moves.

Each lesson is one data file (`lesson.js`). The engine, player and styles are shared. A build script
bundles a lesson into one self-contained HTML file you can attach, commit or publish.

## Install

From the governed-teaching release bundle, which lists this plugin in its own marketplace:
`claude plugin install system-lessons@governed-teaching` (see the bundle's `INSTALL.md`).

On its own, as a Claude Code plugin (from the source folder, which has its own marketplace manifest):

```bash
claude plugin marketplace add <path-or-git-url-of-this-folder>
claude plugin install system-lessons@system-lessons
```

Or link the skill folder directly (Windows, no admin rights needed):

```powershell
New-Item -ItemType Junction -Path "$HOME\.claude\skills\system-lessons" -Target "<this folder>\skills\system-lessons"
```

Needs Python 3.9+ for the scripts and Node.js for the lesson check (optional).

## Use

Ask Claude something like:

> Make a system lesson that explains how our image upload pipeline works, from the browser to the CDN.

Claude storyboards the steps, writes `lesson.js`, checks every step in a browser and builds the
shareable HTML file. Names are written on the components, notes and packet labels are placed in
free space, and the build fails if any text overlaps a component or other text. The skill's `SKILL.md` describes the workflow; `references/lesson-format.md` is
the data format.

By hand:

```bash
python skills/system-lessons/scripts/new_lesson.py lessons/my-topic --example order-flow
python skills/system-lessons/scripts/serve.py lessons        # http://localhost:4321/my-topic/
python skills/system-lessons/scripts/build.py lessons/my-topic   # lessons/my-topic/dist/my-topic.html
```

## Layout

```
.claude-plugin/              plugin + marketplace manifests
skills/system-lessons/
  SKILL.md                   workflow for the agent
  references/                lesson format, storyboarding guide, verification checklist, video guide
  template/                  index.html, styles.css, engine/ (shapes.js draws, layout.js places text
                             and audits overlaps, scene.js animates, player.js runs the page)
  examples/                  order-flow (backend request path), github-actions (beginner CI/CD)
  video/                     narrated-video renderer: template/ (film.js, schedule.js, build.mjs,
                             make_voice.py) and examples/ (narration + choreography for github-actions)
  scripts/                   new_video.py (scaffold a video from a lesson),
                             new_lesson.py, build.py (check, overlap audit, bundle), snapshot.py (screenshot every
                             step with headless Chrome/Edge), serve.py (no-cache live preview)
```
