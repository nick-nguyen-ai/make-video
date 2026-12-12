"""The grounding check of a film (system-lessons scripts/grounding_check.py): every spoken line is in a
row of grounding.md, every row's source is there (a page and its anchor under the docs folder, a code
step, a program's output, or talk), and a quote is in its source. Offline and read only.

The engine is a separate plugin, but this is the bundle's one test suite, so its scripts are tested here.
"""
import importlib.util
import json
from pathlib import Path

import pytest

import conftest
import scene_to_lesson as s2l

ENGINE = next((p for p in [conftest.WORKSPACE.parent / s2l.ENGINE_IN_SKILL, *s2l.engine_places()]
               if (p / "shapes.js").exists()), None)
SCRIPTS = ENGINE.parent.parent / "scripts" if ENGINE is not None else None
pytestmark = pytest.mark.skipif(SCRIPTS is None or not (SCRIPTS / "grounding_check.py").exists(),
                                reason="needs the system-lessons engine")


def mod():
    spec = importlib.util.spec_from_file_location("grounding_check", SCRIPTS / "grounding_check.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


TABLE = """# Grounding

| Says | Claim | Source | Quote |
|---|---|---|---|
| 1.1 | A decorator returns a function. | doc glossary.html#term-decorator | A function   returning another function |
| 1.2, 2.2 | It prints the line. | run step 2 | calling greet |
| 2.1 | Now run it. | talk | |
"""


def film(tmp_path: Path, table: str = TABLE, scenes=None) -> tuple[Path, Path]:
    docs = tmp_path / "docs"
    docs.mkdir(parents=True)
    (docs / "glossary.html").write_text(
        '<dt id="term-decorator">decorator</dt><dd><p>A function returning <em>another</em>\nfunction, usually '
        "applied with the &#64;wrapper syntax.</p></dd>", encoding="utf-8")
    lesson = tmp_path / "deco"
    lesson.mkdir()
    (lesson / "grounding.md").write_text(table, encoding="utf-8")
    (lesson / "code-runs.js").write_text("window.CODE_RUNS = " + json.dumps({"runs": [
        {"step": 2, "output": [{"kind": "in", "text": '>>> greet("Ana")'}, {"kind": "out", "text": "calling greet"}]}]}) + ";\n",
        encoding="utf-8")
    video = tmp_path / "deco-video"
    video.mkdir()
    (video / "narration.json").write_text(json.dumps({"scenes": scenes or [["A decorator returns a function.", "It prints."],
                                                                            ["Now run it.", "See the line."]]}), encoding="utf-8")
    return lesson, docs


def test_a_complete_table_passes(tmp_path, capsys):
    lesson, docs = film(tmp_path)
    assert mod().main([str(lesson), "--docs", str(docs)]) == 0
    out = capsys.readouterr().out.strip().splitlines()[-1]
    assert out.startswith("grounding check PASS: 3 rows, 4 narration lines covered (1 as talk: 2.1)"), out


def test_a_missing_page_anchor_or_quote_fails(tmp_path):
    lesson, docs = film(tmp_path, TABLE.replace("#term-decorator", "#term-wrapper"))
    problems, _ = mod().check(lesson, docs)
    assert any("glossary.html has no anchor #term-wrapper" in p for p in problems)
    lesson2, docs2 = film(tmp_path / "b", TABLE.replace("A function   returning", "A callable returning"))
    problems, _ = mod().check(lesson2, docs2)
    assert any('the quote "A callable returning another function" is not in glossary.html' in p for p in problems)
    lesson3, docs3 = film(tmp_path / "c", TABLE.replace("glossary.html#", "faq.html#"))
    problems, _ = mod().check(lesson3, docs3)
    assert any("no page 'faq.html'" in p for p in problems)
    lesson4, docs4 = film(tmp_path / "d", TABLE.replace("doc glossary.html", "doc ../../secret.html"))
    problems, _ = mod().check(lesson4, docs4)
    assert any("no page '../../secret.html'" in p for p in problems)    # a page outside the docs folder is not read


def test_a_run_row_needs_the_programs_output(tmp_path):
    lesson, docs = film(tmp_path, TABLE.replace("| calling greet |", "| Hello, Ana |"))
    problems, _ = mod().check(lesson, docs)
    assert any("is not in step 2's console output" in p for p in problems)
    lesson2, docs2 = film(tmp_path / "b", TABLE.replace("run step 2", "run step 3"))
    problems, _ = mod().check(lesson2, docs2)
    assert any("step 3 has no program output in code-runs.js" in p for p in problems)
    (lesson2 / "code-runs.js").unlink()
    problems, _ = mod().check(lesson2, docs2)
    assert any("code-runs.js is missing: run code_runs.py" in p for p in problems)


def test_every_narration_line_is_in_a_row(tmp_path):
    lesson, docs = film(tmp_path, scenes=[["A decorator returns a function.", "It prints."], ["Now run it.", "See the line."],
                                          ["One more claim."]])
    problems, _ = mod().check(lesson, docs)
    assert problems == ['narration line 3.1 ("One more claim.") is in no row: add a row that says what it rests on '
                        "(or talk, if it claims nothing)"]
    lesson2, docs2 = film(tmp_path / "b", TABLE.replace("| 2.1 |", "| 4.1 |"))
    problems, _ = mod().check(lesson2, docs2)
    assert any("says 4.1, and the narration has no line 4.1" in p for p in problems)
    assert any("narration line 2.1" in p for p in problems)


def test_a_bad_table_or_source_says_the_format(tmp_path):
    lesson, docs = film(tmp_path, "| Line | Claim | Source |\n|---|---|---|\n| 1 | x | y |\n")
    problems, _ = mod().check(lesson, docs)
    assert problems and "| Says | Claim | Source | Quote |" in problems[0]
    lesson2, docs2 = film(tmp_path / "b", TABLE.replace("| talk |", "| python docs |"))
    problems, _ = mod().check(lesson2, docs2)
    assert any('the source is "doc <page>#<anchor>", "code step <n>", "run step <n>" or "talk"' in p for p in problems)


def test_the_check_writes_nothing(tmp_path):
    lesson, docs = film(tmp_path)
    before = sorted((p, p.stat().st_mtime_ns) for p in tmp_path.rglob("*"))
    mod().check(lesson, docs)
    assert sorted((p, p.stat().st_mtime_ns) for p in tmp_path.rglob("*")) == before


def test_docs_is_needed_only_when_a_row_cites_a_page(tmp_path, capsys):
    talk_only = TABLE.replace("| 1.1 | A decorator returns a function. | doc glossary.html#term-decorator | A function   returning another function |\n",
                              "| 1.1 | A decorator returns a function. | talk | |\n")
    lesson, _ = film(tmp_path / "a", talk_only)
    assert mod().main([str(lesson)]) == 0
    assert "grounding check PASS" in capsys.readouterr().out
    lesson, _ = film(tmp_path / "b")
    assert mod().main([str(lesson)]) == 1
    assert "add --docs <folder>" in capsys.readouterr().out


def test_files_saved_with_a_byte_order_mark_read(tmp_path, capsys):
    # Windows PowerShell 5.1 Set-Content -Encoding utf8 writes a BOM; every script reads past it
    lesson, docs = film(tmp_path)
    for p in [lesson / "grounding.md", tmp_path / "deco-video" / "narration.json"]:
        p.write_bytes(b"\xef\xbb\xbf" + p.read_bytes())
    assert mod().main([str(lesson), "--docs", str(docs)]) == 0, capsys.readouterr().out
