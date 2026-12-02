"""The picture a lesson shows, beyond its facts: the rules a Sonnet builder fell short of while every
gate passed (the summary table and learn list, lines between parts, parts that stay, short notes), the
course's shared cast, and the messages and helpers that keep a builder from guessing. The plan and
script are the walkthrough sample's (plugin/samples/walkthrough), so these run in an installed copy too."""
import copy
import json
from pathlib import Path

import pytest

import conftest  # noqa: F401  (puts the scripts on the path)
from conftest import PLUGIN

import forms
import gates
import rank
import rules
import teach

SAMPLE = PLUGIN / "samples" / "walkthrough"


def plan():
    return json.loads((SAMPLE / "scene-plan.json").read_text(encoding="utf-8"))


def has(found, words):
    return any(words in f for f in found)


# ---------- the picture rules ----------

def test_the_sample_passes_the_picture_rules_with_no_advisory():
    assert rules.picture_rules(plan(), course_lesson=True) == []
    assert rules.picture_advisories(plan()) == []


def test_a_course_lesson_needs_its_table_and_learn_list_and_a_note_does_not():
    p = plan()
    del p["page"]["table"], p["page"]["learn"]
    found = rules.picture_rules(p, course_lesson=True)
    assert has(found, "page.table") and has(found, "page.learn")
    assert rules.picture_rules(p, course_lesson=False) == []


def test_a_lesson_with_no_line_fails_unless_it_says_why():
    p = plan()
    for sp in p["steps"]:
        sp["connections"] = []
        sp["packets"] = []
        sp.pop("beats", None)
    assert has(rules.picture_rules(p, True), "no line joins any two parts")
    p["unlinked"] = "the cited statements join no two parts"
    assert not has(rules.picture_rules(p, True), "no line joins")


def test_lines_are_lesson_wide_as_the_engine_draws_them():
    """A link listed in step 2 is drawn in step 1 too when both ends are on screen there."""
    p = plan()
    p["steps"][0]["on_screen"] = ["program", "agent", "model"]
    views = rules.step_views(p)
    assert ("agent", "program") in views[0]["lines"]


def test_two_lit_parts_need_a_line_or_a_reason():
    p = plan()
    for sp in p["steps"]:
        sp["connections"] = []
    p["steps"][1]["connections"] = [{"from": "agent", "to": "model", "style": "call-and-reply"}]
    p["steps"][0]["status"] = {"program": "active", "model": "error"}   # step 1 shows no agent: no line yet
    found = rules.picture_rules(p, True)
    assert has(found, "step 1: model, program are lit and no line joins")
    p["steps"][0]["unlinked"] = "nothing joins the program and the model yet: that is the problem"
    assert not has(rules.picture_rules(p, True), "step 1:")


def test_a_part_never_leaves_the_screen():
    p = plan()
    p["steps"][3]["on_screen"] = [t for t in p["steps"][3]["on_screen"] if t != "instructions"]
    found = rules.picture_rules(p, True)
    assert has(found, "step 4: instructions left the screen")


def test_notes_are_short_labels():
    p = plan()
    p["steps"][0]["notes"][0]["text"] = "one\ntwo\nthree"
    assert has(rules.picture_rules(p, True), "has 3 lines")
    p = plan()
    p["steps"][0]["notes"][0]["text"] = "a note that runs on for far more than ten words in all"
    assert has(rules.picture_rules(p, True), "13 words")
    p = plan()
    on = p["steps"][0]["on_screen"][0]
    p["steps"][0]["notes"] = [{"on": on, "text": f"note {k}"} for k in range(3)]
    assert has(rules.picture_rules(p, True), "3 notes; at most 2")


def test_lines_and_no_packet_is_advice_not_a_failure():
    p = plan()
    for sp in p["steps"]:
        sp["packets"] = []
        sp["beats"] = [b for b in sp.get("beats", []) if b["action"] != "send"]
    assert rules.picture_advisories(p) and rules.picture_rules(p, True) == []


def test_the_converter_accepts_the_unlinked_reasons():
    import scene_to_lesson as s2l
    assert "unlinked" in s2l.PLAN_KEYS and "unlinked" in s2l.STEP_KEYS


# ---------- the cast ----------

CAST = {"things": {"program": {"label": "Dice game", "component": "your-program", "at": [0, 0]},
                   "agent": {"label": "Agent", "component": "agent", "at": [6.6, 0]},
                   "model": {"label": "Model (LLM)", "component": "language-model", "at": [13.2, 0]}}}


def test_a_lesson_drawn_from_the_cast_passes():
    assert rules.cast_rules(plan(), "01-running-an-agent", CAST, {}) == []


def test_a_cast_thing_keeps_its_label_component_and_place():
    p = plan()
    p["things"]["agent"]["label"] = "Agent harness"
    p["things"]["model"]["at"] = [14, 0]
    found = rules.cast_rules(p, "01-running-an-agent", CAST, {})
    assert has(found, "thing agent: label \"Agent harness\", the cast has \"Agent\"")
    assert has(found, "thing model: at [14, 0], the cast has [13.2, 0]")


def test_a_kept_entry_holds_only_for_its_own_lesson():
    cast = copy.deepcopy(CAST)
    cast["kept"] = {"01-running-an-agent": {"model": {"at": [14, 0]}}}
    p = plan()
    p["things"]["model"]["at"] = [14, 0]
    assert rules.cast_rules(p, "01-running-an-agent", cast, {}) == []
    assert rules.cast_rules(p, "02-other", cast, {})


def test_a_recurring_thing_belongs_in_the_cast():
    other = {"things": {"messages": {"label": "Messages", "component": "message-history", "at": [9.9, 6.0]}}}
    found = rules.cast_rules(plan(), "01-running-an-agent", CAST, {"02-using-tools": other})
    assert has(found, "thing messages: also in 02-using-tools, and not in the cast")


def test_a_new_part_does_not_stand_in_for_a_cast_part():
    """Sonnet's lesson 5 drew its own "Agent" while the course's "Agent harness" was left out."""
    cast = copy.deepcopy(CAST)
    cast["things"]["harness"] = cast["things"].pop("agent")
    found = rules.cast_rules(plan(), "01-running-an-agent", cast, {})
    assert has(found, "thing agent: a new part with component agent, the cast's harness") and has(found, "never draws its own copy")


def test_no_cast_file_is_a_problem_that_says_what_to_do():
    found = rules.cast_rules(plan(), "01-running-an-agent", None, {})
    assert has(found, "no cast.json") and has(found, "--from-lessons")


def test_the_cast_file_shape_is_checked():
    bad = {"things": {"agent": {"label": "", "component": "robot", "at": [1]}}, "kept": {"99-x": {"nope": {}}}}
    found = teach.cast_problems(bad, {"agent", "language-model"}, {"01-a"})
    assert has(found, "no label") and has(found, "\"robot\" is not in the component kit") and has(found, "no place")
    assert has(found, "kept entry for 99-x") and has(found, "nope is not a cast thing")
    assert teach.cast_problems(CAST, {"your-program", "agent", "language-model"}, set()) == []


def test_a_cast_is_made_from_the_lessons_most_draw(tmp_path):
    course = tmp_path / "courses" / "c"
    one = plan()
    two = copy.deepcopy(one)
    two["things"]["agent"]["at"] = [7, 0]
    three = copy.deepcopy(one)
    for name, p in (("01-a", one), ("02-b", two), ("03-c", three)):
        (course / "lessons" / name).mkdir(parents=True)
        (course / "lessons" / name / "scene-plan.json").write_text(json.dumps(p), encoding="utf-8")
    (course / "course.json").write_text(json.dumps({"lessons": ["01-a", "02-b", "03-c"]}), encoding="utf-8")
    cast, notes = teach.generate_cast(course)
    assert cast["things"]["agent"]["at"] == [6.6, 0]          # two of three lessons
    assert "kept" not in cast                                  # no lesson's scene form has passed
    assert any("02-b: agent differs from the cast in at" in n for n in notes)


# ---------- messages a builder had to guess at ----------

def test_the_build_gate_reads_the_audit_look_py_recorded(tmp_path):
    (tmp_path / "look.json").write_text(json.dumps({"audit": {"passed": True, "output": "x\nlesson OK: 6 nodes, 6 steps, no overlaps"}}),
                                        encoding="utf-8")
    assert gates.build_audit(tmp_path, "") == (True, "lesson OK: 6 nodes, 6 steps, no overlaps")
    (tmp_path / "look.json").write_text(json.dumps({"audit": {"passed": False, "warnings": 1, "output": "warning: a tag"}}),
                                        encoding="utf-8")
    ok, why = gates.build_audit(tmp_path, "lesson OK no overlaps")
    assert not ok and "run look.py" in why
    (tmp_path / "look.json").unlink()
    assert gates.build_audit(tmp_path, "")[1] == "no look.json: run look.py"


def test_a_failed_gate_says_which_part_failed():
    line = gates.why_not("build", {"result": "no look.json: run look.py", "text_mismatches": ["step 2: \"x...\""]})
    assert "engine audit: no look.json" in line and "page text differs" in line
    assert "first-time reader: missing" in gates.why_not("script", {"exact_checks": "passed", "grounding_judgement": "0 blocking",
                                                                    "first_time_reader": "missing"})


def test_the_checker_message_carries_the_absolute_run_folder(tmp_path):
    run = tmp_path / "checks" / "scene" / "run-1"
    run.mkdir(parents=True)
    prompt = forms.checker_prompt("scene", run)
    text = prompt.read_text(encoding="utf-8")
    assert prompt.parent == run.parent and "{RUN}" not in text and str(run.resolve()) in text
    assert not text.startswith("# Prompt")          # only the part after the --- line is sent


def test_a_seen_line_names_a_part_of_its_own_step(tmp_path):
    (tmp_path / "scene-plan.json").write_text(json.dumps(plan()), encoding="utf-8")
    unit = {"id": "pictures/1280x720-light/step-01.png", "step": 1, "seen": "the dice game waits and the model stands apart"}
    assert forms.seen_names_a_part(unit, tmp_path) == []
    unit["seen"] = "the instructions card shows the rules for the game"
    assert forms.seen_names_a_part(unit, tmp_path)   # instructions arrive in step 3


def test_rank_brief_lists_what_a_choice_needs():
    cards = [{"id": "agent", "summary": "A program that acts.", "not_for": ["the model (use language-model)"],
              "confused_with": [{"id": "language-model", "choose_this_when": "it acts and loops"},
                                {"id": "runner", "choose_this_when": "a model decides"}]},
             {"id": "language-model", "summary": "Turns text into text."}]
    text = rank.brief(cards)
    assert "1. agent: A program that acts." in text and "rather than language-model: choose this when it acts" in text
    assert "runner" not in text                       # not among the hits listed


def test_rank_help_names_the_kit_look():
    import subprocess
    import sys
    out = subprocess.run([sys.executable, str(Path(rank.__file__)), "--help"], capture_output=True, text=True).stdout
    assert "kit (the scene plans' name)" in " ".join(out.split()) and "--brief" in out


# ---------- course lines ----------

def lines_cast():
    cast = copy.deepcopy(CAST)
    cast["lines"] = [{"from": "agent", "to": "model", "style": "external-call"}]
    return cast


def test_a_lesson_that_shows_both_ends_draws_the_course_line():
    """Sonnet's second lesson 5 drew no line at all, with one plan-level "unlinked" sentence."""
    p = plan()
    for sp in p["steps"]:
        sp["connections"] = [c for c in sp.get("connections", []) if "model" not in (c.get("from"), c.get("to"))]
    p["unlinked"] = "no cited statement says what joins two of these parts"
    found = rules.cast_rules(p, "01-running-an-agent", lines_cast(), {})
    assert has(found, "course line agent - model (external-call): both ends are on screen from step 2")
    assert has(found, "\"unlinked\" does not excuse it")
    assert rules.cast_rules(plan(), "01-running-an-agent", lines_cast(), {}) == []


def test_a_course_line_keeps_its_style_and_a_kept_entry_holds_for_its_lesson():
    cast = lines_cast()
    cast["lines"][0]["style"] = "call-and-reply"
    assert has(rules.cast_rules(plan(), "01-running-an-agent", cast, {}), "style external-call, the cast has call-and-reply")
    cast["kept_lines"] = {"01-running-an-agent": [["agent", "model"]]}
    assert rules.cast_rules(plan(), "01-running-an-agent", cast, {}) == []


def test_unlinked_with_lines_is_a_contradiction():
    p = plan()
    p["unlinked"] = "nothing joins"
    assert has(rules.picture_rules(p, True), "the plan's \"unlinked\" says the lesson draws no line")


def test_a_lesson_only_part_with_no_line_gets_advice():
    p = plan()
    p["things"]["clock"] = {"label": "Clock", "component": "timer", "at": [0, 6]}
    assert has(rules.lesson_part_advisories(p, CAST), "lesson-only part clock has no line")
    p["steps"][1]["connections"].append({"from": "clock", "to": "agent", "style": "one-way-message"})
    assert not has(rules.lesson_part_advisories(p, CAST), "part clock")


def test_course_lines_are_made_from_the_lessons_that_join_them(tmp_path):
    course = tmp_path / "courses" / "c"
    one, two, three = plan(), plan(), plan()
    for sp in three["steps"]:
        sp["connections"] = [c for c in sp.get("connections", []) if "model" not in (c.get("from"), c.get("to"))]
    for name, p in (("01-a", one), ("02-b", two), ("03-c", three)):
        (course / "lessons" / name).mkdir(parents=True)
        (course / "lessons" / name / "scene-plan.json").write_text(json.dumps(p), encoding="utf-8")
    (course / "course.json").write_text(json.dumps({"lessons": ["01-a", "02-b", "03-c"]}), encoding="utf-8")
    lines, kept, notes = teach.generate_lines(course, CAST["things"])
    assert {(ln["from"], ln["to"]) for ln in lines} >= {("agent", "model")}
    assert not kept and any("03-c: shows agent and model without the course line" in n for n in notes)


def test_the_cast_file_checks_its_lines():
    cast = lines_cast()
    cast["lines"].append({"from": "agent", "to": "nobody", "style": "sync"})
    cast["kept_lines"] = {"01-a": [["agent", "program"]]}
    found = teach.cast_problems(cast, {"your-program", "agent", "language-model"}, {"01-a"}, {"sync"})
    assert has(found, "line 2 must join two cast things") and has(found, "style \"external-call\" is not a kit connection")
    assert has(found, "kept_lines 01-a: ['agent', 'program'] is not a course line")


def test_moving_parts_keeps_the_scene_verdicts():
    """Lesson 4's layout-only fix (parts moved, no word changed) re-sent every scene unit (81K tokens). No
    scene question judges where a part stands; the visual form does."""
    a, b = plan(), plan()
    b["things"]["agent"]["at"] = [7, 1]
    b["layout"] = "everything moved"
    assert forms.scene_data_from(a, {"steps": []}, {}) == forms.scene_data_from(b, {"steps": []}, {})
    b["things"]["agent"]["label"] = "Agent harness"
    assert forms.scene_data_from(a, {"steps": []}, {}) != forms.scene_data_from(b, {"steps": []}, {})


def test_the_visual_unit_count_adds_up():
    """Sonnet's stage said 35 units, its checker counted 30 pictures and its build report 34."""
    units = ([{"id": f"pictures/1280x720-light/step-0{k}.png"} for k in range(1, 7)]
             + [{"id": f"pictures/1440x900-dark/step-0{k}-dark.png"} for k in range(1, 7)]
             + [{"id": f"pictures/beats-1280x720-light/step-01-beat-{k}.png"} for k in range(3)] + [{"id": "lesson"}])
    assert forms.unit_breakdown(units) == (" = 12 step pictures (6 in 1280x720-light, 6 in 1440x900-dark) + 3 beat "
                                           "pictures + 1 lesson question (V9)")
    assert forms.unit_breakdown([{"id": "step 1"}]) == ""


def test_a_cast_part_may_go_by_its_general_label():
    """Lesson 5's sources speak of "an instruction file" in general; the cast's part is CLAUDE.md. The cast
    names the wider label once, and a lesson uses the same part (id, component, place) under it."""
    cast = copy.deepcopy(CAST)
    cast["things"]["agent"]["general_label"] = "Agent program"
    p = plan()
    p["things"]["agent"]["label"] = "Agent program"
    assert rules.cast_rules(p, "01-running-an-agent", cast, {}) == []
    p["things"]["agent"]["label"] = "Something else"
    assert has(rules.cast_rules(p, "01-running-an-agent", cast, {}), "thing agent: label")
    assert teach.cast_problems(cast, {"your-program", "agent", "language-model"}, set()) == []


def test_a_cast_that_fills_the_screen_is_told_so():
    """The harness cast spreads 14 across on a 7 grid: a lesson showing all of it had no room for its own
    three parts (Sonnet dropped Bash to pass the 9 px floor)."""
    full = {"things": {"a": {"at": [0, 0]}, "b": {"at": [7, 0]}, "c": {"at": [14, 0]}, "d": {"at": [7, -7]},
                       "e": {"at": [0, -7]}, "f": {"at": [14, 7]}}}
    line = teach.cast_room(full)[0]
    assert "14 grid units left to right" in line and "28 top to bottom" in line and "about 6 apart" in line
    six = {"things": {k: {"at": [x * 6 / 7, y * 6 / 7]} for k, (x, y) in
                      ((k, t["at"]) for k, t in full["things"].items()) if k != "f"}}
    assert teach.cast_room(six) == []          # 12 across, 18 top to bottom: a column and a row stay free


def test_a_course_lesson_without_beats_gets_advice(tmp_path):
    lesson = tmp_path / "c" / "lessons" / "01-a"
    lesson.mkdir(parents=True)
    (tmp_path / "c" / "course.json").write_text("{}", encoding="utf-8")
    p = plan()
    for sp in p["steps"]:
        sp.pop("beats", None)
    (lesson / "scene-plan.json").write_text(json.dumps(p), encoding="utf-8")
    assert has(rules.advisories("plan-scenes", lesson), "a course lesson with no beats")
    (lesson / "scene-plan.json").write_text(json.dumps(plan()), encoding="utf-8")
    assert not has(rules.advisories("plan-scenes", lesson), "no beats")


def test_a_course_line_is_listed_for_the_scene_checker_as_settled(tmp_path):
    """3 of 3 scene checkers rejected the course's harness - Claude line in Sonnet's lesson 5 (S1: no cited
    statement). The unit now lists it as a course line, and the prompt says the course backs it."""
    lesson = tmp_path / "c" / "lessons" / "01-a"
    lesson.mkdir(parents=True)
    (tmp_path / "c" / "course.json").write_text("{}", encoding="utf-8")
    (tmp_path / "c" / "cast.json").write_text(json.dumps(lines_cast()), encoding="utf-8")
    found = forms.course_lines_by_step(lesson, plan())
    assert found[2] == ["agent - model (external-call)"] and 1 not in found      # step 1 shows no agent
    prompt = (PLUGIN / "skills" / "plan-scenes" / "prompts" / "check-scenes.md").read_text(encoding="utf-8")
    assert "course_lines" in prompt and "settled by the course" in prompt


def test_the_skill_examples_name_only_kit_packets_and_styles():
    """plan-scenes once named an `input` packet; the kit's packets are request, response, event, failure
    and batch. Every packet kind and connection style the scene docs name must be a kit id."""
    import re
    try:
        kit = rank.load_kit(additions=None)
    except rank.KitError:
        pytest.skip("no component kit here")
    kinds = {e["id"] for e in kit if e.get("type") == "packet"}
    styles = {e["id"] for e in kit if e.get("type") == "connection"}
    docs = [PLUGIN / "skills" / "plan-scenes" / "SKILL.md", PLUGIN / "skills" / "plan-course" / "SKILL.md",
            PLUGIN / "skills" / "build" / "SKILL.md", PLUGIN / "scripts" / "scene_to_lesson.md",
            PLUGIN / "samples" / "walkthrough" / "README.md"]
    bad = []
    for doc in docs:
        text = doc.read_text(encoding="utf-8")
        for k in re.findall(r'"kind": "([a-z-]+)"', text) + re.findall(r"`([a-z-]+)` packet", text):
            if k not in kinds:
                bad.append(f"{doc.name}: packet kind {k}")
        for st in re.findall(r'"style": "([a-z-]+)"', text):
            if st not in styles:
                bad.append(f"{doc.name}: connection style {st}")
    assert not bad, bad


def test_the_audit_says_what_crowds_a_note():
    """Sonnet rebuilt the page five times guessing at "no side is free"; look.py --audit-only runs in under a
    second and names the parts next to the note's part and the clear sides."""
    import look
    p = plan()
    audit = 'step 5: the note "talks to" on "Messages" overlaps "Agent"; no side is free: move the nodes apart or shorten the note'
    hint = look.crowding(p, audit)[0]
    assert hint.startswith("step 5, note on messages: parts within one grid step on screen:")
    assert "agent" in hint and "full grid step" in hint
    assert look.crowding(p, "lesson OK: 5 nodes, 8 steps, no overlaps") == []


def test_a_dispute_message_says_only_the_flagged_units_are_in_the_answer(tmp_path):
    """The dispute message said "answer every question of every unit" while its answer.json held one unit."""
    run = tmp_path / "checks" / "scene" / "run-2"
    run.mkdir(parents=True)
    (run / "answer.json").write_text(json.dumps({"units": [{"id": "step 3", "answers": {"S1": ""}}]}), encoding="utf-8")
    (run.parent / "stage.json").write_text(json.dumps({"dispute": {"runs": [2, 3]}}), encoding="utf-8")
    text = forms.checker_prompt("scene", run).read_text(encoding="utf-8")
    assert "every question of every unit" not in text and "Answer every question in `answer.json`" in text
    assert "only the 1 unit(s) an earlier checker flagged (step 3)" in text
    first = tmp_path / "checks" / "scene" / "run-1"
    first.mkdir()
    assert "This is a dispute round" not in forms.checker_prompt("scene", first).read_text(encoding="utf-8")


def test_a_spread_too_wide_for_9_px_is_flagged_at_plan_time():
    """Sonnet learned of the 9 px floor only at build. 21 across (x - y from 0 to 21) measured 8.1 px."""
    p = plan()
    assert rules.spread_advisories(p) == []
    p["things"]["model"]["at"] = [21, 0]
    found = rules.spread_advisories(p)
    assert has(found, "step 1: its parts spread 21 grid units left to right") and has(found, "likely fail")
    assert has(rules.picture_advisories(p), "labels readable")
