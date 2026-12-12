"""The done gate of a stage. Read-only: it writes nothing and calls no model.

Usage: python <plugin>/scripts/verify_stage.py <stage> <target> [--workspace <folder>]

  stage         target
  ingest        topic folder                      T
  evaluate      topic folder                      T
  plan-course   course folder                     T/courses/<course>
  write-script  lesson, intro or note folder      T/courses/<course>/lessons/<slug>, T/notes/<slug>
  plan-scenes   lesson folder
  build         lesson folder
  publish       topic folder

It decides from the evidence files alone: each must exist, be current against its inputs (a fingerprint
recorded by the script that wrote it, or the exact check run again in memory), and say that every
required check passed. Each check prints `PASS <name>: ...` or `FAIL <name>: ...`; a later stage also
checks the stages it builds on. The last line is `verify_stage <stage> <target>: PASS` or `FAIL (...)`.
Exit code 0 only on PASS. A stage is done only when this prints PASS.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
import forms  # noqa: E402
import rules  # noqa: E402

STAGES = ["ingest", "evaluate", "plan-course", "write-script", "plan-scenes", "build", "publish"]
DEPENDS = {"evaluate": "ingest", "plan-scenes": "write-script", "build": "plan-scenes"}
PEOPLE_NOT = {"script", "checker", "builder", ""}


class Report:
    def __init__(self) -> None:
        self.rows: list[tuple[bool, str, str]] = []

    def add(self, ok: bool, name: str, detail: str = "") -> bool:
        self.rows.append((bool(ok), name, detail))
        return bool(ok)

    def failed(self) -> list[tuple[bool, str, str]]:
        return [r for r in self.rows if not r[0]]


def exists(r: Report, path: Path, name: str) -> bool:
    return r.add(path.exists(), name, str(path) if path.exists() else f"{path} does not exist")


def problems_line(found: list[str], limit: int = 6) -> str:
    return "; ".join(found[:limit]) + (f"; and {len(found) - limit} more" if len(found) > limit else "")


def form_check(r: Report, name: str, target: Path, verdict: str = "passed") -> dict:
    ok, why, result = forms.result_status(name, target)
    if not ok:
        r.add(False, f"form {name}", why)
        return {}
    if verdict == "passed":
        blocking = [f"{b['unit']} {b['question']} {b['title']}" for b in result["blocking"]]
        r.add(not blocking, f"form {name}", why + (f": {problems_line(blocking)}" if blocking else ""))
    else:
        r.add(True, f"form {name}", why + " (complete and current)")
    return result


def changelog_titles(folder: Path) -> list[tuple[str, str]]:
    """(title, by) of each entry of folder/CHANGELOG.md, newest first."""
    path = folder / "CHANGELOG.md"
    if not path.exists():
        return []
    out = []
    for block in re.split(r"^## ", path.read_text(encoding="utf-8"), flags=re.M)[1:]:
        title = block.splitlines()[0].split(" - ", 1)[-1].strip()
        by = re.search(r"^- By: (.*)$", block, re.M)
        out.append((title, by.group(1).strip() if by else ""))
    return out


# ---------- stages ----------

def check_ingest(r: Report, topic: Path) -> None:
    import teach
    rows = rules.register_rows(topic)
    r.add(bool(rows), "sources registered", f"{len(rows)} source versions" if rows else "no sources/register.csv rows")
    moved = [f"{x['source_id']} {x['version']}" for x in rows
             if not (p := teach.snapshot_path(topic, x["source_id"], x["version"])).exists() or teach.sha256(p) != x["sha256"]]
    r.add(not moved, "snapshots match the register", problems_line(moved) or "every fingerprint matches")
    bundle = teach.load_bundle(topic)["statements"]
    drafts = {s["id"]: s for f in sorted((topic / "knowledge" / "_draft").glob("*.json"))
              for s in teach.read_json(f)["statements"]}
    stale = sorted(set(drafts) ^ set(bundle)) + [i for i in drafts if i in bundle and (
        drafts[i]["text"] != bundle[i]["text"] or drafts[i]["quote"] != bundle[i]["locator"]["quote"])]
    r.add(bool(bundle) and not stale, "bundle built from the current drafts",
          f"{len(bundle)} statements" if not stale else f"run teach.py bundle: {problems_line(stale)}")
    lost = []
    for sid, s in bundle.items():
        snap = teach.snapshot_path(topic, s["source_id"], s["source_version"])
        src = snap.read_text(encoding="utf-8") if snap.exists() else ""
        if teach.norm(s["locator"]["quote"]) not in teach.norm(src):
            lost.append(f"{sid}: quote not in {s['source_id']} {s['source_version']}")
        elif s["locator"]["heading"] != teach.PAGE_INTRO and s["locator"]["heading"] not in teach.headings_before(src, s["locator"]["quote"]):
            lost.append(f"{sid}: heading does not precede the quote")
    r.add(not lost, "every quote is in its snapshot under its heading", problems_line(lost) or "all found")
    found = rules.run("ingest", topic)
    r.add(not found, "statement rules", problems_line(found) or "quote length, numbers, names, critical marks")
    result = form_check(r, "statements", topic, verdict="complete")
    rejected = {b["unit"] for b in result.get("blocking", [])}
    unverified = sorted(i for i, s in bundle.items() if s["verification"] != "verified")
    never = [i for i in unverified if i not in rejected]
    r.add(not never, "every statement verified or rejected by the checkers",
          f"{len(bundle) - len(unverified)} verified, {len(rejected & set(unverified))} rejected (stay uncited)"
          if not never else f"no verdict applied: {problems_line(never)} (run teach.py verify-apply)")
    if result:
        r.add(not (rejected - set(unverified)), "verdicts applied", "teach.py verify-apply has run"
              if not (rejected - set(unverified)) else f"rejected but still verified: {problems_line(sorted(rejected - set(unverified)))}")


def check_evaluate(r: Report, topic: Path) -> None:
    import teach
    import yaml
    ev = topic / "evaluation"
    if not exists(r, ev / "questions.json", "question set"):
        return
    found = rules.run("evaluate", topic)
    r.add(not found, "question set and judgement rules", problems_line(found) or "shape, critical tags, planted checks, causes")
    entries = changelog_titles(topic)
    approved = next((i for i, (t, by) in enumerate(entries) if t.startswith("Question set approved")), None)
    registered = next((i for i, (t, _) in enumerate(entries) if t.startswith("Sources registered")), None)
    who = entries[approved][1] if approved is not None else ""
    ok = approved is not None and (registered is None or approved < registered) and who.lower() not in PEOPLE_NOT
    r.add(ok, "question set approved by a person (case 1)",
          f"by {who}" if ok else "no \"Question set approved\" entry by a person after the newest registration")
    run_dir = ev / "run" / "agent"
    said = lambda b: {i: (s["text"], s["locator"]["quote"]) for i, s in b["statements"].items()}  # noqa: E731
    now = said(teach.load_bundle(topic))
    then = said(teach.load_bundle(run_dir)) if (run_dir / "knowledge").exists() else {}
    differ = sorted(set(now) ^ set(then)) + sorted(i for i in now if i in then and now[i] != then[i])
    r.add(bool(then) and not differ, "the test ran on the current bundle",
          "the answering folder has the same statements as knowledge/" if then and not differ
          else f"run teach.py eval-prepare and the test again: {problems_line(differ) or 'no run folder'}")
    form_check(r, "judgments", topic, verdict="complete")
    run = ev / "run"
    as_map = lambda p: {a["id"]: a for a in teach.read_json(p)} if p.exists() else {}  # noqa: E731
    questions = teach.read_json(ev / "questions.json")
    planted = teach.read_json(ev / "planted.json") if (ev / "planted.json").exists() else []
    result = teach.score(questions, as_map(run / "answers.json"), as_map(run / "judgments.json"),
                         set(teach.load_bundle(topic)["statements"]), planted,
                         as_map(run / "answers-planted.json"), as_map(run / "judgments-planted.json"))
    profile = yaml.safe_load((topic / "profile.yaml").read_text(encoding="utf-8"))["evaluation"]
    marks = {"accuracy": profile["pass_accuracy"], "coverage": profile["pass_coverage"],
             "abstention": profile["pass_abstention"], "critical": profile["pass_critical"], "planted": 1.0}
    checks = teach.passes(result, marks)
    bad = [f"{k} {v}" for k, v in checks.items() if v != "pass"]
    r.add(not bad, "isolation test scores (scored again now)",
          ", ".join(f"{k} {result[k]['count']} of {result[k]['of']}" for k in checks) + (f"; {', '.join(bad)}" if bad else ""))
    stored = teach.read_json(ev / "result.json") if (ev / "result.json").exists() else {}
    r.add(stored.get("passed") is (not bad) and stored.get("misses") == result["misses"], "result.json is current",
          "matches the files" if stored.get("misses") == result["misses"] else "run teach.py eval-score again")


def check_plan_course(r: Report, course: Path) -> None:
    for name in ("course-plan.md", "course.json"):
        exists(r, course / name, name)
    found = rules.run("plan-course", course)
    r.add(not found, "course plan rules", problems_line(found) or "fields, sections, arc rows")
    cast_check(r, course)
    form_check(r, "course-plan", course)
    logged = any(t.startswith("Course plan gate passed") for t, _ in changelog_titles(course))
    r.add(logged, "course changelog entry", "found" if logged else "no \"Course plan gate passed\" entry (teach.py log)")


def cast_check(r: Report, course: Path) -> None:
    """The course's cast.json: every recurring thing with one label, kit component and place."""
    import rank
    import scene_to_lesson
    import teach
    if not exists(r, course / "cast.json", "cast.json (the shared picture)"):
        return
    try:
        kit = rank.load_kit(additions=None)
    except rank.KitError as e:
        r.add(False, "cast check", f"cannot load the component kit: {e}")
        return
    components = {e["id"] for e in kit if e.get("type") == "component" and e.get("status") != "deprecated"}
    cast = teach.read_json(course / "cast.json")
    styles = {e["id"] for e in kit if e.get("type") == "connection"}
    found = teach.cast_problems(cast, components | set(scene_to_lesson.KIT_BORROWS),
                                {name for name, _ in teach.course_plans(course)}, styles)
    r.add(not found, "cast check", problems_line(found) or f"{len(cast.get('things') or {})} things, each with a "
          f"label, a kit component and a place; {len(cast.get('lines') or [])} course line(s)")


def lesson_kind(lesson: Path) -> str:
    return "note" if lesson.parent.name == "notes" else "lesson"


def reader_file(topic: Path, script_id: str) -> str | None:
    found = sorted((topic / "evaluation" / "reader").glob(f"*-{script_id}.txt"))
    return found[0].name if found else None


def check_gates_json(r: Report, topic: Path, lesson: Path, names: list[str]) -> None:
    import gates
    import teach
    path = lesson / "gates.json"
    if not exists(r, path, "gates.json"):
        return
    stored = teach.read_json(path)
    script = teach.read_json(lesson / "script.json")
    fresh = gates.assemble(topic, lesson, lesson_kind(lesson), reader_file(topic, script["id"]), "verify")
    for name in names:
        was, now = stored.get(name, {}).get("passed"), fresh.get(name, {}).get("passed")
        hint = (f"gates.json says {was}; run gates.py {topic} {lesson} --reader-file {reader_file(topic, script['id'])} "
                "to record it" if now else f"gates.json says {was}, the evidence now says {now}: "
                f"{gates.why_not(name, fresh.get(name, {}))}; fix that, then run gates.py")
        r.add(was is True and now is True, f"gate {name}", "passed, and the evidence still says so" if was and now else hint)


def storyboard_check(r: Report, lesson: Path) -> None:
    """The storyboard is approved by a person and current (plan 14, part D). A lesson whose script was staged
    before storyboards (no storyboard record in checks/grounding/stage.json, and no storyboard.json) keeps
    its recorded gate as it is: it is not asked for one until its script is staged again."""
    import storyboard
    name = "storyboard approved by a person and current"
    if not storyboard.required(lesson):
        r.add(True, name, "not required: the script was staged before storyboards (checks/grounding/stage.json "
                          "has no storyboard record); staging it again needs one")
        return
    ok, why = storyboard.approval(lesson)
    r.add(ok, name, why)


def check_write_script(r: Report, lesson: Path) -> None:
    import gates
    import teach
    import yaml
    if not exists(r, lesson / "script.json", "script.json"):
        return
    topic = rules.topic_of(lesson)
    script = teach.read_json(lesson / "script.json")
    bundle = teach.load_bundle(topic)["statements"]
    style_file = forms.PLUGIN / "story-styles" / f"{script.get('story_style')}.yaml"
    if not exists(r, style_file, "story style"):
        return
    storyboard_check(r, lesson)
    report = teach.read_json(lesson / "grounding-report.json") if (lesson / "grounding-report.json").exists() else {}
    if report.get("inputs") and report["inputs"] == teach.exact_inputs(lesson, script, bundle):
        # Same script, statements, style, plan and check code: the checks are deterministic, so the recorded
        # result is the result. Running them again would prove nothing more.
        result = report.get("exact_checks", {})
        r.add(report.get("passed_exact") is True and not result.get("problems"),
              "exact checks (recorded by check-script; inputs unchanged)",
              problems_line(result.get("problems", [])) or f"{len(result.get('facts', []))} numbers and names matched")
    else:
        import settle
        _, _, plan, qualifiers = settle.load(lesson)
        result = teach.check_script(script, bundle, yaml.safe_load(style_file.read_text(encoding="utf-8"))["checks"],
                                    plan, qualifiers, **teach.storyboard_args(lesson))
        r.add(not result["problems"], "exact checks (run again now; run teach.py check-script to record them)",
              problems_line(result["problems"]) or f"{len(result['facts'])} numbers and names matched")
    current = script.get("built_from", {}).get("statements") == result.get("built_from", {}).get("statements")
    r.add(current, "built_from matches the cited statements", "check-script wrote it" if current
          else "run teach.py check-script (built_from is missing or old)")
    found = rules.run("write-script", lesson)
    r.add(not found, "script rules", problems_line(found) or "carried example, terms, prerequisite, house style, check questions")
    sample = forms.sample_dir(script) / "script.json"
    r.add(sample.exists(), "sample script to compare with",
          str(sample) if sample.exists() else f"no {sample}: form grounding G11 cannot run")
    form_check(r, "grounding", lesson, verdict="complete")
    judged = gates.judgement_verdict(
        teach.read_json(topic / "evaluation" / "grounding-judgement.json").get(script["id"], {})
        if (topic / "evaluation" / "grounding-judgement.json").exists() else {}, script)
    r.add(judged["passed"], "grounding judgement", judged["result"])
    form_check(r, "reader", lesson, verdict="complete")
    reader = gates.reader_verdict(
        teach.read_json(topic / "evaluation" / "reader" / "reader-report.json")
        if (topic / "evaluation" / "reader" / "reader-report.json").exists() else {},
        reader_file(topic, script["id"]), script, lesson)
    r.add(reader["passed"], "first-time reader", reader["result"])
    check_gates_json(r, topic, lesson, ["script"])


def check_plan_scenes(r: Report, lesson: Path) -> None:
    import rank
    import teach
    if not exists(r, lesson / "scene-plan.json", "scene-plan.json"):
        return
    try:
        kit = rank.load_kit(additions=None)
        found = teach.check_scene_plan(teach.read_json(lesson / "scene-plan.json"), teach.read_json(lesson / "script.json"), kit)
        r.add(not found, "scene plan check (run again now)", problems_line(found) or f"{len(kit)} kit entries")
    except rank.KitError as e:
        r.add(False, "scene plan check (run again now)", f"cannot load the component kit: {e}")
    found = rules.run("plan-scenes", lesson)
    r.add(not found, "scene rules", problems_line(found) or "pictured facts, shown numbers and names, labels, reasons, "
          "one component per thing, the course cast, table and learn list, lines, parts stay, short notes")
    form_check(r, "scene", lesson)


def build_report_stale(data: dict, lesson: Path, steps: int) -> list[str]:
    """build-report.json is the builder's account of one build: it must name the visual result it
    describes (`result <id>` in the visual form's PASS line), and its counts must be this build's. A report left
    from an earlier round passed the gate in the pilot of 2026-12-07."""
    out = []
    current = forms.result_id("visual", lesson)
    if not current:
        out.append("no visual result to compare with")
    elif str(data.get("visual_result", "")) != current:
        out.append(f"visual_result is {data.get('visual_result') or 'missing'}, the current visual result is "
                   f"{current} (`result <id>` in the visual form's PASS line): write the report again for this build")
    if data.get("steps") != steps:
        out.append(f"steps is {data.get('steps')}, the script has {steps}")
    look_file = lesson / "look.json"
    if look_file.exists():
        shots = len(forms.read_json(look_file).get("shots", []))
        if data.get("snapshots_reviewed") != shots:
            out.append(f"snapshots_reviewed is {data.get('snapshots_reviewed')}, look.py took {shots} pictures")
    return out


CODE_STEP = re.compile(r"""['"]?kind['"]?\s*:\s*['"]code['"]""")


def code_runs_row(r: Report, page: Path, js: str) -> None:
    """A page with a code step: its console must be what the program printed (code_runs.py --check)."""
    if not CODE_STEP.search(js):
        return
    import subprocess
    import look
    script = look.engine_scripts(None) / "code_runs.py"
    if not script.exists():
        r.add(False, "code steps ran (code_runs.py --check)", f"no {script}: set LESSON_ENGINE_DIR to the engine")
        return
    done = subprocess.run([sys.executable, str(script), str(page), "--check"], capture_output=True, text=True,
                          encoding="utf-8", errors="replace")
    lines = [ln for ln in (done.stdout + done.stderr).strip().splitlines() if ln.strip()]
    last = lines[-1] if lines else "no output"
    r.add(done.returncode == 0, "code steps ran (code_runs.py --check)", last if done.returncode == 0 else
          f"{problems_line(lines[:-1] or [last], 3)}; run python {script} {page} to write code-runs.js again")


def check_build(r: Report, lesson: Path) -> None:
    import gates
    import look
    import teach
    topic = rules.topic_of(lesson)
    page = lesson / "page"
    if not exists(r, page / "lesson.js", "page/lesson.js"):
        return
    script = teach.read_json(lesson / "script.json")
    statements = teach.load_bundle(topic)["statements"]
    js = (page / "lesson.js").read_text(encoding="utf-8")
    found, recorded = teach.scene_check_status(lesson, statements)
    name = ("scene check on the page (recorded by check-scene; inputs unchanged)" if recorded else
            "scene check on the page (run again now; run teach.py check-scene to record it)")
    r.add(not found, name, problems_line(found) or "every number and name on screen is supported")
    missing = gates.page_text_mismatches(script, js)
    r.add(not missing, "page text matches the script", problems_line(missing) or "word for word")
    code_runs_row(r, page, js)
    if (page / "voice" / "voice.json").exists():   # the optional voice (page_voice.py)
        import page_voice
        spoken = page_voice.mismatches(lesson)
        r.add(not spoken, "voice says the step cards", problems_line(spoken) or "word for word, files and hashes agree")
    if not exists(r, lesson / "look.json", "look.json (look.py)"):
        pass
    else:
        rec = teach.read_json(lesson / "look.json")
        js_ok = rec.get("lesson_js_sha256") == forms.sha256_file(page / "lesson.js")
        dist = rec.get("dist") or []
        dist_ok = bool(dist) and all((lesson / d["file"]).exists() and forms.sha256_file(lesson / d["file"]) == d["sha256"]
                                     for d in dist)
        r.add(js_ok and dist_ok, "look.json is current", "page and build unchanged since look.py"
              if js_ok and dist_ok else "lesson.js or the built page changed: run look.py again")
        audit = rec.get("audit", {})
        r.add(audit.get("passed") is True, "engine audit", (audit.get("output") or "no output").splitlines()[-1][:160]
              if audit.get("passed") else f"{audit.get('warnings', 0)} warning(s): " + (audit.get("output") or "")[-160:])
        want = look.expected_shots(len(script["steps"]), look.beat_counts(page))
        have = {s["file"]: s for s in rec.get("shots", [])}
        bad = []
        for w in want:
            f = lesson / w["file"]
            s = have.get(w["file"])
            if s is None or not f.exists() or forms.sha256_file(f) != s["sha256"] or forms.png_size(f) != (w["width"], w["height"]):
                bad.append(w["file"])
        r.add(not bad, "pictures of every step, both sizes, both themes" + (", and at each beat" if any("beat" in w for w in want) else ""),
              f"{len(want)} pictures" if not bad else f"missing or changed: {problems_line(bad, 4)}")
        if "page_checks" in rec:
            failed = forms.page_check_failures(lesson)
            advisory = [c["name"] for c in rec["page_checks"] if not c.get("passed") and c["name"] in forms.ADVISORY_PAGE_CHECKS]
            r.add(not failed, "page checks in a headless browser (look.py)", problems_line(failed) or
                  "Next, Back, Replay, Play all, theme toggle, every part reachable at 1280x720"
                  + ("; beats follow the voice" if any(c["name"] == "beats follow the voice" for c in rec["page_checks"]) else "")
                  + (f"; advisory, not passed: {', '.join(advisory)}" if advisory else "; phone width clean"))
        else:   # a page checked before look.py drove it: the visual checker answered V7 and V8 then
            answered = forms.checks_dir("visual", lesson) / "run-1" / "answer.json"
            v7 = any(u.get("answers", {}).get("V7") == "yes"
                     for u in (forms.read_json(answered).get("units", []) if answered.exists() else []))
            r.add(v7, "page checks", "controls passed V7 of the visual form (look.py had not checked them yet)" if v7
                  else "look.json has no page checks: run look.py again")
    sample = forms.sample_dir(script) / "look"
    pictures = sorted(sample.rglob("*.png")) if sample.exists() else []
    r.add(bool(pictures), "sample pictures to compare with",
          f"{len(pictures)} pictures in {sample}" if pictures else f"no pictures in {sample}: form visual V9 cannot run")
    form_check(r, "visual", lesson)
    rep = lesson / "build-report.json"
    if exists(r, rep, "build-report.json"):
        data = teach.read_json(rep)
        r.add(isinstance(data.get("could_not_do"), list), "build report lists what could not be done",
              f"{len(data.get('could_not_do') or [])} item(s)")
        stale = build_report_stale(data, lesson, len(script["steps"]))
        r.add(not stale, "build report is of this build", problems_line(stale) or
              "names the current visual result, the steps and the pictures look.py took")
    check_gates_json(r, topic, lesson, ["script", "scene", "build"])


def check_publish(r: Report, topic: Path) -> None:
    import teach
    found = rules.run("publish", topic)
    r.add(not found, "release rules", problems_line(found) or "public sources, freshness on the newest version, offline site")
    newest_gate = 0.0
    for course in sorted((topic / "courses").glob("*/course.json")):
        meta = teach.read_json(course)
        for slug in meta.get("lessons", []):
            lesson = course.parent / "lessons" / slug
            sub = verify("build", lesson)
            bad = sub.failed()
            r.add(not bad, f"lesson {course.parent.name}/{slug}", "build stage PASS" if not bad
                  else f"build stage FAIL ({len(bad)}): {problems_line([n for _, n, _ in bad], 4)}")
            if (lesson / "gates.json").exists():
                newest_gate = max(newest_gate, (lesson / "gates.json").stat().st_mtime)
        published = any("published" in t for t, _ in changelog_titles(course.parent))
        r.add(published, f"course {course.parent.name} changelog", "release entry found" if published
              else "no \"... published\" entry (teach.py log)")
    index = Path("site") / "index.html"
    if exists(r, index, "site built"):
        r.add(index.stat().st_mtime >= newest_gate, "site built after the newest gate evidence",
              "current" if index.stat().st_mtime >= newest_gate else "run site.py again")


STAGE_FORMS = {"ingest": ["statements"], "evaluate": ["judgments"], "plan-course": ["course-plan"],
               "write-script": ["grounding", "reader"], "plan-scenes": ["scene"], "build": ["visual"], "publish": []}


def cost_line(stage: str, target: Path) -> str:
    """The stage's checker cost, from the cost.json forms.py writes (information, not a check)."""
    totals = {"rounds": 0, "checker_runs": 0, "units_sent": 0, "closed_by_script_or_kept": 0, "repairs": 0, "tokens": 0}
    known = []
    low = high = 0.0
    exact = True
    for name in STAGE_FORMS.get(stage, []):
        path = forms.cost_path(name, target)
        data = (forms.read_json(path)["forms"].get(name) or {}) if path.exists() else {}
        if not data.get("rounds"):
            continue
        t = forms.cost_totals(data["rounds"])   # again now, so the prices are today's table in RULES.md
        for k in totals:
            totals[k] += t.get(k, 0)
        known.append(f"{name} {t.get('tokens_known_for', '')}")
        low, high = low + t["dollars_low"], high + t["dollars_high"]
        done, of = (int(x) for x in re.findall(r"\d+", t["split_known_for"])[:2])
        exact = exact and done == of
    # agents that fill no form (the question writer and the answering agents of evaluate), recorded with
    # forms.py tokens <role> <topic>; they live in the cost.json of the stage's form
    others = ""
    roles = sorted({r for r, s in forms.AGENT_ROLES.items() if s == stage})
    if roles:
        path = forms.cost_path(STAGE_FORMS[stage][0], target)
        agents = ((forms.read_json(path).get("agents") or {}).get(stage) or []) if path.exists() else []
        if agents:
            a = forms.agent_totals(agents)
            totals["tokens"] += a["tokens"]
            low, high = low + a["dollars_low"], high + a["dollars_high"]
            done, of = (int(x) for x in re.findall(r"\d+", a["split_known_for"])[:2])
            exact = exact and done == of
            known.append(f"other agents {a['agents']} of {a['agents']}")
            others = (f", {a['agents']} other agent(s) ({', '.join(f'{r} {n}' for r, n in a['roles'].items())})")
        else:
            others = (f" (other agents: none recorded: forms.py tokens <{'|'.join(roles)}> {target} --tokens <n> "
                      f"after each)")
    money = (f"; {forms.dollars_text(low, high, exact)} at list prices"
             + ("" if exact else " (split unknown for some runs: record it with forms.py tokens --input ... for an exact figure)")
             if known else "")
    return (f"COST {stage}: {totals['rounds']} checker round(s), {totals['checker_runs']} checker run(s), "
            f"{totals['repairs']} repair turn(s){others}, {totals['units_sent']} units sent, "
            f"{totals['closed_by_script_or_kept']} closed by script or kept, {totals['tokens']} tokens"
            + (f" (tokens known: {'; '.join(known)})" if known else " (no cost.json)") + money)


CHECKERS = {"ingest": check_ingest, "evaluate": check_evaluate, "plan-course": check_plan_course,
            "write-script": check_write_script, "plan-scenes": check_plan_scenes, "build": check_build,
            "publish": check_publish}


def verify(stage: str, target: Path) -> Report:
    r = Report()
    if not target.exists():
        r.add(False, "target", f"{target} does not exist")
        return r
    dep = DEPENDS.get(stage)
    if dep:
        dep_target = rules.topic_of(target) if dep == "ingest" else target
        sub = verify(dep, dep_target)
        bad = sub.failed()
        r.add(not bad, f"earlier stage {dep}", "PASS" if not bad else
              f"FAIL ({len(bad)} of {len(sub.rows)}: {problems_line([n for _, n, _ in bad], 5)})")
    try:
        CHECKERS[stage](r, target)
    except (OSError, ValueError, KeyError) as e:
        r.add(False, "evidence readable", f"{type(e).__name__}: {e}")
    return r


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("stage", choices=STAGES)
    ap.add_argument("target", type=Path)
    ap.add_argument("--workspace", type=Path, help="folder holding the topic folders (default: the current folder)")
    a = ap.parse_args()
    if a.workspace:
        os.chdir(a.workspace)
    r = verify(a.stage, a.target)
    for ok, name, detail in r.rows:
        print(f"{'PASS' if ok else 'FAIL'} {name}: {detail}")
    print(cost_line(a.stage, a.target))
    for line in forms.reset_lines(STAGE_FORMS.get(a.stage, []), a.target):   # information, not a check
        print(f"budget reset: {line}")
    bad = r.failed()
    print(f"verify_stage {a.stage} {a.target}: " + ("PASS" if not bad else f"FAIL ({len(bad)} of {len(r.rows)} checks failed)"))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
