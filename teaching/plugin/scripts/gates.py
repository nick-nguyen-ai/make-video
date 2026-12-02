"""Write gates.json for a lesson from real evidence files. Deterministic; nothing is typed by hand.

Usage: python <plugin>/scripts/gates.py <topic> <lesson-dir> --reader-file <name> [--kind lesson|note]
                                        [--workspace <folder>]

Evidence read:
  <lesson>/grounding-report.json                 exact script checks, scene plan check, scene check (teach.py)
  <topic>/evaluation/grounding-judgement.json    the checker's judgement, per lesson id
  <topic>/evaluation/reader/reader-report.json   the first-time reader, per reader file
  <lesson>/look.json                             the engine audit, recorded by look.py (the build gate)
  <lesson>/build-report.json                     pictures reviewed and what could not be done
A gate is passed only if its evidence exists and says so. Missing evidence means not passed:
the first-time reader is part of the script gate, so without --reader-file the gate is not passed.
The checker's problems are blocking or advisory; only blocking problems fail the gate, and advisory
ones are recorded. A problem with no severity counts as blocking.
"""
from __future__ import annotations

import argparse
import functools
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import teach  # noqa: E402


def load(path: Path) -> dict:
    return teach.read_json(path) if path.exists() else {}


def page_text_mismatches(script: dict, lesson_js: str) -> list[str]:
    """Every script paragraph, note and background must appear word for word in the built page.
    Worked out once per process for the same script and page: verify_stage build asks it directly and
    twice more through gates.assemble (write-script and build), with the same inputs."""
    import json
    return list(_page_text_mismatches(json.dumps(script, sort_keys=True, ensure_ascii=False), lesson_js))


@functools.lru_cache(maxsize=64)
def _page_text_mismatches(script_json: str, lesson_js: str) -> tuple[str, ...]:
    import html
    import json
    script = json.loads(script_json)

    def flat(text: str) -> str:
        text = re.sub(r"</?[a-zA-Z][^<>\n]*>", "", text).replace("`", "")  # real tags only, not "a < b"
        text = html.unescape(text).replace("\\'", "'").replace('\\"', '"')
        return re.sub(r"\s+", " ", text).strip()

    page = flat(lesson_js)
    missing = []
    for i, step in enumerate(script["steps"], 1):
        parts = [step["title"]] + step["body"] + ([step["background"]] if step.get("background") else [])
        if step.get("note"):
            parts.append(step["note"]["text"])
        for part in parts:
            if flat(part) not in page:
                missing.append(f"step {i}: \"{part[:60]}...\"")
    return tuple(missing)


def step_number(value) -> int | None:
    m = re.match(r"\s*(\d+)", str(value))
    return int(m.group(1)) if m else None


def judgement_verdict(judgement: dict, script: dict) -> dict:
    """Blocking and advisory problems from the checker's judgement, plus the script's own cross-check
    of the per-sentence support list: every fact sentence names a statement its step cites."""
    if not judgement:
        return {"passed": False, "result": "missing", "blocking": [], "advisory": []}
    problems = judgement.get("problems", [])
    blocking = [p for p in problems if p.get("severity") != "advisory"]
    advisory = [p for p in problems if p.get("severity") == "advisory"]
    support = judgement.get("support")
    if not isinstance(support, list):
        return {"passed": False, "blocking": blocking, "advisory": advisory,
                "result": "incomplete: no per-sentence support list; judge again with the current prompt"}
    cites = {i: set(step.get("cites", [])) for i, step in enumerate(script["steps"], 1)}
    traced = {step_number(row.get("step")) for row in support}
    for i in sorted(i for i, c in cites.items() if c and i not in traced):   # an empty list is not a trace
        blocking.append({"step": i, "dimension": "CITATION", "severity": "blocking", "sentence": "",
                         "problem": f"step {i} cites statements, and no sentence of it is traced to one",
                         "by": "script (support list)"})
    for row in support:
        i, sid = step_number(row.get("step")), row.get("statement")
        if not sid:
            why = "no cited statement says this"
        elif sid not in cites.get(i, set()):
            why = f"supported by {sid}, which step {i} does not cite"
        else:
            continue
        blocking.append({"step": row.get("step"), "dimension": "CITATION", "severity": "blocking",
                         "sentence": row.get("sentence", ""), "problem": why, "by": "script (support list)"})
    return {"passed": not blocking, "blocking": blocking, "advisory": advisory,
            "result": f"{len(blocking)} blocking, {len(advisory)} advisory; {len(support)} sentences traced"}


def term_key(term) -> str:
    """The term itself, without quotes or an explanation after a dash or colon."""
    text = str(term or "").strip()
    text = re.split(r"\s+-\s+|:\s", text, maxsplit=1)[0]
    return text.strip().strip("\"'`").strip().lower()


def assumed_terms(script: dict, lesson: Path) -> set[str]:
    """Terms the lesson may assume: the script's assumed_terms, and the course's when the lesson is in one."""
    terms = list(script.get("assumed_terms", []))
    course = lesson.parent.parent / "course.json"
    if lesson.parent.name == "lessons" and course.exists():
        terms += teach.read_json(course).get("assumed_terms", [])
    return {term_key(t) for t in terms}


def reader_verdict(reader_all: dict, reader_file: str | None, script: dict, lesson: Path) -> dict:
    """The reader passes when it answered the opening question and every blocking item it listed is a
    term the course plan declares as assumed."""
    if not reader_file:
        return {"passed": False, "result": "not run: pass --reader-file", "blocking": [], "assumed": []}
    reader = reader_all.get(reader_file)
    if reader is None:
        return {"passed": False, "result": f"missing: no entry for {reader_file} in reader-report.json",
                "blocking": [], "assumed": []}
    allowed = assumed_terms(script, lesson)
    items = reader.get("blocking", [])
    real = [b for b in items if term_key(b.get("term")) not in allowed]
    waived = [b for b in items if term_key(b.get("term")) in allowed]
    answered = reader.get("could_answer_opening_question") is True
    return {"passed": answered and not real, "blocking": real, "assumed": waived,
            "result": f"answered opening question: {answered}; blocking items: {len(real)}"
                      + (f" (and {len(waived)} declared as assumed)" if waived else "")}


def build_audit(lesson: Path, reported: str) -> tuple[bool, str]:
    """The engine audit, as look.py recorded it in look.json (passed: "lesson OK ... no overlaps" and no
    warning). A lesson looked at before look.py existed falls back to the line its build report copied."""
    look = load(lesson / "look.json")
    audit = look.get("audit")
    if isinstance(audit, dict):
        line = (str(audit.get("output") or "").strip().splitlines() or ["no audit output"])[-1]
        if audit.get("passed") is True:
            return True, line
        return False, f"the engine audit in look.json did not pass ({audit.get('warnings', 0)} warning(s): {line}); fix it and run look.py"
    if "lesson OK" in reported and "no overlaps" in reported:
        return True, reported
    return False, "no look.json: run look.py" if not reported else f"build_check \"{reported}\" lacks \"lesson OK\" and \"no overlaps\""


def why_not(name: str, gate: dict) -> str:
    """The parts of a gate that did not pass, in one line (verify_stage prints it)."""
    if name == "script":
        parts = [f"exact checks {gate.get('exact_checks')}", f"grounding judgement: {gate.get('grounding_judgement')}",
                 f"first-time reader: {gate.get('first_time_reader')}"]
    elif name == "scene":
        parts = [f"scene plan check: {gate.get('scene_plan')}", f"scene check on the page: {gate.get('result')}"]
    else:
        parts = [f"engine audit: {gate.get('result')}"] + (
            [f"page text differs from the script: {'; '.join(gate.get('text_mismatches', [])[:2])}"]
            if gate.get("text_mismatches") else [])
    return "; ".join(parts)


def assemble(topic: Path, lesson: Path, kind: str, reader_file: str | None, checker: str,
             *, reader_required: bool = True) -> dict:
    """reader_required=False leaves the reader out of the verdict. Only calibration uses it, to score
    the grounding checks alone; the command line always requires the reader."""
    script = teach.read_json(lesson / "script.json")
    report = load(lesson / "grounding-report.json")
    judged = judgement_verdict(load(topic / "evaluation" / "grounding-judgement.json").get(script["id"], {}), script)
    reader = reader_verdict(load(topic / "evaluation" / "reader" / "reader-report.json"), reader_file, script, lesson)
    exact_ok = report.get("passed_exact") is True
    reader_ok = reader["passed"] if reader_required else True
    fmt = lambda items: [f"step {b.get('step')}: {b.get('term')}" for b in items]   # noqa: E731
    gates = {"script": {
        "passed": bool(exact_ok and judged["passed"] and reader_ok),
        "exact_checks": "passed" if exact_ok else "failed or missing",
        "grounding_judgement": judged["result"],
        "blocking_problems": judged["blocking"],
        "advisory_problems": judged["advisory"],
        "first_time_reader": reader["result"] if reader_required else "not part of this verdict (calibration)",
        "reader_blocking_items": fmt(reader["blocking"]),
        "reader_items_declared_assumed": fmt(reader["assumed"]),
        "by": checker, "date": teach.today()}}
    if kind == "lesson":
        scene = report.get("scene_checks", {})
        plan = report.get("scene_plan_checks", {})
        build = load(lesson / "build-report.json")
        build_line = str(build.get("build_check", ""))
        gates["scene"] = {"passed": scene.get("passed") is True and plan.get("passed") is True,
                          "scene_plan": ("passed" if plan.get("passed") else
                                         f"{len(plan.get('problems', []))} problems" if plan else "missing"),
                          "scene_plan_problems": plan.get("problems", []),
                          "result": "every number and API name on screen is supported" if scene.get("passed") else "failed or missing",
                          "date": scene.get("checked", "")}
        js = lesson / "page" / "lesson.js"
        mismatches = page_text_mismatches(script, js.read_text(encoding="utf-8")) if js.exists() else ["no page"]
        audit_ok, build_line = build_audit(lesson, build_line)
        gates["build"] = {"passed": audit_ok and not mismatches,
                          "result": build_line or "missing",
                          "page_text_matches_script": not mismatches, "text_mismatches": mismatches,
                          "pictures_reviewed": build.get("snapshots_reviewed"),
                          "could_not_do": build.get("could_not_do", []), "date": teach.today()}
    return gates


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("topic", type=Path)
    p.add_argument("lesson", type=Path)
    p.add_argument("--kind", default="lesson")
    p.add_argument("--reader-file", help="the lesson's reader file: its name in <topic>/evaluation/reader/, for example "
                                         "2-02-using-tools.txt (default: the one file there ending in -<lesson id>.txt)")
    p.add_argument("--checker", default="checker (fresh subagent)")
    p.add_argument("--workspace", type=Path, help="folder holding the topic folders (default: the current folder)")
    a = p.parse_args()
    if a.workspace:
        os.chdir(a.workspace)
    reader_dir = a.topic / "evaluation" / "reader"
    if not a.reader_file:
        sid = teach.read_json(a.lesson / "script.json").get("id", a.lesson.name)
        found = sorted(reader_dir.glob(f"*-{sid}.txt"))
        a.reader_file = found[0].name if len(found) == 1 else None
    elif not (reader_dir / a.reader_file).exists():
        print(f"no reader file {a.reader_file} in {reader_dir}: give the file name only, as packs.py wrote it there")
    gates = assemble(a.topic, a.lesson, a.kind, a.reader_file, a.checker)
    teach.write_json(a.lesson / "gates.json", gates)
    for name, g in gates.items():
        print(f"{name}: {'passed' if g['passed'] else 'NOT passed: ' + why_not(name, g)}")
    if not a.reader_file:
        print(f"script gate needs the first-time reader: no single *-<lesson id>.txt in {reader_dir} "
              "(pass --reader-file <n>-<id>.txt)")
