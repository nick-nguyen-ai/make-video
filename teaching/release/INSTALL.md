# Governed teaching 1.0 - install guide

For the engineer who installs this on a laptop with no internet. Read it once from top to bottom.

## What this is

One folder with two Claude Code plugins and the design kit:

- **governed-teaching** turns source documents (docs, code, a textbook) into grounded notes, lessons,
  courses and short videos. Every fact is traced to a source passage, and every stage passes a gate.
- **system-lessons** is the page engine. It draws the animated, step-by-step lesson pages, the
  narrated videos, and short films in a flat 2D view (code, an agent flow, a user journey).
- **The kit** (`plugins/governed-teaching/kit/`) holds the drawing components, the colours and the
  fonts. The plugins use it by default.

Everything runs on the laptop. The plugins fetch nothing from the network at run time. The only thing
that leaves the laptop is the conversation with the Claude model, through your approved Claude Code
setup.

```
governed-teaching-1.0/
  .claude-plugin/marketplace.json   one marketplace that lists both plugins
  INSTALL.md                        this guide
  LICENSES.md                       third-party licences
  SHA256SUMS.txt                    a checksum for every file
  plugins/governed-teaching/        skills, checklists, scripts, MCP server, samples, kit/
  plugins/system-lessons/           the page engine skill, its template, scripts and video template
```

## Requirements

**Core** (needed for lesson pages):

| Need | Version | Used for |
|---|---|---|
| Claude Code | current | runs the skills |
| Python | 3.10 or newer, on PATH as `python` | every script and the MCP server |
| PyYAML | any recent | reading topic and profile files |
| Node.js | 18 or newer (LTS) | checking and building pages |
| Google Chrome or Microsoft Edge | current | pictures of each step and the page checks |

**Optional** (needed only for the narrated voice and the video):

| Need | Version | Used for |
|---|---|---|
| ffmpeg (with ffprobe) | any recent | joining and measuring sound, encoding video |
| HyperFrames CLI | 0.9.80 or newer (0.9.106 tested), installed with npm | rendering video, running the voice |
| chrome-headless-shell | the build the CLI expects | capturing video frames |
| Kokoro voice model | `kokoro-v1.0.onnx` and `voices-v1.0.bin` (with voice `am_puck`) | the local voice |
| kokoro-onnx, soundfile | recent | running the Kokoro model from Python |

A laptop without the optional parts still builds pages. The doctor says which parts are missing.

## Getting the requirements with no internet

Ask for each one from your internal package mirror or software catalogue. These are the package names:

- **Python**: the CPython installer for your OS (3.10 or newer). Tick "add to PATH" on Windows.
- **PyYAML**: Python package `PyYAML`, from the internal PyPI mirror: `python -m pip install PyYAML`.
- **Node.js**: the Node.js LTS installer (Windows `.msi`, Linux package `nodejs`).
- **Chrome or Edge**: from the internal software catalogue. Edge is already on most Windows laptops.
- **ffmpeg**: package `ffmpeg` (Windows: the `Gyan.FFmpeg` build or your mirror's zip). Put its `bin`
  folder on PATH.
- **HyperFrames CLI**: npm package `hyperframes`, from the internal npm mirror:
  `npm install -g hyperframes@0.9.106`. Never run it with `npx`; the scripts run the installed copy.
  If the CLI is only in the npx cache, keep it once per machine with no download:
  `node <video-folder>/scripts/hf.mjs pin` (the doctor prints the full command). It copies the CLI to
  `%LOCALAPPDATA%\system-lessons\` (`~/.local/share/system-lessons/` elsewhere) and every video uses it.
- **chrome-headless-shell**: the "Chrome for Testing" headless shell archive for your platform. Unpack
  it to `~/.cache/hyperframes/chrome/chrome-headless-shell/<platform>-<version>/`, or set
  `HYPERFRAMES_BROWSER_PATH` to an installed Chrome.
- **Kokoro model**: the two files `kokoro-v1.0.onnx` and `voices-v1.0.bin`, from your internal artifact
  store. Put them in `~/.cache/hyperframes/tts/models/` and `~/.cache/hyperframes/tts/voices/`.
- **kokoro-onnx and soundfile**: Python packages `kokoro-onnx` and `soundfile`, from the internal PyPI
  mirror. They bring `onnxruntime` and `espeakng-loader` with them.

`~` is your home folder (`C:\Users\<you>` on Windows).

## Install

1. Unzip `governed-teaching-1.0.zip` to a folder that stays, for example `C:\tools\governed-teaching-1.0`.
   Optional: check the files against `SHA256SUMS.txt`.
2. Add the marketplace and install both plugins:

   ```
   claude plugin marketplace add C:\tools\governed-teaching-1.0
   claude plugin install governed-teaching@governed-teaching
   claude plugin install system-lessons@governed-teaching
   ```

   Claude Code reads the plugins from this folder, so keep it where it is (to move it, remove the
   marketplace, move the folder and add it again). Install both: the teaching plugin finds the page
   engine next to it.
3. Restart Claude Code. Run `/plugin` and check that both are listed and enabled, and that the
   `lesson-components` MCP server is connected.

## Update from an earlier version

Unzip the new bundle over the same folder, then run:

```
claude plugin marketplace update governed-teaching
claude plugin update governed-teaching@governed-teaching
claude plugin update system-lessons@governed-teaching
```

Restart Claude Code and run the setup check again. Every video made with 1.0.6 was checked for
contrast on the wrong frames. Refresh its renderer and build it again:
`python <engine>/scripts/new_video.py <lesson> <video-folder> --refresh` (narration and beats are
kept), then `node <video-folder>/scripts/build.mjs`, the checks and the render.

## Check the setup

```
python C:\tools\governed-teaching-1.0\plugins\governed-teaching\scripts\doctor.py
python C:\tools\governed-teaching-1.0\plugins\governed-teaching\scripts\doctor.py --offline
```

- It prints PASS or FAIL for each requirement, and how to fix each FAIL.
- It prints the kit and engine folders it found.
- `CORE` items are needed for pages. `OPTIONAL` items are needed only for voice and video.
- `--offline` also builds the sample lesson page with no network, checks that the page and the code
  name no web address they would fetch, and takes one picture of the page.
- It exits with 0 when every core (and offline) item passes, even if optional items fail.

Inside Claude Code you can also ask: "run the governed-teaching doctor".

## First run

1. Make a workspace folder, for example `C:\work\teaching`. All topics, courses and the built site
   live there, never inside the plugin.
2. Copy `plugins/governed-teaching/samples/topic-template/` to `C:\work\teaching\<topic>\` and edit
   `topic.yaml` (title, description, source name) and `profile.yaml` (level, outputs).
3. Put the source files, as Markdown (`.md`, headings kept), in
   `C:\work\teaching\<topic>\sources\incoming\<version>\`. A saved web page can be turned into
   Markdown with `plugins/governed-teaching/scripts/html_to_text.py`.
4. Open Claude Code in the workspace folder and ask, for example:

   > Use the teach skill to make a beginner lesson on <topic> from the sources in <topic>/sources/incoming/v1.

5. The run stops when a person must decide: approving the question set, a gap in the source, or a gate
   that still fails after two checker rounds (see `<workspace>/_review/`). Answer, then ask it to go on.
6. The page is in `<topic>/courses/<course>/lessons/<lesson>/page/dist/`. It is one HTML file that
   opens from disk.

Start with one lesson before a course. Read `plugins/governed-teaching/README.md` and `RULES.md` for
how the gates work.

## Use a different kit

The scripts and the MCP server use the bundled kit by default. To use another kit, set
`LESSON_KIT_DIR` to the folder that holds its `components.json`, for example:

```
setx LESSON_KIT_DIR C:\kits\my-kit          (Windows, then open a new terminal)
export LESSON_KIT_DIR=/opt/kits/my-kit      (Linux or macOS)
```

Then rebuild the engine's drawing data from that kit, so pages draw its components:

```
python <system-lessons plugin>/skills/system-lessons/scripts/import_kit.py C:\kits\my-kit
```

`LESSON_ENGINE_DIR` does the same for the page engine (`.../skills/system-lessons/template/engine`).
Run the doctor again after any change: it prints which kit and engine it uses.

## Models

- The main session (the builder) works best on **Opus 5.5**; **Sonnet 5.5** also works.
- The checkers are fresh subagents. They run on **Sonnet** by default (see `RULES.md`, "Prices").
- The checkers must be able to open images (the visual check reads step pictures).
- The plugins call no model themselves. All model use goes through Claude Code.

## Cost

Expect about **$15 to $27 for a 5-lesson course** at API list prices. This is an estimate. The one
measured run (an intro and 5 lessons, about 9.7 million tokens) cost about $30 to $40, and about a third
of that was avoidable. Each stage writes `cost.json`, and `verify_stage.py` prints
its dollar figure. Prices are in `RULES.md`, "Prices"; update them when list prices change.

## Troubleshooting

| What you see | What to do |
|---|---|
| doctor: `component kit` FAIL | the kit folder is missing or `LESSON_KIT_DIR` points at the wrong folder |
| doctor: `page engine` FAIL | install the `system-lessons` plugin from the same bundle, or set `LESSON_ENGINE_DIR` |
| doctor: `MCP server` FAIL, or `/plugin` shows the server as failed | `python` must start Python 3.10+; on Linux or macOS link `python` to `python3`. Run `python <plugin>/mcp/rank_server.py` by hand and read the error |
| `Node.js not found` | install Node.js and open a new terminal so PATH is read again |
| `No Chrome or Edge found` | install one, or set `LESSON_CHROME` to the browser's `.exe` |
| `HyperFrames CLI (pinned or installed copy, not npx)` FAIL | run the `hf.mjs pin` command the doctor prints, or `npm install -g hyperframes@0.9.106` from the mirror |
| `no Kokoro model ...: it would be downloaded` | copy the two model files into `~/.cache/hyperframes/tts/` as above |
| video: `offline: N request(s) tried to reach the network` | something in the video folder names a web address; `offline.log` lists it |
| a gate keeps failing | read `<workspace>/_review/<target>-open.md`; a person decides there |
| `python` opens the Microsoft Store on Windows | turn off the "App execution aliases" for python, or install Python with "add to PATH" |

## Status

Version 1.1.0. Pilot: built and checked by AI agents in review mode, not yet reviewed by a person, and not
approved for production or internal use. Use review mode (a person passes every stage) until your own
reviewers have approved it.
