"""Checker forms: stage fresh checkers, validate their answers, and combine repeated runs. Deterministic.

A form is a fixed list of yes or no questions, written in a checklist (`## Form `<name>`, version N,
R runs, A to fail`). A checker never writes an essay: it fills `answer.json`, a skeleton this script
writes, with one entry per question for every unit (a sentence, a step, a statement, a picture...).

  python <plugin>/scripts/forms.py stage <form> <target> [--ids <file>]   a round: script checks, then ONE run
  python <plugin>/scripts/forms.py stage <form> <target> --dispute        runs 2..R on run 1's blocking flags
  python <plugin>/scripts/forms.py ready <form> <target>                  right before a checker: inputs unchanged?
  python <plugin>/scripts/forms.py check <form> <target>                  validate, vote, record, keep verdicts
  python <plugin>/scripts/forms.py reset <form> <target> --run <k>        a blank answer for a new checker
  python <plugin>/scripts/forms.py tokens <form> <target> --run <k> --tokens <n> [--repair]   record cost
        [--input <n> --output <n> --cache-read <n> --cache-write <n>] [--model sonnet|opus]   the split, when known
        [--staging <n>] [--replace]   an earlier staging (stage prints its number); correct a wrong number
  python <plugin>/scripts/forms.py tokens <role> <topic> --tokens <n> [--model ...]   an agent that fills no form:
        question-writer, answerer, planted-answerer (skill evaluate); each call adds one agent
  python <plugin>/scripts/forms.py budget <form> <target> [--reset --by <person> --reason <why>] round budget
  python <plugin>/scripts/forms.py open <form> <target>                   write _review/<target>-open.md
  python <plugin>/scripts/forms.py forget <form> <target> --by <who>      drop kept verdicts (a run that only screened)
  python <plugin>/scripts/forms.py show <form>                            print the form

The flow (cheap first, one checker first, re-check only what changed, a hard budget):
  1. `stage` runs the stage's exact script checks; if any fails, no checker starts.
  2. Units a script decides are closed: for form grounding, sentences settle.py settles (near-verbatim
     with the same numbers, names and qualifiers) or checks as course-meta; for every form with a
     fingerprint, units whose kept verdict (in <form>.ledger.json) still has the same fingerprint.
  3. ONE checker reads the rest (run 1). `check` fills what a script can fill, validates, and writes
     fix.md for a rejected run, which the same checker repairs in one short turn.
  4. If run 1 flags a blocking question, `stage --dispute` stages runs 2..R with only those units and
     questions; a pair blocks when `agree` runs say no. A pass by run 1 stands.
  5. Each target has BUDGET (2) checker rounds per form. After that `check` writes every open item to
     `_review/<target>-open.md` and the run stops for a person.
  6. Every round and run is recorded in the stage's cost.json (`tokens` adds what a run cost). Each
     staging has its own number, so a run-1 of round 2 never overwrites the run-1 of round 1. A staging
     that crashes partway changes nothing: no round is used, and the last result stays.

Forms and targets:
  statements   topic folder     (skill ingest)        writes <topic>/evaluation/verdicts.json
  judgments    topic folder     (skill evaluate)      writes <topic>/evaluation/run/judgments*.json, missing-facts.json
  course-plan  course folder    (skill plan-course)
  grounding    lesson folder    (skill write-script)  writes the lesson's entry in <topic>/evaluation/grounding-judgement.json
  reader       lesson folder    (skill write-script)  writes the lesson's entry in <topic>/evaluation/reader/reader-report.json
  scene        lesson folder    (skill plan-scenes)
  visual       lesson folder    (skill build; needs look.json from look.py)

`stage` copies only what the checker may read into <checks>/<form>/run-<k>/, with form.md and a blank
answer.json, and records a fingerprint of every input in stage.json. `check` rejects a run with a
missing or extra entry, an answer other than yes, no or n/a, a "no" without a problem, or a quote that
is not word for word in the run's own files. Then it combines the runs: a blocking question fails a unit
only when at least A runs answer "no" for that same unit and question. A single run's "no" is kept as
advisory. It prints one line: `form <name> <target>: PASS` or `FAIL ...`.
"""
from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
PLUGIN = SCRIPTS.parent
CHECKLISTS = PLUGIN / "checklists"
SAMPLES = PLUGIN / "samples"
sys.path.insert(0, str(SCRIPTS))
from facts import sentences  # noqa: E402

FORM_HEAD = re.compile(r"^## Form `([a-z-]+)`, version (\d+), (\d+) runs?, (\d+) to fail\s*$", re.M)
Q_HEAD = re.compile(r"^### ([A-Z]+\d+) (.+?) \[(blocking|advisory|sort), (sentence|step|once|item|picture)\]\s*$")
FIELD = re.compile(r"^- (Question|Quote|Pass|Fail|Only when|Relaxed since): (.*)$")
ANSWERS = ("yes", "no", "n/a")
SEEN_MIN_WORDS = 6
CHECKS = "checks"
BUDGET = 2                      # checker rounds per gate and target; then the open items go to a person
QUOTE_JOIN = re.compile(r"\s*(?:\.\.\.|…|\s/\s)\s*")   # a quote joined from pieces; each piece must be verbatim
PEOPLE_NOT = {"script", "checker", "builder", ""}
SET_ASIDE = ".set-aside"        # the last staging's folder while a new one is written; back in place on a crash
# Agents that fill no form but cost tokens: role -> the stage whose cost line counts them (forms.py tokens <role>)
AGENT_ROLES = {"question-writer": "evaluate", "answerer": "evaluate", "planted-answerer": "evaluate"}
PLACEHOLDER = re.compile(r"\{[A-Z]+\}")


# ---------- small helpers ----------

def read_json(path: Path):
    # utf-8-sig: a checker's editor may save answer.json with a byte order mark; the content is the
    # same, so it is not a format error worth a repair turn (run-log problems 25 and 34).
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def sha256_json(data) -> str:
    return sha256_bytes(json.dumps(data, sort_keys=True, ensure_ascii=False).encode("utf-8"))


def script_fingerprint(path: Path) -> str:
    """A script.json's content without built_from, which check-script rewrites with today's date."""
    data = read_json(path)
    data.pop("built_from", None)
    return sha256_json(data)


def today() -> str:
    return dt.date.today().isoformat()


def flat(text: str) -> str:
    """For quote matching: one case, straight quotes, no backticks or markdown emphasis, single spaces."""
    text = str(text or "").replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    text = re.sub(r"[`*]", "", text)
    return re.sub(r"\s+", " ", text).strip().lower()


def strings_of(data) -> list[str]:
    if isinstance(data, str):
        return [data]
    if isinstance(data, dict):
        return [s for v in data.values() for s in strings_of(v)] + [str(k) for k in data]
    if isinstance(data, list):
        return [s for v in data for s in strings_of(v)]
    return []


def corpus_of(folder: Path) -> str:
    """Every word a checker of this run could read: text files whole, JSON as its string values,
    and the path of every file in the run (a picture is quoted by its name, for example V9's sample)."""
    parts = [f.relative_to(folder).as_posix() for f in sorted(folder.rglob("*")) if f.is_file()]
    for f in sorted(folder.rglob("*")):
        if not f.is_file() or f.name in ("answer.json", "form.md") or f.suffix.lower() not in (".md", ".txt", ".json", ".yaml", ".js"):
            continue
        text = f.read_text(encoding="utf-8", errors="replace")
        if f.suffix == ".json":
            try:
                parts += strings_of(json.loads(text))
                continue
            except json.JSONDecodeError:
                pass
        parts.append(text)
    return flat("\n".join(parts))


def png_size(path: Path) -> tuple[int, int] | None:
    head = path.read_bytes()[:24]
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", head[16:24])


# ---------- reading forms from the checklists ----------

def load_forms() -> dict[str, dict]:
    forms = {}
    for f in sorted(CHECKLISTS.glob("*.md")):
        text = f.read_text(encoding="utf-8")
        heads = list(FORM_HEAD.finditer(text))
        for n, m in enumerate(heads):
            end = text.find("\n## ", m.end())
            body = text[m.start(): end if end > 0 else len(text)]
            forms[m.group(1)] = {"name": m.group(1), "version": int(m.group(2)), "runs": int(m.group(3)),
                                 "agree": int(m.group(4)), "file": f.name, "text": body.strip() + "\n",
                                 "questions": parse_questions(body)}
    return forms


def parse_questions(body: str) -> list[dict]:
    out, cur = [], None
    for line in body.splitlines():
        m = Q_HEAD.match(line)
        if m:
            cur = {"id": m.group(1), "title": m.group(2), "severity": m.group(3), "scope": m.group(4)}
            out.append(cur)
            continue
        f = FIELD.match(line)
        if f and cur is not None:
            cur[f.group(1).lower().replace(" ", "_")] = f.group(2).strip()
    for q in out:
        for field in ("question", "quote", "pass", "fail"):
            if not q.get(field):
                raise SystemExit(f"form question {q['id']} has no '- {field.capitalize()}:' line")
    return out


def get_form(name: str) -> dict:
    forms = load_forms()
    if name not in forms:
        raise SystemExit(f"no form `{name}` in {CHECKLISTS} (forms: {', '.join(sorted(forms))})")
    return forms[name]


def staged_form(name: str, folder: Path, stage: dict | None = None) -> dict:
    """The form as it was staged, read from the run's own form.md. A checklist edit made while a round is
    out (a question added or dropped, a run count changed) never breaks the check of that round; the
    result records the staged version, and result_status says when the form has moved on since."""
    form = get_form(name)
    text_file = folder / "run-1" / "form.md"
    if not text_file.exists():
        return form
    text = text_file.read_text(encoding="utf-8")
    head = FORM_HEAD.search(text)
    try:
        questions = parse_questions(text)
    except SystemExit:
        return form
    if not head or head.group(1) != name or not questions:
        return form
    stage = stage or {}
    return {**form, "text": text, "questions": questions, "version": int(head.group(2)),
            "runs": int(stage.get("runs", head.group(3))), "agree": int(stage.get("agree", head.group(4)))}


def condition(q: dict) -> tuple[str, str] | None:
    """'Only when: G1 is yes' -> ('G1', 'yes'). Other conditions are decided when the units are made."""
    m = re.match(r"([A-Z]+\d+) is (yes|no)$", q.get("only_when", ""))
    return (m.group(1), m.group(2)) if m else None


# ---------- where things are ----------

def topic_of(path: Path) -> Path:
    for p in [path.resolve(), *path.resolve().parents]:
        if (p / "topic.yaml").exists():
            return p
    raise SystemExit(f"no topic.yaml at or above {path}")


def checks_dir(form: str, target: Path) -> Path:
    if form in ("statements", "judgments"):
        return target / "evaluation" / CHECKS / form
    return target / CHECKS / form


PROMPTS = {"statements": "ingest/prompts/verify.md", "judgments": "evaluate/prompts/judge.md",
           "course-plan": "plan-course/prompts/check-plan.md", "grounding": "write-script/prompts/judge-grounding.md",
           "reader": "write-script/prompts/first-time-reader.md", "scene": "plan-scenes/prompts/check-scenes.md",
           "visual": "build/prompts/check-visual.md"}


def reader_level(lesson: Path) -> str:
    """The first-time reader's level: `learner.level` in the topic's profile.yaml, else the lesson's own
    `level`, else beginner. What the reader already knows is the lesson's "Before you start" line, which
    its files carry."""
    try:
        import yaml
        profile = yaml.safe_load((topic_of(lesson) / "profile.yaml").read_text(encoding="utf-8")) or {}
        level = str(((profile.get("learner") or {}).get("level")) or "").strip()
    except (OSError, SystemExit, AttributeError, ImportError):
        level = ""
    if not level and (lesson / "script.json").exists():
        level = str(read_json(lesson / "script.json").get("level") or "").strip()
    return level or "beginner"


def checker_prompt(form: str, run_dir: Path, dispute: bool = False, level: str | None = None) -> Path | None:
    """Write the checker's message for one run folder: the text after the prompt file's `---` line, with
    {RUN} set to the folder's absolute path and, for the reader, {LEVEL} to the reader's level. It sits
    beside the run folder (never inside it, so the checker's files stay what stage recorded). Returns its
    path, or None when the form has no prompt. A placeholder left unfilled stops it: a checker never gets one."""
    src = PLUGIN / "skills" / PROMPTS.get(form, "")
    if form not in PROMPTS or not src.exists():
        return None
    text = src.read_text(encoding="utf-8")
    body = text.split("\n---\n", 1)[1] if "\n---\n" in text else text
    body = body.strip().replace("{RUN}", str(run_dir.resolve()))
    if "{LEVEL}" in body:
        body = body.replace("{LEVEL}", level or reader_level(run_dir.parent.parent.parent))
    left = sorted(set(PLACEHOLDER.findall(body)))
    if left:
        raise SystemExit(f"the prompt {src} keeps {', '.join(left)} unfilled; forms.py fills only {{RUN}} and {{LEVEL}}")
    staged = run_dir.parent / "stage.json"
    if not dispute and staged.exists():   # ready and reset print the message again: a dispute run stays one
        runs = (read_json(staged).get("dispute") or {}).get("runs", [])
        dispute = run_dir.name in {f"run-{k}" for k in runs}
    if dispute:   # the run's answer.json holds only the flagged units, with only the questions asked again
        units = read_json(run_dir / "answer.json").get("units", []) if (run_dir / "answer.json").exists() else []
        body = body.replace("Answer every question of every unit", "Answer every question in `answer.json`")
        body += (f"\n\nThis is a dispute round: `answer.json` holds only the {len(units)} unit(s) an earlier checker "
                 f"flagged ({', '.join(str(u.get('id')) for u in units)}), each with only the questions asked again. "
                 "Answer those questions of those units; there is nothing else to answer.")
    out = run_dir.parent / f"prompt-{run_dir.name}.md"
    out.write_text(body + "\n", encoding="utf-8")
    return out


def start_lines(form: str, run_dirs: list[Path], dispute: bool = False) -> list[str]:
    """What to do for each run folder: start ONE new checker with the ready message."""
    out = []
    for run_dir in run_dirs:
        prompt = checker_prompt(form, run_dir, dispute)
        out.append(f"  {run_dir.resolve()}" + (f"\n    send a NEW checker exactly the text of {prompt.resolve()}" if prompt else ""))
    return out


def ledger_path(form: str, target: Path) -> Path:
    """Kept verdicts and the round count. Beside the form's folder, which every stage replaces."""
    return checks_dir(form, target).parent / f"{form}.ledger.json"


def cost_path(form: str, target: Path) -> Path:
    """One cost.json per stage target: the lesson folder, the course folder, or <topic>/evaluation."""
    return checks_dir(form, target).parent.parent / "cost.json"


def read_ledger(form: str, target: Path) -> dict:
    path = ledger_path(form, target)
    return read_json(path) if path.exists() else {"verdicts": {}, "rounds": 0, "history": []}


def rel(path: Path, base: Path) -> str:
    try:
        return str(path.resolve().relative_to(base.resolve())).replace("\\", "/")
    except ValueError:
        return str(path.resolve()).replace("\\", "/")


# ---------- what each form reads (the inputs) and asks about (the units) ----------

def source_sections(topic: Path, statements: list[dict]) -> dict[str, str]:
    """source id -> the sections (heading to heading, at most 30 lines either side) around each quote."""
    import calibrate
    spans: dict[tuple[str, str], list[str]] = {}
    for s in statements:
        spans.setdefault((s["source_id"], s["source_version"]), []).append(s["locator"]["quote"])
    out = {}
    for (source_id, version), quotes in sorted(spans.items()):
        path = topic / "sources" / "snapshots" / source_id / f"{version}.md"
        if not path.exists():
            continue
        lines = path.read_text(encoding="utf-8").splitlines()
        ranges = sorted({r for q in quotes if (r := calibrate.quote_span(lines, q))})
        merged: list[list[int]] = []
        for a, b in ranges:
            if merged and a <= merged[-1][1] + 1:
                merged[-1][1] = max(merged[-1][1], b)
            else:
                merged.append([a, b])
        parts = [f"# {source_id} {version}\n"]
        parts += [f"\n## lines {a + 1}-{b + 1}\n\n" + "\n".join(lines[a:b + 1]) + "\n" for a, b in merged]
        out[source_id] = "".join(parts)
    return out


def sample_dir(script: dict) -> Path:
    """The sample lesson for a script's story style: plugin/samples/<style>/ holding script.json,
    scene-plan.json and look/<size>-<theme>/step-NN.png, as look.py writes them."""
    return SAMPLES / str(script.get("story_style", ""))


def statement_view(s: dict) -> dict:
    return {"id": s["id"], "text": s["text"], "source_id": s["source_id"], "source_version": s["source_version"],
            "heading": s["locator"]["heading"], "quote": s["locator"]["quote"]}


PRESENT = {"the step has background": "background", "the step has narration": "narration",
           "a course plan is present": "course_plan", "a sample is present": "sample",
           "the step has beats": "beats", "the lesson has a storyboard": "storyboard",
           "the lesson has a storyboard and this is not its first step": "follows"}


def applies(q: dict, unit: dict) -> bool:
    """A question whose 'Only when' names something the unit may lack is left out of that unit."""
    key = PRESENT.get(q.get("only_when", ""))
    return bool(unit.get("has", {}).get(key)) if key else True


def make_units(form: dict, raw: list[dict]) -> list[dict]:
    """raw units: {id, scope, ... display fields, has: {...}}. Adds the blank answers."""
    out = []
    for u in raw:
        qs = [q for q in form["questions"] if q["scope"] == u["scope"] and applies(q, u)]
        if not qs:
            continue
        unit = {k: v for k, v in u.items() if k != "has"}
        unit["answers"] = {q["id"]: "" for q in qs}
        if u["scope"] == "once":
            unit["quotes"] = {q["id"]: "" for q in qs}
        unit["problems"] = []
        out.append(unit)
    return out


def stage_inputs(form: str, target: Path, ids_file: Path | None) -> tuple[dict[str, object], list[dict], dict, dict]:
    """Returns (files to write in each run folder: name -> text or Path to copy, raw units, the
    fingerprints that make the result current, extra skeleton fields)."""
    import teach
    import packs
    files: dict[str, object] = {}
    prints: dict[str, str] = {}
    extra: dict = {}
    if form == "statements":
        topic = target
        statements = teach.load_bundle(topic)["statements"]
        ids = sorted(statements)
        if ids_file:   # the listed ids, and every statement still unverified, so no rejection is lost
            listed = read_json(ids_file)
            ids = sorted({x["id"] if isinstance(x, dict) else x for x in listed}
                         | {i for i, s in statements.items() if s["verification"] != "verified"})
        chosen = [statements[i] for i in ids if i in statements]
        files["statements.json"] = json.dumps([statement_view(s) for s in chosen], indent=2, ensure_ascii=False)
        for sid, text in source_sections(topic, chosen).items():
            files[f"sources/{sid}.md"] = text
        prints = {f"statement {s['id']}": sha256_json(statement_view(s)) for s in chosen}
        units = [{"id": s["id"], "scope": "item", "text": s["text"]} for s in chosen]
        return files, units, prints, extra
    if form == "judgments":
        topic, ev = target, target / "evaluation"
        questions = read_json(ev / "questions.json")
        planted = read_json(ev / "planted.json") if (ev / "planted.json").exists() else []
        expected = {p["question_id"]: p.get("expected") for p in planted}
        for name in ("answers.json", "answers-planted.json"):
            if (ev / "run" / name).exists():
                files[name] = ev / "run" / name
                prints[f"run/{name}"] = sha256_file(ev / "run" / name)
        files["questions.json"] = json.dumps(
            [{**q, **({"expected_planted": expected[q["id"]]} if q["id"] in expected else {})} for q in questions],
            indent=2, ensure_ascii=False)
        for f in sorted((topic / "knowledge").glob("*.md")):
            files[f"knowledge/{f.name}"] = f
        # A planted answer cites the altered copy it was answered from; judged against knowledge/ it
        # would always look wrong, so the judge gets that copy too.
        for f in sorted((ev / "run" / "agent-planted" / "knowledge").glob("*.md")):
            files[f"knowledge-planted/{f.name}"] = f
            prints[f"run/agent-planted/knowledge/{f.name}"] = sha256_file(f)
        prints["questions.json"] = sha256_file(ev / "questions.json")
        if (ev / "planted.json").exists():
            prints["planted.json"] = sha256_file(ev / "planted.json")
        units = [{"id": q["id"], "scope": "item", "text": q["question"], "planted": q["id"] in expected,
                  "cause": "", "missing_topic": "", "source_id": ""} for q in questions]
        return files, units, prints, extra
    if form == "course-plan":
        topic = topic_of(target)
        for name in ("course-plan.md", "course.json"):
            if not (target / name).exists():
                raise SystemExit(f"{target / name} does not exist")
            files[name] = target / name
            prints[name] = sha256_file(target / name)
        files["knowledge-index.md"] = topic / "knowledge" / "index.md"
        files["teaching-order.txt"] = " -> ".join(teach.teaching_order(topic)) + "\n"
        for f in sorted((PLUGIN / "story-styles").glob("*.yaml")):
            files[f"story-styles/{f.name}"] = f
        return files, [{"id": "course", "scope": "once"}], prints, extra
    # lesson forms
    lesson, topic = target, topic_of(target)
    script = read_json(lesson / "script.json")
    statements = teach.load_bundle(topic)["statements"]
    cited_ids = list(dict.fromkeys(c for st in script["steps"] for c in st.get("cites", [])))
    cited = [statements[c] for c in cited_ids if c in statements]
    prints["script.json"] = script_fingerprint(lesson / "script.json")
    prints["cited statements"] = sha256_json([statement_view(s) for s in cited])
    course = lesson.parent.parent if lesson.parent.name == "lessons" else None
    if form == "grounding":
        files.update(grounding_files(script, statements, topic, None))
        has_board = (lesson / "storyboard.json").exists()
        style = PLUGIN / "story-styles" / f"{script['story_style']}.yaml"
        files["style.yaml"] = style
        prints["style.yaml"] = sha256_file(style)
        plan = course / "course-plan.md" if course else None
        if plan and plan.exists():
            files["course-plan.md"] = plan
            prints["course-plan.md"] = sha256_file(plan)
        sample = sample_dir(script) / "script.json"
        if sample.exists():
            files["samples/script.json"] = sample
            prints["samples/script.json"] = sha256_file(sample)
        units = []
        for i, step in enumerate(script["steps"], 1):
            texts = [step["title"]] + step["body"] + ([step["note"]["text"]] if step.get("note") else [])
            n = 0
            for unit_text in texts:
                for sentence in sentences(unit_text):
                    n += 1
                    units.append({"id": f"{i}.{n}", "scope": "sentence", "step": i, "text": sentence,
                                  "cites": step.get("cites", []), "statement": ""})
            units.append({"id": f"step {i}", "scope": "step", "step": i,
                          "has": {"background": bool(step.get("background")), "narration": bool(step.get("narration")),
                                  "follows": has_board and i > 1}})
        units.append({"id": "lesson", "scope": "once", "has": {"course_plan": bool(plan and plan.exists()),
                                                                 "sample": sample.exists(), "storyboard": has_board}})
        return files, units, prints, extra
    if form == "reader":   # what the reader reads is the reader files alone
        prints = {}
        reader_dir = topic / "evaluation" / "reader"
        mine = sorted(reader_dir.glob(f"*-{script['id']}.txt"))
        if not mine:
            raise SystemExit(f"no reader file for {script['id']} in {reader_dir}: run packs.py first")
        files[f"lessons/{mine[0].name}"] = mine[0]
        prints[f"reader/{mine[0].name}"] = sha256_file(mine[0])
        earlier, whole = earlier_terms(lesson, script, mine[0], reader_dir)
        for f in whole:   # an earlier lesson whose script is not found is read whole, as before
            files[f"lessons/{f.name}"] = f
            prints[f"reader/{f.name}"] = sha256_file(f)
        if earlier:
            files["earlier.txt"] = earlier
            prints["earlier terms"] = sha256_bytes(earlier.encode("utf-8"))
        extra = {"reader_file": mine[0].name}
        units = [{"id": f"step {i}", "scope": "step", "step": i, "title": st["title"]}
                 for i, st in enumerate(script["steps"], 1)]
        units.append({"id": "lesson", "scope": "once", "opening_answer": "",
                      "check_answers": ["" for _ in script.get("check_questions", [])]})
        return files, units, prints, extra
    if form == "scene":
        plan = lesson / "scene-plan.json"
        files["scene-plan.json"] = plan
        files["script.json"] = lesson / "script.json"
        files["statements.json"] = json.dumps([statement_view(s) for s in cited], indent=2, ensure_ascii=False)
        prints["scene-plan.json"] = sha256_file(plan)
        units = []
        script_steps = read_json(lesson / "script.json")["steps"]
        course_lines = course_lines_by_step(lesson, read_json(plan))
        for i, sp in enumerate(read_json(plan).get("steps", []), 1):
            unit = {"id": f"step {i}", "scope": "step", "step": i, "point": sp.get("point", "")}
            if course_lines.get(i):   # settled by the course: the checker does not judge them (S1)
                unit["course_lines"] = course_lines[i]
            if sp.get("beats"):   # each beat beside the words of its own sentence (S5)
                unit["beats"] = beat_lines(sp["beats"], script_steps[i - 1] if i <= len(script_steps) else {})
            unit["has"] = {"beats": bool(sp.get("beats"))}
            units.append(unit)
        units.append({"id": "lesson", "scope": "once"})
        return files, units, prints, extra
    if form == "visual":
        look = lesson / "look.json"
        if not look.exists():
            raise SystemExit(f"{look} does not exist: run look.py first")
        shots = read_json(look)
        files["scene-plan.json"] = lesson / "scene-plan.json"
        files["script.json"] = lesson / "script.json"
        data = visual_data(lesson)
        if data and all(picture_name(s) in data for s in shots["shots"]) and "lesson" in data:
            # what makes the pictures, not the capture: re-running look.py on the same page changes nothing
            prints["pictures"] = sha256_json(sorted(sha256_json(v) for v in data.values()))
        else:   # a look.json from before look.py recorded its inputs
            prints["look.json"] = sha256_file(look)
        units = []
        for shot in shots["shots"]:
            name = picture_name(shot)
            files[name] = lesson / shot["file"]
            units.append({"id": name, "scope": "picture", "step": shot["step"], "size": shot["size"],
                          "theme": shot["theme"], "seen": ""})
        sample_look = sample_dir(read_json(lesson / "script.json")) / "look"
        samples = sorted(p for p in sample_look.rglob("*.png")) if sample_look.exists() else []
        for p in samples:
            files[f"samples/{p.relative_to(sample_look).as_posix()}"] = p
        units.append({"id": "lesson", "scope": "once", "has": {"sample": bool(samples)}})
        return files, units, prints, extra
    raise SystemExit(f"unknown form {form}")


READER_SCHEME = "own lesson and the earlier terms it uses"


def reader_number(f: Path) -> int:
    return int(f.name.split("-", 1)[0])


def course_scripts(lesson: Path) -> dict[str, dict]:
    """script id -> script, for every lesson and the intro of the lesson's course."""
    course = lesson.parent.parent if lesson.parent.name == "lessons" else lesson.parent
    out = {}
    for f in sorted(course.glob("*/script.json")) + sorted(course.glob("lessons/*/script.json")):
        try:
            data = read_json(f)
        except (OSError, json.JSONDecodeError):
            continue
        out.setdefault(str(data.get("id", f.parent.name)), data)
    return out


def term_use(term: str) -> re.Pattern:
    """A use starts at a word start, as teach.py check-script counts it ("turn" is not in "returns")."""
    return re.compile(r"(?<![\w-])" + re.escape(gates_term(term)), re.I)


def gates_term(term) -> str:
    import gates
    return gates.term_key(term)


def clauses_with(text: str, term: str) -> list[str]:
    """The sentences (or the parts of a sentence between semicolons) of a text that use a term."""
    found = []
    for s in sentences(text or ""):
        for part in re.split(r";\s+", s):
            if term_use(term).search(part):
                found.append(part.strip())
    return found


def earlier_terms(lesson: Path, script: dict, mine: Path, reader_dir: Path) -> tuple[str, list[Path]]:
    """What a first-time reader of this lesson uses from the earlier lessons: the level line of the first
    lesson, and each term an earlier lesson explains (its `terms`) or assumes (its `assumed_terms`) that
    this lesson uses, with the words that explained it. The reader verdict depends on this and on the
    lesson's own text, so a change elsewhere in an earlier lesson no longer makes it stale (run-log
    problem 24). Returns (the text, earlier reader files read whole because their script is not found)."""
    number = reader_number(mine)
    before = [f for f in sorted(reader_dir.glob("*.txt"), key=reader_number) if reader_number(f) < number]
    if not before:
        return "", []
    scripts = course_scripts(lesson)
    own = mine.read_text(encoding="utf-8")
    whole, lines, seen = [], [], set()
    first = None
    for f in before:
        sid = f.stem.split("-", 1)[1]
        s = scripts.get(sid)
        if s is None:
            whole.append(f)
            continue
        n = reader_number(f)
        if first is None:
            first = (n, s.get("prerequisite", "nothing"))
        for t in s.get("terms", []):
            key = gates_term(t.get("term"))
            if not key or key in seen or not term_use(key).search(own):
                continue
            step = (s.get("steps") or [{}])[max(0, int(t.get("step", 1)) - 1)] if s.get("steps") else {}
            texts = list(step.get("body", [])) + [step.get("background") or ""] + [(step.get("note") or {}).get("text", "")]
            said = [c for x in texts for c in clauses_with(x, key)] or list(step.get("body", []))
            seen.add(key)
            lines.append(f"- \"{t.get('term')}\" (lesson {n}, step {t.get('step')}): " + " ".join(said))
        for t in s.get("assumed_terms", []):
            key = gates_term(t)
            if not key or key in seen or not term_use(key).search(own):
                continue
            said = clauses_with(s.get("prerequisite", ""), key)
            seen.add(key)
            lines.append(f"- \"{t}\" (lesson {n}, assumed known): " + (" ".join(said) if said else
                                                                        "named in its \"Before you start\" line."))
    if first is None and not lines:
        return "", whole
    head = ["Earlier lessons of this course: the words they explained or assumed that this lesson uses.",
            "Count each one as explained. Lessons of one course build on each other.", ""]
    if first is not None:
        head += [f"The reader's level, from the first lesson (lesson {first[0]}): Before you start: {first[1]}", ""]
    return "\n".join(head + (lines or ["(none of them is used in this lesson)"])) + "\n", whole


def legacy_reader_prints(target: Path) -> dict[str, str]:
    """The fingerprints of a reader round staged before READER_SCHEME: every earlier reader file whole."""
    topic = topic_of(target)
    script = read_json(target / "script.json")
    reader_dir = topic / "evaluation" / "reader"
    mine = sorted(reader_dir.glob(f"*-{script['id']}.txt"))
    if not mine:
        return {}
    return {f"reader/{f.name}": sha256_file(f) for f in sorted(reader_dir.glob("*.txt"))
            if reader_number(f) <= reader_number(mine[0])}


def narrow_files(name: str, files: dict[str, object], units: list[dict]) -> dict[str, object]:
    """A run folder holds what its units need, no more (run-log problem 6). Visual: the pictures of the
    units sent; every picture and the samples only when the lesson unit (V9, the whole lesson beside the
    sample) is sent."""
    if name != "visual" or any(u["scope"] == "once" for u in units):
        return files
    sent = {u["id"] for u in units}
    return {k: v for k, v in files.items()
            if not k.startswith("samples/") and (not k.startswith("pictures/") or k in sent)}


def checker_pack(script: dict, statements: dict, wording: str = "plain") -> dict:
    """The grounding pack a checker reads: narration without its course-meta sentences, which the
    script checks against the course plan and no checker reads. A topic that keeps the source's wording
    (settle.wording "source") says so in `wording` (G3); the default, plain words, adds nothing."""
    import packs
    import settle
    pack = packs.grounding_pack(script, statements)
    for st in pack["steps"]:
        st["narration"] = settle.strip_meta(st.get("narration"))
    if wording != "plain":
        pack["wording"] = wording
    return pack


def grounding_files(script: dict, statements: dict, topic: Path, steps: set[int] | None) -> dict[str, object]:
    """pack.json and the source sections, for every step or only the steps given (a later round or a
    dispute reads only the steps it is asked about)."""
    import settle
    pack = checker_pack(script, statements, settle.wording(topic))
    if steps is not None:
        follows = pack.get("why") is not None   # a storyboard lesson: G13 and G14 read the step before
        wanted = steps | ({s - 1 for s in steps if s > 1} if follows else set())
        pack["steps"] = [st for st in pack["steps"] if st["step"] in wanted]
        pack["note"] = ("Only the steps with a question to answer are included"
                        + (", and the step before each, which G13 and G14 read." if follows else "."))
    cited_ids = list(dict.fromkeys(c["id"] for st in pack["steps"] for c in st["cited"]))
    files: dict[str, object] = {"pack.json": json.dumps(pack, indent=2, ensure_ascii=False)}
    for sid, text in source_sections(topic, [statements[c] for c in cited_ids]).items():
        files[f"sources/{sid}.md"] = text
    return files


def unit_prints(form: str, target: Path, prints: dict, units: list[dict] | None = None) -> dict[str, str]:
    """unit id -> fingerprint. A kept verdict stays while its unit's fingerprint is the same."""
    import settle
    if form == "grounding":
        import teach
        topic = topic_of(target)
        script = read_json(target / "script.json")
        pack = checker_pack(script, teach.load_bundle(topic)["statements"], settle.wording(target))
        lesson_extra = {k: v for k, v in prints.items() if k in ("style.yaml", "course-plan.md", "samples/script.json")}
        return {k: sha256_json([form, get_form(form)["version"], v])
                for k, v in settle.fingerprints(pack, lesson_extra).items()}
    if form == "statements":
        return {k.split(" ", 1)[1]: sha256_json([form, get_form(form)["version"], v])
                for k, v in prints.items() if k.startswith("statement ")}
    if form in ("scene", "visual") and units is not None:
        data = scene_data(target) if form == "scene" else visual_data(target)
        qinfo = {q["id"]: q for q in get_form(form)["questions"]}
        out = {}
        for u in units:
            if data.get(u["id"]) is None:
                continue   # nothing to key it on (an old look.json): the unit is always sent
            asked = [question_view(qinfo[q]) for q in u["answers"] if q in qinfo]
            out[u["id"]] = sha256_json([form, asked, data[u["id"]]])
        return out
    return {}


def course_lines_by_step(lesson: Path, plan: dict) -> dict[int, list[str]]:
    """step number -> the course lines (cast.json `lines`) the step shows, as the scene checker reads them.
    A course line is the course's standard picture, which every lesson showing both ends must draw
    (rules.py), so it is settled by the course, not by this lesson's citations: the unit lists it and the
    prompt tells the checker not to judge it under S1. Nothing here enters a verdict's fingerprint."""
    import rules
    import teach
    course = rules.course_folder(lesson)
    cast = read_json(course / "cast.json") if course and (course / "cast.json").exists() else {}
    drawn = teach.plan_lines(plan)
    out: dict[int, list[str]] = {}
    for i, sp in enumerate(plan.get("steps", []), 1):
        on = sp.get("on_screen") or [] if isinstance(sp, dict) else []
        for ln in cast.get("lines") or []:
            a, b = ln.get("from"), ln.get("to")
            if a in on and b in on and frozenset((a, b)) in drawn:
                out.setdefault(i, []).append(f"{a} - {b} ({ln.get('style')})")
    return out


def beat_lines(beats: list[dict], step: dict) -> list[str]:
    """One line per beat for the scene checker: the sentence it lands on, word for word, and what it does."""
    import page_voice
    said = page_voice.body_sentences(step) if step.get("body") else []
    out = []
    for b in beats:
        n = b.get("sentence")
        text = said[n - 1] if isinstance(n, int) and 1 <= n <= len(said) else "(no such sentence)"
        label = f" \"{b['label']}\"" if b.get("label") else ""
        out.append(f"sentence {n}: \"{text}\" -> {b.get('action')} {b.get('target')}{label}")
    return out


def question_view(q: dict) -> list:
    """What a verdict answers: the question's own words. A kept verdict stays while these and the unit's
    inputs are the same, so a form edit that leaves a question alone (another question added or dropped,
    the run count changed) keeps its verdicts, and an edit to the question itself sends it again."""
    return [q["id"], q["severity"], q["title"], q["question"], q["quote"], q["pass"], q["fail"], q.get("only_when", "")]


def scene_data(lesson: Path) -> dict[str, object]:
    """unit id -> what the scene checker judges for that unit. A step: the plan's lesson-wide parts (things
    without their places, panels), that step's plan, that step's words and its cited statements. The lesson
    unit: the lesson-wide parts (S4 reads the things and their reasons). Places and the layout sentence are
    left out (scene_data_from)."""
    import teach
    statements = teach.load_bundle(topic_of(lesson))["statements"]
    return scene_data_from(read_json(lesson / "scene-plan.json"), read_json(lesson / "script.json"),
                           {k: statement_view(s) for k, s in statements.items()})


def scene_data_from(plan: dict, script: dict, views: dict[str, dict]) -> dict[str, object]:
    """scene_data from the files themselves (views: statement id -> statement_view), so a run folder's
    own copies give the same keys as the lesson's files when nothing changed."""
    # Where parts stand is the visual form's to judge (V1 to V6 on the pictures); no scene question asks
    # about it. So a place (a thing's `at`) and the `layout` sentence are left out of what a verdict is
    # keyed on: moving parts to fix the picture keeps the scene verdicts, and the visual form looks again.
    whole = {k: v for k, v in plan.items() if k not in ("steps", "layout")}
    if isinstance(whole.get("things"), dict):
        whole["things"] = {tid: ({f: x for f, x in t.items() if f != "at"} if isinstance(t, dict) else t)
                           for tid, t in whole["things"].items()}
    out: dict[str, object] = {"lesson": ["lesson", whole]}
    for i, sp in enumerate(plan.get("steps", []), 1):
        st = script["steps"][i - 1] if i <= len(script["steps"]) else {}
        words = {k: st.get(k) for k in ("title", "body", "note", "cites")}
        cited = [views[c] for c in st.get("cites", []) if c in views]
        out[f"step {i}"] = ["step", whole, sp, words, cited]
    return out


def visual_data(lesson: Path) -> dict[str, object]:
    """unit id -> the inputs that make the picture, as look.py records them: that step's lesson data with
    the lesson-wide data every picture shows, the engine digest, the size and the theme (never the PNG
    bytes, which differ on every capture). The lesson unit (V9): the lesson-wide data, the engine and the
    sample pictures. Empty when look.json predates these records."""
    look = lesson / "look.json"
    if not look.exists():
        return {}
    rec = read_json(look)
    out: dict[str, object] = {}
    for shot in rec.get("shots", []):
        if shot.get("input_sha256"):
            out[picture_name(shot)] = ["picture", shot["input_sha256"]]
    if rec.get("lesson_input_sha256"):
        sample_look = sample_dir(read_json(lesson / "script.json")) / "look"
        samples = sorted(sample_look.rglob("*.png")) if sample_look.exists() else []
        out["lesson"] = ["lesson", rec["lesson_input_sha256"],
                         [[p.relative_to(sample_look).as_posix(), sha256_file(p)] for p in samples]]
    return out


def picture_name(shot: dict) -> str:
    return f"pictures/{Path(shot['file']).parent.name}/{Path(shot['file']).name}"


def unit_breakdown(units: list[dict]) -> str:
    """What the units of a visual round are, so the count adds up against the pictures and the build
    report: the step pictures per folder (size and theme), the beat pictures, and the lesson question."""
    folders: dict[str, int] = {}
    for u in units:
        if str(u.get("id", "")).startswith("pictures/"):
            folder = u["id"].split("/")[1]
            folders[folder] = folders.get(folder, 0) + 1
    if not folders:
        return ""
    beats = sum(n for f, n in folders.items() if f.startswith("beats-"))
    steps = {f: n for f, n in folders.items() if not f.startswith("beats-")}
    parts = [f"{sum(steps.values())} step pictures ({', '.join(f'{n} in {f}' for f, n in sorted(steps.items()))})"]
    if beats:
        parts.append(f"{beats} beat pictures")
    rest = len(units) - sum(folders.values())
    if rest:
        parts.append(f"{rest} lesson question{'s' if rest > 1 else ''} (V9)")
    return " = " + " + ".join(parts)


def target_id(form: str, target: Path) -> str:
    return target.resolve().name


# ---------- stage ----------

def write_run(run_dir: Path, files: dict[str, object], form: dict, skeleton: dict) -> None:
    if run_dir.exists():
        shutil.rmtree(run_dir)
    run_dir.mkdir(parents=True)
    for name, content in files.items():
        dest = run_dir / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content, Path):
            shutil.copyfile(content, dest)
        else:
            dest.write_text(str(content), encoding="utf-8")
    (run_dir / "form.md").write_text(form["text"], encoding="utf-8")
    write_json(run_dir / "answer.json", skeleton)


def run_folder_prints(run_dir: Path) -> dict[str, str]:
    """path in the run folder -> sha256, for every file but the answer: what the checker will read."""
    return {f.relative_to(run_dir).as_posix(): sha256_file(f) for f in sorted(run_dir.rglob("*"))
            if f.is_file() and f.name not in ("answer.json", "fix.md")}


def skeleton_of(form: dict, tid: str, run: int, units: list[dict], extra: dict) -> dict:
    return {"form": form["name"], "version": form["version"], "target": tid, "run": run, **extra,
            "units": units}


def storyboard_print(lesson: Path) -> str:
    import storyboard
    board = storyboard.load(lesson)
    return storyboard.fingerprint(board) if board is not None else ""


def storyboard_failures(lesson: Path) -> list[str]:
    """The storyboard is approved by a person and current (storyboard.approval), as one script check."""
    import storyboard
    ok, why = storyboard.approval(lesson)
    return [] if ok else [f"storyboard: {why}"]


def script_failures(name: str, target: Path) -> list[str]:
    """The stage's exact checks, run before any checker starts (cheap first). Empty when they pass."""
    import rules
    import teach
    if name in ("grounding", "reader"):
        import settle
        import yaml
        script, statements, plan, qualifiers = settle.load(target)
        style = yaml.safe_load((PLUGIN / "story-styles" / f"{script['story_style']}.yaml").read_text(encoding="utf-8"))
        # A script staged from now on always needs its storyboard, approved by a person and current (plan 14,
        # part D): no checker starts on a story no person has seen.
        import storyboard
        return (storyboard_failures(target)
                + teach.check_script(script, statements, style["checks"], plan, qualifiers,
                                     board=storyboard.load(target), board_required=True,
                                     wording=settle.wording(target))["problems"]
                + rules.run("write-script", target))
    if name == "scene":
        import rank
        import storyboard
        try:
            kit = rank.load_kit(additions=None)
        except rank.KitError as e:
            return [f"cannot load the component kit: {e}"]
        # plan-scenes does not start before the storyboard is approved; a lesson whose script was staged
        # before storyboards (storyboard.legacy) keeps its recorded script gate as it is.
        return ((storyboard_failures(target) if storyboard.required(target) else [])
                + teach.check_scene_plan(read_json(target / "scene-plan.json"), read_json(target / "script.json"), kit)
                + rules.run("plan-scenes", target)
                + layout_failures(target))
    if name == "visual":
        import gates
        script = read_json(target / "script.json")
        js = (target / "page" / "lesson.js").read_text(encoding="utf-8")
        found, _ = teach.scene_check_status(target, teach.load_bundle(topic_of(target))["statements"])
        return found + gates.page_text_mismatches(script, js) + page_check_failures(target)
    if name == "statements":
        return rules.run("ingest", target)
    if name == "course-plan":
        return rules.run("plan-course", target)
    return []


def layout_failures(lesson: Path) -> list[str]:
    """The layout is settled before the scene form is staged (decided 2026-12-07): L/page/lesson.js is what
    scene_to_lesson.py writes from the scene plan as it stands, and `look.py L --audit-only` passes (the
    engine audit and the line checks). A layout fix after the scene form passed would change the plan and
    send its steps to a checker again. Read-only: the page data is written to a temporary file to compare."""
    import tempfile
    here = Path(__file__).resolve().parent
    page_js = lesson / "page" / "lesson.js"
    make = (f"python \"${{CLAUDE_PLUGIN_ROOT}}/scripts/scene_to_lesson.py\" {lesson} -o {page_js} --replace-page "
            "--look kit")
    if not page_js.exists():
        return [f"layout: no {page_js}: scaffold the page (python <engine>/scripts/new_lesson.py {lesson / 'page'}), "
                f"run {make}, then look.py {lesson} --audit-only until it passes (skill plan-scenes, step 7)"]
    with tempfile.TemporaryDirectory() as tmp:
        fresh = Path(tmp) / "lesson.js"
        made = subprocess.run([sys.executable, str(here / "scene_to_lesson.py"), str(lesson), "-o", str(fresh),
                               "--look", "kit"], capture_output=True, text=True, encoding="utf-8", errors="replace")
        if made.returncode != 0 or not fresh.exists():
            tail = (made.stderr or made.stdout).strip().splitlines()[-1:] or ["no output"]
            return [f"layout: scene_to_lesson.py could not write the page data from the scene plan: {tail[0]}"]
        if fresh.read_bytes() != page_js.read_bytes():
            return [f"layout: {page_js} is not the page data of the scene plan as it stands: run {make}, then "
                    f"look.py {lesson} --audit-only until it passes (skill plan-scenes, step 7)"]
    audit = subprocess.run([sys.executable, str(here / "look.py"), str(lesson), "--audit-only"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
    if audit.returncode == 0:
        return []
    rows = [ln.strip() for ln in audit.stdout.splitlines()
            if ln.strip() and (ln.startswith(("line check:", "warning:", "error:", "hint:")) or "FAIL" in ln)]
    return [f"layout: look.py {lesson} --audit-only fails; fix the scene plan, run {make} and the audit again "
            f"(skill plan-scenes, step 7): " + "; ".join(rows[:6] or ["see its output"])]


def page_check_failures(lesson: Path) -> list[str]:
    """What look.py found when it drove the built page in a headless browser: Next, Back, Replay and Play
    all give a visible result, no sideways scroll at 375 px, every part reachable, the theme toggle. No
    checker answers these any more (they were V7 and V8)."""
    look = lesson / "look.json"
    if not look.exists():
        return ["no look.json: run look.py"]
    rec = read_json(look)
    if "page_checks" not in rec:
        return ["look.json has no page checks (controls, phone width, parts reachable, theme): run look.py again"]
    return [f"page check {c['name']}: {c.get('detail', '')}" for c in rec["page_checks"]
            if not c.get("passed") and c["name"] not in ADVISORY_PAGE_CHECKS] + \
        ([f"page checks did not run: {rec.get('page_checks_error')}"] if rec.get("page_checks_error") else [])


# Phone width was advisory when a checker answered it (V8); it stays advisory: recorded, printed, not blocking.
ADVISORY_PAGE_CHECKS = {"no sideways scroll at 375 px", "every part reachable at 375 px"}


def closed_units(name: str, target: Path, units: list[dict], uprints: dict[str, str], ledger: dict) -> dict[str, dict]:
    """Units no checker needs to read: sentences the script settles or checks as course-meta, and units
    whose kept verdict still has the same fingerprint. unit id -> the answer that stands for it."""
    closed: dict[str, dict] = {}
    classes = {}
    if name == "grounding":
        import settle
        classes = {r["id"]: r for r in settle.run(target) if not r["id"].startswith("step ")}
    for u in units:
        kept = ledger["verdicts"].get(uprints.get(u["id"], ""))
        row = classes.get(u["id"])
        if row and row["class"] == "settled":
            closed[u["id"]] = {"answers": {q: "yes" for q in u["answers"]}, "statement": row["statement"],
                               "problems": [], "quotes": {}, "by": "script: settled"}
        elif row and row["class"] == "course-meta":
            closed[u["id"]] = {"answers": {q: ("no" if q == "G1" else "n/a") for q in u["answers"]}, "statement": "",
                               "problems": [], "quotes": {}, "by": "script: course-meta, checked against the course plan"}
        elif row and row["class"] == "hand-over" and not row["problems"]:
            # a question states no fact (G1 no); the script held it to the question rules and to the approved
            # storyboard; whether the next step answers it is the lesson unit's G13
            closed[u["id"]] = {"answers": {q: ("no" if q == "G1" else "n/a") for q in u["answers"]}, "statement": "",
                               "problems": [], "quotes": {}, "by": "script: hand-over question, checked by the question rules"}
        elif row and row["class"] == "title":
            # RULES.md rule 11a: the step title the person approved with the storyboard is their label for the
            # step, kept as written and not fact-checked; scripts still hold it to no number and no exact name
            closed[u["id"]] = {"answers": {q: ("no" if q == "G1" else "n/a") for q in u["answers"]}, "statement": "",
                               "problems": [], "quotes": {}, "by": "script: approved title, the person's label"}
        elif kept and set(kept["answers"]) == set(u["answers"]):
            closed[u["id"]] = {**kept, "by": f"kept: {kept.get('by', 'checker')}, {kept.get('date', '')}"}
    return closed


def import_old_result(name: str, target: Path, ledger: dict) -> int:
    """Once, when a target has no ledger yet: keep the verdicts of its last complete result (any version
    of the inputs). Each unit's fingerprint is taken from the pack the checkers read then, so a unit whose
    text or cited statements changed since is not kept. Units with a blocking line are not kept."""
    folder = checks_dir(name, target)
    if ledger.get("imported") is not None:
        return 0
    ledger["imported"] = "nothing to import"
    if name != "grounding" or not (folder / "result.json").exists() or not (folder / "stage.json").exists():
        return 0
    import settle
    result, stage = read_json(folder / "result.json"), read_json(folder / "stage.json")
    if ("staged_runs" in stage or result.get("version") != get_form(name)["version"]
            or not (folder / "run-1" / "pack.json").exists()):
        return 0
    ledger["imported"] = result.get("checked", "")
    if any(not (folder / r / "answer.json").exists() or sha256_file(folder / r / "answer.json") != s
           for r, s in result.get("answers_sha256", {}).items()):
        return 0
    old_pack = read_json(folder / "run-1" / "pack.json")
    lesson_extra = {k: v for k, v in stage["inputs"].items() if k in ("style.yaml", "course-plan.md", "samples/script.json")}
    prints = {k: sha256_json([name, result["version"], v]) for k, v in settle.fingerprints(old_pack, lesson_extra).items()}
    runs = [read_json(folder / r / "answer.json") for r in sorted(result.get("answers_sha256", {}))]
    blocked = {b["unit"] for b in result["blocking"]}
    n = 0
    for idx, unit in enumerate(runs[0]["units"]):
        if unit["id"] in blocked or unit["id"] not in prints:
            continue
        all_ = [r["units"][idx] for r in runs]
        final = {q: ("no" if sum(a["answers"].get(q) == "no" for a in all_) >= result["agree"] else
                     majority([a["answers"].get(q, "") for a in all_ if a["answers"].get(q) != "no"]) or "yes")
                 for q in unit["answers"]}
        ledger["verdicts"][prints[unit["id"]]] = {
            "unit": unit["id"], "answers": final,
            "statement": majority([a.get("statement", "") for a in all_ if a["answers"].get("G2") == "yes"]) or "",
            "quotes": unit.get("quotes", {}), "problems": [p for a in all_ for p in a.get("problems", [])][:3],
            "by": f"form v{result['version']}, {result['runs']} runs", "date": result.get("checked", "")}
        n += 1
    return n


def last_result_data(name: str, target: Path, folder: Path, stage: dict) -> dict[str, object]:
    """unit id -> the inputs the last result's checkers judged, taken from what they read: for scene, the
    run folder's own copies of the plan, the script and the statements; for visual, the current inputs
    when look.json still describes the very page those pictures showed (same look.json, or look.py found
    the same page and build since)."""
    run = folder / "run-1"
    if name == "scene":
        if not all((run / f).exists() for f in ("scene-plan.json", "script.json", "statements.json")):
            return {}
        return scene_data_from(read_json(run / "scene-plan.json"), read_json(run / "script.json"),
                               {s["id"]: s for s in read_json(run / "statements.json")})
    if name == "visual":
        look = target / "look.json"
        if not look.exists():
            return {}
        then = stage.get("inputs", {})
        same = (then.get("look.json") in [sha256_file(look)] + read_json(look).get("same_page_as", [])
                or ("pictures" in then and then["pictures"] == stage_inputs(name, target, None)[2].get("pictures")))
        return visual_data(target) if same else {}
    return {}


def import_last_verdicts(name: str, target: Path, ledger: dict, units: list[dict], uprints: dict[str, str]) -> int:
    """Once per target, for the forms that kept no verdicts before (scene, visual): keep the verdicts of the
    last complete result for every unit whose inputs then equal its inputs now and whose questions are
    asked in the same words. A unit with a blocking line is not kept. Script only: no checker reads again
    what a checker already passed (run-log problem 38)."""
    if name not in ("scene", "visual") or ledger.get("kept_from_last_result") is not None:
        return 0
    ledger["kept_from_last_result"] = "nothing to keep"
    folder = checks_dir(name, target)
    if not (folder / "result.json").exists() or not (folder / "stage.json").exists():
        return 0
    result, stage = read_json(folder / "result.json"), read_json(folder / "stage.json")
    if any(not (folder / r / "answer.json").exists() or sha256_file(folder / r / "answer.json") != s
           for r, s in result.get("answers_sha256", {}).items()) or result.get("inputs") != stage.get("inputs"):
        return 0   # the answers changed after forms.py check, or the result is not this round's: nothing is kept
    then = last_result_data(name, target, folder, stage)
    now = visual_data(target) if name == "visual" else scene_data(target)
    old_form = staged_form(name, folder, stage)
    old_q = {q["id"]: question_view(q) for q in old_form["questions"]}
    new_q = {q["id"]: question_view(q) for q in get_form(name)["questions"]}
    runs = [read_json(folder / r / "answer.json") for r in sorted(result.get("answers_sha256", {}))]
    if not runs:
        return 0
    blocked = {b["unit"] for b in result["blocking"]}
    n = 0
    for unit in units:
        uid = unit["id"]
        old = [u for r in runs for u in r["units"] if u["id"] == uid]
        if (uid in blocked or not old or uid not in uprints or then.get(uid) is None
                or sha256_json(then[uid]) != sha256_json(now.get(uid))
                or any(q not in old[0]["answers"] or old_q.get(q) != new_q.get(q) for q in unit["answers"])):
            continue
        final = {q: ("no" if sum(a["answers"].get(q) == "no" for a in old) >= result["agree"] else
                     majority([a["answers"].get(q, "") for a in old if a["answers"].get(q) != "no"]) or "yes")
                 for q in unit["answers"]}
        ledger["verdicts"][uprints[uid]] = {
            "unit": uid, "answers": final, "statement": "",
            "quotes": {q: v for q, v in (old[0].get("quotes") or {}).items() if q in unit["answers"]},
            "problems": [p for a in old for p in a.get("problems", []) if p.get("q") in unit["answers"]][:3],
            "by": f"form v{result['version']}, last result", "date": result.get("checked", "")}
        n += 1
    ledger["kept_from_last_result"] = f"{n} verdict(s) from the result of {result.get('checked', '')}"
    return n


class Staging:
    """All or nothing: a staging that crashes partway (run-log 2026-12-03: a crashed staging used one of
    the two rounds) leaves the ledger, cost.json and the form's folder exactly as they were, so no round
    is used and the last result stays. `set_aside` moves the last staging's folder out of the way instead
    of deleting it; it is deleted only once the new staging is complete."""

    def __init__(self, name: str, files: list[Path], folder: Path):
        self.name, self.folder = name, folder
        self.aside = folder.with_name(folder.name + SET_ASIDE)
        if self.aside.exists() and not folder.exists():   # a staging killed before it could put it back
            self.aside.rename(folder)
        self.saved = {p: (p.read_bytes() if p.exists() else None) for p in files}
        self.moved = False
        self.created: list[Path] = []

    def set_aside(self) -> None:
        if self.aside.exists():
            shutil.rmtree(self.aside)
        if self.folder.exists():
            self.folder.rename(self.aside)
            self.moved = True

    def undo(self) -> None:
        if self.moved:
            if self.folder.exists():
                shutil.rmtree(self.folder)
            self.aside.rename(self.folder)
        for p in reversed(self.created):
            if p.is_dir():
                shutil.rmtree(p, ignore_errors=True)
            else:
                p.unlink(missing_ok=True)
        for p, data in self.saved.items():
            if data is None:
                p.unlink(missing_ok=True)
            else:
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(data)

    def new(self, path: Path) -> Path:
        """A file or folder this staging makes; removed again on a crash when it was not there before."""
        if not path.exists():
            self.created.append(path)
        return path

    def done(self) -> None:
        if self.moved and self.aside.exists():
            shutil.rmtree(self.aside, ignore_errors=True)


@contextlib.contextmanager
def all_or_nothing(name: str, target: Path, folder: Path, extra: list[Path] | None = None):
    staging = Staging(name, [ledger_path(name, target), cost_path(name, target)] + (extra or []), folder)
    try:
        yield staging
    except BaseException as e:
        staging.undo()
        print(f"form {name}: NOT STAGED (the staging stopped: {type(e).__name__}: {e}); nothing changed and no "
              f"round was used: fix the cause, then stage again")
        raise
    staging.done()


def form_change(name: str, target: Path, ledger: dict, version: int) -> str | None:
    """"version X to Y" when this target's last staging used an older version of the form, else None. The
    ledger records the version of each staging; a ledger from before that record is read from stage.json."""
    then = ledger.get("form_version")
    if then is None:
        stage = checks_dir(name, target) / "stage.json"
        then = read_json(stage).get("version") if stage.exists() and ledger.get("history") else None
    return f"version {then} to {version}" if isinstance(then, int) and then < version else None


UNUSED = "replaced by a new staging before any checker answered or any tokens were recorded"


def unused_staging(name: str, target: Path, ledger: dict) -> int | None:
    """The staging number of the newest round when no checker used it: it sent units, it is the newest entry of
    the ledger's history, no run's answer.json has an answer filled, no result was written, and cost.json holds
    no tokens, restart or repair for any of its runs. A new staging that replaces it gives its round back
    (plan 14, decided 2026-12-06). A dispute staging is never given back. Read before the old folder is set
    aside."""
    folder = checks_dir(name, target)
    if not (folder / "stage.json").exists() or (folder / "result.json").exists():
        return None
    stage = read_json(folder / "stage.json")
    number, runs = stage.get("staging"), stage.get("staged_runs") or []
    history = ledger.get("history") or []
    if (not number or not runs or stage.get("dispute") or ledger.get("rounds", 0) < 1
            or stage.get("round") != ledger["rounds"] or not history or history[-1].get("round") != ledger["rounds"]):
        return None
    for k in runs:
        answer = folder / f"run-{k}" / "answer.json"
        if answer.exists() and any(a for u in read_json(answer).get("units", []) for a in (u.get("answers") or {}).values()):
            return None
        found = cost_slot(name, target, k, number)
        if found is None:
            return None
        slot = found[1]["runs"][f"run-{k}"]
        if slot.get("tokens") is not None or slot.get("again") or slot.get("repairs") or slot.get("restarts"):
            return None
    return number


def mark_unused(name: str, target: Path, number: int, unused: bool) -> None:
    """Mark (or unmark) a staging's cost.json entry as replaced unused: its runs are no checker runs and it is
    no round in the totals; the entry itself stays as the record."""
    path = cost_path(name, target)
    data = read_json(path)
    rounds = data["forms"][name]["rounds"]
    for x in rounds:
        if x.get("staging") == number and x.get("runs"):
            if unused:
                x["unused"] = UNUSED
            else:
                x.pop("unused", None)
    data["forms"][name]["totals"] = cost_totals(rounds)
    write_json(path, data)


def cmd_stage(name: str, target: Path, ids_file: Path | None, dispute: bool = False) -> int:
    """Round: one checker reads only the units no script settled. Dispute: two more checkers read only
    the units the first flagged as blocking. Exit 1, and no checker starts, when a script check fails or
    the round budget is spent. A staging that crashes changes nothing (Staging)."""
    folder = checks_dir(name, target)
    if dispute:
        with all_or_nothing(name, target, folder, [folder / "stage.json"]) as staging:
            return stage_dispute(name, target, staging)
    unrecorded = unrecorded_runs(name, target)
    with all_or_nothing(name, target, folder, [folder / "stage.json", folder / "result.json"]) as staging:
        code = stage_round(name, target, ids_file, staging)
    if unrecorded:
        print(f"note: staging {unrecorded[0]} has run(s) with no tokens recorded ({', '.join(unrecorded[1])}); "
              f"record each: forms.py tokens {name} {target} --run <k> --tokens <n> --staging {unrecorded[0]}")
    return code


def stage_round(name: str, target: Path, ids_file: Path | None, staging: Staging) -> int:
    form = get_form(name)
    tid = target_id(name, target)
    failed = script_failures(name, target)
    if failed:
        for line in failed:
            print(f"  script: {line}")
        print(f"form {name} {tid}: NOT STAGED ({len(failed)} script check(s) fail; fix them first, no checker starts)")
        record_cost(name, target, {"round": None, "kind": "stopped by script checks", "script_failures": len(failed),
                                   "units": 0, "sent": 0, "runs": {}})
        return 1
    ledger = read_ledger(name, target)
    changed = form_change(name, target, ledger, form["version"])
    if changed:
        # A newer form asks other questions: its rounds start a fresh budget. Not a reset by a person, so it
        # goes to history and cost.json as a form change, never to ledger["resets"].
        ledger["history"].append({"form changed": changed, "date": today(), "after_rounds": ledger["rounds"]})
        ledger["rounds"] = 0
        record_cost(name, target, {"round": None, "kind": f"form changed ({changed})", "units": 0, "sent": 0,
                                   "runs": {}})
        print(f"form {name} {tid}: form changed ({changed}); the round budget starts again")
    ledger["form_version"] = form["version"]
    if changed:   # recorded even when no round follows (a reader result that stands)
        write_json(ledger_path(name, target), ledger)
    unused = None if changed else unused_staging(name, target, ledger)
    if unused:
        # The newest round sent units that no checker answered and that cost nothing on record: replacing it
        # (the builder staged on text that then changed) does not use the budget. Written with the new round.
        given = ledger["rounds"]
        ledger["rounds"] -= 1
        ledger["history"].append({"unused staging": unused, "date": today(), "round given back": given})
        print(f"form {name} {tid}: staging {unused} (round {given}) was replaced before any checker answered or any "
              f"tokens were recorded, so it does not count as a round. If a checker did run on it, record its tokens "
              f"now (forms.py tokens {name} {target} --run 1 --tokens <n> --staging {unused}); then it counts again")
    if ledger["rounds"] >= BUDGET:
        print(f"form {name} {tid}: NOT STAGED (the budget of {BUDGET} checker rounds is spent; the open items are in "
              f"{open_list_path(target)}; a person decides, then `forms.py budget {name} {target} --reset --by <name> --reason <why>`)")
        return 1
    if name == "reader" and result_status(name, target)[0]:
        # The reader has one verdict for the whole lesson: while it is current, a new round would only read
        # the same files again. A round staged before READER_SCHEME is re-anchored to what the reader uses.
        folder = checks_dir(name, target)
        stage, result = read_json(folder / "stage.json"), read_json(folder / "result.json")
        anchored = stage.get("scheme") != READER_SCHEME
        if anchored:
            prints = stage_inputs(name, target, None)[2]
            stage.update(inputs=prints, scheme=READER_SCHEME)
            result["inputs"] = prints
            write_json(folder / "stage.json", stage)
            write_json(folder / "result.json", result)
        record_cost(name, target, {"round": None, "kind": "kept: the result is current", "units": stage.get("units", 0),
                                   "sent": 0, "runs": {}})
        print(f"form reader {tid}: the last result is current; sent to a checker: 0"
              + ("; re-anchored to the lesson and the earlier terms it uses" if anchored else "")
              + "\nno checker needed: the recorded result stands")
        return 0
    imported = import_old_result(name, target, ledger)
    files, raw, prints, extra = stage_inputs(name, target, ids_file)
    units = make_units(form, raw)
    uprints = unit_prints(name, target, prints, units)
    imported += import_last_verdicts(name, target, ledger, units, uprints)
    closed = closed_units(name, target, units, uprints, ledger)
    open_ = [u for u in units if u["id"] not in closed]
    if name == "grounding" and open_ and not any(u["scope"] == "once" for u in open_):
        import teach   # a later round reads only the steps it is asked about
        sub = grounding_files(read_json(target / "script.json"), teach.load_bundle(topic_of(target))["statements"],
                              topic_of(target), {u["step"] for u in open_})
        files = {k: v for k, v in files.items() if k != "pack.json" and not k.startswith("sources/")} | sub
    files = narrow_files(name, files, open_)
    folder = checks_dir(name, target)
    staging.set_aside()
    folder.mkdir(parents=True)
    runs = [1] if open_ else []
    number = next_staging(name, target) if open_ else None
    run_files = {}
    if open_:
        write_run(folder / "run-1", files, form, skeleton_of(form, tid, 1, open_, extra))
        write_json(folder / "skeleton-run-1.json", open_)
        run_files["run-1"] = run_folder_prints(folder / "run-1")
    ledger["rounds"] += 1 if open_ else 0
    ledger["history"].append({"round": ledger["rounds"], "staged": today(), "units": len(units), "sent": len(open_)})
    write_json(ledger_path(name, target), ledger)
    if unused:
        mark_unused(name, target, unused, True)
    write_json(folder / "skeleton.json", units)
    write_json(folder / "closed.json", closed)
    write_json(folder / "stage.json", {"form": name, "version": form["version"], "target": tid,
                                       "runs": form["runs"], "agree": form["agree"], "staged": today(),
                                       "inputs": prints, "units": len(units), "extra": extra,
                                       "skeleton_sha256": sha256_json(units), "round": ledger["rounds"],
                                       "staged_runs": runs, "dispute": None, "unit_prints": uprints,
                                       "run_files": run_files, "staging": number,
                                       **({"scheme": READER_SCHEME} if name == "reader" else {}),
                                       # the approved storyboard this script was staged against (plan 14, part
                                       # D); a grounding stage.json without it was staged before storyboards
                                       **({"storyboard": storyboard_print(target)} if name in ("grounding", "reader") else {})})
    by = {}
    for c in closed.values():
        key = c["by"].split(":")[0] if not c["by"].startswith("script") else c["by"].split(",")[0]
        by[key] = by.get(key, 0) + 1
    record_cost(name, target, {"round": ledger["rounds"], "kind": "first", "units": len(units), "sent": len(open_),
                               "closed": by, "runs": {f"run-{k}": {"units": len(open_), "tokens": None} for k in runs},
                               **({"staging": number} if number else {})})
    print(f"form {name} {tid}: {len(units)} units{unit_breakdown(units)}; closed by script or kept: {len(closed)} "
          f"({', '.join(f'{k} {v}' for k, v in sorted(by.items())) or 'none'}); "
          f"sent to a checker: {len(open_)}" + (f"; {imported} kept from the last result" if imported else ""))
    if not open_:
        print(f"no checker needed: run `forms.py check {name} {target}`")
        return 0
    again = ""
    if ledger["rounds"] == 1 and len(ledger["history"]) > 1:
        before = ledger["history"][-2]
        again = (f" The count started again because the form changed ({before['form changed']}), so no earlier "
                 "round counts." if "form changed" in before else
                 f" Staging {before['unused staging']} was replaced unused, so it does not count." if "unused staging"
                 in before else
                 " The count started again after the last PASS or a budget reset, so no earlier round counts.")
    print(f"round {ledger['rounds']} of {BUDGET} (staging {number}): this staging uses one round of the budget.{again} "
          f"Run forms.py ready {name} {target}, then start ONE new checker on:")
    print("\n".join(start_lines(name, [folder / "run-1"])))
    print(tokens_line(name, target, [1]))
    return 0


def tokens_line(name: str, target: Path, runs: list[int]) -> str:
    """The exact command that records what each checker cost, printed when its run is staged."""
    return (f"when each checker has finished, record its tokens from the agent tool's report: "
            + "; ".join(f"forms.py tokens {name} {target} --run {k} --tokens <n>" for k in runs))


def stage_dispute(name: str, target: Path, staging: Staging) -> int:
    """Runs 2 to R read only the units run 1 flagged as blocking, with only those questions (and the
    question each depends on). The vote then applies to those pairs; a pass by run 1 stands."""
    folder = checks_dir(name, target)
    stage = read_json(folder / "stage.json")
    form = staged_form(name, folder, stage)
    if form["runs"] < 2 or 1 not in stage.get("staged_runs", []):
        print(f"form {name}: no dispute (the form has one run, or nothing was sent to a checker)")
        return 1
    found = validate_run(form, stage, folder / "run-1")
    if found:
        print("run 1 is not complete: repair it first (forms.py check)")
        return 1
    first = read_json(folder / "run-1" / "answer.json")
    pairs = flagged_pairs(form, first)
    if not pairs:
        print("run 1 flagged nothing blocking: no dispute; run forms.py check")
        return 1
    qinfo = {q["id"]: q for q in form["questions"]}
    want: dict[str, set[str]] = {}
    for uid, qid in pairs:
        want.setdefault(uid, set()).add(qid)
        cond = condition(qinfo[qid])
        if cond:
            want[uid].add(cond[0])
    blank = {u["id"]: u for u in read_json(folder / "skeleton-run-1.json")}
    for uid, qs in want.items():   # and the questions asked only after a disputed one (G12 after G2)
        qs |= {q for q in blank[uid]["answers"] if (c := condition(qinfo[q])) and c[0] in qs}
    units = []
    for uid, qs in want.items():
        u = json.loads(json.dumps(blank[uid]))
        u["answers"] = {q: "" for q in u["answers"] if q in qs}
        if "quotes" in u:
            u["quotes"] = {q: "" for q in u["quotes"] if q in qs}
        units.append(u)
    files = stage_inputs(name, target, None)[0]
    if name == "grounding" and not any(u["scope"] == "once" for u in units):
        import teach
        script = read_json(target / "script.json")
        sub = grounding_files(script, teach.load_bundle(topic_of(target))["statements"], topic_of(target),
                              {u["step"] for u in units})
        files = {k: v for k, v in files.items() if k != "pack.json" and not k.startswith("sources/")} | sub
    if name == "statements":   # the dispute checkers read only the flagged statements and their sections
        import teach
        statements = teach.load_bundle(target)["statements"]
        chosen = [statements[u["id"]] for u in units if u["id"] in statements]
        files = {"statements.json": json.dumps([statement_view(s) for s in chosen], indent=2, ensure_ascii=False)}
        files |= {f"sources/{sid}.md": text for sid, text in source_sections(target, chosen).items()}
    files = narrow_files(name, files, units)
    tid = stage["target"]
    runs = list(range(2, form["runs"] + 1))
    for k in runs:
        for p in (folder / f"run-{k}", folder / f"skeleton-run-{k}.json", folder / f"prompt-run-{k}.md"):
            staging.new(p)
        write_run(folder / f"run-{k}", files, form, skeleton_of(form, tid, k, units, stage["extra"]))
        write_json(folder / f"skeleton-run-{k}.json", units)
        stage.setdefault("run_files", {})[f"run-{k}"] = run_folder_prints(folder / f"run-{k}")
    stage["staged_runs"] = [1] + runs
    stage["dispute"] = {"pairs": [list(p) for p in pairs], "runs": runs}
    write_json(folder / "stage.json", stage)
    record_cost(name, target, {"round": stage["round"], "kind": "dispute", "units": len(units), "sent": len(units),
                               "runs": {f"run-{k}": {"units": len(units), "tokens": None} for k in runs},
                               **({"staging": stage["staging"]} if stage.get("staging") else {})})
    print(f"dispute: {len(pairs)} blocking flag(s) on {len(units)} unit(s); start one NEW checker per folder:")
    print("\n".join(start_lines(name, [folder / f"run-{k}" for k in runs], dispute=True)))
    print(tokens_line(name, target, runs))
    return 0


def cmd_ready(name: str, target: Path) -> int:
    """Right before a checker starts: are the inputs and the run folders still what stage wrote? An edit
    between staging and checking wastes the whole checker run (run-log problem 43), so this fails fast,
    for free. Exit 1 when anything moved: stage again, then start the checker."""
    folder = checks_dir(name, target)
    if not (folder / "stage.json").exists():
        print(f"ready {name} {target}: NOT READY (not staged: run forms.py stage {name} {target})")
        return 1
    stage = read_json(folder / "stage.json")
    problems = [f"input changed since staging: {m}" for m in moved_inputs(name, target, stage)]
    for run, recorded in (stage.get("run_files") or {}).items():
        now = run_folder_prints(folder / run) if (folder / run).exists() else {}
        problems += [f"{run}/{f} changed since staging" for f in sorted(set(recorded) | set(now))
                     if recorded.get(f) != now.get(f)]
    if problems:
        for p in problems[:12]:
            print(f"  {p}")
        print(f"ready {name} {stage['target']}: NOT READY ({len(problems)} change(s) since staging; start no checker: "
              f"stage again)")
        return 1
    blank = [k for k in stage.get("staged_runs", [])
             if (folder / f"run-{k}" / "answer.json").exists()
             and not any(a for u in read_json(folder / f"run-{k}" / "answer.json").get("units", [])
                         for a in (u.get("answers") or {}).values())]
    print(f"ready {name} {stage['target']}: OK" + (": start one new checker per folder:" if blank else
                                                   " (no blank run to start; run forms.py check)"))
    if blank:
        print("\n".join(start_lines(name, [folder / f"run-{k}" for k in blank])))
    return 0


def flagged_pairs(form: dict, answer: dict) -> list[tuple[str, str]]:
    qinfo = {q["id"]: q for q in form["questions"]}
    return [(u["id"], q) for u in answer["units"] for q, a in u.get("answers", {}).items()
            if a == "no" and qinfo.get(q, {}).get("severity") == "blocking"]


def run_skeleton(run_dir: Path) -> list[dict]:
    own = run_dir.parent / f"skeleton-{run_dir.name}.json"
    return read_json(own if own.exists() else run_dir.parent / "skeleton.json")


def cmd_reset(name: str, target: Path, run: int) -> None:
    folder = checks_dir(name, target)
    stage = read_json(folder / "stage.json")
    form = staged_form(name, folder, stage)
    if run not in stage.get("staged_runs", range(1, stage["runs"] + 1)):
        raise SystemExit(f"run {run} was not staged (runs {stage.get('staged_runs')})")
    answer = folder / f"run-{run}" / "answer.json"
    write_json(answer, skeleton_of(form, stage["target"], run, run_skeleton(answer.parent), stage["extra"]))
    (answer.parent / "fix.md").unlink(missing_ok=True)
    slot = cost_slot(name, target, run, stage.get("staging"))
    if slot is not None:   # a new checker on the same run: its tokens add to the run's, never replace them
        data, entry = slot
        entry["runs"][f"run-{run}"]["restarts"] = entry["runs"][f"run-{run}"].get("restarts", 0) + 1
        data["forms"][name]["totals"] = cost_totals(data["forms"][name]["rounds"])
        write_json(cost_path(name, target), data)
    print(f"run {run} of form {name} for {stage['target']} is blank again: start a NEW checker on")
    print("\n".join(start_lines(name, [answer.parent])))


# ---------- validate one run ----------

def validate_run(form: dict, stage: dict, run_dir: Path) -> list[str]:
    path = run_dir / "answer.json"
    if not path.exists():
        return [f"{path} does not exist"]
    try:
        data = read_json(path)
    except json.JSONDecodeError as e:
        return [f"answer.json is not valid JSON: {e}"]
    problems = []
    for field, want in (("form", form["name"]), ("version", form["version"]), ("target", stage["target"])):
        if data.get(field) != want:
            problems.append(f"{field} is {data.get(field)!r}, expected {want!r}")
    units = data.get("units")
    if not isinstance(units, list):
        return problems + ["no units list"]
    skeleton = run_skeleton(run_dir)
    if [identity(u) for u in units if isinstance(u, dict)] != [identity(u) for u in skeleton]:
        return problems + ["the units were changed: add or remove no unit and change no unit's id or text"]
    for u, blank in zip(units, skeleton):
        if set(u.get("answers") or {}) != set(blank["answers"]):
            problems.append(f"{u.get('id')}: answer exactly the questions {', '.join(blank['answers'])}")
    corpus = corpus_of(run_dir)
    qinfo = {q["id"]: q for q in form["questions"]}
    for u in units:
        uid = u.get("id")
        answers = u.get("answers") or {}
        for qid, ans in answers.items():
            q = qinfo.get(qid)
            if q is None:
                problems.append(f"{uid}: {qid} is not a question of this form")
                continue
            if ans not in ANSWERS:
                problems.append(f"{uid}: {qid} is {ans!r}; answer yes, no or n/a")
                continue
            cond = condition(q)
            if ans == "n/a" and not (cond and answers.get(cond[0]) not in (cond[1], "")):
                problems.append(f"{uid}: {qid} is n/a, which is allowed only when \"{q.get('only_when', 'never')}\" is "
                                f"false; set {qid} to yes or no")
            if cond and ans != "n/a" and answers.get(cond[0]) in ANSWERS and answers.get(cond[0]) != cond[1]:
                problems.append(f"{uid}: {qid} must be n/a because {cond[0]} is {answers.get(cond[0])}")
            if ans == "no" and q["severity"] != "sort" and not any(p.get("q") == qid for p in u.get("problems", [])):
                problems.append(f"{uid}: {qid} is no, and no problem entry quotes why. Add to the \"problems\" list of "
                                f"unit {uid}: {{\"q\": \"{qid}\", \"quote\": \"<words copied exactly from a file>\", "
                                f"\"fix\": \"<the corrected text>\"}}, or set {qid} to yes")
        for p in u.get("problems", []):
            qid = p.get("q")
            if answers.get(qid) != "no":
                problems.append(f"{uid}: a problem names {qid}, which is not answered no: remove that problem or set {qid} to no")
            quote = str(p.get("quote", "")).strip()
            if not quote:
                problems.append(f"{uid}: the problem for {qid} has no quote: copy the words exactly from a file")
            elif not quoted(quote, corpus):
                problems.append(f"{uid}: the quote for {qid} is not word for word in the files of this run: \"{quote[:70]}\". "
                                f"Copy it again, character for character, from one file")
            if qinfo.get(qid, {}).get("severity") == "blocking" and not str(p.get("fix", "")).strip():
                problems.append(f"{uid}: the blocking problem for {qid} has no fix: write the corrected text in \"fix\"")
        for qid, quote in (u.get("quotes") or {}).items():
            if answers.get(qid) in ("yes", "no") and not str(quote).strip():
                problems.append(f"{uid}: {qid} needs a quote in \"quotes\": {qinfo.get(qid, {}).get('quote', 'see the question')}")
            elif str(quote).strip() and not quoted(str(quote), corpus):
                problems.append(f"{uid}: the quote for {qid} is not word for word in the files of this run: \"{str(quote)[:70]}\". "
                                f"Copy it again, character for character, from one file")
        problems += unit_extras(form["name"], u, corpus)
        if form["name"] == "visual" and u.get("scope") == "picture":
            problems += seen_names_a_part(u, run_dir)
    return problems


def seen_names_a_part(u: dict, run_dir: Path) -> list[str]:
    """A picture's `seen` line names at least one part on screen in that picture's step, by its label:
    a line that could be written without the picture's step (a template) does not pass."""
    plan_file = run_dir / "scene-plan.json"
    if not plan_file.exists() or not str(u.get("seen", "")).strip():
        return []
    plan = read_json(plan_file)
    steps = [s for s in plan.get("steps", []) if isinstance(s, dict)]
    step = u.get("step")
    if not isinstance(step, int) or not 1 <= step <= len(steps):
        return []
    things = plan.get("things") or {}
    labels = [str((things.get(t) or {}).get("label", "")) for t in steps[step - 1].get("on_screen", [])]
    seen = flat(u.get("seen", ""))
    if any(lab and flat(lab) in seen for lab in labels):
        return []
    return [f"{u.get('id')}: seen names no part of step {step} by its label ({', '.join(l for l in labels if l)}): "
            "open the picture and say what it shows"]


def quoted(quote: str, corpus: str) -> bool:
    """A quote is word for word in the run's files. A quote joined from pieces with "...", "…" or " / " is
    accepted when every piece is."""
    pieces = [p for p in QUOTE_JOIN.split(str(quote).strip()) if p.strip()]
    return bool(pieces) and all(flat(p) in corpus for p in pieces)


# Questions whose quote is words of the unit's own sentence: a script can fill a missing quote.
SENTENCE_QUOTES = {"grounding": ("G2", "G3", "G12")}


def fill_by_script(form: dict, run_dir: Path) -> list[str]:
    """Fill what a script can fill, so a checker's answer is not rejected for it. Writes answer.json and
    lists what it filled in "filled_by_script". Never changes a yes or a no."""
    path = run_dir / "answer.json"
    try:
        data = read_json(path)
    except (OSError, json.JSONDecodeError):
        return []
    qinfo = {q["id"]: q for q in form["questions"]}
    done = []
    for u in data.get("units") or []:
        if not isinstance(u, dict):
            continue
        answers = u.get("answers") or {}
        uid = u.get("id")
        for qid, ans in list(answers.items()):
            cond = condition(qinfo.get(qid, {}))
            if ans in ("", None) and cond and answers.get(cond[0]) in ("yes", "no") and answers.get(cond[0]) != cond[1]:
                answers[qid] = "n/a"
                done.append(f"{uid} {qid}: n/a, because {cond[0]} is {answers.get(cond[0])}")
        problems = u.setdefault("problems", [])
        for qid in SENTENCE_QUOTES.get(form["name"], ()):
            if answers.get(qid) != "no" or not u.get("text"):
                continue
            mine = [p for p in problems if isinstance(p, dict) and p.get("q") == qid]
            if not mine and qinfo[qid]["severity"] == "advisory":
                problems.append({"q": qid, "quote": u["text"], "fix": ""})
                done.append(f"{uid} {qid}: problem added, quoting the sentence")
            for p in mine:
                if not str(p.get("quote", "")).strip():
                    p["quote"] = u["text"]
                    done.append(f"{uid} {qid}: quote set to the sentence")
        if form["name"] == "grounding" and answers.get("G2") == "yes" and not str(u.get("statement", "")).strip() \
                and len(u.get("cites", [])) == 1:
            u["statement"] = u["cites"][0]
            done.append(f"{uid}: statement set to the step's only citation")
    if done:
        data["filled_by_script"] = data.get("filled_by_script", []) + done
        write_json(path, data)
    return done


ANSWER_FIELDS = ("answers", "quotes", "problems", "statement", "seen", "opening_answer", "check_answers",
                 "cause", "missing_topic", "source_id")


def identity(unit: dict) -> dict:
    """The fields of a unit the checker must not change."""
    return {k: v for k, v in unit.items() if k not in ANSWER_FIELDS}


def unit_extras(name: str, u: dict, corpus: str) -> list[str]:
    """Fields a form asks for beyond yes and no."""
    out, uid, answers = [], u.get("id"), u.get("answers") or {}
    if name == "grounding" and u.get("scope") == "sentence":
        st = str(u.get("statement", "")).strip()
        if answers.get("G2") == "yes" and st not in u.get("cites", []):
            out.append(f"{uid}: G2 is yes, so statement must be one id this step cites ({', '.join(u.get('cites', [])) or 'none'}): "
                       f"the one that says it, or the first one a joined or linking sentence draws on; not {st!r}")
        if answers.get("G2") in ("no", "n/a") and st not in ("", "none"):
            out.append(f"{uid}: G2 is {answers.get('G2')}, so statement must be empty")
    if name == "visual" and u.get("scope") == "picture":
        words = str(u.get("seen", "")).split()
        if len(words) < SEEN_MIN_WORDS:
            out.append(f"{uid}: seen must say in at least {SEEN_MIN_WORDS} words what the picture shows")
        elif not any(flat(w) in corpus for w in re.findall(r"[A-Za-z][\w-]{3,}", u.get("seen", ""))):
            out.append(f"{uid}: seen names nothing that is in the lesson's plan or script")
    if name == "reader" and u.get("scope") == "once":
        if answers.get("R1") == "yes" and not str(u.get("opening_answer", "")).strip():
            out.append(f"{uid}: R1 is yes, so opening_answer must say the answer in your own words")
        if any(not str(a).strip() for a in u.get("check_answers", [])):
            out.append(f"{uid}: every check question needs a one-sentence answer")
    if name == "judgments":
        if "no" in answers.values():
            from rules import CAUSES
            if u.get("cause") not in CAUSES:
                out.append(f"{uid}: a miss needs cause, one of {', '.join(CAUSES)}")
            if u.get("cause") == "extraction" and not str(u.get("missing_topic", "")).strip():
                out.append(f"{uid}: an extraction miss needs missing_topic (a neutral description, without the answer)")
    return out


# ---------- combine the runs ----------

def combine(form: dict, merged: list[dict], disputed: set[tuple[str, str]]) -> dict:
    """Per (unit, question). A disputed pair (run 1 said no on a blocking question) is a vote of every run
    that answered it: blocking when at least `agree` say no. Any other pair stands on its first answer
    (run 1, or the script's or the kept answer); a later run's no there is advisory.
    merged: [{"unit": <blank unit>, "answers": [<answered unit>, ...]}], first answer first.
    Adds "final" to each merged entry: the answers that stand."""
    agree_max = form["agree"]
    qinfo = {q["id"]: q for q in form["questions"]}
    blocking, advisory = [], []
    for m in merged:
        unit, all_ = m["unit"], m["answers"]
        m["final"] = {}
        for qid in unit.get("answers", {}):
            q = qinfo[qid]
            vote = all_ if (unit["id"], qid) in disputed else all_[:1]
            voters = [a for a in vote if qid in a.get("answers", {})]
            noes = [a for a in voters if a["answers"].get(qid) == "no"]
            agree = min(agree_max, len(voters)) or 1
            m["final"][qid] = "no" if len(noes) >= agree else (
                majority([a["answers"].get(qid, "") for a in voters if a["answers"].get(qid) != "no"]) or "yes")
            if q["severity"] == "sort":
                continue
            later = [a for a in all_[1:] if a not in vote and a.get("answers", {}).get(qid) == "no"]
            if not noes and not later:
                continue
            found = [p for a in noes + later for p in a.get("problems", []) if p.get("q") == qid]
            row = {"unit": unit["id"], "step": unit.get("step"), "question": qid, "title": q["title"],
                   "text": unit.get("text", ""), "flagged_by": f"{len(noes) + len(later)} of {len(all_)}",
                   "quotes": sorted({p.get("quote", "") for p in found}),
                   "fix": next((p.get("fix") for p in found if p.get("fix")), "")}
            if m.get("closed_by"):
                row["by"] = m["closed_by"]
            (blocking if q["severity"] == "blocking" and len(noes) >= agree else advisory).append(row)
    runs = max((len(m["answers"]) for m in merged), default=0)
    return {"runs": runs, "agree": min(agree_max, runs) or 1, "blocking": blocking, "advisory": advisory}


def majority(values: list[str]) -> str | None:
    values = [v for v in values if v]
    return max(sorted(set(values)), key=values.count) if values else None


# ---------- what each form writes for the older scripts ----------

def write_outputs(name: str, target: Path, merged: list[dict], result: dict, meta: dict) -> list[str]:
    """Write the files gates.py, teach.py verify-apply and eval-score read. Returns the paths written.
    merged: as combine() leaves it; meta: the form's version, target, and extra skeleton fields."""
    agree = result["agree"]
    runs = [{**meta, "units": [m["answers"][0] for m in merged]}]   # the first answer of every unit
    if name == "grounding":
        topic = topic_of(target)
        support = []
        for m in merged:
            unit = m["unit"]
            if unit["scope"] != "sentence" or m["final"].get("G1") != "yes":
                continue
            sid = None if m["final"].get("G2") == "no" else majority(
                [a.get("statement", "") for a in m["answers"] if a["answers"].get("G2") == "yes"])
            support.append({"step": unit["step"], "sentence": unit["text"], "statement": sid})
        problems = [{"step": b["step"] or "lesson", "dimension": b["title"].upper(), "severity": "blocking",
                     "sentence": b["text"] or "; ".join(b["quotes"]), "problem": f"{b['question']} no, "
                     f"{b['flagged_by']} runs: " + " | ".join(b["quotes"]), "fix": b["fix"]} for b in result["blocking"]]
        problems += [{"step": a["step"] or "lesson", "dimension": a["title"].upper(), "severity": "advisory",
                      "sentence": a["text"] or "; ".join(a["quotes"]), "problem": f"{a['question']} no, "
                      f"{a['flagged_by']} runs: " + " | ".join(a["quotes"]), "fix": a["fix"]} for a in result["advisory"]]
        path = topic / "evaluation" / "grounding-judgement.json"
        allj = read_json(path) if path.exists() else {}
        closed = sum(bool(m.get("closed_by")) for m in merged)
        allj[runs[0]["target"]] = {"support": support, "problems": problems,
                                   "passed": not result["blocking"] and all(s["statement"] for s in support),
                                   "notes": f"form grounding v{runs[0]['version']}, one checker first and up to "
                                            f"{result['runs']} on a dispute, {agree} to fail; {closed} units settled "
                                            f"by script or kept; written by forms.py"}
        write_json(path, allj)
        return [str(path)]
    if name == "reader":
        topic = topic_of(target)
        path = topic / "evaluation" / "reader" / "reader-report.json"
        allr = read_json(path) if path.exists() else {}
        lesson_m = next(m for m in merged if m["unit"]["id"] == "lesson")
        once = lesson_m["answers"]
        could = lesson_m["final"].get("R1") == "yes"
        blocking = [{"step": b["step"], "term": q, "why": b["fix"]} for b in result["blocking"] if b["question"] == "R2"
                    for q in b["quotes"]]
        minor = [{"step": a["step"], "term": q, "why": a["fix"]} for a in result["advisory"] for q in a["quotes"]]
        allr[runs[0]["reader_file"]] = {"opening_answer": once[0].get("opening_answer", ""),
                                        "check_answers": once[0].get("check_answers", []),
                                        "blocking": blocking, "minor": minor,
                                        "could_answer_opening_question": could,
                                        "notes": f"form reader v{runs[0]['version']}, {result['runs']} run(s); written by forms.py"}
        write_json(path, allr)
        return [str(path)]
    if name == "statements":
        path = target / "evaluation" / "verdicts.json"
        bad = {b["unit"] for b in result["blocking"]}
        verdicts = {}
        for unit in runs[0]["units"]:
            why = [f"{b['question']} {b['title']}: {' | '.join(b['quotes'])}" for b in result["blocking"] if b["unit"] == unit["id"]]
            fix = next((b["fix"] for b in result["blocking"] if b["unit"] == unit["id"] and b["fix"]), "")
            verdicts[unit["id"]] = {"verdict": "rejected" if unit["id"] in bad else "verified",
                                    "note": ("; ".join(why) + (f". Corrected text: {fix}" if fix else "")) if why else
                                    f"all questions yes in at least {result['runs'] - agree + 1} of {result['runs']} runs"}
        write_json(path, verdicts)
        return [str(path)]
    if name == "judgments":
        run_dir = target / "evaluation" / "run"
        main, planted, missing = [], [], []
        units = runs[0]["units"]
        for u in units:
            ok = "no" not in u["answers"].values()
            row = {"id": u["id"], "correct": ok, "cause": "" if ok else u.get("cause", ""),
                   "note": " | ".join(p.get("quote", "") for p in u.get("problems", [])), "answers": u["answers"]}
            (planted if u.get("planted") else main).append(row)
            if not ok and u.get("cause") == "extraction":
                missing.append({"question_id": u["id"], "topic": u.get("missing_topic", ""), "source_id": u.get("source_id", "")})
        write_json(run_dir / "judgments.json", main)
        write_json(run_dir / "judgments-planted.json", planted)
        write_json(run_dir / "missing-facts.json", missing)
        return [str(run_dir / n) for n in ("judgments.json", "judgments-planted.json", "missing-facts.json")]
    return []


def moved_inputs(name: str, target: Path, stage: dict) -> list[str]:
    """The inputs whose fingerprint differs from the one recorded when the form was staged."""
    if name == "statements":   # the chosen statements must still say the same
        import teach
        now = teach.load_bundle(target)["statements"]
        return sorted(k for k, v in stage["inputs"].items()
                      if k.split(" ", 1)[1] not in now or sha256_json(statement_view(now[k.split(" ", 1)[1]])) != v)
    try:
        prints = stage_inputs(name, target, None)[2]
        if name == "reader" and stage.get("scheme") != READER_SCHEME:   # a round staged before it: as then
            prints = legacy_reader_prints(target)
    except SystemExit as e:
        return [str(e)]
    keys = set(stage["inputs"]) | set(prints)
    if name == "reader":   # the reader reads only the reader files; narration and citations are not in them
        keys -= {"script.json", "cited statements"}
    kept = past_sample_prints(target) if any(k.startswith("samples/") for k in keys) else set()
    kept_styles = past_style_prints() if "style.yaml" in keys else set()
    return sorted(k for k in keys if stage["inputs"].get(k) != prints.get(k)
                  and not (k.startswith("samples/") and stage["inputs"].get(k) in kept)
                  and not (k == "style.yaml" and stage["inputs"].get(k) in kept_styles))


def past_style_prints() -> set[str]:
    """Fingerprints of the earlier versions of a story style, kept byte for byte in story-styles/past/ when a
    style was changed only to ask less of a lesson (decided 2026-12-07: the walkthrough no longer asks for the
    example in every step). A result whose checkers read one of them was held to as much or more: it stands
    (a result that failed still fails). The next staging sends the style of now. A change that
    asks more keeps no copy, so every result staged before it goes stale."""
    past = PLUGIN / "story-styles" / "past"
    return {sha256_file(p) for p in sorted(past.glob("*.yaml"))} if past.exists() else set()


def past_sample_prints(target: Path) -> set[str]:
    """Fingerprints of the earlier versions of the style's sample, kept byte for byte in
    samples/<style>/past/ when the sample was raised to new rules. A result staged against one of them was
    compared with that sample, which still exists: it stands. The next staging compares with the sample of
    now (its lesson unit is sent again, since the sample is in the lesson unit's print)."""
    script = target / "script.json"
    if not script.exists():
        return set()
    past = sample_dir(read_json(script)) / "past"
    return {sha256_file(p) for p in sorted(past.rglob("*")) if p.is_file()} if past.exists() else set()


def past_questions(name: str, version) -> list[dict] | None:
    """The questions of an earlier version of a form, from the copy kept in checklists/past/<name>-v<N>.md
    when the version was raised. None when no copy is kept."""
    f = CHECKLISTS / "past" / f"{name}-v{version}.md"
    if not f.exists():
        return None
    text = f.read_text(encoding="utf-8")
    head = FORM_HEAD.search(text)
    if not head or head.group(1) != name or int(head.group(2)) != version:
        return None
    return parse_questions(text)


def relaxed_since(q: dict) -> int | None:
    """N from a question's "Relaxed since: version N" line: since version N the question was only reworded to
    ask less, so a result of version N or later that did not answer it no still stands."""
    m = re.match(r"version (\d+)\b", q.get("relaxed_since", ""))
    return int(m.group(1)) if m else None


def asks_the_same(name: str, folder: Path, stage: dict, target: Path | None = None) -> bool:
    """The round was staged with an older version of the form, and every question the form asks now was
    asked then in the same words (questions only dropped, or the run count changed): its result stands.
    A question added since that asks nothing of this target (its "Only when" holds for none of the
    target's units, such as S5 on a lesson without beats) does not stop it standing. A question that only
    became blocking, or that the form marks "Relaxed since: version N" (reworded so that it asks no more
    than it did in version N and later), asks the same of a result that no run answered no on it."""
    if (folder / "run-1" / "form.md").exists():
        then_qs = staged_form(name, folder, stage)["questions"]
    else:   # every unit was closed by script or kept, so no run folder holds the form: read the kept copy
        then_qs = past_questions(name, stage.get("version"))
        if then_qs is None:
            return False
    then = {q["id"]: question_view(q) for q in then_qs}
    changed = [q for q in get_form(name)["questions"] if then.get(q["id"]) != question_view(q)]
    # A question that only became blocking (same words, advisory before) asks the same: the result stands
    # when no run answered it no, since a yes passes either way. A no on it was advisory then and blocks now,
    # so that result is stale and the lesson is checked again (plan 14, A6: G9).
    raised = {q["id"] for q in changed if q["id"] in then and question_view({**q, "severity": "advisory"}) == then[q["id"]]
              and q["severity"] == "blocking"}
    # A question reworded to ask less (plan 14, decided 2026-12-06: G9 asks for a limit only where a cited
    # statement states one): a yes given to the older, stricter words is a yes to these.
    raised |= {q["id"] for q in changed if q["id"] in then and relaxed_since(q) is not None
               and isinstance(stage.get("version"), int) and stage["version"] >= relaxed_since(q)}
    if raised:
        result = read_json(folder / "result.json") if (folder / "result.json").exists() else {}
        flagged = {row.get("question") for row in result.get("blocking", []) + result.get("advisory", [])}
        if raised & flagged:
            return False
        changed = [q for q in changed if q["id"] not in raised]
    if not changed:
        return True
    if target is None or any(q["id"] in then or q.get("only_when", "") not in PRESENT for q in changed):
        return False
    try:
        raw = stage_inputs(name, target, None)[1]
    except (OSError, ValueError, KeyError, SystemExit):
        return False
    return not any(applies(q, u) for q in changed for u in raw if u.get("scope") == q["scope"])


def result_status(name: str, target: Path) -> tuple[bool, str, dict]:
    """Is the recorded result of a form complete and current? (ok, why, result). Read-only."""
    folder = checks_dir(name, target)
    if not (folder / "result.json").exists():
        return False, f"no result: run forms.py stage {name}, the checkers, then forms.py check {name}", {}
    result, stage = read_json(folder / "result.json"), read_json(folder / "stage.json")
    version = get_form(name)["version"]
    if (result.get("version") != version or stage.get("version") != version) and not asks_the_same(name, folder, stage, target):
        return False, f"checked with form version {result.get('version')}, the form is now version {version}", result
    for run, sha in result.get("answers_sha256", {}).items():
        f = folder / run / "answer.json"
        if not f.exists() or sha256_file(f) != sha:
            return False, f"{run}/answer.json changed after forms.py check", result
    moved = moved_inputs(name, target, stage)
    if moved:
        return False, f"inputs changed since the checkers ran: {', '.join(moved[:4])}", result
    if result.get("inputs") != stage.get("inputs"):
        return False, "result does not match the staged run", result
    return True, f"{result['runs']} run(s), {len(result['blocking'])} blocking, {len(result['advisory'])} advisory", result


def result_id(name: str, target: Path) -> str:
    """A form result's id: the first 12 hex digits of its result.json's hash. A report written about a
    result names it (build-report.json: visual_result), so a report left from an earlier round is caught."""
    path = checks_dir(name, target) / "result.json"
    return sha256_file(path)[:12] if path.exists() else ""


def cmd_check(name: str, target: Path) -> int:
    folder = checks_dir(name, target)
    if not (folder / "stage.json").exists():
        print(f"form {name} {target}: FAIL (not staged: run forms.py stage {name} {target})")
        return 1
    stage = read_json(folder / "stage.json")
    form = staged_form(name, folder, stage)
    if stage["version"] != form["version"]:
        print(f"form {name} {target}: FAIL (staged with form version {stage['version']}, the form is now "
              f"version {form['version']}: stage again)")
        return 1
    moved = moved_inputs(name, target, stage)
    if moved:
        print(f"form {name} {target}: FAIL (inputs changed since staging: {', '.join(moved[:5])}; stage again)")
        return 1
    staged = stage.get("staged_runs", list(range(1, stage["runs"] + 1)))
    answers, bad = {}, False
    for k in staged:
        run_dir = folder / f"run-{k}"
        filled = fill_by_script(form, run_dir)
        found = validate_run(form, stage, run_dir)
        if found:
            bad = True
            print(f"run {k}: INCOMPLETE ({len(found)} problems)")
            for line in found[:40]:
                print(f"  {line}")
            (run_dir / "fix.md").write_text(
                "# Corrections to answer.json\n\nChange only what each line names, then save answer.json. Keep every "
                "other answer as it is.\n\n" + "\n".join(f"- {line}" for line in found) + "\n", encoding="utf-8")
            print(f"  -> repair: send the SAME checker one message: \"Read {(run_dir / 'fix.md').resolve()} and correct "
                  f"{(run_dir / 'answer.json').resolve()} as it says.\" Then check again. If the repair is rejected too, run "
                  f"`forms.py reset {name} {target} --run {k}` and start a NEW checker. Never fix an answer by hand.")
        else:
            answers[k] = read_json(run_dir / "answer.json")
            (run_dir / "fix.md").unlink(missing_ok=True)
            print(f"run {k}: complete" + (f" ({len(filled)} entries filled by script)" if filled else ""))
    if bad:
        print(f"form {name} {target}: FAIL (incomplete runs)")
        return 1
    if form["runs"] > 1 and 1 in answers and stage.get("dispute") is None and flagged_pairs(form, answers[1]):
        pairs = flagged_pairs(form, answers[1])
        # A pass by run 1 stands whatever the dispute finds, so the units it did not flag are kept now: when the
        # builder concedes a flag and fixes that unit instead, the next round re-sends only what changed.
        flagged = {u for u, _ in pairs}
        unflagged = []
        for u in answers[1]["units"]:
            if u["id"] in flagged:
                continue
            final = {q: a for q, a in u.get("answers", {}).items()}
            unflagged.append({"unit": u, "answers": [u], "final": final})
        keep_verdicts(name, target, stage, unflagged, {"blocking": []})
        print(f"run 1 flags {len(pairs)} blocking pair(s): {', '.join(f'{u} {q}' for u, q in pairs[:8])}; "
              f"{len(unflagged)} unflagged unit(s) kept")
        print(f"form {name} {stage['target']}: DISPUTE (run `forms.py stage {name} {target} --dispute`, "
              f"start the two checkers, then check again)")
        return 1
    disputed = {tuple(p) for p in (stage.get("dispute") or {}).get("pairs", [])}
    closed = read_json(folder / "closed.json") if (folder / "closed.json").exists() else {}
    by_run = {k: {u["id"]: u for u in a["units"]} for k, a in answers.items()}
    merged = []
    for unit in read_json(folder / "skeleton.json"):
        if unit["id"] in closed:
            c = closed[unit["id"]]
            merged.append({"unit": unit, "closed_by": c["by"], "answers": [{**unit, "answers": c["answers"],
                           "statement": c.get("statement", ""), "quotes": c.get("quotes", {}),
                           "problems": c.get("problems", [])}]})
        else:
            merged.append({"unit": unit, "answers": [by_run[k][unit["id"]] for k in staged if unit["id"] in by_run[k]]})
    result = combine(form, merged, disputed)
    if name == "reader":   # a word the lesson declares as assumed does not block (gates.py rule)
        import gates
        script = read_json(target / "script.json")
        allowed = gates.assumed_terms(script, target)
        waived = [b for b in result["blocking"] if b["quotes"] and all(gates.term_key(q) in allowed for q in b["quotes"])]
        result["blocking"] = [b for b in result["blocking"] if b not in waived]
        result["advisory"] += [{**b, "title": b["title"] + " (declared assumed)"} for b in waived]
    meta = {"form": name, "version": form["version"], "target": stage["target"], **stage["extra"]}
    written = write_outputs(name, target, merged, result, meta)
    record = {"form": name, "version": form["version"], "target": stage["target"], "checked": today(),
              "passed": not result["blocking"], **result, "inputs": stage["inputs"], "round": stage.get("round"),
              "units": len(merged), "closed": len(closed), "sent": sum(1 for m in merged if not m.get("closed_by")),
              "answers_sha256": {f"run-{k}": sha256_file(folder / f"run-{k}" / "answer.json") for k in staged},
              "wrote": {Path(p).name: sha256_file(Path(p)) for p in written}}
    write_json(folder / "result.json", record)
    keep_verdicts(name, target, stage, merged, result)
    if record["passed"]:   # a passed gate starts a later change with a fresh budget
        ledger = read_ledger(name, target)
        if ledger["rounds"]:
            ledger["history"].append({"passed": today(), "after_rounds": ledger["rounds"]})
            ledger["rounds"] = 0
            write_json(ledger_path(name, target), ledger)
    for b in result["blocking"]:
        print(f"  blocking {b['unit']} {b['question']} {b['title']} ({b['flagged_by']}): {'; '.join(b['quotes'])[:120]}")
    print(f"  advisory: {len(result['advisory'])}")
    print(f"form {name} {stage['target']}: {'PASS' if record['passed'] else 'FAIL'} "
          f"(result {result_id(name, target)}; {len(result['blocking'])} blocking, {len(result['advisory'])} advisory; {record['sent']} of "
          f"{record['units']} units read by checkers, {len(staged)} checker run(s))")
    if not record["passed"]:
        if read_ledger(name, target)["rounds"] >= BUDGET:
            path = write_open_list(target)
            print(f"STOP: {BUDGET} checker rounds spent. Every open item is in {path}; a person decides. No third round.")
        else:
            print(f"fix the blocking lines, then stage again: round {read_ledger(name, target)['rounds'] + 1} of {BUDGET} "
                  f"re-checks only what changed")
    return 0 if record["passed"] else 1


def keep_verdicts(name: str, target: Path, stage: dict, merged: list[dict], result: dict) -> None:
    """Store the verdict of every unit with no blocking line under its fingerprint; drop the others."""
    uprints = stage.get("unit_prints") or {}
    if not uprints:
        return
    ledger = read_ledger(name, target)
    blocked = {b["unit"] for b in result["blocking"]}
    for m in merged:
        fp = uprints.get(m["unit"]["id"])
        if not fp:
            continue
        if m["unit"]["id"] in blocked:
            ledger["verdicts"].pop(fp, None)
            continue
        if m.get("closed_by", "").startswith("kept"):
            continue
        first = m["answers"][0]
        ledger["verdicts"][fp] = {
            "unit": m["unit"]["id"], "answers": m["final"],
            "statement": majority([a.get("statement", "") for a in m["answers"] if a["answers"].get("G2") == "yes"]) or "",
            "quotes": first.get("quotes", {}),
            "problems": [p for a in m["answers"] for p in a.get("problems", []) if m["final"].get(p.get("q")) == "no"],
            "by": m.get("closed_by") or f"checker, {len(m['answers'])} run(s)", "date": today()}
    write_json(ledger_path(name, target), ledger)


# ---------- cost, budget and the owner's open list ----------

def record_cost(name: str, target: Path, entry: dict) -> None:
    path = cost_path(name, target)
    data = read_json(path) if path.exists() else {"forms": {}}
    rounds = data.setdefault("forms", {}).setdefault(name, {"rounds": []})["rounds"]
    rounds.append({"date": today(), **entry})
    data["forms"][name]["totals"] = cost_totals(rounds)
    write_json(path, data)


def next_staging(name: str, target: Path) -> int:
    """A number for a new staging, never used before for this form and target: round numbers start again
    after a pass or a budget reset, so they cannot tell two run-1 folders apart (run-log 2026-12-03)."""
    path = cost_path(name, target)
    rounds = ((read_json(path).get("forms") or {}).get(name) or {}).get("rounds", []) if path.exists() else []
    return 1 + max([int(x.get("staging") or 0) for x in rounds] + [len(rounds)])


def cost_slot(name: str, target: Path, run: int, staging: int | None) -> tuple[dict, dict] | None:
    """(cost.json data, the entry holding run-<run> of that staging); without a staging number (a round
    staged before they existed), the newest entry holding run-<run>."""
    path = cost_path(name, target)
    if not path.exists():
        return None
    data = read_json(path)
    rounds = ((data.get("forms") or {}).get(name) or {}).get("rounds", [])
    found = [x for x in rounds if f"run-{run}" in (x.get("runs") or {})
             and (staging is None or x.get("staging") == staging)]
    return (data, found[-1]) if found else None


def unrecorded_runs(name: str, target: Path) -> tuple[int, list[str]] | None:
    """The newest staging's runs whose tokens nobody recorded, or None."""
    path = cost_path(name, target)
    if not path.exists():
        return None
    rounds = ((read_json(path).get("forms") or {}).get(name) or {}).get("rounds", [])
    numbered = [x for x in rounds if x.get("staging") and x.get("runs")]
    if not numbered:
        return None
    last = max(x["staging"] for x in numbered)
    missing = [run for x in numbered if x["staging"] == last for run, slot in x["runs"].items()
               if slot.get("tokens") is None]
    return (last, missing) if missing else None


def checker_turns(slot: dict) -> list[tuple[int | None, dict | None]]:
    """Every checker turn a run slot paid for: its first checker, a checker started again on the same run
    after `reset` (`again`), and repair turns. (tokens, split); tokens None when not recorded."""
    out = [(slot.get("tokens"), slot.get("split"))]
    out += [(t, None) for t in slot.get("again", [])]
    out += list(zip(slot.get("repairs", []), slot.get("repair_splits", []) + [None] * len(slot.get("repairs", []))))
    return out


SPLIT = ("input", "output", "cache_read", "cache_write")
DEFAULT_MODEL = "sonnet"            # the checkers' model when a run does not say
UNKNOWN_SPLIT_HIGH_OUTPUT = 0.2     # a split-unknown run is priced between all input and 80% input, 20% output


def prices() -> dict[str, dict[str, float | None]]:
    """model -> US dollars per million tokens, from the "## Prices" table in RULES.md (list prices; the
    owner updates them there). An empty cell is an unknown price."""
    text = (PLUGIN / "RULES.md").read_text(encoding="utf-8")
    m = re.search(r"^## Prices\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    out = {}
    for line in (m.group(1) if m else "").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 5 or not cells[0] or cells[0].lower() == "model" or set(cells[1]) <= set("-: "):
            continue
        num = lambda s: float(s.replace("$", "")) if s.replace("$", "").replace(".", "", 1).isdigit() else None  # noqa: E731
        out[cells[0].strip("`").lower()] = dict(zip(SPLIT, (num(c) for c in cells[1:])))
    return out


def run_dollars(tokens: int | None, split: dict | None, model: str | None, table: dict) -> tuple[float, float, bool]:
    """(low, high, exact) for one run or repair turn. With the split: the exact list price (a cache write
    with no listed price counts at the input price, low, to twice it, high). Without: between all tokens
    at the input price and UNKNOWN_SPLIT_HIGH_OUTPUT of them at the output price."""
    p = table.get((model or DEFAULT_MODEL).lower()) or table.get(DEFAULT_MODEL) or {}
    pin, pout = p.get("input") or 0.0, p.get("output") or 0.0
    if split:
        low = high = sum((split.get(k) or 0) * (p.get(k) or 0.0) for k in ("input", "output", "cache_read")) / 1e6
        cw = split.get("cache_write") or 0
        if p.get("cache_write") is not None:
            return low + cw * p["cache_write"] / 1e6, high + cw * p["cache_write"] / 1e6, True
        return low + cw * pin / 1e6, high + cw * 2 * pin / 1e6, not cw
    t = tokens or 0
    return t * pin / 1e6, t * ((1 - UNKNOWN_SPLIT_HIGH_OUTPUT) * pin + UNKNOWN_SPLIT_HIGH_OUTPUT * pout) / 1e6, False


def cost_totals(rounds: list[dict]) -> dict:
    """Totals over every staging. A round is a staging that sent work to a checker (its dispute belongs to
    it); round numbers start again after a pass or a reset, so they are not counted. A checker started
    again on a run after `reset` is a checker run of its own."""
    rounds = [x for x in rounds if not x.get("unused")]   # replaced before any checker ran (unused_staging)
    runs = [r for x in rounds for r in x.get("runs", {}).values()]
    started = len(runs) + sum(int(r.get("restarts", 0)) for r in runs)
    known = [r["tokens"] for r in runs if r.get("tokens") is not None] + [t for r in runs for t in r.get("again", [])]
    repairs = [t for x in rounds for r in x.get("runs", {}).values() for t in r.get("repairs", [])]
    table = prices()
    low = high = 0.0
    exact = 0
    turns = 0
    for r in runs:
        for tokens, split in checker_turns(r):
            if tokens is None:
                continue
            a, b, ok = run_dollars(tokens, split, r.get("model"), table)
            low, high, exact, turns = low + a, high + b, exact + ok, turns + 1
    return {"rounds": sum(1 for x in rounds if x.get("runs") and x.get("kind") != "dispute"), "checker_runs": started,
            "units_sent": sum(r.get("units", 0) * (1 + int(r.get("restarts", 0))) for r in runs),
            "closed_by_script_or_kept": sum(sum((x.get("closed") or {}).values()) for x in rounds),
            "repairs": len(repairs), "tokens": sum(known) + sum(repairs),
            "tokens_known_for": f"{len(known)} of {started} runs",
            "dollars_low": round(low, 4), "dollars_high": round(high, 4),
            "split_known_for": f"{exact} of {turns} turns"}


def agent_totals(agents: list[dict]) -> dict:
    """Totals of the agents that fill no form (the question writer, the answering agents)."""
    table = prices()
    low = high = 0.0
    exact = 0
    roles: dict[str, int] = {}
    for a in agents:
        roles[a["role"]] = roles.get(a["role"], 0) + 1
        x, y, ok = run_dollars(a.get("tokens"), a.get("split"), a.get("model"), table)
        low, high, exact = low + x, high + y, exact + ok
    return {"agents": len(agents), "roles": dict(sorted(roles.items())), "tokens": sum(a.get("tokens") or 0 for a in agents),
            "dollars_low": round(low, 4), "dollars_high": round(high, 4), "split_known_for": f"{exact} of {len(agents)} turns"}


def dollars_text(low: float, high: float, exact: bool) -> str:
    """"$1.23 exact" when every turn's split is known, else "$1.10 to $1.50"."""
    return f"${low:.2f} exact" if exact and abs(high - low) < 0.005 else f"${low:.2f} to ${high:.2f}"


def cmd_tokens(name: str, target: Path, run: int | None, tokens: int | None, repair: bool,
               split: dict | None = None, model: str | None = None, staging: int | None = None,
               replace: bool = False) -> None:
    """Record what a checker run cost, from the agent tool's report: forms.py tokens <form> <target> --run k
    --tokens N, and, when known, the split (--input, --output, --cache-read, --cache-write) and --model.
    The run is the one staged now (stage.json names its staging), or the staging --staging names. A run
    already recorded is refused, so a second call never silently replaces or doubles it: --repair adds a
    repair turn, a checker started again after `reset` adds its own, --replace corrects a wrong number.
    For an agent that fills no form (AGENT_ROLES), each call adds one agent to the stage's cost."""
    split = {k: v for k, v in (split or {}).items() if v is not None} or None
    if tokens is None:
        tokens = sum(split.values()) if split else 0
    if name in AGENT_ROLES:
        return agent_tokens(name, target, tokens, repair, split, model, run)
    run = run or 1
    path = cost_path(name, target)
    stage_file = checks_dir(name, target) / "stage.json"
    if staging is None and stage_file.exists():
        staging = read_json(stage_file).get("staging")
    found = cost_slot(name, target, run, staging)
    if found is None:
        raise SystemExit(f"tokens: no run-{run} of form {name} for {target}"
                         + (f" in staging {staging}" if staging is not None else "") + " in " + str(path))
    data, entry = found
    rounds = data["forms"][name]["rounds"]
    slot = entry["runs"][f"run-{run}"]
    where = f"run-{run}" + (f" of staging {entry['staging']}" if entry.get("staging") else "")
    if repair:
        n = len(slot.setdefault("repairs", []))
        slot["repairs"].append(tokens)
        splits = slot.setdefault("repair_splits", [])
        splits += [None] * (n - len(splits))
        splits.append(split)
        what = "repair turn"
    elif slot.get("tokens") is None or (replace and not slot.get("again")):
        slot["tokens"] = tokens
        if split:
            slot["split"] = split
        else:
            slot.pop("split", None)
        what = "first checker" if not replace else "first checker (replaced)"
    elif replace:
        slot["again"][-1] = tokens
        what = f"checker {1 + len(slot['again'])} (replaced)"
    elif 1 + len(slot.get("again", [])) <= int(slot.get("restarts", 0)):
        slot.setdefault("again", []).append(tokens)
        what = f"checker {1 + len(slot['again'])} (started again after reset)"
    else:
        raise SystemExit(f"tokens: {name} {where} already recorded ({slot['tokens']} tokens"
                         + (f", then {', '.join(map(str, slot.get('again', [])))}" if slot.get("again") else "")
                         + "); nothing written. A repair turn: --repair. A wrong number: --replace. A round staged "
                           "earlier: --staging <its number, printed by stage>.")
    if model:
        slot["model"] = model.lower()
    taken_back = entry.pop("unused", None) is not None
    data["forms"][name]["totals"] = cost_totals(rounds)
    write_json(path, data)
    if taken_back:   # a checker did run on a staging that was given back as unused: its round counts again
        ledger = read_ledger(name, target)
        ledger["rounds"] += 1
        ledger["history"].append({"unused staging counted again": entry.get("staging"), "date": today(),
                                  "reason": "tokens recorded for it"})
        write_json(ledger_path(name, target), ledger)
        print(f"form {name}: staging {entry.get('staging')} had a checker after all; it counts as a round again "
              f"({ledger['rounds']} of {BUDGET} used)")
    print(f"{name} {where}: {what}, {tokens} tokens"
          + (f" ({', '.join(f'{k} {v}' for k, v in split.items())})" if split else "") + f" recorded in {path}")


def agent_tokens(role: str, target: Path, tokens: int, repair: bool, split: dict | None, model: str | None,
                 run: int | None) -> None:
    """One agent that fills no form, added to <target's evaluation>/cost.json under agents.<stage>. The
    question writer runs before anything is staged, so the file may not exist yet."""
    if repair or run is not None:
        raise SystemExit(f"tokens {role}: an agent that fills no form has no runs and no repair turns; each call "
                         f"adds one agent (forms.py tokens {role} <topic> --tokens <n>)")
    stage = AGENT_ROLES[role]
    path = cost_path("judgments", target)
    data = read_json(path) if path.exists() else {"forms": {}}
    agents = data.setdefault("agents", {}).setdefault(stage, [])
    agents.append({"date": today(), "role": role, "tokens": tokens,
                   **({"split": split} if split else {}), **({"model": model.lower()} if model else {})})
    write_json(path, data)
    n = sum(1 for a in agents if a["role"] == role)
    print(f"{role}: agent {n} of the {stage} stage, {tokens} tokens recorded in {path}")


def cmd_budget(name: str, target: Path, reset: bool, by: str, reason: str = "") -> int:
    """A reset is an exception: it needs a person and a reason. The reason goes to the ledger and, by
    script, to the course changelog (or the topic's, for a target outside a course), where people look."""
    ledger = read_ledger(name, target)
    if not reset:
        print(f"form {name} {target}: {ledger['rounds']} of {BUDGET} checker rounds used")
        return 0
    if by.strip().lower() in PEOPLE_NOT:
        print("only a person resets the budget: pass --by <their name>")
        return 1
    if not reason.strip():
        print("a reset needs its reason: pass --reason \"<why the person allows more rounds>\"")
        return 1
    used = ledger["rounds"]
    ledger.setdefault("resets", []).append({"by": by, "date": today(), "after": used, "reason": reason.strip()})
    ledger["rounds"] = 0
    write_json(ledger_path(name, target), ledger)
    import teach
    folder = reset_log_folder(target)
    teach.cmd_log(folder, f"Round budget reset: {name} {target.resolve().name}",
                  [f"reason: {reason.strip()}", f"rounds used before the reset: {used} of {BUDGET}"], by)
    print(f"form {name} {target}: budget reset by {by}")
    return 0


def reset_log_folder(target: Path) -> Path:
    """Where a reset is logged: the lesson's course, else the target itself (a topic or a course)."""
    t = target.resolve()
    return t.parent.parent if t.parent.name == "lessons" else t


def reset_lines(names: list[str], target: Path) -> list[str]:
    """Every budget reset of these forms on a target, oldest first: date, form, who, reason."""
    out = []
    for name in names:
        if not ledger_path(name, target).exists():
            continue
        for r in read_ledger(name, target).get("resets", []):
            out.append(f"{r.get('date', '?')} {name} by {r.get('by', '?')} after {r.get('after', '?')} round(s): "
                       + (r.get("reason") or "no reason recorded (before 1.0.6)"))
    return sorted(out)


def cmd_forget(name: str, target: Path, by: str) -> int:
    """Drop every kept verdict of a form for a target, so the next stage sends every unit again.
    For a run that passed the format check but was not a full read (the checker said it only
    screened). It only adds checking, never removes it, so the builder may run it; it is recorded."""
    if not by.strip():
        print("forget needs --by <who decided it>")
        return 1
    ledger = read_ledger(name, target)
    dropped = len(ledger["verdicts"])
    ledger["verdicts"] = {}
    ledger.setdefault("forgotten", []).append({"by": by, "date": today(), "verdicts": dropped})
    write_json(ledger_path(name, target), ledger)
    print(f"form {name} {target}: {dropped} kept verdict(s) dropped by {by}; the next stage sends every unit")
    return 0


def open_list_path(target: Path) -> Path:
    return Path("_review") / f"{target.resolve().name}-open.md"


def write_open_list(target: Path) -> Path:
    """One list per target of everything a person must decide: the failing script checks and every
    blocking line of every form's last result. Written by script; nothing is fixed here."""
    lines = [f"# Open items for {target.resolve().name}", "",
             f"Written by forms.py on {today()}. Target: `{target}`. The run stopped here for a person: "
             f"nothing below was fixed.", ""]
    count = 0
    for name in sorted(load_forms()):
        folder = checks_dir(name, target)
        if not (folder / "stage.json").exists() and not ledger_path(name, target).exists():
            continue
        try:
            failed = script_failures(name, target)
        except (OSError, KeyError, ValueError):
            failed = []
        ledger = read_ledger(name, target)
        result = read_json(folder / "result.json") if (folder / "result.json").exists() else {}
        rows = result.get("blocking", [])
        if not failed and not rows:
            continue
        lines += [f"## Form `{name}`: {ledger['rounds']} of {BUDGET} checker rounds used", ""]
        if failed:
            lines += ["Script checks that fail (no checker starts until they pass):", ""]
            lines += [f"- {f}" for f in failed] + [""]
            count += len(failed)
        if rows:
            lines += [f"Blocking lines of the last result ({result.get('checked', '')}, round {result.get('round', '?')}):", "",
                      "| Unit | Question | Sentence | Flagged by | Quoted | Proposed fix |", "|---|---|---|---|---|---|"]
            for b in rows:
                cell = lambda s: str(s).replace("|", "/").replace("\n", " ")  # noqa: E731
                lines.append(f"| {b['unit']} | {b['question']} {cell(b['title'])} | {cell(b.get('text', ''))} | "
                             f"{b['flagged_by']} | {cell('; '.join(b['quotes']))} | {cell(b.get('fix', ''))} |")
            lines.append("")
            count += len(rows)
    path = open_list_path(target)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines + [f"{count} open item(s)."]) + "\n", encoding="utf-8")
    return path


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["stage", "ready", "check", "reset", "show", "tokens", "budget", "open", "forget"])
    ap.add_argument("form")
    ap.add_argument("target", type=Path, nargs="?")
    ap.add_argument("--ids", type=Path, help="stage statements: a JSON list of ids (or of objects with id), "
                                             "for example <topic>/evaluation/to-verify.json")
    ap.add_argument("--dispute", action="store_true", help="stage: the two more runs on run 1's blocking flags")
    ap.add_argument("--run", type=int)
    ap.add_argument("--tokens", type=int, help="tokens: what the checker run cost, from the agent tool's report")
    ap.add_argument("--repair", action="store_true", help="tokens: the cost of a repair turn of that run")
    for flag in ("input", "output", "cache-read", "cache-write"):
        ap.add_argument(f"--{flag}", type=int, help=f"tokens: the run's {flag.replace('-', ' ')} tokens, when known")
    ap.add_argument("--model", help=f"tokens: the checker's model, a row of the RULES.md price table "
                                    f"(default {DEFAULT_MODEL})")
    ap.add_argument("--staging", type=int, help="tokens: the staging number of an earlier round (stage prints it); "
                                                "default: the round staged now")
    ap.add_argument("--replace", action="store_true", help="tokens: correct a number recorded wrongly")
    ap.add_argument("--reset", action="store_true", help="budget: a person resets the round count")
    ap.add_argument("--by", default="", help="budget --reset: the person's name")
    ap.add_argument("--reason", default="", help="budget --reset: why the person allows more rounds (required; "
                                                 "logged in the course changelog)")
    ap.add_argument("--workspace", type=Path)
    a = ap.parse_args()
    if a.workspace:
        os.chdir(a.workspace)
    if a.cmd == "show":
        print(get_form(a.form)["text"])
        return 0
    if a.target is None:
        ap.error("target is required")
    if a.cmd == "stage":
        return cmd_stage(a.form, a.target, a.ids, a.dispute)
    if a.cmd == "ready":
        return cmd_ready(a.form, a.target)
    if a.cmd == "reset":
        cmd_reset(a.form, a.target, a.run or 1)
        return 0
    if a.cmd == "tokens":
        cmd_tokens(a.form, a.target, a.run, a.tokens, a.repair,
                   {"input": a.input, "output": a.output, "cache_read": a.cache_read, "cache_write": a.cache_write},
                   a.model, a.staging, a.replace)
        return 0
    if a.cmd == "budget":
        return cmd_budget(a.form, a.target, a.reset, a.by, a.reason)
    if a.cmd == "open":
        print(f"written: {write_open_list(a.target)}")
        return 0
    if a.cmd == "forget":
        return cmd_forget(a.form, a.target, a.by)
    return cmd_check(a.form, a.target)


if __name__ == "__main__":
    sys.exit(main())
