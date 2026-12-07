"""The fixes the owner's delegate chose on 2026-12-07 (plan 14, "Decisions taken by the owner's delegate"):
an approved move is drawn (rules.moves_rules) and a move no statement backs is named early
(storyboard.moves_advisories); the layout is settled before the scene form (forms.layout_failures); the
carried example may use short forms after step 1 (rules.script_rules, note 20); and a step title the person
approved is their label, closed by script, with a title holding an absolute word named in the message
(RULES.md rule 11a)."""
import copy
import json
import shutil
from pathlib import Path

import pytest

import conftest
from conftest import PLUGIN, needs_pilot

import forms
import rules
import settle
import storyboard
import teach
from test_quality import make_topic

SAMPLE = PLUGIN / "samples" / "walkthrough"
HARNESS_01 = (PLUGIN.parent / "harness-engineering" / "courses" / "harness-engineering" / "lessons"
              / "01-what-a-harness-is")


def sample(name: str) -> dict:
    return json.loads((SAMPLE / name).read_text(encoding="utf-8"))


@pytest.fixture
def ws(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    topic = make_topic(tmp_path)
    return topic, topic / "courses" / "c" / "lessons" / "01-first"


# ---------- 1. an approved move is drawn ----------

def test_the_sample_draws_every_move_its_storyboard_approved():
    assert rules.moves_rules(sample("scene-plan.json"), sample("storyboard.json")) == []


def test_an_approved_move_with_no_packet_and_no_state_change_fails():
    plan, board = sample("scene-plan.json"), sample("storyboard.json")
    step = plan["steps"][7]
    step["packets"], step["status"] = [], {}
    step["beats"] = [b for b in step.get("beats") or [] if b.get("action") != "state"]
    found = rules.moves_rules(plan, board)
    assert found == ['step 8: the approved storyboard moves "requests and responses loop between the agent and the '
                     'model", and this step draws no packet and no state change: draw it, or change the storyboard '
                     'and get it approved again']


@pytest.mark.parametrize("draw", [
    lambda s: s.update(packets=[{"from": "agent", "to": "model", "label": "request"}]),
    lambda s: s.update(beats=[{"action": "state", "at": "x"}]),
    lambda s: s.update(status={"model": "ok"}),
    lambda s: s.update(status={"model": "error"}),
])
def test_a_packet_a_state_beat_or_an_ok_or_error_status_draws_the_move(draw):
    plan, board = sample("scene-plan.json"), sample("storyboard.json")
    step = plan["steps"][7]
    step["packets"], step["status"], step["beats"] = [], {}, []
    draw(step)
    assert rules.moves_rules(plan, board) == []


def test_a_status_kept_from_the_step_before_draws_nothing():
    plan, board = sample("scene-plan.json"), sample("storyboard.json")
    plan["steps"][6]["status"] = {"model": "ok"}
    step = plan["steps"][7]
    step["packets"], step["beats"], step["status"] = [], [], {"model": "ok"}
    assert [p.split(":")[0] for p in rules.moves_rules(plan, board)] == ["step 8"]
    plan["steps"][6]["status"] = {"model": "error"}   # error to ok: the part turned ok in step 8
    assert rules.moves_rules(plan, board) == []


def test_a_step_with_no_approved_move_and_a_lesson_with_no_storyboard_need_nothing_drawn():
    plan, board = sample("scene-plan.json"), sample("storyboard.json")
    for step in plan["steps"]:
        step["packets"], step["status"], step["beats"] = [], {}, []
    for st in board["steps"]:
        st["picture"]["moves"] = ""
    assert rules.moves_rules(plan, board) == []
    assert rules.moves_rules(plan, None) == []


def test_the_plan_scenes_stage_runs_the_moves_rule(ws):
    _, lesson = ws
    board = teach.read_json(lesson / "storyboard.json")
    board["steps"][2]["picture"]["moves"] = "the prompts go to the model"
    teach.write_json(lesson / "storyboard.json", board)
    teach.write_json(lesson / "scene-plan.json", {"steps": [{"on_screen": ["program"]} for _ in range(5)]})
    found = rules.run("plan-scenes", lesson)
    assert [p for p in found if "approved storyboard moves" in p] == [
        'step 3: the approved storyboard moves "the prompts go to the model", and this step draws no packet and no '
        'state change: draw it, or change the storyboard and get it approved again']


# ---------- 1. a move no statement backs is named before the approval ----------

def board_with_move(moves: str, cites: list[str]) -> dict:
    return {"carried_example": "dice game",
            "steps": [{"title": "t", "cites": cites, "picture": {"on_screen": ["agent", "model"], "new": [], "moves": moves}}]}


STATEMENTS = {"s1": {"text": "The agent sends the prompt to the model.", "locator": {"quote": "sends the prompt"}}}


def test_a_word_of_a_move_no_cited_statement_or_label_says_is_an_advisory():
    found = storyboard.moves_advisories(board_with_move("the invoice goes from the agent to the model", ["s1"]),
                                        STATEMENTS, [])
    assert len(found) == 1 and found[0].startswith('step 1: picture.moves "the invoice goes from the agent to the '
                                                   'model" uses invoice, which neither')
    assert "(S3)" in found[0]


def test_a_move_the_statements_parts_labels_or_example_say_gives_no_advisory():
    assert storyboard.moves_advisories(board_with_move("the prompt travels from the agent to the model", ["s1"]),
                                       STATEMENTS, []) == []
    assert storyboard.moves_advisories(board_with_move("the invoice goes to the bank", ["s1"]),
                                       STATEMENTS, ["Invoice", "Bank"]) == []
    assert storyboard.moves_advisories(board_with_move("the dice game sends prompts", ["s1"]), STATEMENTS, []) == []
    assert storyboard.moves_advisories(board_with_move("", ["s1"]), STATEMENTS, []) == []


@needs_pilot
def test_the_sample_storyboard_has_one_move_advisory_its_statements_do_not_say():
    """Step 8 shows "requests and responses"; its cited statements speak of messages and model turns."""
    cast = json.loads((conftest.TOPIC / "courses" / "how-agents-work" / "cast.json").read_text(encoding="utf-8"))
    labels = [str(t[k]) for t in cast["things"].values() for k in ("label", "general_label") if t.get(k)]
    found = storyboard.moves_advisories(sample("storyboard.json"), teach.load_bundle(conftest.TOPIC)["statements"],
                                        labels)
    assert [f.split(":")[0] for f in found] == ["step 8"] and "uses responses," in found[0]


def test_check_storyboard_prints_the_move_advisory(ws, capsys):
    topic, lesson = ws
    board = teach.read_json(lesson / "storyboard.json")
    board["steps"][2]["picture"]["moves"] = "the invoice goes to the model"
    teach.write_json(lesson / "storyboard.json", board)
    teach.cmd_check_storyboard(topic, lesson, PLUGIN / "story-styles")
    assert "  advisory: step 3: picture.moves \"the invoice goes to the model\" uses invoice" in capsys.readouterr().out


# ---------- 2. the layout is settled before the scene form ----------

def test_no_page_is_a_layout_failure_that_says_how_to_make_one(tmp_path):
    lesson = tmp_path / "01-x"
    lesson.mkdir()
    found = forms.layout_failures(lesson)
    assert len(found) == 1 and found[0].startswith("layout: no ") and "scaffold the page" in found[0]
    assert "skill plan-scenes, step 7" in found[0]


needs_example = pytest.mark.skipif(not (HARNESS_01 / "page" / "lesson.js").exists(),
                                   reason="the harness-engineering example is not in this copy")


def copy_of_example(tmp_path: Path) -> Path:
    lesson = tmp_path / HARNESS_01.name
    lesson.mkdir()
    for name in ("script.json", "scene-plan.json"):
        shutil.copy(HARNESS_01 / name, lesson / name)
    shutil.copytree(HARNESS_01 / "page", lesson / "page", ignore=shutil.ignore_patterns("voice", "dist"))
    return lesson


@needs_example
def test_a_settled_example_passes_the_layout_check(tmp_path):
    assert forms.layout_failures(copy_of_example(tmp_path)) == []


@needs_example
def test_page_data_older_than_the_scene_plan_is_a_layout_failure(tmp_path):
    lesson = copy_of_example(tmp_path)
    plan = teach.read_json(lesson / "scene-plan.json")
    plan["steps"][0]["notes"][0]["text"] = "tests fail"   # the plan changed after the page data was made
    teach.write_json(lesson / "scene-plan.json", plan)
    found = forms.layout_failures(lesson)
    assert len(found) == 1 and "is not the page data of the scene plan as it stands" in found[0]


@needs_example
def test_a_failing_audit_is_a_layout_failure_with_its_rows(tmp_path, monkeypatch):
    """The page data is current; look.py --audit-only fails (here made to, as an overlap would): its rows are named."""
    lesson = copy_of_example(tmp_path)
    real = forms.subprocess.run

    def run(args, **kw):
        if any(str(a).endswith("look.py") for a in args):
            out = "\n".join(["lesson OK", "warning: note of step 2 overlaps part model",
                             "line check: step 3 line a-b crosses part c", f"audit {lesson}: FAIL (audit only)"])
            return forms.subprocess.CompletedProcess(args, 1, out + "\n", "")
        return real(args, **kw)
    monkeypatch.setattr(forms.subprocess, "run", run)
    found = forms.layout_failures(lesson)
    assert len(found) == 1 and found[0].startswith(f"layout: look.py {lesson} --audit-only fails;")
    assert found[0].endswith("warning: note of step 2 overlaps part model; line check: step 3 line a-b crosses part c; "
                             f"audit {lesson}: FAIL (audit only)")


def test_the_scene_form_is_not_staged_while_the_layout_fails(ws, monkeypatch):
    import rank
    _, lesson = ws
    monkeypatch.setattr(rank, "load_kit", lambda additions=None: [])
    monkeypatch.setattr(teach, "check_scene_plan", lambda plan, script, kit: [])
    monkeypatch.setattr(rules, "run", lambda stage, target: [])
    teach.write_json(lesson / "scene-plan.json", {"steps": []})
    found = forms.script_failures("scene", lesson)
    assert len(found) == 1 and found[0].startswith("layout: no ")
    monkeypatch.setattr(forms, "layout_failures", lambda lesson: [])
    assert forms.script_failures("scene", lesson) == []
    assert all(not f.startswith("layout") for f in forms.script_failures("grounding", lesson))


# ---------- 3. the carried example: the full name in step 1, short forms after ----------

def carried_problems(topic: Path, lesson: Path, script: dict) -> list[str]:
    found = rules.script_rules(script, lesson.name, teach.load_bundle(topic)["statements"])
    return [p for p in found if "note 20" in p]


def test_a_short_form_after_step_one_carries_the_example(ws):
    topic, lesson = ws
    script = teach.read_json(lesson / "script.json")
    assert carried_problems(topic, lesson, script) == []
    script["carried_example"] = ["dice game", "the game"]
    script["steps"][3]["body"][0] = "The default retry count is 1 in the game."
    assert carried_problems(topic, lesson, script) == []


def test_the_full_name_must_be_in_step_one(ws):
    topic, lesson = ws
    script = teach.read_json(lesson / "script.json")
    script["carried_example"] = ["dice game of chance", "dice game"]
    assert carried_problems(topic, lesson, script) == [
        'carried example "dice game of chance" is not named in full in step 1 (note 20)']


def test_a_step_may_leave_the_example_out(ws):
    """Decided 2026-12-07 (part 4): no rule asks for the example in every step; G14 judges where it appears."""
    topic, lesson = ws
    script = teach.read_json(lesson / "script.json")
    script["steps"][3]["body"][0] = "The default retry count is 1."
    assert carried_problems(topic, lesson, script) == []


def test_a_storyboard_step_after_the_first_may_have_no_example_line(ws):
    topic, lesson = ws
    board = teach.read_json(lesson / "storyboard.json")
    board["steps"][3]["example"] = ""
    found = storyboard.board_problems(board, lesson.name, teach.load_bundle(topic)["statements"], None, None, True)
    assert not [p for p in found if "step 4" in p and "example" in p]


# ---------- 4. titles: the person's label, closed by script ----------

def test_an_approved_title_is_its_own_class_and_a_reworded_one_is_judged(ws):
    topic, lesson = ws
    script = teach.read_json(lesson / "script.json")
    statements = teach.load_bundle(topic)["statements"]
    titles = storyboard.approved_titles(teach.read_json(lesson / "storyboard.json"))
    rows = {r["id"]: r for r in settle.classify(script, statements, None, [], story=True, titles=titles)}
    assert [rows[f"{i}.1"]["class"] for i in range(1, 6)] == ["title"] * 5
    assert rows["2.1"]["problems"] == [] and rows["2.1"]["statement"] == ""
    script["steps"][1]["title"] = "Choose the model"     # reworded after the approval: judged as before
    rows = {r["id"]: r for r in settle.classify(script, statements, None, [], story=True, titles=titles)}
    assert rows["2.1"]["class"] != "title" and rows["3.1"]["class"] == "title"
    rows = {r["id"]: r for r in settle.classify(script, statements, None, [], story=True)}
    assert all(r["class"] != "title" for r in rows.values())   # no storyboard: no title class


def test_a_title_qualifier_warning_skips_an_approved_title():
    script = {"steps": [{"title": "Agents can run tools", "body": [], "cites": ["s"]}]}
    statements = {"s": {"id": "s", "text": "Agents can run tools only when the user allows it.",
                        "locator": {"quote": "Agents can run tools only when the user allows it."}}}
    assert settle.title_qualifiers(script, statements) != []
    assert settle.title_qualifiers(script, statements, titles={1: "Agents can run tools"}) == []
    assert settle.title_qualifiers(script, statements, titles={1: "Agents run tools"}) != []


def test_check_script_counts_approved_titles(ws):
    topic, lesson = ws
    script = teach.read_json(lesson / "script.json")
    board = teach.read_json(lesson / "storyboard.json")
    style = __import__("yaml").safe_load((PLUGIN / "story-styles" / "walkthrough.yaml").read_text(encoding="utf-8"))["checks"]
    result = teach.check_script(script, teach.load_bundle(topic)["statements"], style, None, [], board=board,
                                board_required=True)
    assert [r["id"] for r in result["classes"] if r["class"] == "title"] == ["1.1", "2.1", "3.1", "4.1", "5.1"]


def test_an_absolute_word_in_a_title_is_named_for_the_person():
    board = copy.deepcopy(sample("storyboard.json"))
    board["steps"][0]["title"] = "Nothing leaves the laptop"
    md = storyboard.render(board, "a reader")
    line = next(ln for ln in md.splitlines() if ln.startswith("To check: step 1 "))
    assert line == ("To check: step 1 (Nothing leaves the laptop) has an absolute word in its title ('nothing'). The "
                    "title is kept as written and is not fact-checked later. Keep it, or change it.")
    assert storyboard.absolute_words("Every step, always and only") == ["every", "always", "only"]
    assert storyboard.absolute_words("All in all") == ["all"]
    assert storyboard.absolute_words("Notably, the everyday tool") == []


def test_a_step_with_two_things_to_check_gets_one_line_that_asks_both():
    board = copy.deepcopy(sample("storyboard.json"))
    board["steps"][0].update(title="Nothing leaves the laptop", illustration=True)
    lines = [ln for ln in storyboard.render(board, "a reader").splitlines() if ln.startswith("To check: step 1 ")]
    assert len(lines) == 1
    assert "uses an invented example" in lines[0] and " It also has an absolute word in its title ('nothing')" in lines[0]


def test_the_message_says_the_titles_are_the_persons_and_not_fact_checked():
    md = (SAMPLE / "storyboard.md").read_text(encoding="utf-8")
    assert storyboard.TITLES_LINE in md.splitlines()
    assert "not fact-checked later" in storyboard.TITLES_LINE and "wording is yours" in storyboard.TITLES_LINE


# ---------- the person sees each move: "On screen:" ----------

def test_each_step_with_a_move_shows_it_on_screen_and_a_step_without_shows_nothing():
    lines = (SAMPLE / "storyboard.md").read_text(encoding="utf-8").splitlines()
    steps = [ln for ln in lines if ln[:2] in {f"{i}." for i in range(1, 9)}]
    assert [i for i, ln in enumerate(steps, 1) if " On screen: " in ln] == [5, 6, 7, 8]
    assert steps[5] == ("6. The run ends - The model replies in plain text, and that reply ends the run. "
                        "On screen: plain text from the model to the agent.")
    board = copy.deepcopy(sample("storyboard.json"))
    board["steps"][0]["picture"]["moves"] = "the guess goes to the program."
    first = next(ln for ln in storyboard.render(board, "a reader").splitlines() if ln.startswith("1. "))
    assert first.endswith("but nothing carries the question yet. On screen: the guess goes to the program.")


def test_a_move_is_written_in_plain_words():
    board = copy.deepcopy(sample("storyboard.json"))
    board["steps"][4]["picture"]["moves"] = "run_sync() from the dice game to the agent"
    found = storyboard.board_problems(board, "01-running-an-agent", {}, None, None, True)
    assert 'step 5: picture.moves names "run_sync"; ids and code stay in storyboard.json' in found
    board["steps"][4]["picture"]["moves"] = "`run` from the dice game to the agent"
    found = storyboard.board_problems(board, "01-running-an-agent", {}, None, None, True)
    assert "step 5: picture.moves has backticks; write it in plain words" in found


# ---------- part 4: the example is named where something happens to it (form version 8) ----------

@pytest.mark.parametrize("flag", [None, "G14", "G11"])
def test_a_version_7_result_stands_unless_it_flagged_a_relaxed_question(ws, flag):
    """G14 and G11 were reworded in version 8 only to ask less (marked "Relaxed since"): a yes stands."""
    from test_quality import answer_runs
    _, lesson = ws
    forms.cmd_stage("grounding", lesson, None)
    assert answer_runs("grounding", lesson, {}) == 0
    folder = forms.checks_dir("grounding", lesson)
    for name in ("stage.json", "result.json"):
        data = teach.read_json(folder / name)
        data["version"] = 7
        teach.write_json(folder / name, data)
    v7 = (PLUGIN / "checklists" / "past" / "grounding-v7.md").read_text(encoding="utf-8")
    (folder / "run-1" / "form.md").write_text(v7, encoding="utf-8")
    if flag:
        result = teach.read_json(folder / "result.json")
        result["advisory"].append({"unit": "lesson", "question": flag, "title": "x"})
        teach.write_json(folder / "result.json", result)
    ok, why, _ = forms.result_status("grounding", lesson)
    assert ok is (flag is None), why
    if flag:
        assert why == "checked with form version 7, the form is now version 8"


def test_g14_and_g11_no_longer_ask_for_the_example_in_every_step():
    now = {q["id"]: q for q in forms.get_form("grounding")["questions"]}
    then = {q["id"]: q for q in forms.past_questions("grounding", 7)}
    assert "since the step before?" in then["G14"]["question"]
    assert "may leave it out: answer yes for a step that does not name it" in now["G14"]["question"]
    assert forms.relaxed_since(now["G14"]) == 5 and forms.relaxed_since(now["G11"]) == 4
    assert "the carried example in every step" in then["G11"]["question"]
    assert "every step" not in now["G11"]["question"].split("When `pack.json`")[0]


def test_the_form_says_g12_is_n_a_when_g2_is_no():
    text = (PLUGIN / "checklists" / "script.md").read_text(encoding="utf-8")
    assert "When G2 is `no`, G12 is\n   `n/a` (it asks only when G2 is yes), and no problem names G12." in text.replace("\r\n", "\n")


def test_a_result_checked_against_a_kept_earlier_style_stands_and_an_unknown_one_does_not(ws):
    import hashlib
    _, lesson = ws
    forms.cmd_stage("grounding", lesson, None)
    folder = forms.checks_dir("grounding", lesson)
    stage = teach.read_json(folder / "stage.json")
    assert "style.yaml" not in forms.moved_inputs("grounding", lesson, stage)
    kept = PLUGIN / "story-styles" / "past" / "walkthrough-6c17b358850d.yaml"
    stage["inputs"]["style.yaml"] = hashlib.sha256(kept.read_bytes()).hexdigest()
    assert stage["inputs"]["style.yaml"].startswith("6c17b358850d")
    assert "style.yaml" not in forms.moved_inputs("grounding", lesson, stage)
    stage["inputs"]["style.yaml"] = "0" * 64
    assert "style.yaml" in forms.moved_inputs("grounding", lesson, stage)


def test_the_walkthrough_style_asks_for_the_example_only_where_something_happens_to_it():
    import yaml
    style = yaml.safe_load((PLUGIN / "story-styles" / "walkthrough.yaml").read_text(encoding="utf-8"))
    text = " ".join(style["shape"] + style["rules_for_the_checker"])
    assert "every step" not in text
    assert "Never add it to a sentence only to carry it." in text
