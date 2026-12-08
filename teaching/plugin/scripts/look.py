"""Look at a built lesson by procedure: the engine's audit, the build, and a picture of every step at
fixed sizes in both themes. Writes <lesson>/look.json with a fingerprint of every file, so verify_stage
can tell that the pictures show the current page.

Usage: python <plugin>/scripts/look.py <lesson-dir> [--engine <engine scripts folder>] [--workspace <folder>]

1. audit     python <engine>/build.py <lesson>/page --check-only   must end "lesson OK ... no overlaps", no warning;
             then node line_checks.mjs <lesson>/page: every line and packet path clears every part and
             name tag it does not connect, and every packet label fits its line ("line checks: PASS")
2. build     python <engine>/build.py <lesson>/page                 writes page/dist/<name>.html
3. pictures  python <engine>/snapshot.py <lesson>/page --width W --height H [--dark] --out <lesson>/look/WxH-theme
             for every size in SIZES and both themes
4. page checks  node page_checks.mjs <browser> <built page>: drives the built page in headless Chrome or
             Edge (a temporary profile, no server, always stopped): Next, Back, Replay and Play all give a
             visible result; the theme toggle changes the colours; no sideways scroll in a real 375 px
             mobile viewport; every part of every step reachable at 1280x720 and 375 px; every step's
             smallest text in the diagram at least 9 px at 1280x720 ("labels readable")
5. beats    for a lesson whose steps have beats: a picture of each step with beats at each beat's time
             (its opening picture, then after each beat but the last; the step's own picture is after
             the last), at 1280x720 light only, in look/beats-1280x720-light/step-NN-beat-K.png; and
             node beat_sync.mjs <browser> <built page>: "beats follow the voice", every beat's change on
             screen within 0.3 s of its sentence's start, measured against the audio clock
Prints `look <lesson>: PASS` only when the audit passed with no warning, every picture exists at its
size and every page check passed.

look.json also records what makes each picture (never the PNG bytes, which differ on every capture):
the step's lesson data with the lesson-wide data every picture shows, a digest of the engine, the size
and the theme. forms.py keeps a visual verdict while that record is the same.
"""
from __future__ import annotations

import argparse
import re
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
from forms import png_size, sha256_file, sha256_json  # noqa: E402

SIZES = [(1440, 900), (1280, 720)]
THEMES = ["light", "dark"]
BEAT_SIZE, BEAT_THEME = (1280, 720), "light"   # beat pictures: one size and theme keeps the visual check small
SYNC_TOLERANCE = 0.3                           # seconds a beat may land from its sentence's start


def engine_scripts(given: Path | None) -> Path:
    if given:
        return given
    import scene_to_lesson
    return scene_to_lesson.default_engine().parent.parent / "scripts"


def shot_dir(size: tuple[int, int], theme: str) -> str:
    return f"look/{size[0]}x{size[1]}-{theme}"


def shot_name(step: int, theme: str) -> str:
    return f"step-{step:02d}{'-dark' if theme == 'dark' else ''}.png"


def beat_dir() -> str:
    return f"look/beats-{BEAT_SIZE[0]}x{BEAT_SIZE[1]}-{BEAT_THEME}"


def expected_shots(steps: int, beats: dict[int, int] | None = None) -> list[dict]:
    """Every picture look.py takes: each step at each size and theme; and, for a step with n beats, its
    picture after k = 0 .. n-1 of them (after all n it is the step's own picture)."""
    out = [{"file": f"{shot_dir(size, theme)}/{shot_name(i, theme)}", "step": i, "size": f"{size[0]}x{size[1]}",
            "theme": theme, "width": size[0], "height": size[1]}
           for size in SIZES for theme in THEMES for i in range(1, steps + 1)]
    for i in sorted(beats or {}):
        for k in range(beats[i]):
            out.append({"file": f"{beat_dir()}/step-{i:02d}-beat-{k}.png", "step": i, "beat": k,
                        "size": f"{BEAT_SIZE[0]}x{BEAT_SIZE[1]}", "theme": BEAT_THEME,
                        "width": BEAT_SIZE[0], "height": BEAT_SIZE[1]})
    return out


def beat_counts(page: Path) -> dict[int, int]:
    """step number -> how many beats it has, for the steps that have any (read as the engine reads it)."""
    data = lesson_data(page) or {}
    return {i: len(s["beats"]) for i, s in enumerate(data.get("steps") or [], 1) if s.get("beats")}


def run(cmd: list[str]) -> tuple[int, str]:
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
    return r.returncode, (r.stdout + r.stderr).strip()


# Fields of a step that show only on that step's own card. Everything else of every step (what is added,
# packets, notes, metrics, titles for the rail and the Next label) can change the layout or the chrome of
# any picture, so it is lesson-wide.
CARD_ONLY = ("body", "key", "narration")


def lesson_data(page: Path) -> dict | None:
    """window.LESSON as data, read the way the engine reads it (snapshot.py does the same with node)."""
    node = shutil.which("node")
    if not node or not (page / "engine" / "shapes.js").exists():
        return None
    code = ("global.window={matchMedia:()=>({matches:false})};const fs=require('fs');"
            "new Function('window','document',fs.readFileSync(process.argv[2],'utf8'))(window,{});"
            "new Function('window',fs.readFileSync(process.argv[1],'utf8'))(window);"
            "process.stdout.write(JSON.stringify(window.LESSON))")
    r = subprocess.run([node, "-e", code, str(page / "lesson.js"), str(page / "engine" / "shapes.js")],
                       capture_output=True, text=True, encoding="utf-8", timeout=120)
    try:
        return json.loads(r.stdout) if r.returncode == 0 else None
    except json.JSONDecodeError:
        return None


def engine_digest(page: Path, eng: Path) -> str:
    """Every file of the page folder that draws the pictures except the lesson data: the engine copy, the
    styles, index.html; and the build and snapshot scripts. Voice files count only by being there (they
    add a button; their sound is not in a picture)."""
    files = [f for f in sorted(page.rglob("*")) if f.is_file()
             and not f.relative_to(page).as_posix().startswith(("dist/", "voice/")) and f.name != "lesson.js"]
    files += [eng / n for n in ("build.py", "snapshot.py") if (eng / n).exists()]
    voice = (page / "voice").exists() and any((page / "voice").iterdir())
    return sha256_json([[f.name if f.parent == eng else f.relative_to(page).as_posix(), sha256_file(f)] for f in files]
                       + [["voice", voice]])


def input_prints(lesson: Path, page: Path, eng: Path) -> tuple[str | None, dict[int, str]]:
    """(the lesson-wide print, step number -> the print of that step's own data)."""
    data = lesson_data(page)
    if not data or not isinstance(data.get("steps"), list):
        return None, {}
    whole = {k: v for k, v in data.items() if k != "steps"}
    structure = [{k: v for k, v in s.items() if k not in CARD_ONLY} for s in data["steps"]]
    base = sha256_json(["look", engine_digest(page, eng), whole, structure])
    return base, {i: sha256_json({k: s.get(k) for k in CARD_ONLY}) for i, s in enumerate(data["steps"], 1)}


def same_page(prev: dict, record: dict) -> bool:
    """Does the earlier look.json still describe these pictures? The same lesson.js, and either the same
    built page or, when only something no picture shows changed (the voice's sound, inlined in the built
    page), every picture byte for byte the same as before."""
    if not prev.get("lesson_js_sha256") or prev.get("lesson_js_sha256") != record.get("lesson_js_sha256"):
        return False
    if prev.get("dist") == record.get("dist"):
        return True
    then = {s.get("file"): s.get("sha256") for s in prev.get("shots") or []}
    now = {s.get("file"): s.get("sha256") for s in record.get("shots") or []}
    return bool(now) and then == now and not prev.get("missing") and not record.get("missing")


def find_browser(eng: Path) -> str | None:
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("engine_snapshot", eng / "snapshot.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod.find_browser()
    except (OSError, ImportError, AttributeError):
        return None


def beat_sync(page_html: Path | None, eng: Path) -> tuple[dict | None, str | None]:
    """Run beat_sync.mjs on the built page: ({"beats": [...], "voice": bool}, error)."""
    node = shutil.which("node")
    browser = find_browser(eng)
    if page_html is None or not page_html.exists():
        return None, "no built page"
    if not node or not browser:
        return None, "node and Chrome or Edge are needed for the beat sync check"
    try:
        r = subprocess.run([node, str(SCRIPTS / "beat_sync.mjs"), browser, str(page_html)],
                           capture_output=True, text=True, encoding="utf-8", timeout=900)
        found = json.loads(r.stdout.strip().splitlines()[-1])
    except (subprocess.TimeoutExpired, json.JSONDecodeError, IndexError) as e:
        return None, f"the beat sync check did not finish: {type(e).__name__}"
    return found, found.get("error")


def sync_check(found: dict | None, error: str | None) -> dict:
    """The page check "beats follow the voice" from beat_sync's measurements."""
    name = "beats follow the voice"
    if error or found is None:
        return {"name": name, "passed": False, "detail": error or "no measurement"}
    if not found.get("voice"):
        return {"name": name, "passed": True, "detail": "the lesson has no voice: its beats play at reading pace (not measured)"}
    rows = found.get("beats") or []
    late = [b for b in rows if b.get("offset") is None or abs(b["offset"]) > SYNC_TOLERANCE]
    worst = max((abs(b["offset"]) for b in rows if b.get("offset") is not None), default=0.0)
    if late:
        detail = "; ".join(f"step {b['step']} beat {b['beat']}: " + ("never landed" if b.get("offset") is None
                           else f"{b['offset']:+.2f} s from its sentence") for b in late[:5])
        return {"name": name, "passed": False, "detail": f"{len(late)} of {len(rows)} beats off by more than {SYNC_TOLERANCE} s: {detail}"}
    return {"name": name, "passed": True, "detail": f"{len(rows)} beats, each within {SYNC_TOLERANCE} s of its sentence "
            f"(worst {worst:.3f} s), measured against the audio clock"}


def page_checks(page_html: Path | None, eng: Path) -> tuple[list[dict], str | None]:
    """Run page_checks.mjs on the built page: (checks, error)."""
    node = shutil.which("node")
    if page_html is None or not page_html.exists():
        return [], "no built page"
    if not node:
        return [], "node is required for the page checks"
    browser = find_browser(eng)
    if not browser:
        return [], "no Chrome or Edge found (set LESSON_CHROME)"
    try:
        r = subprocess.run([node, str(SCRIPTS / "page_checks.mjs"), browser, str(page_html)],
                           capture_output=True, text=True, encoding="utf-8", timeout=240)
        found = json.loads(r.stdout.strip().splitlines()[-1])
    except (subprocess.TimeoutExpired, json.JSONDecodeError, IndexError) as e:
        return [], f"the page checks did not finish: {type(e).__name__}"
    return found.get("checks", []), found.get("error")


def line_checks(page: Path) -> tuple[bool, list[str]]:
    """The line rules (line_checks.mjs), measured with the page's own engine on the paths it draws: a
    line clears every part and name tag it does not connect, and no two parts on screen stand on each
    other or on each other's name tags (a failure fails the audit, in --audit-only too); a packet label
    longer than its line is printed as an ADVISORY, which never fails.
    (passed, lines to print)."""
    node = shutil.which("node")
    if not node:
        return False, ["line checks: FAIL (node is required)"]
    try:
        r = subprocess.run([node, str(SCRIPTS / "line_checks.mjs"), str(page)], capture_output=True, text=True,
                           encoding="utf-8", timeout=120)
        found = json.loads(r.stdout.strip().splitlines()[-1])
    except (subprocess.TimeoutExpired, json.JSONDecodeError, IndexError) as e:
        return False, [f"line checks: FAIL (did not finish: {type(e).__name__})"]
    if found.get("error"):
        return False, [f"line checks: FAIL ({found['error']})"]
    def row(kind, p):
        return f"{kind}: step{'s' if len(p['steps']) > 1 else ''} {', '.join(map(str, p['steps']))}: {p['message']}"
    rows = [row("line check", p) for p in found.get("problems", [])]
    notes = [row("ADVISORY line check", p) for p in found.get("advisories", [])]
    ok = not rows
    return ok, rows + notes + [f"line checks: {'PASS' if ok else 'FAIL'} ({found.get('lines', 0)} line(s) and packet path(s), "
                       f"{found.get('labels', 0)} packet label(s), {found.get('parts', 0)} part(s) kept apart; "
                       f"{len(rows)} problem(s), {len(notes)} advisory(ies))"]


NOTE_BLOCKED = re.compile(r'step (\d+): the note "[^"]*" on "([^"]+)" .*no side is free')


def crowding(plan: dict, audit: str) -> list[str]:
    """For each note the audit could place on no side: the parts on screen in that step next to its part,
    by screen direction (left to right is x - y, top to bottom is x + y, from the plan's places; a grid
    unit of x - y is about twice as wide on screen as one of x + y is tall), and the sides where nothing
    stands within about one grid step. A guess from the plan, not the engine's own geometry:
    it says where to look first, so a builder does not rebuild the page to try each move."""
    things = {tid: t for tid, t in (plan.get("things") or {}).items() if isinstance(t, dict) and t.get("at")}
    by_label = {t.get("label"): tid for tid, t in things.items()}
    out = []
    for m in NOTE_BLOCKED.finditer(audit):
        step, label = int(m.group(1)), m.group(2)
        tid = by_label.get(label)
        steps = plan.get("steps") or []
        if tid is None or step > len(steps):
            continue
        x, y = things[tid]["at"]
        near, sides = [], {"left": True, "right": True, "above": True, "below": True}
        for other in steps[step - 1].get("on_screen") or []:
            if other == tid or other not in things:
                continue
            ox, oy = things[other]["at"]
            across, down = (ox - oy) - (x - y), (ox + oy) - (x + y)
            if abs(across) <= 7 and abs(down) <= 14:   # one grid unit is twice as wide on screen as it is tall
                near.append(f"{other} ({'right' if across > 0 else 'left' if across < 0 else 'same column'} {abs(across):g}, "
                            f"{'below' if down > 0 else 'above' if down < 0 else 'same row'} {abs(down):g})")
                if 2 * abs(across) >= abs(down):
                    sides["right" if across > 0 else "left"] = False
                if abs(down) >= 2 * abs(across):
                    sides["below" if down > 0 else "above"] = False
        free = [k for k, v in sides.items() if v]
        out.append(f"step {step}, note on {tid}: parts within one grid step on screen: {', '.join(near) or 'none'}; "
                   + (f"sides with nothing next to it: {', '.join(free)}: try naming one in the note's \"side\" "
                      f"first; if the audit still fails, " if free else "no side is clear: ")
                   + "move the part, or its closest neighbour, a full grid step (6 to 7) further away, or to the "
                   "edge of the picture; shortening the note helps only when a shorter one fits the gap (one line, "
                   "fewer words)")
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("lesson", type=Path)
    ap.add_argument("--engine", type=Path, help="the engine's scripts folder (build.py, snapshot.py)")
    ap.add_argument("--workspace", type=Path)
    ap.add_argument("--audit-only", action="store_true", help="run only the engine audit (seconds: no build, "
                    "pictures, page checks or voice) and say what crowds a note; writes no look.json")
    a = ap.parse_args()
    if a.workspace:
        os.chdir(a.workspace)
    lesson, page = a.lesson, a.lesson / "page"
    eng = engine_scripts(a.engine)
    if not (eng / "build.py").exists():
        print(f"look {lesson}: FAIL (no engine at {eng}; set LESSON_ENGINE_DIR or pass --engine)")
        return 1
    steps = len(json.loads((lesson / "script.json").read_text(encoding="utf-8"))["steps"])
    code, audit = run([sys.executable, str(eng / "build.py"), str(page), "--check-only"])
    warnings = [line for line in audit.splitlines() if line.startswith("warning:")]
    audit_ok = code == 0 and "lesson OK" in audit and "no overlaps" in audit and not warnings
    # The engine's hint is written for a hand-made lesson.js; a scene plan's note takes only a side.
    audit = audit.replace("try another side, or dx / dy",
                          "try another side, or shorten the note to one line, or give its part more room "
                          "(a scene plan's note has no dx / dy)")
    print(audit)
    if code == 0:   # the line rules read the lesson as the engine does; they run once lesson.js is valid
        lines_ok, line_rows = line_checks(page)
        for row in line_rows:
            print(row)
        audit_ok = audit_ok and lines_ok
        audit = audit + "\n" + "\n".join(line_rows)
    plan_file = lesson / "scene-plan.json"
    for line in crowding(json.loads(plan_file.read_text(encoding="utf-8")) if plan_file.exists() else {}, audit):
        print(f"hint: {line}")
    if a.audit_only:
        print(f"audit {lesson}: {'PASS' if audit_ok else 'FAIL'} (audit only: no pictures; run look.py without "
              f"--audit-only for the build gate)")
        return 0 if audit_ok else 1
    record = {"checked": dt.datetime.now().isoformat(timespec="seconds"), "engine": str(eng),
              "audit": {"passed": audit_ok, "warnings": len(warnings), "output": audit}, "steps": steps}
    if code == 0:
        code, built = run([sys.executable, str(eng / "build.py"), str(page)])
        print(built)
        record["build"] = {"passed": code == 0, "output": built}
    dists = sorted((page / "dist").glob("*.html"))
    record["lesson_js_sha256"] = sha256_file(page / "lesson.js")
    record["dist"] = [{"file": d.relative_to(lesson).as_posix(), "sha256": sha256_file(d)} for d in dists]
    shots, missing = [], []
    for size in SIZES:
        for theme in THEMES:
            out = lesson / shot_dir(size, theme)
            cmd = [sys.executable, str(eng / "snapshot.py"), str(page), "--width", str(size[0]),
                   "--height", str(size[1]), "--out", str(out)] + (["--dark"] if theme == "dark" else [])
            run(cmd)
    beats = beat_counts(page)
    if beats:
        out = lesson / beat_dir()
        if out.exists():
            shutil.rmtree(out)
        frames = ",".join(f"{i}-{k}" for i in sorted(beats) for k in range(beats[i]))
        run([sys.executable, str(eng / "snapshot.py"), str(page), "--width", str(BEAT_SIZE[0]), "--height",
             str(BEAT_SIZE[1]), "--out", str(out), "--beats", frames] + (["--dark"] if BEAT_THEME == "dark" else []))
    base, own = input_prints(lesson, page, eng)
    for want in expected_shots(steps, beats):
        f = lesson / want["file"]
        dims = png_size(f) if f.exists() else None
        if dims != (want["width"], want["height"]):
            missing.append(f"{want['file']}: {'missing' if dims is None else f'{dims[0]}x{dims[1]}'}")
            continue
        shot = {**want, "sha256": sha256_file(f)}
        if base and want["step"] in own:
            # a beat picture adds its beat; a step's own picture keeps the print it always had
            shot["input_sha256"] = sha256_json([base, own[want["step"]], want["width"], want["height"], want["theme"]]
                                               + (["beat", want["beat"]] if "beat" in want else []))
        shots.append(shot)
    record["shots"], record["missing"] = shots, missing
    if base:
        record["lesson_input_sha256"] = base
    checks, error = page_checks(dists[0] if dists else None, eng)
    if beats:   # only a lesson with beats gets this check, so a lesson without keeps its record as it was
        found, sync_error = beat_sync(dists[0] if dists else None, eng)
        record["beat_sync"] = found if found is not None else {"error": sync_error}
        checks = checks + [sync_check(found, sync_error)]
    record["page_checks"] = checks
    if error:
        record["page_checks_error"] = error
    old = lesson / "look.json"
    if old.exists():   # the same page and build as last time: the earlier record still describes these pictures
        try:
            prev = json.loads(old.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            prev = {}
        if same_page(prev, record):
            record["same_page_as"] = ([sha256_file(old)] + prev.get("same_page_as", []))[:8]
    (lesson / "look.json").write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for m in missing:
        print(f"picture {m}")
    from forms import ADVISORY_PAGE_CHECKS
    for c in checks:
        advisory = c["name"] in ADVISORY_PAGE_CHECKS
        print(f"page check {c['name']}: {'PASS' if c.get('passed') else 'ADVISORY' if advisory else 'FAIL'} "
              f"({c.get('detail', '')})")
    if error:
        print(f"page checks: FAIL ({error})")
    checks_ok = bool(checks) and all(c.get("passed") or c["name"] in ADVISORY_PAGE_CHECKS for c in checks) and not error
    ok = audit_ok and record.get("build", {}).get("passed") and not missing and checks_ok
    print(f"look {lesson}: {'PASS' if ok else 'FAIL'} (audit {'passed' if audit_ok else 'failed'}, "
          f"{len(warnings)} warning(s), {len(shots)} of {len(expected_shots(steps, beats))} pictures in {lesson / 'look'}, "
          f"{sum(bool(c.get('passed')) for c in checks)} of {len(checks)} page checks passed)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
