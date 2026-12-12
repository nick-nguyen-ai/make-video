#!/usr/bin/env python3
"""Run the code a lesson shows, and keep what it printed: the console of every code step.

    python code_runs.py <lesson-dir>            run every program, write <lesson-dir>/code-runs.js
    python code_runs.py <lesson-dir> --check    run them again; fail if code-runs.js is missing,
                                                stale or no longer what the programs print

A code step (lesson.js step.scene, kind 'code') with a console, console: { run: ['greet("Ana")'] },
shows the program in its editor and, in the console, each line of `run` after a >>> prompt with
what Python answers. That answer is never typed by hand: this script writes the program
(scene.lines) to a file named scene.file in a fresh temporary folder, runs it with the local Python
(-I: isolated, no user site, no PYTHON* settings; a timeout; the network blocked inside the run),
then evaluates each line of `run` as the interactive prompt does (compile mode 'single': a value
that is not None is shown as its repr, so a string comes back in quotes; a one-line compound
statement such as `with Tag(): print("block")` runs as typed). It captures what the
program prints and those values, and writes them to code-runs.js (window.LESSON_RUNS), keyed by
the file, the program and the input. build.py --check-only and the video's build.mjs read that file
and fail when a step's key is not in it (the code or the input changed since it ran).

Each program runs twice. Output that differs between the runs (a time, a random number, the order of
a set) fails, and the script says which row: a film shows one run, so it must be the only one.
A program that raises, exits with an error or runs past the timeout fails too: to show an error,
catch it (try/except that prints the error) or show its outcome in a `run` line.
Needs Node.js (to read lesson.js as the engine does). Standard library only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

TIMEOUT = 10        # seconds a program may run
RUNS = 2            # how many times each program runs; their output must be the same
OUT = "code-runs.js"
PREFIX = "window.LESSON_RUNS = "

# Reads the lesson the way build.py's check does: the engine's shapes.js (and kit.js), then lesson.js.
READ_JS = r"""
const fs = require('fs');
global.window = { matchMedia: () => ({ matches: false }) };
for (const f of ['shapes.js', 'kit.js']) if (fs.existsSync(process.argv[2] + '/' + f)) new Function('window', 'document', fs.readFileSync(process.argv[2] + '/' + f, 'utf8'))(window, {});
new Function('window', fs.readFileSync(process.argv[1], 'utf8'))(window);
const L = window.LESSON;
if (!L) { console.error('lesson.js did not set window.LESSON'); process.exit(1); }
process.stdout.write(JSON.stringify((L.steps || []).map((s) => (s.scene && s.scene.kind === 'code' ? s.scene : null))));
"""

# Runs inside the child Python: block the network, run the file, then each input as the prompt does.
DRIVER = r"""
import io, json, socket, sys, traceback
def _blocked(*a, **k):
    raise OSError("code_runs: the network is blocked while the code runs")
socket.socket.connect = socket.socket.connect_ex = _blocked
socket.create_connection = socket.getaddrinfo = _blocked
events = []
class Tap(io.TextIOBase):
    def writable(self): return True
    def write(self, s):
        events.append(["out", s]); return len(s)
real = sys.stdout
sys.stdout = sys.stderr = Tap()
def show(value):
    if value is None: return
    import builtins; builtins._ = value
    events.append(["value", repr(value)])
sys.displayhook = show
path, inputs = sys.argv[1], json.loads(sys.argv[2])
code = open(path, encoding="utf-8-sig").read()
ns = {"__name__": "__main__", "__file__": path}
status = "ok"
try:
    exec(compile(code, path, "exec"), ns)
    for line in inputs:
        events.append(["in", line])
        exec(compile(line + "\n", "<stdin>", "single"), ns)   # the newline ends a one-line compound statement
except BaseException as e:
    status = "".join(traceback.format_exception_only(type(e), e)).strip()
sys.stdout = real
real.write(json.dumps({"status": status, "events": events}))
"""


class RunError(Exception):
    """A program could not be shown: it failed, or it prints something different each time."""


def run_key(scene: dict) -> str:
    """The same string as shapes.js runKey: JSON.stringify([file, lines, run])."""
    return json.dumps([scene["file"], scene["lines"], scene["console"]["run"]], separators=(",", ":"), ensure_ascii=False)


def read_lesson(lesson: Path) -> list:
    node = shutil.which("node")
    if not node:
        raise SystemExit("Node.js not found: it reads lesson.js as the engine does. Install Node.js.")
    r = subprocess.run([node, "-e", READ_JS, str(lesson / "lesson.js"), str(lesson / "engine")],
                       capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        raise SystemExit(f"could not read {lesson / 'lesson.js'}: {(r.stderr or r.stdout).strip()}")
    return json.loads(r.stdout)


def rows_of(events: list) -> list[dict]:
    """The console's rows: each input after a >>> prompt, then what was printed and shown, line by line."""
    rows, buf = [], ""

    def flush() -> None:
        nonlocal buf
        if buf:
            rows.extend({"kind": "out", "text": t} for t in buf.rstrip("\n").split("\n"))
        buf = ""
    for kind, text in events:
        if kind == "out":
            buf += text
            continue
        flush()
        if kind == "in":
            rows.append({"kind": "in", "text": ">>> " + text})
        else:
            rows.extend({"kind": "value", "text": t} for t in text.split("\n"))
    flush()
    return rows


def run_once(scene: dict) -> list[dict]:
    name = Path(scene["file"]).name
    with tempfile.TemporaryDirectory(prefix="code-runs-") as tmp:
        path = Path(tmp) / name
        path.write_text("\n".join(scene["lines"]) + "\n", encoding="utf-8")
        try:
            r = subprocess.run([sys.executable, "-I", "-X", "utf8", "-c", DRIVER, name, json.dumps(scene["console"]["run"])],
                               cwd=tmp, capture_output=True, text=True, encoding="utf-8", timeout=TIMEOUT)
        except subprocess.TimeoutExpired:
            raise RunError(f"{name} ran past {TIMEOUT} s and was stopped")
    if r.returncode != 0:
        raise RunError(f"{name}: Python exited with code {r.returncode}: {(r.stderr or r.stdout).strip()[-300:]}")
    result = json.loads(r.stdout)
    if result["status"] != "ok":
        raise RunError(f"{name} raised {result['status']}; a console shows a program that runs")
    return rows_of(result["events"])


def run(scene: dict) -> list[dict]:
    """The console rows of one program, the same on every run (RunError otherwise)."""
    first = run_once(scene)
    for _ in range(RUNS - 1):
        again = run_once(scene)
        if again != first:
            k = next((i for i, (a, b) in enumerate(zip(first, again)) if a != b), min(len(first), len(again)))
            a = first[k]["text"] if k < len(first) else "(nothing)"
            b = again[k]["text"] if k < len(again) else "(nothing)"
            raise RunError(f"{scene['file']} prints something different each time it runs (row {k + 1}: "
                           f"\"{a}\" then \"{b}\"); a film shows one run, so show output that does not vary (no times, random numbers or set order)")
    return first


def code_steps(steps: list) -> list[tuple[int, dict]]:
    return [(i, s) for i, s in enumerate(steps, 1) if s and s.get("console")]


def read_runs(lesson: Path) -> dict | None:
    p = lesson / OUT
    if not p.exists():
        return None
    text = p.read_text(encoding="utf-8-sig")
    start = text.find(PREFIX)
    if start < 0:
        raise SystemExit(f"{p} is not a file this script wrote; run it again without --check")
    return json.loads(text[start + len(PREFIX):].strip().rstrip(";"))


def write_runs(lesson: Path, runs: list[dict]) -> None:
    data = {"python": platform.python_version(), "runs": runs}
    (lesson / OUT).write_text(
        "/* GENERATED by scripts/code_runs.py: the console of each code step, what the program printed when it ran\n"
        "   offline with the local Python. Do not edit; run code_runs.py again. */\n"
        + PREFIX + json.dumps(data, ensure_ascii=False, indent=1) + ";\n", encoding="utf-8", newline="\n")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("lesson_dir", type=Path)
    ap.add_argument("--check", action="store_true", help="run again and compare with code-runs.js; write nothing")
    args = ap.parse_args(argv)
    lesson = args.lesson_dir.resolve()
    if not (lesson / "lesson.js").exists():
        print(f"{lesson} has no lesson.js", file=sys.stderr)
        return 1
    todo = code_steps(read_lesson(lesson))
    problems, runs = [], []
    for i, scene in todo:
        try:
            rows = run(scene)
        except RunError as e:
            problems.append(f"step {i}: {e}")
            continue
        key = run_key(scene)
        runs.append({"step": i, "file": scene["file"], "key": key,
                     "sha256": hashlib.sha256(key.encode("utf-8")).hexdigest(), "output": rows})
        print(f"step {i}: {scene['file']}: {len(rows)} console row(s)")
    if args.check:
        have = read_runs(lesson)
        if todo and have is None:
            problems.append(f"{OUT} is missing: run code_runs.py {lesson}")
        elif have is not None:
            kept = {r["key"]: r for r in have.get("runs", [])}
            for r in runs:
                old = kept.get(r["key"])
                if old is None:
                    problems.append(f"step {r['step']}: {OUT} is stale (the code or the input changed since it ran): run code_runs.py {lesson}")
                elif old["output"] != r["output"]:
                    problems.append(f"step {r['step']}: the program now prints something else than {OUT} holds: run code_runs.py {lesson}")
    for p in problems:
        print(p)
    if problems:
        print(f"code runs FAIL: {len(problems)} problem(s)")
        return 1
    if not args.check:
        if runs:
            write_runs(lesson, runs)
        elif (lesson / OUT).exists():
            (lesson / OUT).unlink()   # no console left to show: the file would only go stale
    print(f"code runs OK: {len(runs)} program(s) ran {RUNS} times each, the same output every time"
          + (f", {OUT} is fresh" if args.check else (f", written to {OUT}" if runs else ", no console to show")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
