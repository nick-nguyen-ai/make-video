#!/usr/bin/env python3
"""Create (or refresh) a narrated-video project for a lesson.

    python new_video.py <lesson-dir> <video-dir> [--example github-actions] [--refresh]

The video project gets the renderer (assets/film.js, assets/schedule.js, compositions/diagram.html,
scripts/), a copy of the lesson and its engine (assets/lesson/; for a lesson in the kit look also
the kit's drawings and styles, engine/kit.js and kit.css), and two files you write:

    narration.json    what the voice says, one scene per lesson step, split into phrases
    assets/beats.js   when each thing in the lesson happens, as a phrase of that narration

Without --example both start as working placeholders (the step titles as narration, default
timing), so the pipeline runs end to end before you write a word. --example copies a finished
pair from video/examples/. --refresh re-copies the renderer and the lesson into an existing
project and keeps narration.json, assets/beats.js and the generated voice.

The project is offline: GSAP, the fonts (with their licences) and the kit ship in it, and this
script ends by running scripts/check_offline.mjs, which fails if anything in the project points at
an http(s) address. Render with `node scripts/hf.mjs render ...`: the CLI installed here, never npx.

Next: read references/video.md.
"""
import argparse
import datetime
import json
import shutil
import subprocess
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
TEMPLATE = SKILL / "video" / "template"
EXAMPLES = SKILL / "video" / "examples"
SFX = ["pop.mp3", "error.mp3", "ping.mp3", "whoosh-short.mp3"]
SFX_SOURCES = [Path.home() / ".claude/skills/media-use/audio/assets/sfx", Path.home() / ".agents/skills/media-use/audio/assets/sfx"]

READ_LESSON = (
    "const fs=require('fs');const w={};"
    "for(const f of [process.argv[1]+'/engine/shapes.js',process.argv[1]+'/lesson.js'])"
    "new Function('window','document',fs.readFileSync(f,'utf8'))(w,{});"
    "console.log(JSON.stringify({title:w.LESSON.title,theme:w.LESSON.theme||null,steps:w.LESSON.steps.map(s=>({title:s.title,add:s.add||[],scene:s.scene?s.scene.kind:null,"
    "sentences:(s.beats||[]).length?w.Lessons.bodySentences(s.body).map(x=>x.replace(/`/g,'')):null}))}))"
)

BEATS_HEAD = """/*
 * Choreography: when each thing in the lesson happens, as a cue in that scene's narration.
 * One entry per lesson step (assets/lesson/lesson.js), in order. An empty entry {} uses the
 * defaults: new nodes land on the first phrase, packets start 0.3 s into it, notes appear on the
 * second phrase, the key idea on the last. Every field is described in the skill's references/video.md.
 */
"""


def read_lesson(lesson: Path) -> dict:
    node = shutil.which("node")
    if not node:
        sys.exit("Node.js is needed to read the lesson")
    r = subprocess.run([node, "-e", READ_LESSON, str(lesson)], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(r.stderr.strip() or "could not read the lesson")
    return json.loads(r.stdout)


def starter_beats(info: dict) -> str:
    rows = []
    for i, step in enumerate(info["steps"]):
        title = step["title"].replace("*/", "")
        if step.get("scene"):
            # a scene step: its parts on cues, under a field named as its kind (references/video.md)
            fields = {"code": "lines, mark, console", "timeline": "bars, dots, rows, stop", "screen": "tap, state"}.get(step["scene"], "")
            rows.append(f"    {{ }}, // {i + 1} {title} (a {step['scene']} step: time it with {step['scene']}: {{ {fields} }})")
        elif step.get("sentences"):
            # the lesson's beats time this step from its sentences (schedule.js): no timing fields here
            rows.append(f"    {{ }}, // {i + 1} {title} (timed by its beats)")
        elif i == 0:
            enter = ", ".join(f"{json.dumps(n)}: 'start'" for n in step["add"])
            rows.append(f"    {{ // 1 {title}\n      enter: {{ {enter} }},   // on screen from the first frame (the thumbnail)\n      status: {{ cue: -1 }},\n    }},")
        else:
            rows.append(f"    {{ }}, // {i + 1} {title}")
    return BEATS_HEAD + "(function () {\n  window.BEATS = [\n" + "\n".join(rows) + "\n  ];\n})();\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("lesson_dir", type=Path)
    ap.add_argument("video_dir", type=Path)
    ap.add_argument("--example", help="start from video/examples/<name> (its narration and beats)")
    ap.add_argument("--refresh", action="store_true", help="update the renderer and the lesson copy; keep narration, beats and voice")
    args = ap.parse_args()

    lesson, video = args.lesson_dir.resolve(), args.video_dir.resolve()
    if not (lesson / "lesson.js").exists() or not (lesson / "engine" / "layout.js").exists():
        sys.exit(f"{lesson} is not a lesson built with the current engine (run new_lesson.py <dir> --force to refresh it)")
    exists = video.exists() and any(video.iterdir())
    if exists and not args.refresh:
        sys.exit(f"{video} is not empty. Use --refresh to update the renderer and lesson copy (narration and beats are kept).")
    if args.example and not (EXAMPLES / args.example).is_dir():
        sys.exit(f'no example "{args.example}" (have: {", ".join(p.name for p in EXAMPLES.iterdir() if p.is_dir())})')

    # renderer
    shutil.copytree(TEMPLATE, video, dirs_exist_ok=True)
    # the lesson and the engine parts the renderer shares with the page
    dest = video / "assets" / "lesson"
    dest.mkdir(parents=True, exist_ok=True)
    shutil.copy2(lesson / "lesson.js", dest / "lesson.js")
    for f in ("shapes.js", "layout.js"):
        shutil.copy2(lesson / "engine" / f, dest / f)
    # the kit look: the engine's kit drawings (kit.js) and the kit's tokens, art and fonts (kit.css),
    # both generated by import_kit.py and used as they are, never a second copy of the art
    # and the console output of the lesson's code steps (code-runs.js, written by code_runs.py)
    kit = {"kit.js": lesson / "engine" / "kit.js", "kit.css": lesson / "kit.css", "code-runs.js": lesson / "code-runs.js"}
    for name, src in kit.items():
        if src.exists():
            shutil.copy2(src, dest / name)
        elif (dest / name).exists():
            (dest / name).unlink()
    # sound effects come from the HyperFrames media skill when it is installed; the film is fine without them
    sfx = video / "assets" / "sfx"
    sfx.mkdir(parents=True, exist_ok=True)
    source = next((p for p in SFX_SOURCES if p.is_dir()), None)
    copied = 0
    for name in SFX:
        if source and (source / name).exists():
            shutil.copy2(source / name, sfx / name)
            copied += 1

    info = read_lesson(lesson)
    narration, beats = video / "narration.json", video / "assets" / "beats.js"
    if not (args.refresh and narration.exists()):
        if args.example:
            shutil.copy2(EXAMPLES / args.example / "narration.json", narration)
        else:
            narration.write_text(json.dumps({
                "engine": "kokoro", "voice": "af_heart", "speed": 0.92, "gap": 0.3, "loudness": -17.5, "say": {},
                # a step with beats is narrated by its card's body sentences, one phrase each (its beats land on them)
                "scenes": [s["sentences"] or [s["title"] + "."] for s in info["steps"]],
            }, indent=2) + "\n", encoding="utf-8")
    if not (args.refresh and beats.exists()):
        if args.example:
            shutil.copy2(EXAMPLES / args.example / "beats.js", beats)
        else:
            beats.write_text(starter_beats(info), encoding="utf-8")
    meta = video / "meta.json"
    if not meta.exists():
        meta.write_text(json.dumps({"id": video.name, "name": video.name, "createdAt": datetime.datetime.now(datetime.timezone.utc).isoformat()}, indent=2) + "\n")

    # nothing in the project may point outside this machine
    check = subprocess.run([shutil.which("node"), str(video / "scripts" / "check_offline.mjs"), str(video)], capture_output=True, text=True)
    if check.returncode != 0:
        sys.exit((check.stderr or check.stdout).strip() or "the offline check failed")

    scenes = len(json.loads(narration.read_text(encoding="utf-8-sig"))["scenes"])
    print(f"Video project ready: {video}")
    print(f"  lesson: {info['title']} ({len(info['steps'])} steps, {info.get('theme') or 'paper'} look); narration: {scenes} scenes; sound effects: {copied} of {len(SFX)}")
    print("  offline: no external addresses (GSAP, the fonts" + (" and the kit" if (dest / "kit.css").exists() else "") + " ship in the project)")
    if scenes != len(info["steps"]):
        print(f"  warning: narration.json has {scenes} scenes but the lesson has {len(info['steps'])} steps; they must match")
    if not copied:
        print("  no sound effects found (HyperFrames media-use skill not installed); the film will have voice only")
    print("Next: write narration.json, then python scripts/make_voice.py, then node scripts/build.mjs,")
    print("      then node scripts/hf.mjs render ... (see references/video.md)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
