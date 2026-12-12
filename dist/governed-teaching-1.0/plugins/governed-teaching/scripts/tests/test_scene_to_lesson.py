import copy
import json
import os
import shutil
import sys
from pathlib import Path

import pytest

from conftest import HAS_PILOT, TOPIC, WORKSPACE  # noqa: E402

import scene_to_lesson as s2l  # noqa: E402
import gates  # noqa: E402

ENGINE = WORKSPACE.parent / s2l.ENGINE_IN_SKILL
if not HAS_PILOT or not (ENGINE / "shapes.js").exists():
    pytest.skip("needs the pilot workspace and the system-lessons engine next to it", allow_module_level=True)
os.environ.setdefault("LESSON_ENGINE_DIR", str(ENGINE))

LESSON = TOPIC / "courses" / "how-agents-work" / "lessons" / "01-running-an-agent"
# Lesson 1's pilot scene plan and its player-look page, frozen here: the live course has since moved on
# (kit look, build fields in the plan), and these tests are about turning the pilot plan into that page.
PILOT = Path(__file__).resolve().parent / "fixtures" / "pilot-01"
PILOT_PLAN = PILOT / "scene-plan.json"
PILOT_PAGE = PILOT / "lesson.js"

# What lesson 1's scene plan lacked for the page (see scene_to_lesson.md), added to a copy of it.
ADDITIONS = {
    "look": "player",
    "page": {
        "eyebrow": "Pydantic AI", "code_title": "Dice game",
        "table": {"title": "Parts of a run", "rows": [
            {"id": "agent", "label": "Agent"}, {"id": "instructions", "label": "Instructions"},
            {"id": "model", "label": "Model"}, {"id": "run", "label": "Run"}, {"id": "output", "label": "Output"}]},
        "learn": [{"question": 1, "step": 3}, {"question": 2, "step": 6}, {"question": 3, "step": 7}],
    },
    "things": {"program": {"at": [0, 0]}, "agent": {"at": [6.6, 0]}, "model": {"at": [13.2, 0]},
               "instructions": {"at": [6.6, -3.6]}, "messages": {"at": [9.9, 6.0], "shape": {"hx": 2.5, "hy": 0.62}}},
    "steps": [
        {"short": "A question", "tag": "Problem"},
        {"short": "The agent", "tag": "Concept",
         "connections": ["program - agent", {"from": "agent", "to": "model", "style": "external"}],
         "row": "agent", "values": {"agent": "a container"},
         "notes": [{"text": "a container\nfor components", "tone": "accent"}]},
        {"short": "Instructions", "tag": "How it works", "row": "instructions", "values": {"instructions": "set the rules"},
         "status": {"instructions": "active", "program": "dim", "model": "dim"},
         "notes": [{"text": "written by\nthe developer", "tone": "accent"}]},
        {"short": "The model", "tag": "How it works", "row": "model", "values": {"model": "swappable"},
         "status": {"model": "active", "program": "dim"}, "notes": [{"text": "swappable\nwith a string", "tone": "accent"}]},
        {"short": "Run", "tag": "How it works", "row": "run", "values": {"run": "a conversation"}, "queues": {"messages": 2},
         "notes": [{"text": "a run is\na conversation", "tone": "event"}],
         "packets": [{"from": "program", "to": "agent", "label": "player's message", "dur": 1200},
                     {"from": "agent", "to": "model", "label": "prompts + user message", "dur": 1400}]},
        {"short": "The run ends", "tag": "How it works", "row": "output", "values": {"output": "final value"},
         "queues": {"messages": 3}, "status": {"model": "active", "program": "dim"}, "notes": [{"tone": "ok"}],
         "packets": [{"from": "model", "to": "agent", "kind": "res", "label": "plain text", "dur": 1400}]},
        {"short": "Read the answer", "tag": "How it works", "row": "output",
         "status": {"program": "ok", "model": "dim"}, "notes": [{"tone": "ok"}],
         "packets": [{"from": "agent", "to": "program", "kind": "res", "label": "result", "dur": 1400}]},
        {"short": "How long?", "tag": "Recap", "row": "run", "queues": {"messages": 99},
         "status": {"messages": "active", "program": "dim"},
         "notes": [{"text": "no limit on messages\nin a run", "tone": "bad"}],
         "packets": [{"from": "agent", "to": "model", "dur": 520}, {"from": "model", "to": "agent", "kind": "res", "dur": 520}] * 3},
    ],
}


def merge(base, over):
    if isinstance(base, dict) and isinstance(over, dict):
        return {**base, **{k: merge(base[k], v) if k in base else v for k, v in over.items()}}
    if isinstance(base, list) and isinstance(over, list) and over and all(isinstance(x, dict) for x in base + over):
        return [merge(base[i], o) if i < len(base) else o for i, o in enumerate(over)] + base[len(over):]
    return over


def inputs():
    script = json.loads((LESSON / "script.json").read_text(encoding="utf-8"))
    plan = merge(json.loads(PILOT_PLAN.read_text(encoding="utf-8")), copy.deepcopy(ADDITIONS))
    return script, plan


def test_page_words_come_from_the_script():
    script, plan = inputs()
    lesson = s2l.build(script, plan)
    assert lesson["title"] == script["title"] and lesson["summary"] == script["question"]
    for step, ss in zip(lesson["steps"], script["steps"]):
        assert step["title"] == ss["title"]
        expected = ["<p>" + s2l.paragraph(p) + "</p>" for p in ss["body"]]
        if ss.get("background"):
            expected.append(f"<p class=\"background\"><em>{s2l.BACKGROUND}</em> " + s2l.paragraph(ss["background"]) + "</p>")
        assert step["body"] == "".join(expected)
        assert ("key" in step) == ("note" in ss)
    assert gates.page_text_mismatches(script, s2l.render(lesson, "test")) == []
    assert s2l.foreign_text(lesson, script, plan) == []


def test_scene_plan_cannot_supply_script_words():
    script, plan = inputs()
    plan["steps"][1]["body"] = "Agents are magic."
    with pytest.raises(s2l.PlanError, match="unknown field"):
        s2l.build(script, plan)


def test_invented_words_are_caught():
    script, plan = inputs()
    lesson = s2l.build(script, plan)
    lesson["steps"][2]["notes"][0]["text"] = "set by the model"
    lesson["steps"][4]["flows"].items[0]["label"] = "a secret"
    problems = s2l.foreign_text(lesson, script, plan)
    assert len(problems) == 2 and "set by the model" in problems[0] and "a secret" in problems[1]


def test_unknown_component_fails():
    script, plan = inputs()
    plan["things"]["agent"]["component"] = "spaceship"
    with pytest.raises(s2l.PlanError, match='unknown component "spaceship"'):
        s2l.build(script, plan)


def test_kit_look_takes_kit_ids_only():
    script, plan = inputs()
    with pytest.raises(s2l.PlanError, match='unknown component "client" for look kit'):
        s2l.build(script, plan, look="kit")
    kit = {"program": "service", "agent": "agent", "model": "language-model", "instructions": "instructions", "messages": "model-trace"}
    for tid, comp in kit.items():
        plan["things"][tid]["component"] = comp
        plan["things"][tid].pop("shape", None)
    for st in plan["steps"]:
        st.pop("queues", None)
    with pytest.raises(s2l.PlanError, match="needs a style"):
        s2l.build(script, plan, look="kit")
    plan["steps"][1]["connections"] = [{"from": "program", "to": "agent", "style": "call-and-reply"},
                                       {"from": "agent", "to": "model", "style": "external-call"}]
    assert s2l.build(script, plan, look="kit")["theme"] == "kit"


def test_missing_position_fails():
    script, plan = inputs()
    del plan["things"]["model"]["at"]
    with pytest.raises(s2l.PlanError, match="needs a position"):
        s2l.build(script, plan)


def test_never_overwrites_the_page(tmp_path):
    page = LESSON / "page" / "lesson.js"
    before = page.read_bytes()
    assert s2l.main([str(LESSON), "-o", str(page)]) == 2
    assert page.read_bytes() == before


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node.js to load lesson.js")
def test_lesson_01_round_trips(tmp_path):
    script, plan = inputs()
    plan_file = tmp_path / "scene-plan.json"
    plan_file.write_text(json.dumps(plan), encoding="utf-8")
    out = tmp_path / "lesson.js"
    assert s2l.main([str(LESSON), "--plan", str(plan_file), "-o", str(out)]) == 0
    diffs = s2l.differences(s2l.evaluate(out), s2l.evaluate(PILOT_PAGE))
    # the only difference allowed: "You'll learn" now uses the script's check questions word for word
    assert all(d.startswith(".learn[") and d.split("]", 1)[1].startswith(".text:") for d in diffs), diffs


def kit_plan():
    """Lesson 1's plan in the kit look: kit component ids and kit link styles."""
    script, plan = inputs()
    kit = {"program": "service", "agent": "agent", "model": "language-model", "instructions": "instructions",
           "messages": "model-trace"}
    for tid, comp in kit.items():
        plan["things"][tid]["component"] = comp
        plan["things"][tid].pop("shape", None)
    for st in plan["steps"]:
        st.pop("queues", None)
    plan["steps"][1]["connections"] = [{"from": "program", "to": "agent", "style": "call-and-reply"},
                                       {"from": "agent", "to": "model", "style": "external-call"}]
    return script, plan


KIT_DIR = WORKSPACE.parent / "lesson-kit"


@pytest.mark.skipif(not (KIT_DIR / "components.json").exists(), reason="needs the lesson kit")
def test_a_kit_plan_passes_the_scene_plan_check_and_builds():
    import rank
    import teach
    script, plan = kit_plan()
    assert teach.check_scene_plan(plan, script, rank.load_kit(KIT_DIR, additions=None)) == []
    assert s2l.build(script, plan, look="kit")["theme"] == "kit"


def kit_counting_plan():
    """The kit plan with the messages drawn by the kit's own counting lane and a retry budget tray."""
    script, plan = kit_plan()
    plan["things"]["messages"]["component"] = "message-history"
    plan["things"]["budget"] = {"what": "a count", "component": "retry-budget", "label": "Retries", "at": [0, 6]}
    plan["steps"][4]["counts"] = {"messages": 2}
    plan["steps"][5]["counts"] = {"messages": 3}
    plan["steps"][7]["on_screen"] = plan["steps"][7]["on_screen"] + ["budget"]
    plan["steps"][7]["counts"] = {"messages": 8, "budget": 1}
    plan["steps"][7]["of"] = {"budget": 1}
    return script, plan


def test_kit_lanes_and_trays_carry_counts_and_totals():
    script, plan = kit_counting_plan()
    lesson = s2l.build(script, plan, look="kit")
    assert lesson["steps"][4]["counts"] == {"messages": 2} and lesson["steps"][5]["counts"] == {"messages": 3}
    assert lesson["steps"][7]["counts"] == {"messages": 8, "budget": 1} and lesson["steps"][7]["of"] == {"budget": 1}
    assert "of" not in lesson["steps"][4]


def test_counts_only_on_kit_parts_that_count():
    script, plan = kit_counting_plan()
    plan["steps"][4]["counts"] = {"agent": 2}
    with pytest.raises(s2l.PlanError, match='counts for "agent", which is a agent'):
        s2l.build(script, plan, look="kit")
    script, plan = kit_counting_plan()
    plan["steps"][7]["of"] = {"agent": 1}
    with pytest.raises(s2l.PlanError, match='of for "agent"'):
        s2l.build(script, plan, look="kit")
    script, plan = kit_counting_plan()
    plan["steps"][7]["counts"]["budget"] = 2
    with pytest.raises(s2l.PlanError, match="past its total"):
        s2l.build(script, plan, look="kit")
    script, plan = kit_counting_plan()
    plan["steps"][4]["queues"] = {"messages": 2}
    with pytest.raises(s2l.PlanError, match="queues do not apply in look kit"):
        s2l.build(script, plan, look="kit")


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node.js to load lesson.js")
def test_kit_counts_reach_the_page(tmp_path):
    script, plan = kit_counting_plan()
    plan_file = tmp_path / "scene-plan.json"
    plan_file.write_text(json.dumps(plan), encoding="utf-8")
    out = tmp_path / "lesson.js"
    assert s2l.main([str(LESSON), "--plan", str(plan_file), "--look", "kit", "-o", str(out)]) == 0
    page = s2l.evaluate(out)
    assert page["steps"][7]["counts"] == {"messages": 8, "budget": 1} and page["steps"][7]["of"] == {"budget": 1}


@pytest.mark.skipif(not (KIT_DIR / "components.json").exists(), reason="needs the lesson kit")
def test_the_pilot_plan_without_build_fields_fails_the_scene_plan_check():
    import rank
    import teach
    script = json.loads((LESSON / "script.json").read_text(encoding="utf-8"))
    plan = json.loads(PILOT_PLAN.read_text(encoding="utf-8"))
    found = teach.check_scene_plan(plan, script, rank.load_kit(KIT_DIR, additions=None))
    assert any("not in the component kit" in f for f in found) and any("no position" in f for f in found)


def code_plan():
    """The kit plan with step 3 shown as code (plan/15): an editor and a console, cut in."""
    script, plan = kit_plan()
    sp = plan["steps"][2]
    for k in s2l.CODE_STEP_DIAGRAM + ("on_screen",):
        sp.pop(k, None)
    sp["code_scene"] = {"file": "dice.py", "lines": ["def roll():", "    return 4"], "mark": 2, "console": {"run": ["roll()"]}}
    sp["transition"] = "cut"
    return script, plan


def test_a_code_step_passes_through_from_the_scene_plan():
    script, plan = code_plan()
    lesson = s2l.build(script, plan, look="kit")
    step = lesson["steps"][2]
    assert step["scene"] == {"kind": "code", "file": "dice.py", "lines": ["def roll():", "    return 4"], "mark": 2,
                             "console": {"run": ["roll()"]}}
    assert step["transition"] == "cut"
    # the diagram stays as the step before left it
    assert not any(k in step for k in ("add", "remove", "status", "notes", "flows"))
    assert s2l.foreign_text(lesson, script, plan) == []
    # the code is on-screen text: it must come from the plan like every other word
    lesson["steps"][2]["scene"]["lines"][1] = "    return 6"
    assert any("return 6" in p for p in s2l.foreign_text(lesson, script, plan))


@pytest.mark.skipif(not (KIT_DIR / "components.json").exists(), reason="needs the lesson kit")
def test_a_code_step_passes_the_scene_plan_check():
    import rank
    import teach
    script, plan = code_plan()
    assert teach.check_scene_plan(plan, script, rank.load_kit(KIT_DIR, additions=None)) == []


def test_a_code_step_cannot_draw_the_diagram():
    for field, value in (("status", {"agent": "active"}), ("notes", [{"on": "agent", "text": "x"}]),
                         ("on_screen", ["program"])):
        script, plan = code_plan()
        plan["steps"][2][field] = value
        with pytest.raises(s2l.PlanError, match="code step"):
            s2l.build(script, plan, look="kit")
    script, plan = code_plan()
    plan["steps"][2]["code_scene"]["colour"] = "red"
    with pytest.raises(s2l.PlanError, match="unknown field"):
        s2l.build(script, plan, look="kit")
    script, plan = code_plan()
    plan["steps"][2]["transition"] = "zoom"
    with pytest.raises(s2l.PlanError, match="transition"):
        s2l.build(script, plan, look="kit")


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node.js to load lesson.js")
def test_a_code_step_reaches_the_page(tmp_path):
    script, plan = code_plan()
    plan_file = tmp_path / "scene-plan.json"
    plan_file.write_text(json.dumps(plan), encoding="utf-8")
    out = tmp_path / "lesson.js"
    assert s2l.main([str(LESSON), "--plan", str(plan_file), "--look", "kit", "-o", str(out)]) == 0
    page = s2l.evaluate(out)
    assert page["steps"][2]["scene"]["kind"] == "code" and page["steps"][2]["scene"]["console"] == {"run": ["roll()"]}
    assert page["steps"][2]["transition"] == "cut"


TIMELINE = {"until": 10, "lanes": [{"id": "wf", "label": "Workflow"}, {"id": "a", "label": "Worker A"}],
            "dots": [{"lane": "wf", "at": 0.5}],
            "bars": [{"lane": "a", "from": 0.6, "to": 2.6, "label": "charge", "state": "done"}],
            "history": {"title": "history", "rows": [{"text": "ActivityTaskCompleted", "of": "charge"}]}}


def scene_plan(field, scene, at=2):
    """The kit plan with one step shown as a scene of another kind (plan/15): a timeline or a screen."""
    script, plan = kit_plan()
    sp = plan["steps"][at]
    for k in s2l.CODE_STEP_DIAGRAM + ("on_screen",):
        sp.pop(k, None)
    sp[field] = json.loads(json.dumps(scene))
    return script, plan


def test_a_timeline_step_passes_through_from_the_scene_plan():
    script, plan = scene_plan("timeline_scene", TIMELINE)
    lesson = s2l.build(script, plan, look="kit")
    step = lesson["steps"][2]
    assert step["scene"] == dict(kind="timeline", **TIMELINE)
    assert not any(k in step for k in ("add", "remove", "status", "notes", "flows"))
    assert s2l.foreign_text(lesson, script, plan) == []
    # lane names, bar labels and history rows are on-screen words, checked against the plan
    lesson["steps"][2]["scene"]["history"]["rows"][0]["text"] = "WorkflowTaskFailed"
    assert any("WorkflowTaskFailed" in p for p in s2l.foreign_text(lesson, script, plan))
    script, plan = scene_plan("timeline_scene", dict(TIMELINE, colour="red"))
    with pytest.raises(s2l.PlanError, match="unknown field"):
        s2l.build(script, plan, look="kit")
    script, plan = scene_plan("timeline_scene", TIMELINE)
    plan["steps"][2]["status"] = {"agent": "active"}
    with pytest.raises(s2l.PlanError, match="timeline step"):
        s2l.build(script, plan, look="kit")


def zoom_plan():
    """The kit plan whose program is a phone: step 3 zooms into its screen, step 4 back out."""
    script, plan = scene_plan("screen_scene", {"device": "phone", "title": "Book a room", "rows": 3, "button": "Ask", "tap": True})
    plan["things"]["program"]["component"] = "mobile-app"
    plan["steps"][2]["transition"] = {"zoom": "program"}
    plan["steps"][3]["transition"] = {"zoom": "program"}
    return script, plan


def test_a_screen_step_and_its_zooms_pass_through_from_the_scene_plan():
    script, plan = zoom_plan()
    lesson = s2l.build(script, plan, look="kit")
    assert lesson["steps"][2]["scene"] == {"kind": "screen", "device": "phone", "title": "Book a room", "rows": 3, "button": "Ask", "tap": True}
    assert lesson["steps"][2]["transition"] == {"zoom": "program"} and lesson["steps"][3]["transition"] == {"zoom": "program"}
    assert s2l.foreign_text(lesson, script, plan) == []
    lesson["steps"][2]["scene"]["button"] = "Pay"
    assert any("Pay" in p for p in s2l.foreign_text(lesson, script, plan))


def test_a_zoom_goes_between_a_diagram_and_the_screen_of_a_device_on_it():
    script, plan = zoom_plan()
    plan["things"]["program"]["component"] = "service"
    with pytest.raises(s2l.PlanError, match="device's screen"):
        s2l.build(script, plan, look="kit")
    script, plan = zoom_plan()
    plan["steps"][2]["screen_scene"]["device"] = "browser"
    with pytest.raises(s2l.PlanError, match="device's screen"):
        s2l.build(script, plan, look="kit")
    script, plan = zoom_plan()
    plan["steps"][5]["transition"] = {"zoom": "program"}
    with pytest.raises(s2l.PlanError, match="joins a diagram step and a screen step"):
        s2l.build(script, plan, look="kit")
    script, plan = zoom_plan()
    plan["steps"][3]["on_screen"].remove("program")
    with pytest.raises(s2l.PlanError, match="not on screen"):
        s2l.build(script, plan, look="kit")
    script, plan = zoom_plan()
    plan["steps"][2]["transition"] = {"zoom": "program", "speed": 2}
    with pytest.raises(s2l.PlanError, match="transition"):
        s2l.build(script, plan, look="kit")
    script, plan = zoom_plan()
    plan["steps"][2]["timeline_scene"] = TIMELINE
    with pytest.raises(s2l.PlanError, match="one scene"):
        s2l.build(script, plan, look="kit")


@pytest.mark.skipif(not (KIT_DIR / "components.json").exists(), reason="needs the lesson kit")
def test_timeline_and_screen_steps_pass_the_scene_plan_check():
    import rank
    import teach
    for script, plan in (scene_plan("timeline_scene", TIMELINE), zoom_plan()):
        assert teach.check_scene_plan(plan, script, rank.load_kit(KIT_DIR, additions=None)) == []


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node.js to load lesson.js")
def test_a_screen_step_and_a_zoom_reach_the_page(tmp_path):
    script, plan = zoom_plan()
    plan_file = tmp_path / "scene-plan.json"
    plan_file.write_text(json.dumps(plan), encoding="utf-8")
    out = tmp_path / "lesson.js"
    assert s2l.main([str(LESSON), "--plan", str(plan_file), "--look", "kit", "-o", str(out)]) == 0
    page = s2l.evaluate(out)
    assert page["steps"][2]["scene"]["kind"] == "screen" and page["steps"][2]["scene"]["tap"] is True
    assert page["steps"][3]["transition"] == {"zoom": "program"}
