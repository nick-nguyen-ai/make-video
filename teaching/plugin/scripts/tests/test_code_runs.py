"""Code steps (plan/15 part C) and the two gates that come with them, in the system-lessons engine:

- code runs (scripts/code_runs.py): the console of a code step is what the shown program printed when it
  ran offline with the local Python, captured in code-runs.js and never typed by hand. The check fails
  when that file is missing or stale, when a program prints something different on each run, raises, or
  runs past its timeout, and the network is blocked inside the run;
- the scene check (build.py --check-only, shapes.js codeLayout): every line fits the editor at the
  drawn size, and a code step changes nothing of the diagram.

The engine is a separate plugin, but this is the bundle's one test suite, so its scripts are tested here.
"""
import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

import conftest
import scene_to_lesson as s2l

ENGINE = next((p for p in [conftest.WORKSPACE.parent / s2l.ENGINE_IN_SKILL, *s2l.engine_places()]
               if (p / "shapes.js").exists()), None)
TEMPLATE = ENGINE.parent if ENGINE is not None else None
SCRIPTS = TEMPLATE.parent / "scripts" if TEMPLATE is not None else None
pytestmark = pytest.mark.skipif(SCRIPTS is None or not (SCRIPTS / "code_runs.py").exists() or not (ENGINE / "kit.js").exists()
                                or not shutil.which("node"), reason="needs the system-lessons engine and Node.js")

GREET = ['def greet(name):', '    return f"Hello, {name}!"']


def code_runs():
    spec = importlib.util.spec_from_file_location("code_runs", SCRIPTS / "code_runs.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def make_lesson(root: Path, lines: list[str], run: list[str] | None = None, extra: str = "") -> Path:
    """A kit lesson whose first step is a code step and whose second is a diagram of one part."""
    page = root / "page"
    shutil.copytree(TEMPLATE, page)
    scene = {"kind": "code", "file": "greet.py", "lines": lines}
    if run is not None:
        scene["console"] = {"run": run}
    (page / "lesson.js").write_text(
        "(function () {\n  window.LESSON = { title: 't', theme: 'kit', view: 'flat',\n"
        "    nodes: { f: { kind: 'function', x: 0, y: 0, label: 'greet' } }, links: [],\n"
        f"    steps: [{{ title: 'code', body: '<p>x.</p>', scene: {json.dumps(scene)}{extra} }},\n"
        "            { title: 'picture', body: '<p>y.</p>', add: ['f'] }] };\n})();\n", encoding="utf-8")
    return page


def check(page: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPTS / "build.py"), str(page), "--check-only"],
                          capture_output=True, text=True, encoding="utf-8")


def runs(page: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPTS / "code_runs.py"), str(page), *args],
                          capture_output=True, text=True, encoding="utf-8")


def test_the_console_is_what_the_program_printed_and_the_check_passes(tmp_path):
    page = make_lesson(tmp_path, ["def greet(name):", '    print("calling greet")', '    return f"Hello, {name}!"'], ['greet("Ana")'])
    r = runs(page)
    assert r.returncode == 0 and r.stdout.strip().splitlines()[-1].startswith("code runs OK"), r.stdout
    data = code_runs().read_runs(page)
    # as the interactive prompt shows it: the input after >>>, what was printed, then the value's repr
    assert data["runs"][0]["output"] == [{"kind": "in", "text": '>>> greet("Ana")'}, {"kind": "out", "text": "calling greet"},
                                         {"kind": "value", "text": "'Hello, Ana!'"}]
    assert check(page).returncode == 0
    assert runs(page, "--check").returncode == 0


def test_a_missing_or_stale_console_fails_the_build_check(tmp_path):
    page = make_lesson(tmp_path, GREET, ['greet("Ana")'])
    r = check(page)
    assert r.returncode == 1 and "code-runs.js is missing" in r.stdout
    assert runs(page).returncode == 0 and check(page).returncode == 0
    # the code changes after it ran: the console on screen would no longer be its output
    js = page / "lesson.js"
    js.write_text(js.read_text(encoding="utf-8").replace("Hello", "Hi"), encoding="utf-8")
    r = check(page)
    assert r.returncode == 1 and "changed since code-runs.js was written" in r.stdout, r.stdout
    r = runs(page, "--check")
    assert r.returncode == 1 and "stale" in r.stdout and r.stdout.strip().endswith("problem(s)")


def test_output_that_varies_between_runs_fails(tmp_path):
    page = make_lesson(tmp_path, ["import os", "def token():", "    return os.urandom(4).hex()"], ["token()"])
    r = runs(page)
    assert r.returncode == 1 and "prints something different each time it runs" in r.stdout, r.stdout
    assert not (page / "code-runs.js").exists()


def test_a_program_that_raises_or_reaches_the_network_fails(tmp_path):
    page = make_lesson(tmp_path, ["def greet(name):", "    return 1 / 0"], ['greet("Ana")'])
    r = runs(page)
    assert r.returncode == 1 and "raised ZeroDivisionError" in r.stdout
    page = make_lesson(tmp_path / "net", ["import socket", "def fetch():",
                                          '    return socket.create_connection(("127.0.0.1", 9))'], ["fetch()"])
    r = runs(page)
    assert r.returncode == 1 and "the network is blocked" in r.stdout, r.stdout


def test_a_program_past_its_timeout_is_stopped(tmp_path, monkeypatch, capsys):
    page = make_lesson(tmp_path, ["def spin():", "    while True:", "        pass"], ["spin()"])
    mod = code_runs()
    monkeypatch.setattr(mod, "TIMEOUT", 2)
    assert mod.main([str(page)]) == 1
    assert "ran past 2 s" in capsys.readouterr().out


def test_the_scene_check_measures_every_line_at_its_drawn_size(tmp_path):
    # the editor grows to its longest line, up to the frame's width with its margins: 76 characters at 34 px
    fits = "x = " + "1" * 72
    page = make_lesson(tmp_path, [fits], ['x'])
    assert runs(page).returncode == 0
    r = check(page)
    assert r.returncode == 0, r.stdout       # a wide editor puts its console below it, and both still fit
    page = make_lesson(tmp_path / "long", [fits + "1"])
    r = check(page)
    assert r.returncode == 1 and "line 1 is 77 characters; the editor holds 76 at 34 px (the frame's width): split the line" in r.stdout, r.stdout
    page = make_lesson(tmp_path / "tall", [f"x{i} = {i}" for i in range(12)])
    r = check(page)
    assert r.returncode == 1 and "do not fit the editor's height" in r.stdout


def test_a_code_step_changes_nothing_of_the_diagram(tmp_path):
    page = make_lesson(tmp_path, GREET, extra=", add: ['f']")
    r = check(page)
    assert r.returncode == 1 and "a code step shows code in place of the diagram; it cannot have add" in r.stdout
    page = make_lesson(tmp_path / "t", GREET, extra=", transition: 'zoom'")
    r = check(page)
    assert r.returncode == 1 and 'transition: "zoom" is not one of fade, cut' in r.stdout


def test_the_build_gate_runs_the_code_check_for_a_page_with_code(tmp_path, monkeypatch):
    import verify_stage
    import look
    monkeypatch.setattr(look, "engine_scripts", lambda given: SCRIPTS)
    page = make_lesson(tmp_path, GREET, ['greet("Ana")'])
    js = (page / "lesson.js").read_text(encoding="utf-8")

    def rows():
        r = verify_stage.Report()
        verify_stage.code_runs_row(r, page, js)
        return [(ok, name, detail) for ok, name, detail in r.rows]

    (ok, name, detail), = rows()
    assert not ok and name.startswith("code steps ran") and "code-runs.js" in detail and "to write code-runs.js again" in detail
    assert runs(page).returncode == 0
    (ok, _, detail), = rows()
    assert ok, detail
    # a page with no code step gets no such row
    r = verify_stage.Report()
    verify_stage.code_runs_row(r, page, js.replace("'code'", "'screen'").replace('"code"', '"screen"'))
    assert r.rows == []


def test_every_skill_example_passes_its_checks():
    """The examples a lesson or film starts from (new_lesson.py --example) pass the engine's checks as
    they ship: the audit and scene check, and for a code example its console is the program's output."""
    examples = sorted(p for p in (TEMPLATE.parent / "examples").iterdir() if (p / "lesson.js").exists())
    assert {"order-flow", "journey-flat", "decorator-flat"} <= {p.name for p in examples}
    for ex in examples:
        r = check(ex)
        assert r.returncode == 0 and r.stdout.strip().splitlines()[-1].startswith("lesson OK"), f"{ex.name}: {r.stdout[-400:]}"
        if (ex / "code-runs.js").exists():
            r = runs(ex, "--check")
            assert r.returncode == 0, f"{ex.name}: {r.stdout[-400:]}"


def test_code_steps_of_one_file_in_a_row_share_one_place():
    """A cut from a code step to the next one of the same file that adds a console moved the editor
    (centred alone, then centred with the console): a run shares the widest layout, console room kept."""
    js = r"""
    global.window = {}; global.document = {};
    for (const f of ['shapes.js', 'kit.js', 'layout.js']) require(process.argv[1] + '/' + f);
    const NS = window.Lessons;
    const a = { kind: 'code', file: 'greet.py', lines: ['def greet(name):', '    return name'] };
    const b = Object.assign({}, a, { lines: a.lines.concat(['print(greet("Ana"))']), console: { run: ['greet("Ana")'] } });
    const c = { kind: 'code', file: 'other.py', lines: ['x = 1'] };
    const steps = [{ scene: a }, { scene: b }, { title: 'diagram' }, { scene: c }];
    const rows = [{ text: '>>> greet("Ana")', kind: 'in' }, { text: "'Ana'", kind: 'value' }];
    window.LESSON_RUNS = { runs: [{ key: NS.runKey(b), output: rows }] };   // as code-runs.js holds it
    const la = NS.codeLayout(a, null, NS.codeRun(steps, 0)), lb = NS.codeLayout(b, rows, NS.codeRun(steps, 1));
    const alone = NS.codeLayout(a, null);
    console.log(JSON.stringify({ run: NS.codeRun(steps, 1).length, other: NS.codeRun(steps, 3).length, none: NS.codeRun(steps, 2),
      a: la.ed, b: lb.ed, alone: alone.ed, con: lb.con, conA: la.con }));
    """
    out = json.loads(subprocess.run(["node", "-e", js, str(ENGINE)], capture_output=True, text=True, check=True).stdout)
    assert out["run"] == 2 and out["other"] == 1 and out["none"] is None
    assert out["a"] == out["b"], out                      # the same editor, place and size, on both sides of the cut
    assert out["alone"]["x"] > out["a"]["x"]               # alone it would be centred without the console's room
    assert out["conA"] is None and out["con"]["x"] > out["b"]["x"] + out["b"]["w"]


def test_a_run_line_may_be_a_one_line_compound_statement(tmp_path):
    # as typed at the prompt: compiled with its closing newline, so `with` and `for` on one line run
    tag = ["class Tag:", "    def __enter__(self):", '        print("enter")', "    def __exit__(self, *exc):", '        print("exit")']
    page = make_lesson(tmp_path, tag, ['with Tag(): print("block")', "for i in range(2): print(i)"])
    r = runs(page)
    assert r.returncode == 0, r.stdout
    texts = [row["text"] for row in code_runs().read_runs(page)["runs"][0]["output"]]
    assert texts == ['>>> with Tag(): print("block")', "enter", "block", "exit", ">>> for i in range(2): print(i)", "0", "1"]


def test_the_mark_on_a_blank_line_fails_the_scene_check(tmp_path):
    page = make_lesson(tmp_path, ["x = 1", "", "y = 2"], extra="")
    js = (page / "lesson.js").read_text(encoding="utf-8").replace('"lines": ["x = 1", "", "y = 2"]', '"lines": ["x = 1", "", "y = 2"], "mark": 2')
    (page / "lesson.js").write_text(js, encoding="utf-8")
    r = check(page)
    assert r.returncode == 1 and "the mark is on line 2, a blank line; mark a line with code on it" in r.stdout, r.stdout
