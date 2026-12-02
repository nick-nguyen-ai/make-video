#!/usr/bin/env python3
"""Generate the narration with local Kokoro, one clip per phrase, and join each scene's phrases.

    python scripts/make_voice.py            # all scenes
    python scripts/make_voice.py s06 s07    # only these

Writes assets/voice/<scene>.wav and assets/voice/timing.js (window.VO), which the composition reads
for scene lengths and phrase cue times. Phrases are the cue points: the picture changes on them.
Needs ffmpeg/ffprobe on PATH and kokoro-onnx (pip install kokoro-onnx soundfile).
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "voice"
VOICE = "af_heart"
SPEED = 0.92
LOUDNORM = "loudnorm=I=-17.5:TP=-1.5:LRA=11"  # voice level for social video; effects sit under it
GAP = 0.3  # silence between phrases, seconds

SCENES = {
    "s01": ["You fixed a bug in the shopping cart, and ran git push.",
            "Now someone has to test it, build it, and ship it.",
            "Every single time."],
    "s02": ["To GitHub, your push is an event.",
            "GitHub Actions finds every workflow file that listens for it,",
            "and starts it."],
    "s03": ["Each job gets a runner:",
            "a brand-new machine that starts empty, and is thrown away afterwards.",
            "Test and lint run side by side."],
    "s04": ["Inside a job, steps run in order.",
            "Check out the code.", "Set up Node.", "Install.", "Then test."],
    "s05": ["On an empty machine, installing packages is slow.",
            "A cache keyed on your lockfile",
            "brings them back in seconds."],
    "s06": ["Then a test fails.",
            "The cart shows forty-two hundred dollars, instead of forty-two.",
            "The pull request gets a red X,",
            "and the merge is blocked."],
    "s07": ["You fix it, and push again.",
            "Everything reruns on its own,",
            "and the check turns green.",
            "That loop is continuous integration."],
    "s08": ["Merging to main is another event.",
            "A second workflow builds one Docker image,",
            "and stores it, tagged with the commit."],
    "s09": ["That image goes to staging first,",
            "using a password from the repo's secrets.",
            "Smoke tests confirm checkout still works."],
    "s10": ["Production waits for a person to approve.",
            "That's continuous delivery.",
            "Let it ship without asking,",
            "and it's continuous deployment."],
    "s11": ["So: you push,",
            "and the robot tests, builds, and ships, the same way every time.",
            "You just make the decisions."],
}

HF = ["node", str(Path.home() / ".claude/skills/hyperframes/scripts/plugin-cli.mjs")]


def duration(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def make_scene(sid: str, phrases: list[str]) -> dict:
    tmp = OUT / "parts"
    tmp.mkdir(parents=True, exist_ok=True)
    parts, cues, t = [], [], 0.0
    for i, text in enumerate(phrases):
        p = tmp / f"{sid}-{i + 1}.wav"
        subprocess.run(HF + ["tts", text, "-v", VOICE, "-s", str(SPEED), "-o", str(p), "--json"],
                       cwd=ROOT, check=True, capture_output=True)
        d = duration(p)
        cues.append({"text": text, "start": round(t, 3), "end": round(t + d, 3)})
        parts.append(p)
        t += d + GAP
    # join: phrase, gap, phrase... (same sample format as Kokoro writes)
    silence = tmp / "gap.wav"
    if not silence.exists():
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
                        "-t", str(GAP), "-c:a", "pcm_s16le", str(silence)], check=True)
    listing = tmp / f"{sid}.txt"
    seq = []
    for i, p in enumerate(parts):
        if i:
            seq.append(silence)
        seq.append(p)
    listing.write_text("".join(f"file '{q.as_posix()}'\n" for q in seq))
    target = OUT / f"{sid}.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(listing),
                    "-af", LOUDNORM, "-ar", "44100", "-ac", "1", "-c:a", "pcm_s16le", str(target)], check=True)
    return {"file": f"assets/voice/{sid}.wav", "duration": round(duration(target), 3), "cues": cues}


def main() -> int:
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg is not on PATH")
    wanted = sys.argv[1:] or list(SCENES)
    timing_path = OUT / "timing.json"
    timing = json.loads(timing_path.read_text()) if timing_path.exists() else {}
    for sid in wanted:
        timing[sid] = make_scene(sid, SCENES[sid])
        print(sid, timing[sid]["duration"], "s")
    timing = {k: timing[k] for k in SCENES if k in timing}
    timing_path.write_text(json.dumps(timing, indent=1))
    (OUT / "timing.js").write_text("window.VO = " + json.dumps(timing, indent=1) + ";\n")
    print("total voice", round(sum(v["duration"] for v in timing.values()), 2), "s")
    return 0


if __name__ == "__main__":
    os.chdir(ROOT)
    sys.exit(main())
