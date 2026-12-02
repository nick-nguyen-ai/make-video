"""Exact rules that the older checks do not cover yet. Pure functions; nothing is written.

Each function returns a list of problem lines. verify_stage.py runs them as part of a stage's done
gate, so a rule here fails the stage. The rules are listed, with the skill text they come from, in
the "Script checks" table of each checklist. Usage, to see the problems without the gate:

  python <plugin>/scripts/rules.py <stage> <target> [--workspace <folder>]

stage: ingest (target: topic), evaluate (topic), plan-course (course folder), write-script (lesson),
plan-scenes (lesson), publish (topic).
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from facts import has_token, name_supported, names_in, numbers_in, sentences, stem  # noqa: E402

QUOTE_MIN, QUOTE_MAX = 40, 400            # extract.md: a quote is 40 to 400 characters
QUESTIONS_MIN, QUESTIONS_MAX = 20, 100    # question-set checklist: 20 to 30 small, 50 to 100 full
KINDS = ("number", "name", "relationship", "condition", "unanswerable")
CAUSES = ("extraction", "retrieval", "reasoning", "reference", "scoring")
CRITICAL_WORDS = ("default", "maximum", "minimum", "limit")
LONG_DASH = "—"                       # house style: no em dash in our own text (quotes are verbatim)
COURSE_FIELDS = ("title", "summary", "level", "version", "lessons")
PLAN_SECTIONS = ("header", "question the course answers", "arc", "shared threads", "voice", "story style",
                 "design", "assumed")
# Something the page would load from another host (a link the reader clicks is not a load):
# src=, <link href=, url(...), @import, with http(s) or a protocol-relative address.
EXTERNAL = re.compile(r"(?:\bsrc\s*=\s*[\"']?|<link\b[^>]*?\bhref\s*=\s*[\"']?|url\(\s*[\"']?|@import\s+[\"']?)"
                      r"((?:https?:)?//[^\s\"')>]+)", re.I)
NAMESPACES = ("http://www.w3.org/",)


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", str(text or "")).strip()


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def version_key(version: str) -> list:
    return [int(p) if p.isdigit() else p for p in re.split(r"(\d+)", version)]


# ---------- ingest ----------

def statement_rules(statements: dict) -> list[str]:
    """Each statement: a quote of 40 to 400 characters; every number and code name in its text is in
    its quote (the quote is the proof); a statement with a number, a code name or a default or limit
    is marked critical."""
    problems = []
    for sid, s in sorted(statements.items()):
        quote = s["locator"]["quote"]
        size = len(norm(quote))
        if not QUOTE_MIN <= size <= QUOTE_MAX:
            problems.append(f"{sid}: quote is {size} characters, the rule is {QUOTE_MIN} to {QUOTE_MAX}")
        extra = sorted(numbers_in(s["text"]) - numbers_in(quote))
        if extra:
            problems.append(f"{sid}: the number(s) {', '.join(extra)} in the text are not in the quote")
        for name in sorted(names_in(s["text"])):
            if not has_token(name, quote):
                problems.append(f"{sid}: the name `{name}` in the text is not in the quote")
        lowered = s["text"].lower()
        if not s.get("critical") and (numbers_in(s["text"]) or names_in(s["text"])
                                      or any(re.search(rf"\b{w}", lowered) for w in CRITICAL_WORDS)):
            problems.append(f"{sid}: has a number, a code name or a default or limit, and is not marked critical")
    return problems


# ---------- evaluate ----------

def question_rules(questions: list[dict], planted: list[dict], concept_texts: dict[str, str]) -> list[str]:
    """The question set's shape (write-questions.md) and the planted checks (note 10)."""
    problems = []
    ids = [q.get("id") for q in questions]
    if len(ids) != len(set(ids)):
        problems.append("question ids are not unique")
    if not QUESTIONS_MIN <= len(questions) <= QUESTIONS_MAX:
        problems.append(f"{len(questions)} questions, the rule is {QUESTIONS_MIN} to {QUESTIONS_MAX}")
    kinds = {q.get("kind") for q in questions}
    for kind in KINDS:
        if kind not in kinds:
            problems.append(f"no question of kind {kind}")
    by_id = {q.get("id"): q for q in questions}
    for q in questions:
        qid, kind = q.get("id"), q.get("kind")
        if kind not in KINDS:
            problems.append(f"{qid}: kind \"{kind}\" is not one of {', '.join(KINDS)}")
            continue
        if kind == "unanswerable":
            if norm(q.get("answer")).lower() != "not stated":
                problems.append(f"{qid}: an unanswerable question's answer must be \"not stated\"")
            if q.get("quote") or q.get("source_id"):
                problems.append(f"{qid}: an unanswerable question has no source fields")
            continue
        for field in ("question", "answer", "source_id", "source_version", "quote"):
            if not q.get(field):
                problems.append(f"{qid}: no {field}")
        if kind in ("number", "name") and q.get("critical") is not True:
            problems.append(f"{qid}: a {kind} question must be critical")
        quote = q.get("quote", "")
        if kind == "number":
            missing = sorted(numbers_in(q.get("answer", "")) - numbers_in(quote))
            if missing or not numbers_in(q.get("answer", "")):
                problems.append(f"{qid}: the answer's number is not stated in the quote")
        if kind == "name":
            name = norm(q.get("answer", "")).strip("`").rstrip("()").lower()
            if name and name not in norm(quote).replace("`", "").lower():
                problems.append(f"{qid}: the answer \"{q.get('answer')}\" is not stated in the quote")
    for p in planted:
        qid, concept = p.get("question_id"), p.get("concept")
        q = by_id.get(qid)
        if q is None or q.get("kind") == "unanswerable":
            problems.append(f"planted {qid}: not an answerable question of the set")
        if concept not in concept_texts:
            problems.append(f"planted {qid}: no concept file {concept}.md")
            continue
        if p.get("action") == "alter":
            find = p.get("find", "")
            if not find or find not in concept_texts[concept]:
                problems.append(f"planted {qid}: \"{find}\" is not in {concept}.md")
            others = sorted(c for c, t in concept_texts.items() if c != concept and find and find in t)
            if others:
                problems.append(f"planted {qid}: \"{find}\" is also in {', '.join(others)}, so the answering "
                                f"agent would see the real value (note 10)")
        elif p.get("action") == "remove":
            if p.get("statement_id", "\0") not in concept_texts[concept]:
                problems.append(f"planted {qid}: statement {p.get('statement_id')} is not in {concept}.md")
        else:
            problems.append(f"planted {qid}: action must be alter or remove")
    return problems


def judgment_rules(questions: list[dict], planted: list[dict], judgments: list[dict],
                   planted_judgments: list[dict], missing: list[dict]) -> list[str]:
    """The judge's files: one judgement per question, a cause for every miss, and a neutral missing-facts
    entry (without the answer) for every extraction miss."""
    problems = []
    planted_ids = {p.get("question_id") for p in planted}
    want = {q["id"] for q in questions if q["id"] not in planted_ids}
    for name, rows, expected in (("judgments.json", judgments, want), ("judgments-planted.json", planted_judgments, planted_ids)):
        got = [r.get("id") for r in rows]
        for qid in sorted(expected - set(got)):
            problems.append(f"{name}: no judgement for {qid}")
        for qid in sorted(set(got) - expected):
            problems.append(f"{name}: {qid} is not a question of this file")
        if len(got) != len(set(got)):
            problems.append(f"{name}: a question is judged twice")
        for r in rows:
            if not isinstance(r.get("correct"), bool):
                problems.append(f"{name}: {r.get('id')}: correct must be true or false")
            elif r["correct"] is False and r.get("cause") not in CAUSES:
                problems.append(f"{name}: {r.get('id')}: a miss needs a cause, one of {', '.join(CAUSES)}")
    answers = {q["id"]: norm(q.get("answer")).strip("`").lower() for q in questions}
    listed = {m.get("question_id"): m for m in missing}
    for r in judgments:
        if r.get("correct") is False and r.get("cause") == "extraction":
            m = listed.get(r.get("id"))
            if m is None:
                problems.append(f"missing-facts.json: no entry for extraction miss {r.get('id')}")
                continue
            answer = answers.get(r.get("id"), "")
            if len(answer) >= 3 and answer in norm(m.get("topic")).lower():
                problems.append(f"missing-facts.json: {r.get('id')}: the topic gives away the answer")
    return problems


# ---------- course plan ----------

def course_rules(course: dict, plan_md: str) -> list[str]:
    problems = []
    for field in COURSE_FIELDS:
        if not course.get(field):
            problems.append(f"course.json: no {field}")
    lessons = course.get("lessons") or []
    if len(lessons) != len(set(lessons)):
        problems.append("course.json: a lesson is listed twice")
    for slug in lessons:
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", str(slug)):
            problems.append(f"course.json: lesson folder \"{slug}\" is not lower-case words joined by hyphens")
    heads = [h.lower() for h in re.findall(r"^#{2,3}\s+(.+?)\s*$", plan_md, re.M)]
    for section in PLAN_SECTIONS:
        if not any(section in h for h in heads):
            problems.append(f"course-plan.md: no section on \"{section}\"")
    arc = re.search(r"^#{2,3}\s+Arc.*?$(.*?)(?=^#{2,3}\s|\Z)", plan_md, re.M | re.S | re.I)
    rows = [line for line in (arc.group(1) if arc else "").splitlines()
            if line.startswith("|") and not re.match(r"^\|[\s|:-]+\|?$", line)]
    if arc and len(rows) - 1 != len(lessons):
        problems.append(f"course-plan.md: the arc table has {max(0, len(rows) - 1)} lessons, course.json lists {len(lessons)}")
    if LONG_DASH in plan_md:
        problems.append("course-plan.md: uses the long dash; use a plain hyphen")
    return problems


# ---------- script ----------

def own_texts(script: dict) -> list[tuple[str, str]]:
    """Our own words in a script (never quotes): where, text."""
    out = [("question", script.get("question", "")), ("answer", script.get("answer", "")),
           ("title", script.get("title", "")), ("prerequisite", script.get("prerequisite", ""))]
    for i, step in enumerate(script.get("steps", []), 1):
        out.append((f"step {i} title", step.get("title", "")))
        out += [(f"step {i} body", b) for b in step.get("body", [])]
        for field in ("background", "illustration", "narration"):
            out.append((f"step {i} {field}", step.get(field) or ""))
        if step.get("note"):
            out.append((f"step {i} note", step["note"].get("text", "")))
    for n, q in enumerate(script.get("check_questions", []), 1):
        out += [(f"check question {n}", q.get("q", "")), (f"check answer {n}", q.get("a", ""))]
    return [(w, t) for w, t in out if t]


def script_rules(script: dict, folder_name: str, statements: dict, earlier_text: str = "",
                 course_lesson: bool = True) -> list[str]:
    """earlier_text: everything the reader already read in the course's earlier lessons (their
    prerequisite lines and steps). An assumed term found there needs no place in this prerequisite.
    course_lesson: a lesson of a course needs check questions (the quiz); a note or intro does not.
    The carried example is a rule of the walkthrough style only."""
    problems = []
    steps = script.get("steps", [])
    if script.get("id") != folder_name:
        problems.append(f"script id \"{script.get('id')}\" is not the folder name \"{folder_name}\"")
    for field in ("title", "question", "answer", "story_style", "level"):
        if not script.get(field):
            problems.append(f"script has no {field}")
    # The title and question are shown on the page (header and summary); the build's scene check holds
    # every number on the page to the statements the steps cite, so catch them here, before any checker.
    step_support = " ".join(statements[c]["text"] + " " + statements[c]["locator"]["quote"]
                            for st in steps for c in st.get("cites", []) if c in statements)
    for field in ("title", "question"):
        for number in sorted(numbers_in(str(script.get(field, ""))) - numbers_in(step_support)):
            problems.append(f"{field} states the number {number}, not in the statements the steps cite "
                            f"(note 11; the page shows it)")
    lowered = [" ".join([s.get("title", "")] + s.get("body", []) + [(s.get("note") or {}).get("text", ""),
                                                                    s.get("illustration", "") or "",
                                                                    s.get("background", "") or ""]).lower()
               for s in steps]
    for kw in script.get("carried_example", []):
        missing = [i for i, t in enumerate(lowered, 1) if kw.lower() not in t]
        if missing:
            problems.append(f"carried example \"{kw}\" is missing from step(s) {missing} (note 20)")
    if script.get("story_style") == "walkthrough" and not script.get("carried_example"):
        problems.append("a walkthrough names no carried_example")
    for term in script.get("terms", []):
        if not isinstance(term.get("step"), int) or not 1 <= term["step"] <= len(steps):
            problems.append(f"term \"{term.get('term')}\" names step {term.get('step')}, which does not exist")
    seen = {stem(w) for w in re.findall(r"[a-z][a-z0-9]+", (script.get("prerequisite", "") + " " + earlier_text).lower())}
    for term in script.get("assumed_terms", []):
        words = {stem(w) for w in re.findall(r"[a-z][a-z0-9]+", str(term).lower())}
        if words and not words <= seen:
            problems.append(f"assumed term \"{term}\" is neither in the prerequisite line nor in an earlier "
                            f"lesson of the course (note 18)")
    for where, text in own_texts(script):
        if LONG_DASH in text:
            problems.append(f"{where}: uses the long dash; use a plain hyphen")
    for i, step in enumerate(steps, 1):
        note = (step.get("note") or {}).get("text", "")
        if note and len(sentences(note)) != 1:
            problems.append(f"step {i}: the key idea is {len(sentences(note))} sentences, the rule is one")
    checks = script.get("check_questions", [])
    if course_lesson and not checks:
        problems.append("no check_questions (the reader test and the quiz need them)")
    for n, q in enumerate(checks, 1):
        cited = [statements.get(c) for c in q.get("cites", [])]
        if not cited:
            problems.append(f"check question {n} cites no statement")
        for cid, s in zip(q.get("cites", []), cited):
            if s is None:
                problems.append(f"check question {n} cites unknown statement {cid}")
            elif s["verification"] != "verified" or s["freshness"] != "current":
                problems.append(f"check question {n} cites {cid}, which is {s['verification']}/{s['freshness']}")
        support = " ".join(s["text"] + " " + s["locator"]["quote"] for s in cited if s)
        text = f"{q.get('q', '')} {q.get('a', '')}"
        for number in sorted(numbers_in(text) - numbers_in(support)):
            problems.append(f"check question {n} states the number {number}, not in its cited statements")
        for name in sorted(names_in(text)):
            if not name_supported(name, support):
                problems.append(f"check question {n} uses the name `{name}`, not code in its cited statements")
    return problems


# ---------- scene plan ----------

def shown_strings(plan: dict) -> list[str]:
    """Plan text the learner sees on the page: labels, notes, packet labels, code, page fields, counts."""
    out = [t.get("label", "") for t in (plan.get("things") or {}).values() if isinstance(t, dict)]
    out += [str(line) for line in plan.get("code_panel", [])]
    page = plan.get("page") or {}
    out += [str(page.get(k, "")) for k in ("eyebrow", "code_title")]
    table = page.get("table") or {}
    out += [str(table.get("title", ""))] + [str(r.get("label", "")) for r in table.get("rows", [])]
    for sp in plan.get("steps", []):
        if not isinstance(sp, dict):
            continue
        out += [n.get("text", "") for n in sp.get("notes", []) if isinstance(n, dict)]
        out += [p.get("label", "") for p in sp.get("packets", []) if isinstance(p, dict)]
        out += [str(v) for v in (sp.get("values") or {}).values()]
        out += [str(v) for v in (sp.get("counts") or {}).values()]
        out += [str(sp.get(k, "")) for k in ("short", "tag")]
    return [s for s in out if s]


def scene_rules(plan: dict, script: dict, statements: dict, other_plans: dict[str, dict]) -> list[str]:
    """Pictured facts cite what the step cites and carry only their numbers; everything shown has its
    numbers and names in the lesson's cited statements; every packet is labelled; every component
    choice has a reason; one thing, one component across the course."""
    import teach   # needs yaml; only this rule uses its scene check
    problems = []
    support_of = lambda ids: " ".join(statements[c]["text"] + " " + statements[c]["locator"]["quote"]  # noqa: E731
                                      for c in ids if c in statements)
    steps = script.get("steps", [])
    lesson_cites = [c for st in steps for c in st.get("cites", [])]
    for i, sp in enumerate(plan.get("steps", []), 1):
        if not isinstance(sp, dict):
            continue
        step_cites = set(steps[i - 1].get("cites", [])) if i <= len(steps) else set()
        for f in sp.get("pictured_facts", []):
            cites = f.get("cites", [])
            if not cites:
                problems.append(f"step {i}: pictured fact \"{f.get('fact', '')[:50]}\" cites nothing")
            for c in cites:
                if c not in step_cites:
                    problems.append(f"step {i}: pictured fact cites {c}, which the script step does not cite")
            for number in sorted(numbers_in(f.get("fact", "")) - numbers_in(support_of(cites))):
                problems.append(f"step {i}: pictured fact \"{f.get('fact', '')[:50]}\" shows the number {number}, "
                                f"which its cited statements do not state")
        for p in sp.get("packets", []):
            if isinstance(p, dict) and not p.get("burst") and not str(p.get("label", "")).strip():
                problems.append(f"step {i}: a packet {p.get('from')} -> {p.get('to')} has no label (note 24)")
    for line in teach.check_scene(json.dumps(shown_strings(plan), ensure_ascii=False), support_of(lesson_cites)):
        problems.append(line.replace("scene: ", "scene plan: ", 1))
    for tid, t in (plan.get("things") or {}).items():
        if isinstance(t, dict) and not str(t.get("reason", "")).strip():
            problems.append(f"thing {tid}: no reason for its component")
    for other, op in sorted(other_plans.items()):
        for tid, t in (plan.get("things") or {}).items():
            o = (op.get("things") or {}).get(tid)
            if isinstance(t, dict) and isinstance(o, dict) and o.get("component") != t.get("component"):
                problems.append(f"thing {tid}: component {t.get('component')} here, {o.get('component')} in {other} "
                                f"(one thing, one component per course)")
    return problems


# ---------- publish ----------

def release_rules(register: list[dict], freshness: dict, site_dir: Path) -> list[str]:
    problems = []
    for r in register:
        if r.get("sensitivity", "public") != "public":
            problems.append(f"source {r['source_id']} {r['version']} is {r['sensitivity']}: a person must decide "
                            f"who may see the lessons (no script checks this yet)")
    newest = max((r["version"] for r in register), key=version_key, default=None)
    if not freshness:
        problems.append("no evaluation/freshness.json: run teach.py freshness before a release")
    elif newest and freshness.get("version") != newest:
        problems.append(f"freshness was checked against {freshness.get('version')}, the newest registered "
                        f"version is {newest}")
    pages = sorted(site_dir.rglob("*.html")) if site_dir.exists() else []
    if not pages:
        problems.append(f"no site pages in {site_dir}")
    for page in pages:
        found = sorted({u for u in EXTERNAL.findall(page.read_text(encoding="utf-8", errors="replace"))
                        if not u.startswith(NAMESPACES)})
        if found:
            problems.append(f"{page.relative_to(site_dir)}: reaches the network ({len(found)} address(es), "
                            f"first {found[0]}); the site must work offline")
    return problems


# ---------- loading, shared with verify_stage ----------

def concept_texts(topic: Path) -> dict[str, str]:
    return {f.stem: f.read_text(encoding="utf-8") for f in sorted((topic / "knowledge").glob("*.md"))
            if f.name not in ("index.md", "log.md")}


def register_rows(topic: Path) -> list[dict]:
    path = topic / "sources" / "register.csv"
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def course_of(lesson: Path) -> Path | None:
    return lesson.parent.parent if lesson.parent.name == "lessons" else None


def earlier_lessons_text(lesson: Path) -> str:
    """The prerequisite lines and steps of the lessons before this one in course.json order."""
    course = course_of(lesson)
    if not course or not (course / "course.json").exists():
        return ""
    order = read_json(course / "course.json").get("lessons", [])
    if lesson.name not in order:
        return ""
    parts = []
    for slug in order[:order.index(lesson.name)]:
        f = course / "lessons" / slug / "script.json"
        if f.exists():
            parts += [t for _, t in own_texts(read_json(f))]
    return " ".join(parts)


def run(stage: str, target: Path) -> list[str]:
    import teach
    if stage == "ingest":
        return statement_rules(teach.load_bundle(target)["statements"])
    if stage == "evaluate":
        ev = target / "evaluation"
        load = lambda name: read_json(ev / name) if (ev / name).exists() else []  # noqa: E731
        questions, planted = load("questions.json"), load("planted.json")
        out = question_rules(questions, planted, concept_texts(target))
        run_dir = ev / "run"
        loadr = lambda name: read_json(run_dir / name) if (run_dir / name).exists() else []  # noqa: E731
        return out + judgment_rules(questions, planted, loadr("judgments.json"), loadr("judgments-planted.json"),
                                    loadr("missing-facts.json"))
    if stage == "plan-course":
        course = read_json(target / "course.json") if (target / "course.json").exists() else {}
        plan = (target / "course-plan.md").read_text(encoding="utf-8") if (target / "course-plan.md").exists() else ""
        return course_rules(course, plan)
    topic = topic_of(target)
    statements = teach.load_bundle(topic)["statements"]
    if stage == "write-script":
        return script_rules(read_json(target / "script.json"), target.name, statements, earlier_lessons_text(target),
                            course_lesson=course_of(target) is not None)
    if stage == "plan-scenes":
        course = course_of(target)
        others = {}
        if course:
            for f in sorted((course / "lessons").glob("*/scene-plan.json")):
                if f.parent.resolve() != target.resolve():
                    others[f.parent.name] = read_json(f)
        return scene_rules(read_json(target / "scene-plan.json"), read_json(target / "script.json"), statements, others)
    if stage == "publish":
        fresh = target / "evaluation" / "freshness.json"
        return release_rules(register_rows(target), read_json(fresh) if fresh.exists() else {}, Path("site"))
    raise SystemExit(f"unknown stage {stage}")


def topic_of(path: Path) -> Path:
    """The topic folder holding a lesson, note or course folder (the one with topic.yaml)."""
    for p in [path, *path.resolve().parents]:
        if (p / "topic.yaml").exists():
            return p
    raise SystemExit(f"no topic.yaml at or above {path}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("stage", choices=["ingest", "evaluate", "plan-course", "write-script", "plan-scenes", "publish"])
    ap.add_argument("target", type=Path)
    ap.add_argument("--workspace", type=Path)
    a = ap.parse_args()
    if a.workspace:
        os.chdir(a.workspace)
    found = run(a.stage, a.target)
    print("\n".join(found))
    print(f"rules {a.stage}: {'PASS' if not found else f'FAIL ({len(found)} problems)'}")
    sys.exit(1 if found else 0)
