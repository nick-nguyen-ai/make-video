#!/usr/bin/env python3
"""Generate the narration from narration.json, one clip per phrase, joined per scene.

    python scripts/make_voice.py            # every scene
    python scripts/make_voice.py s06 s07    # only these (after editing their text)

narration.json (project root):

    { "engine": "kokoro", "voice": "af_heart", "speed": 0.92, "gap": 0.3, "loudness": -17.5,
      "say": { "npm ci": "N P M C I" },
      "scenes": [ ["First phrase of scene 1.", "Second phrase."], ["Scene 2 ..."] ] }

One scene per lesson step, in order. Each phrase is a cue point the picture can change on
(assets/beats.js), so split where something should happen on screen. `say` replaces words the
voice mispronounces, for the audio only.

Writes assets/voice/sNN.wav and assets/voice/timing.js (window.VO: scene lengths and cue times).
Phrases are cached by text, voice and speed: changing one sentence re-generates one clip.

The voice runs on this machine. `engine`:
  kokoro   Kokoro-82M through the HyperFrames CLI installed here (`node scripts/hf.mjs tts`, offline);
           needs kokoro-onnx, and the model in ~/.cache/hyperframes/tts (fetched once when the
           machine is set up: the offline guard refuses the download at voice time).
  command  any local TTS: set "command" to a template with {text}, {out} and {voice}, for example
           "piper --model voices/en.onnx --output_file {out} --text {text}".
  recorded your own recordings: put assets/voice/recorded/sNN-K.wav (scene NN, phrase K) and they
           are used as they are, only levelled.
Needs ffmpeg and ffprobe on PATH.
"""
import hashlib
import json
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "voice"
CACHE = OUT / "parts"
# the installed CLI, offline (never npx): see scripts/hf.mjs
HF = ["node", str(ROOT / "scripts" / "hf.mjs")]
WORD = 0.4   # seconds a word, for the silent engine


def duration(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def spoken(text: str, say: dict) -> str:
    for word, sound in say.items():
        text = text.replace(word, sound)
    return text


def synth(cfg: dict, sid: str, k: int, text: str) -> Path:
    engine = cfg.get("engine", "kokoro")
    if engine == "recorded":
        src = OUT / "recorded" / f"{sid}-{k}.wav"
        if not src.exists():
            sys.exit(f"missing recording {src}")
        return src
    voice, speed = cfg.get("voice", "af_heart"), cfg.get("speed", 0.92)
    said = spoken(text, cfg.get("say", {}))
    key = hashlib.sha1(json.dumps([engine, voice, speed, said, cfg.get("command")]).encode()).hexdigest()[:16]
    part = CACHE / f"{key}.wav"
    if part.exists():
        return part
    if engine == "kokoro":
        cmd = HF + ["tts", said, "-v", voice, "-s", str(speed), "-o", str(part), "--json"]
    elif engine == "command":
        cmd = [a.format(text=said, out=str(part), voice=voice) for a in shlex.split(cfg["command"])]
    else:
        sys.exit(f'unknown engine "{engine}" (use kokoro, command, recorded or silent)')
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0 or not part.exists():
        sys.exit(f"voice failed for {sid} phrase {k}: {(r.stderr or r.stdout).strip()[:400]}")
    return part


def silent_scene(cfg: dict, phrases: list[str]) -> dict:
    gap, cues, t = cfg.get("gap", 0.3), [], 0.0
    for text in phrases:
        d = max(1.0, WORD * len(text.split()))
        cues.append({"text": text, "start": round(t, 3), "end": round(t + d, 3)})
        t += d + gap
    return {"file": None, "duration": round(t - gap, 3), "cues": cues}


def make_scene(cfg: dict, sid: str, phrases: list[str]) -> dict:
    if cfg.get("engine") == "silent":
        return silent_scene(cfg, phrases)
    gap = cfg.get("gap", 0.3)
    silence = CACHE / f"gap-{gap}.wav"
    if not silence.exists():
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
                        "-t", str(gap), "-c:a", "pcm_s16le", str(silence)], check=True)
    seq, cues, t = [], [], 0.0
    for k, text in enumerate(phrases, 1):
        part = synth(cfg, sid, k, text)
        d = duration(part)
        cues.append({"text": text, "start": round(t, 3), "end": round(t + d, 3)})
        if seq:
            seq.append(silence)
        seq.append(part)
        t += d + gap
    listing = CACHE / f"{sid}.txt"
    listing.write_text("".join(f"file '{q.as_posix()}'\n" for q in seq))
    target = OUT / f"{sid}.wav"
    # level every scene the same, with a peak limit; effects sit under the voice
    norm = f"loudnorm=I={cfg.get('loudness', -17.5)}:TP=-1.5:LRA=11"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(listing),
                    "-af", norm, "-ar", "44100", "-ac", "1", "-c:a", "pcm_s16le", str(target)], check=True)
    return {"file": f"assets/voice/{sid}.wav", "duration": round(duration(target), 3), "cues": cues}


def main() -> int:
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        sys.exit("ffmpeg and ffprobe must be on PATH")
    cfg = json.loads((ROOT / "narration.json").read_text(encoding="utf-8-sig"))
    scenes = {f"s{i:02d}": phrases for i, phrases in enumerate(cfg["scenes"], 1)}
    for sid, phrases in scenes.items():
        if not phrases or not all(isinstance(p, str) and p.strip() for p in phrases):
            sys.exit(f"{sid}: every scene needs at least one non-empty phrase")
        words = sum(len(p.split()) for p in phrases)
        if words > 26:
            print(f"warning: {sid} is {words} words; about 19 is comfortable, 26 the most a scene carries")
    CACHE.mkdir(parents=True, exist_ok=True)
    wanted = sys.argv[1:] or list(scenes)
    timing_path = OUT / "timing.json"
    timing = json.loads(timing_path.read_text(encoding="utf-8-sig")) if timing_path.exists() else {}
    for sid in wanted:
        if sid not in scenes:
            sys.exit(f"no scene {sid} (there are {len(scenes)})")
        timing[sid] = make_scene(cfg, sid, scenes[sid])
        print(sid, timing[sid]["duration"], "s", flush=True)
    timing = {k: timing[k] for k in scenes if k in timing}
    timing_path.write_text(json.dumps(timing, indent=1))
    (OUT / "timing.js").write_text("window.VO = " + json.dumps(timing, indent=1) + ";\n")
    missing = [k for k in scenes if k not in timing]
    if missing:
        print("not generated yet:", " ".join(missing))
    print("total voice", round(sum(v["duration"] for v in timing.values()), 2), "s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
