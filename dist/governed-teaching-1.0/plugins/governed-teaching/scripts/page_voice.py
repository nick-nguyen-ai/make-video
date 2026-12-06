"""The page's optional voice: each step's card read aloud, offline, with the local Kokoro voice.

Usage (from the workspace folder):
    python <plugin>/scripts/page_voice.py make  <lesson> [--voice am_puck] [--speed 0.92] [--bitrate 48k]
    python <plugin>/scripts/page_voice.py check <lesson>

make   For every step of <lesson>/script.json it speaks the step title, then the body paragraphs: the
       words of the step card (not the background line, not the key idea). Each part is spoken by
       Kokoro through the video template's offline runner (scripts/hf.mjs: the installed CLI, every
       web request refused and logged), sentence by sentence with the same voice and speed, joined with
       a short pause (SENTENCE_GAP inside a paragraph, GAP between the title, paragraphs and bridges),
       levelled, and encoded as compact mono MP3. Writes <lesson>/page/voice/step-NN.mp3, voice.json
       (the manifest: step, text spoken, file, duration, text hash, and `sentences`: when each sentence
       starts and ends in the step's sound) and voice.js (the same, for the page opened from disk). The
       engine plays a step's beats at the start of their sentences. The engine's
       build.py inlines them as data: URIs, and the page gets its Voice button. A step whose text,
       voice, speed and bitrate are unchanged keeps its file, so a second run changes nothing.
       Anything that tries to reach the network stops the run.
check  The spoken text of every step equals the words of the page's step card (title and body
       paragraphs in page/lesson.js), word for word; the text hashes, the files and voice.js agree
       with the manifest; the sentence times, where the manifest has them, say the same words in order,
       never go back and end within the sound. verify_stage build runs it on every lesson that has a voice.

Sentences in voice.json, per step, in the order spoken:
    {"part": "before", "bridge": true, "text": ..., "start": 0.0, "end": 2.31}
    {"part": "title", "text": ..., "start": 2.66, "end": 3.9}
    {"part": "body", "n": 1, "text": ..., "start": 4.25, "end": 9.8}      n: the card's body sentence, from 1
    {"part": "after", "bridge": true, ...}
Body sentences are split as facts.sentences splits them, paragraph by paragraph; a beat in the scene
plan names one by its n. Bridges never carry beats.

Bridges (optional, spoken only): <lesson>/page/voice/bridges.json gives a step a "before" line that
recalls the previous step and an "after" line that says what the next step covers (the last step's
"after" closes the lesson):
    {"steps": [{"step": 1, "after": "..."}, {"step": 2, "before": "...", "after": "..."}, ...]}
The card on screen does not change. The voice says before, then the card word for word, then after;
the manifest keeps the bridges apart from the card ("before", "card", "after"). Every bridge line must
pass bridge_problems(): one sentence of at most 25 words; no digits or number words; nothing
code-shaped; every capitalised or technical word in the title or card of the step it refers to; no
em dash. make stops before speaking when a line fails, and check reports it. In a lesson with a
storyboard, a card that ends on a hand-over question takes no bridge on either side of that link: no
"after" on that step and no "before" on the next. The question is the link; only the last step's closing
"after" line stays. A step without a hand-over question (at most half of them) keeps its bridges: the
next step's pick-up and its bridge link it. A lesson from before storyboards keeps every bridge.

Needs node, ffmpeg and ffprobe, and the Kokoro model already in ~/.cache/hyperframes/tts.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
VOICE, SPEED, BITRATE = "am_puck", 0.92, "48k"   # the course intro's narration voice
GAP = 0.35                                        # seconds between the title, each paragraph and a bridge
SENTENCE_GAP = 0.2                                # seconds between two sentences of one paragraph
TIMING = "sentences-1"                            # how the sound is cut; part of each step's key
LOUDNESS = -17.5
WORDS_PER_SECOND = (1.2, 4.5)                     # outside this the synthesis likely cut or stalled


# ---------- the words ----------

def spoken_parts(step: dict) -> list[str]:
    """What is read for one script step: the title, then each body paragraph, as the card shows them
    (backticks are code marks on the page, not words)."""
    return [step["title"].replace("`", "")] + [p.replace("`", "") for p in step["body"]]


def body_sentences(step: dict) -> list[str]:
    """The card's body sentences, in order, as the voice speaks them and as beats number them (from 1)."""
    from facts import sentences
    return [x.replace("`", "") for p in step["body"] for x in sentences(p)]


def spoken_pieces(step: dict, bridge: dict) -> list[dict]:
    """Every piece the voice says for one step, in order: {part, text, n?, bridge?, gap} where gap is
    the pause before it. Each piece is spoken on its own."""
    from facts import sentences
    out = []
    if bridge.get("before"):
        out.append({"part": "before", "bridge": True, "text": bridge["before"], "gap": 0.0})
    out.append({"part": "title", "text": step["title"].replace("`", ""), "gap": GAP if out else 0.0})
    n = 0
    for p in step["body"]:
        for k, x in enumerate(sentences(p)):   # split with the code marks, as the engine does
            n += 1
            out.append({"part": "body", "n": n, "text": x.replace("`", ""), "gap": GAP if k == 0 else SENTENCE_GAP})
    if bridge.get("after"):
        out.append({"part": "after", "bridge": True, "text": bridge["after"], "gap": GAP})
    return out


def spoken_text(parts: list[str]) -> str:
    """The parts as one text; the title gets a full stop so the voice pauses after it."""
    title = parts[0].rstrip()
    if not re.search(r"[.!?:]$", title):
        title += "."
    return " ".join([title] + parts[1:])


def words(text: str) -> list[str]:
    """Words for the word-for-word comparison: tags and code marks removed, entities decoded, and
    the punctuation around each word dropped (the title's added full stop is not a word)."""
    text = re.sub(r"</?[a-zA-Z][^<>\n]*>", " ", text).replace("`", "")
    text = html.unescape(text)
    out = []
    for w in text.split():
        w = re.sub(r"^[^\w]+|[^\w%]+$", "", w)
        if w:
            out.append(w)
    return out


def text_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# ---------- the bridges: spoken lines between steps ----------

BRIDGE_WORDS = 25
NUMBER_WORDS = set("""zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen
    fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred
    thousand million billion dozen once twice first second third fourth fifth sixth seventh eighth ninth
    tenth eleventh twelfth twentieth hundredth thousandth""".split())
EM_DASH = chr(0x2014)   # the em dash, written as a code point so the source has none


def bridges_path(lesson: Path) -> Path:
    return lesson / "page" / "voice" / "bridges.json"


def load_bridges(lesson: Path) -> dict[int, dict]:
    """step -> {"before": ..., "after": ...} from page/voice/bridges.json; {} when there is none."""
    path = bridges_path(lesson)
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    return {int(s["step"]): {k: s[k].strip() for k in ("before", "after") if (s.get(k) or "").strip()}
            for s in data.get("steps", [])}


def code_shaped(token: str) -> bool:
    """A name that reads as code: backticks, underscores, slashes, a dot or brackets inside, camelCase."""
    return bool(re.search(r"[`_/\\<>{}\[\]()=]|\w\.\w|[a-z][A-Z]", token))


def technical(word: str, first: bool) -> bool:
    """A capitalised or technical word: any capital after the first letter of the line, an acronym, or
    a digit. The line's first word may start with a capital like any sentence."""
    rest = word[1:] if first else word
    return any(c.isupper() or c.isdigit() for c in rest)


def bridge_problems(line: str, refers: str | None) -> list[str]:
    """What is wrong with one bridge line; `refers` is the title and card text of the step it talks
    about (the previous step for "before", the next for "after"; None for the closing line)."""
    found = []
    text = line.strip()
    if EM_DASH in text:
        found.append("has an em dash")
    if not re.search(r"[.!?]$", text) or re.search(r"[.!?](\s|$)", text[:-1]):
        found.append("is not one sentence")
    ws = words(text)
    if len(ws) > BRIDGE_WORDS:
        found.append(f"has {len(ws)} words (at most {BRIDGE_WORDS})")
    if re.search(r"\d", text):
        found.append("has a digit")
    nums = [w for w in ws if any(part in NUMBER_WORDS for part in w.lower().split("-"))]
    if nums:
        found.append("has the number word " + ", ".join(f'"{w}"' for w in nums))
    code = [t for t in text.split() if code_shaped(t.strip(".,;:!?\"'"))]
    if code:
        found.append("has a code-shaped name " + ", ".join(f'"{t}"' for t in code))
    allowed = set(words(refers)) if refers else set()
    new = [w for k, w in enumerate(ws) if technical(w, k == 0) and w not in allowed and not code_shaped(w)]
    if new:
        where = "the step it refers to" if refers else "a closing line (which refers to no step)"
        found.append("has " + ", ".join(f'"{w}"' for w in new) + f", not in {where}")
    return found


def bridges_problems(bridges: dict[int, dict], cards: list[str], story: bool = True) -> list[str]:
    """Every failing bridge line of a lesson, one line each. cards[i-1] is step i's title and card.
    story: the lesson has a storyboard, so a card ending in a question mark ends on its hand-over question."""
    found = []
    n = len(cards)
    for step in sorted(bridges):
        if not 1 <= step <= n:
            found.append(f"bridges.json: step {step} is not on the page ({n} steps)")
            continue
        for side in ("before", "after"):
            line = bridges[step].get(side)
            if not line:
                continue
            if side == "before" and step == 1:
                found.append("bridge step 1 before: the first step has nothing to recall")
                continue
            ref = step - 1 if side == "before" else step + 1
            # A card that ends on a hand-over question (plan 14, A3) already leads into the next step, and the
            # next card opens by picking it up: a spoken bridge there would make the learner hear two links.
            # Only the last step's closing "after" line stays.
            ends = step if side == "after" else step - 1
            if story and 1 <= ends < n and cards[ends - 1].rstrip().endswith("?"):
                found.append(f"bridge step {step} {side}: step {ends} ends on its hand-over question, which "
                             f"replaces this bridge; remove the line")
                continue
            for p in bridge_problems(line, cards[ref - 1] if 1 <= ref <= n else None):
                found.append(f"bridge step {step} {side}: \"{line}\" {p}")
    return found


def has_storyboard(lesson: Path) -> bool:
    return (lesson / "storyboard.json").exists()


LOAD_JS = r"""
const fs = require('fs'), path = require('path');
global.window = { matchMedia: () => ({ matches: false }) };
const shapes = path.join(process.argv[1], 'engine', 'shapes.js');
if (fs.existsSync(shapes)) new Function('window', 'document', fs.readFileSync(shapes, 'utf8'))(window, {});
window.Lessons = window.Lessons || {};
window.Lessons.seq = window.Lessons.seq || ((...xs) => xs);
new Function('window', fs.readFileSync(path.join(process.argv[1], 'lesson.js'), 'utf8'))(window);
console.log(JSON.stringify((window.LESSON.steps || []).map((s) => ({ title: s.title || '', body: s.body || '' }))));
"""


def card_texts(page: Path) -> list[str]:
    """The words of each step card as the page shows them: the title and the body paragraphs of
    page/lesson.js, without background paragraphs (<p class="background">)."""
    node = shutil.which("node")
    if not node:
        raise SystemExit("node is needed to read page/lesson.js")
    r = subprocess.run([node, "-e", LOAD_JS, str(page)], capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        raise SystemExit(f"could not read {page / 'lesson.js'}: {(r.stderr or r.stdout).strip()[:300]}")
    out = []
    for s in json.loads(r.stdout):
        body = re.sub(r'<p\s+class="background"[^>]*>[\s\S]*?</p>', " ", s["body"])
        paras = [p for p in re.split(r"</p>", body) if p.strip()]
        out.append(" ".join([s["title"]] + paras))
    return out


# ---------- the check ----------

def mismatches(lesson: Path) -> list[str]:
    """[] when the lesson has no voice, or when every step's spoken text equals its card word for
    word and the manifest, files and voice.js agree. Otherwise one line per problem."""
    page = lesson / "page"
    manifest = page / "voice" / "voice.json"
    if not manifest.exists():
        return []
    data = json.loads(manifest.read_text(encoding="utf-8"))
    entries = {e.get("step"): e for e in data.get("steps", [])}
    cards = card_texts(page)
    bridges = load_bridges(lesson)
    found = bridges_problems(bridges, cards, has_storyboard(lesson))
    if len(entries) != len(cards) or set(entries) != set(range(1, len(cards) + 1)):
        found.append(f"voice.json has steps {sorted(k for k in entries if k is not None)}, the page has {len(cards)}")
    for i, card in enumerate(cards, 1):
        e = entries.get(i)
        if not e:
            continue
        b = bridges.get(i, {})
        for side in ("before", "after"):
            if (e.get(side) or "") != b.get(side, ""):
                found.append(f"step {i}: the {side} line in voice.json is not the one in bridges.json: "
                             "run page_voice.py make again")
        # what is said: the before line, then the card word for word, then the after line
        said = words(e.get("text", ""))
        shown = words(b.get("before", "")) + words(card) + words(b.get("after", ""))
        if said != shown:
            k = next((j for j, (a, c) in enumerate(zip(said, shown)) if a != c), min(len(said), len(shown)))
            found.append(f"step {i}: the voice says \"{' '.join(said[k:k + 6])}\" where the card shows "
                         f"\"{' '.join(shown[k:k + 6])}\" (word {k + 1})")
        if "card" in e and words(e["card"]) != words(card):
            found.append(f"step {i}: the card text in voice.json is not the card on the page")
        if e.get("sha256") != text_hash(e.get("text", "")):
            found.append(f"step {i}: the text hash in voice.json does not match its text")
        f = page / e.get("file", "")
        if not e.get("file") or not f.is_file():
            found.append(f"step {i}: sound file {e.get('file')} is missing")
        found += [f"step {i}: {p}" for p in sentence_problems(e)]
    js = page / "voice" / "voice.js"
    if not js.exists() or js.read_text(encoding="utf-8") != voice_js(data):
        found.append("voice/voice.js does not match voice.json: run page_voice.py make again")
    return found


def sentence_problems(entry: dict) -> list[str]:
    """What is wrong with one step's sentence times ([] when it has none: a voice made before them)."""
    said = entry.get("sentences")
    if said is None:
        return []
    found = []
    if [w for x in said for w in words(x.get("text", ""))] != words(entry.get("text", "")):
        found.append("the sentences in voice.json do not say the step's text: run page_voice.py make again")
    last = 0.0
    for x in said:
        start, end = x.get("start"), x.get("end")
        if not (isinstance(start, (int, float)) and isinstance(end, (int, float)) and last - 0.001 <= start <= end):
            found.append(f"the sentence \"{x.get('text', '')[:40]}\" has times {start} to {end} after {last}")
            break
        last = end
    if said and last > float(entry.get("duration") or 0) + 0.15:
        found.append(f"the sentences end at {last} s, after the sound ({entry.get('duration')} s)")
    body = [x.get("n") for x in said if x.get("part") == "body"]
    if body != list(range(1, len(body) + 1)):
        found.append("the body sentences are not numbered 1, 2, 3 ... in order")
    if any(x.get("part") in ("before", "after") and not x.get("bridge") for x in said):
        found.append("a bridge sentence is not marked as a bridge")
    return found


def voice_js(data: dict) -> str:
    return "/* written by page_voice.py from voice.json; do not edit */\nwindow.LESSON_VOICE = " + \
        json.dumps(data, indent=1, ensure_ascii=False) + ";\n"


# ---------- making the sound ----------

def engine_skill() -> Path:
    import scene_to_lesson
    return scene_to_lesson.default_engine().parent.parent


class Synth:
    """Kokoro through the video template's offline runner, in a scratch folder: hf.mjs checks and logs
    relative to its own folder, so the engine's template stays clean."""

    def __init__(self, skill: Path, voice: str, speed: float) -> None:
        self.voice, self.speed = voice, speed
        src = skill / "video" / "template" / "scripts"
        if not (src / "hf.mjs").exists():
            raise SystemExit(f"no offline runner at {src / 'hf.mjs'}")
        self.dir = Path(tempfile.mkdtemp(prefix="page-voice-"))
        (self.dir / "scripts").mkdir()
        for name in ("hf.mjs", "check_offline.mjs"):
            shutil.copy2(src / name, self.dir / "scripts" / name)
        self.runs = 0
        r = subprocess.run(["node", str(self.dir / "scripts" / "hf.mjs"), "where"], capture_output=True, text=True)
        if r.returncode != 0:
            raise SystemExit("the HyperFrames CLI is not installed here; nothing was downloaded:\n" + (r.stderr or r.stdout))
        model = Path.home() / ".cache" / "hyperframes" / "tts" / "models"
        if not model.exists() or not any(model.iterdir()):
            raise SystemExit(f"no Kokoro model in {model}: it would be downloaded, so this stops here")

    def part(self, text: str, k: int) -> Path:
        out = self.dir / f"part-{k:03d}.wav"
        r = subprocess.run(["node", str(self.dir / "scripts" / "hf.mjs"), "tts", text, "-v", self.voice,
                            "-s", str(self.speed), "-o", str(out), "--json"],
                           cwd=self.dir, capture_output=True, text=True, encoding="utf-8")
        self.runs += 1
        log = (self.dir / "offline.log").read_text(encoding="utf-8") if (self.dir / "offline.log").exists() else ""
        if "refused" in log:
            raise SystemExit("STOP: the voice tried to reach the network (refused). offline.log:\n" + log[-1500:])
        if r.returncode != 0 or not out.exists():
            raise SystemExit(f"the voice failed for \"{text[:60]}\": {(r.stderr or r.stdout).strip()[-600:]}")
        return out

    def network_requests(self) -> int:
        log = (self.dir / "offline.log").read_text(encoding="utf-8") if (self.dir / "offline.log").exists() else ""
        return sum(int(n) for n in re.findall(r"(\d+) network request\(s\)", log))

    def close(self) -> None:
        shutil.rmtree(self.dir, ignore_errors=True)


def duration(path: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def wav_seconds(path: Path) -> float:
    """The exact length of a WAV file the voice wrote."""
    import wave
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / float(w.getframerate())


def silence(work: Path, seconds: float) -> Path:
    gap = work / f"gap-{int(round(seconds * 1000))}.wav"
    if not gap.exists():
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", str(seconds),
                        "-c:a", "pcm_s16le", str(gap)], check=True)
    return gap


def encode(parts: list[Path], target: Path, work: Path, bitrate: str, gaps: list[float] | None = None) -> None:
    """The parts joined with a pause before each (gaps[k] before parts[k]; GAP between parts when not
    given), levelled, as mono MP3 with no tags (the same input gives the same bytes)."""
    gaps = gaps if gaps is not None else [0.0] + [GAP] * (len(parts) - 1)
    seq = []
    for p, g in zip(parts, gaps):
        if g > 0:
            seq.append(silence(work, g))
        seq.append(p)
    listing = work / "list.txt"
    listing.write_text("".join(f"file '{q.as_posix()}'\n" for q in seq), encoding="utf-8")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(listing),
                    "-af", f"loudnorm=I={LOUDNESS}:TP=-1.5:LRA=11", "-ar", "24000", "-ac", "1",
                    "-c:a", "libmp3lame", "-b:a", bitrate, "-map_metadata", "-1", "-id3v2_version", "0",
                    "-write_id3v1", "0", "-fflags", "+bitexact", "-flags:a", "+bitexact", str(target)], check=True)


def make(lesson: Path, voice: str, speed: float, bitrate: str) -> int:
    for tool in ("node", "ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            raise SystemExit(f"{tool} must be on PATH")
    script = json.loads((lesson / "script.json").read_text(encoding="utf-8"))
    out_dir = lesson / "page" / "voice"
    manifest = out_dir / "voice.json"
    old = json.loads(manifest.read_text(encoding="utf-8")) if manifest.exists() else {}
    kept = {e["step"]: e for e in old.get("steps", [])}
    out_dir.mkdir(parents=True, exist_ok=True)
    bridges = load_bridges(lesson)
    if bridges:
        bad = bridges_problems(bridges, card_texts(lesson / "page"), has_storyboard(lesson))
        if bad:
            for b in bad:
                print(b)
            raise SystemExit(f"bridges.json has {len(bad)} failing line(s): rewrite them; nothing was spoken")
    synth, steps, made = None, [], 0
    try:
        for i, step in enumerate(script["steps"], 1):
            card_parts = spoken_parts(step)
            card = spoken_text(card_parts)
            b = bridges.get(i, {})
            text = " ".join(([b["before"]] if b.get("before") else []) + [card] + ([b["after"]] if b.get("after") else []))
            key = text_hash(json.dumps([text, voice, speed, bitrate, TIMING]))
            name = f"step-{i:02d}.mp3"
            prev = kept.get(i)
            if prev and prev.get("key") == key and (out_dir / name).is_file():
                steps.append(prev)
                continue
            synth = synth or Synth(engine_skill(), voice, speed)
            pieces = spoken_pieces(step, b)
            wavs = [synth.part(x["text"], len(steps) * 100 + k) for k, x in enumerate(pieces)]
            encode(wavs, out_dir / name, synth.dir, bitrate, [x["gap"] for x in pieces])
            made += 1
            # each sentence's place in the joined sound: the pauses and the sentences before it
            said, at = [], 0.0
            for x, w in zip(pieces, wavs):
                at += x["gap"]
                length = wav_seconds(w)
                row = {"part": x["part"]}
                if "n" in x:
                    row["n"] = x["n"]
                if x.get("bridge"):
                    row["bridge"] = True
                row.update({"text": x["text"], "start": round(at, 3), "end": round(at + length, 3)})
                said.append(row)
                at += length
            entry = {"step": i, "title": step["title"], "text": text, "file": f"voice/{name}",
                     "duration": round(duration(out_dir / name), 2), "sha256": text_hash(text), "key": key}
            if b:   # the bridges, kept apart from the card's own words
                entry.update({k: b[k] for k in ("before",) if b.get(k)})
                entry["card"] = card
                entry.update({k: b[k] for k in ("after",) if b.get(k)})
            entry["sentences"] = said
            if abs(at - entry["duration"]) > 0.25:
                raise SystemExit(f"step {i}: the sentences add up to {at:.2f} s, the sound is {entry['duration']} s")
            steps.append(entry)
        net = synth.network_requests() if synth else 0
        if net:
            raise SystemExit(f"STOP: {net} network request(s) were refused while making the voice")
    finally:
        if synth:
            synth.close()
    for stale in out_dir.glob("step-*.mp3"):
        if stale.name not in {Path(s["file"]).name for s in steps}:
            stale.unlink()
    data = {"engine": "kokoro", "voice": voice, "speed": speed, "bitrate": bitrate,
            "reads": ("the before line, the step title and the body paragraphs of the step card, then the after line"
                      if bridges else "the step title, then the body paragraphs of the step card"), "steps": steps}
    manifest.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (out_dir / "voice.js").write_text(voice_js(data), encoding="utf-8")
    slow = []
    for e in steps:
        rate = len(words(e["text"])) / max(e["duration"], 0.01)
        if not WORDS_PER_SECOND[0] <= rate <= WORDS_PER_SECOND[1]:
            slow.append(f"step {e['step']}: {rate:.1f} words a second")
    size = sum((lesson / "page" / s["file"]).stat().st_size for s in steps)
    print(f"voice {lesson}: {len(steps)} steps, {made} made, {len(steps) - made} kept, "
          f"{sum(e['duration'] for e in steps):.1f} s, {size // 1024} KB")
    for s in slow:
        print(f"warning: {s}; listen to it")
    found = mismatches(lesson)
    for f in found:
        print(f)
    print(f"voice text check {lesson}: {'PASS' if not found else 'FAIL'}")
    return 1 if found or slow else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["make", "check"])
    ap.add_argument("lesson", type=Path)
    ap.add_argument("--voice", default=VOICE)
    ap.add_argument("--speed", type=float, default=SPEED)
    ap.add_argument("--bitrate", default=BITRATE)
    a = ap.parse_args()
    if a.cmd == "make":
        return make(a.lesson, a.voice, a.speed, a.bitrate)
    if not (a.lesson / "page" / "voice" / "voice.json").exists():
        print(f"voice text check {a.lesson}: no voice")
        return 0
    found = mismatches(a.lesson)
    for f in found:
        print(f)
    print(f"voice text check {a.lesson}: {'PASS' if not found else 'FAIL'} ({len(card_texts(a.lesson / 'page'))} steps)")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
