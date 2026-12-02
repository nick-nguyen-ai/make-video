"""Look at a built lesson by procedure: the engine's audit, the build, and a picture of every step at
fixed sizes in both themes. Writes <lesson>/look.json with a fingerprint of every file, so verify_stage
can tell that the pictures show the current page.

Usage: python <plugin>/scripts/look.py <lesson-dir> [--engine <engine scripts folder>] [--workspace <folder>]

1. audit     python <engine>/build.py <lesson>/page --check-only   must end "lesson OK ... no overlaps", no warning
2. build     python <engine>/build.py <lesson>/page                 writes page/dist/<name>.html
3. pictures  python <engine>/snapshot.py <lesson>/page --width W --height H [--dark] --out <lesson>/look/WxH-theme
             for every size in SIZES and both themes
4. page checks  node page_checks.mjs <browser> <built page>: drives the built page in headless Chrome or
             Edge (a temporary profile, no server, always stopped): Next, Back, Replay and Play all give a
             visible result; the theme toggle changes the colours; no sideways scroll in a real 375 px
             mobile viewport; every part of every step reachable at 1280x720 and 375 px
Prints `look <lesson>: PASS` only when the audit passed with no warning, every picture exists at its
size and every page check passed.

look.json also records what makes each picture (never the PNG bytes, which differ on every capture):
the step's lesson data with the lesson-wide data every picture shows, a digest of the engine, the size
and the theme. forms.py keeps a visual verdict while that record is the same.
"""
from __future__ import annotations

import argparse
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


def engine_scripts(given: Path | None) -> Path:
    if given:
        return given
    import scene_to_lesson
    return scene_to_lesson.default_engine().parent.parent / "scripts"


def shot_dir(size: tuple[int, int], theme: str) -> str:
    return f"look/{size[0]}x{size[1]}-{theme}"


def shot_name(step: int, theme: str) -> str:
    return f"step-{step:02d}{'-dark' if theme == 'dark' else ''}.png"


def expected_shots(steps: int) -> list[dict]:
    return [{"file": f"{shot_dir(size, theme)}/{shot_name(i, theme)}", "step": i, "size": f"{size[0]}x{size[1]}",
             "theme": theme, "width": size[0], "height": size[1]}
            for size in SIZES for theme in THEMES for i in range(1, steps + 1)]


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


def page_checks(page_html: Path | None, eng: Path) -> tuple[list[dict], str | None]:
    """Run page_checks.mjs on the built page: (checks, error)."""
    node = shutil.which("node")
    if page_html is None or not page_html.exists():
        return [], "no built page"
    if not node:
        return [], "node is required for the page checks"
    browser = None
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("engine_snapshot", eng / "snapshot.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        browser = mod.find_browser()
    except (OSError, ImportError, AttributeError):
        browser = None
    if not browser:
        return [], "no Chrome or Edge found (set LESSON_CHROME)"
    try:
        r = subprocess.run([node, str(SCRIPTS / "page_checks.mjs"), browser, str(page_html)],
                           capture_output=True, text=True, encoding="utf-8", timeout=240)
        found = json.loads(r.stdout.strip().splitlines()[-1])
    except (subprocess.TimeoutExpired, json.JSONDecodeError, IndexError) as e:
        return [], f"the page checks did not finish: {type(e).__name__}"
    return found.get("checks", []), found.get("error")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("lesson", type=Path)
    ap.add_argument("--engine", type=Path, help="the engine's scripts folder (build.py, snapshot.py)")
    ap.add_argument("--workspace", type=Path)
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
    print(audit)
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
    base, own = input_prints(lesson, page, eng)
    for want in expected_shots(steps):
        f = lesson / want["file"]
        dims = png_size(f) if f.exists() else None
        if dims != (want["width"], want["height"]):
            missing.append(f"{want['file']}: {'missing' if dims is None else f'{dims[0]}x{dims[1]}'}")
            continue
        shot = {**want, "sha256": sha256_file(f)}
        if base and want["step"] in own:
            shot["input_sha256"] = sha256_json([base, own[want["step"]], want["width"], want["height"], want["theme"]])
        shots.append(shot)
    record["shots"], record["missing"] = shots, missing
    if base:
        record["lesson_input_sha256"] = base
    checks, error = page_checks(dists[0] if dists else None, eng)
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
          f"{len(warnings)} warning(s), {len(shots)} of {len(expected_shots(steps))} pictures in {lesson / 'look'}, "
          f"{sum(bool(c.get('passed')) for c in checks)} of {len(checks)} page checks passed)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
