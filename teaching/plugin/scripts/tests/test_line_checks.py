"""The line rules of the look.py audit (plan note 13, part A): a line clears every part and every name
tag it does not connect, and a packet label fits its line. Measured with the engine's own Layout on the
path it draws (layout.hop, which follows a link's "bend"). The two layouts the audit passed in the run of
2026-12-03, and the visual checker caught, are the first two tests: the engine audit says "lesson OK ...
no overlaps" on both, and look.py must fail them."""
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest

import conftest
import look
import scene_to_lesson as s2l

ENGINE = next((p for p in [conftest.WORKSPACE.parent / s2l.ENGINE_IN_SKILL, *s2l.engine_places()]
               if (p / "shapes.js").exists()), None)
TEMPLATE = ENGINE.parent if ENGINE is not None else None
needs_engine = pytest.mark.skipif(ENGINE is None or not (ENGINE / "kit.js").exists() or not shutil.which("node"),
                                  reason="needs the system-lessons engine and Node.js")
ENGINE_SCRIPTS = TEMPLATE.parent / "scripts" if TEMPLATE is not None else None

SOURCES = ("document-source", 6, 0, "Source documents")
BUNDLE = ("knowledge-base", 12, 0, "Knowledge bundle")
ONE_WAY = {"from": "sources", "to": "bundle", "style": "one-way-message"}


def make_lesson(root: Path, nodes: dict, links: list[dict], flows: list[dict] | None = None) -> Path:
    """A kit lesson of one step from the engine template: its page and a script.json of one step."""
    lesson = root / "lesson"
    shutil.copytree(TEMPLATE, lesson / "page")
    ns = ",\n".join(f'{k}: {{ kind: "{v[0]}", x: {v[1]}, y: {v[2]}, label: {json.dumps(v[3])} }}' for k, v in nodes.items())
    fl = f", flows: seq(...{json.dumps(flows)})" if flows else ""
    (lesson / "page" / "lesson.js").write_text(
        "(function () {\n  const seq = window.Lessons.seq;\n  window.LESSON = { title: \"t\", theme: \"kit\", "
        f"nodes: {{ {ns} }}, links: {json.dumps(links)},\n  steps: [{{ title: \"s\", add: {json.dumps(list(nodes))}, "
        f"body: \"<p>x.</p>\"{fl} }}] }};\n}})();\n", encoding="utf-8")
    (lesson / "script.json").write_text(json.dumps({"steps": [{"title": "s"}]}), encoding="utf-8")
    return lesson


def engine_audit(lesson: Path) -> str:
    return subprocess.run([sys.executable, str(ENGINE_SCRIPTS / "build.py"), str(lesson / "page"), "--check-only"],
                          capture_output=True, text=True, encoding="utf-8").stdout


def audit_only(lesson: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(conftest.SCRIPTS / "look.py"), str(lesson), "--audit-only",
                           "--engine", str(ENGINE_SCRIPTS)], capture_output=True, text=True, encoding="utf-8")


def problems(lesson: Path) -> list[str]:
    ok, rows = look.line_checks(lesson / "page")
    return [r for r in rows if r.startswith("line check:")]


def line_problems(lesson: Path) -> list[str]:
    """Only the lines' own problems: the first fixtures stand parts close enough to fail rule 3 too."""
    return [r for r in problems(lesson) if "runs through" in r]


@needs_engine
def test_a_line_through_a_third_part_fails_the_audit(tmp_path):
    """The run of 2026-12-03: the line from the source documents to the knowledge bundle ran through the gate."""
    lesson = make_lesson(tmp_path, {"sources": SOURCES, "gate": ("guardrail", 9, 0, "Gate"), "bundle": BUNDLE}, [ONE_WAY])
    assert "lesson OK" in engine_audit(lesson) and "no overlaps" in engine_audit(lesson)   # what the audit missed
    found = line_problems(lesson)
    assert len(found) == 1 and 'the line sources - bundle runs through the part "Gate"' in found[0]
    r = audit_only(lesson)
    assert r.returncode == 1 and r.stdout.strip().splitlines()[-1].startswith(f"audit {lesson}: FAIL")


@needs_engine
def test_a_line_through_a_name_tag_fails_the_audit(tmp_path):
    """The run of 2026-12-03: a line ran through name tags. The builder stands behind the line, clear of
    it, and its tag below it lies across the line."""
    lesson = make_lesson(tmp_path, {"sources": SOURCES, "builder": ("agent", 7, -2, "Builder"), "bundle": BUNDLE}, [ONE_WAY])
    assert "lesson OK" in engine_audit(lesson) and "no overlaps" in engine_audit(lesson)
    found = line_problems(lesson)
    assert len(found) == 1 and 'runs through the name tag of "Builder"' in found[0]
    assert "runs through the part" not in found[0]   # the part itself stands clear of the line
    assert audit_only(lesson).returncode == 1


@needs_engine
def test_a_line_through_the_name_tag_of_its_own_end_fails(tmp_path):
    """The path is cut at each end part's outline; a tag stands outside it, so the tag is checked too.
    A corner line (bend x) comes down onto the model from above, through the model's tag above it."""
    lesson = make_lesson(tmp_path, {"agent": ("agent", 0, 0, "Agent"), "model": ("language-model", 6, 3, "Model")},
                         [{"from": "agent", "to": "model", "style": "external-call", "bend": "x"}])
    page = lesson / "page" / "lesson.js"
    page.write_text(page.read_text(encoding="utf-8").replace('label: "Model"', 'label: "Model", labelAt: "above"'),
                    encoding="utf-8")
    assert "no overlaps" in engine_audit(lesson)
    found = problems(lesson)
    assert len(found) == 1 and 'the line agent - model runs through the name tag of "Model"' in found[0]


@needs_engine
def test_a_packet_path_through_a_part_fails_even_without_a_line(tmp_path):
    """The engine's own "passes through" warning never fires (a 3 px path is never 4 px deep in a part)."""
    lesson = make_lesson(tmp_path, {"sources": SOURCES, "gate": ("guardrail", 9, 0, "Gate"), "bundle": BUNDLE}, [],
                         flows=[{"from": "sources", "to": "bundle", "kind": "event"}])
    assert "no overlaps" in engine_audit(lesson)
    found = line_problems(lesson)
    assert len(found) == 1 and 'the packet path sources - bundle runs through the part "Gate"' in found[0]


@needs_engine
def test_the_check_follows_the_bend_the_engine_draws(tmp_path):
    """A corner line: one bend passes the third part, the other clears it."""
    nodes = {"a": ("agent", 0, 0, "Agent"), "b": ("language-model", 6, 6, "Model"), "c": ("tool", 6, 0, "Tool")}
    along_x = make_lesson(tmp_path / "x", nodes, [{"from": "a", "to": "b", "style": "call-and-reply", "bend": "x"}])
    along_y = make_lesson(tmp_path / "y", nodes, [{"from": "a", "to": "b", "style": "call-and-reply", "bend": "y"}])
    assert any('runs through the part "Tool"' in p for p in problems(along_x))   # a -> (6, 0) -> b: through c
    assert not any('the part "Tool"' in p for p in problems(along_y))           # a -> (0, 6) -> b: clear of c


@needs_engine
def test_a_packet_label_longer_than_its_line_is_an_advisory_and_does_not_fail(tmp_path):
    nodes = {"agent": ("agent", 0, 0, "Agent"), "model": ("language-model", 6, 0, "Model")}
    link = [{"from": "agent", "to": "model", "style": "external-call"}]
    long = make_lesson(tmp_path / "long", nodes, link,
                       flows=[{"from": "agent", "to": "model", "kind": "req", "label": "prompts and the user message"}])
    assert problems(long) == []
    r = audit_only(long)
    assert r.returncode == 0 and "line checks: PASS" in r.stdout and "1 advisory(ies)" in r.stdout
    assert 'ADVISORY line check: step 1: the label "prompts and the user message" (agent -> model) is' in r.stdout
    short = make_lesson(tmp_path / "short", nodes, link, flows=[{"from": "agent", "to": "model", "kind": "req", "label": "prompt"}])
    r = audit_only(short)
    assert r.returncode == 0 and "0 advisory(ies)" in r.stdout and "ADVISORY line check" not in r.stdout


@needs_engine
def test_a_clean_layout_passes_and_the_audit_stays_under_a_second(tmp_path):
    lesson = make_lesson(tmp_path, {"sources": SOURCES, "builder": ("agent", 6, -6, "Builder"), "bundle": BUNDLE}, [ONE_WAY],
                         flows=[{"from": "sources", "to": "bundle", "kind": "event", "label": "statements"}])
    assert problems(lesson) == []
    start = time.perf_counter()
    r = audit_only(lesson)
    took = time.perf_counter() - start
    assert r.returncode == 0 and ("line checks: PASS (1 line(s) and packet path(s), 1 packet label(s), 3 part(s) kept apart; "
                                  "0 problem(s), 0 advisory(ies))") in r.stdout
    assert took < 3.0   # about half a second on the laptop that made it; a slow test machine gets room


@needs_engine
def test_a_moved_part_standing_on_another_fails_the_audit(tmp_path):
    """The pilot of 2026-12-07: the checker moved to (6, -6) in cast.json and the gate, still at (3, -9),
    stood on it. The engine audit said "no overlaps" and only the visual checker saw it, a round later.
    The places the pilot moved the gate to, (0, -12), stand clear."""
    near = make_lesson(tmp_path / "near", {"checker": ("agent", 6, -6, "Checker"), "gate": ("guardrail", 3, -9, "Gate")}, [])
    assert "no overlaps" in engine_audit(near)   # what the audit missed
    found = problems(near)
    assert len(found) == 1 and 'the parts "Checker" and "Gate" stand on each other' in found[0]
    assert "cast.json" in found[0]
    assert audit_only(near).returncode == 1
    clear = make_lesson(tmp_path / "clear", {"checker": ("agent", 6, -6, "Checker"), "gate": ("guardrail", 0, -12, "Gate")}, [])
    assert problems(clear) == []


@needs_engine
def test_the_finished_example_lessons_keep_their_parts_apart():
    """The rule fails no finished lesson: every example page measured 0 px of overlap (2026-12-07)."""
    pages = sorted(p.parent for p in (conftest.WORKSPACE.parent / "teaching").glob("*/courses/*/**/page/lesson.js")
                   if (p.parent / "engine" / "layout.js").exists())
    assert pages
    for page in pages:
        ok, rows = look.line_checks(page)
        assert not [r for r in rows if "stand on each other" in r or "covers the name tag" in r], page


def test_the_note_hint_names_no_field_a_scene_plan_refuses(tmp_path, monkeypatch, capsys):
    """The engine's note hint says "dx / dy", which a scene plan's note cannot carry: look.py says what
    a builder can do instead."""
    lesson = make_lesson(tmp_path / "hint", {"agent": ("agent", 0, 0, "Agent"), "model": ("language-model", 6, 0, "Model")},
                         [{"from": "agent", "to": "model", "style": "external-call"}])
    engine_says = 'error: step 1: the note "x" on "Agent" overlaps the highlight; try another side, or dx / dy\n'
    monkeypatch.setattr(look, "run", lambda *a, **k: (1, engine_says))
    monkeypatch.setattr(sys, "argv", ["look.py", str(lesson), "--audit-only"])
    assert look.main() == 1
    out = capsys.readouterr().out
    assert "try another side, or dx / dy" not in out
    assert "shorten the note to one line" in out and "has no dx / dy" in out
