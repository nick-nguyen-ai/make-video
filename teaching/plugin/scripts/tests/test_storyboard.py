"""The storyboard a person approves before the script (plan 14, part D), the reason line and hand-over
questions (A1, A3), the blocking story check (A6), and how lessons from before the storyboard keep their
recorded gate."""
import json
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

import conftest
import forms
import packs
import page_voice
import settle
import storyboard
import teach
import verify_stage
from test_quality import (HANDOVERS, LEARNER, answer_runs, approve_storyboard, make_topic, storyboard_of,
                          write_storyboard)

SAMPLE = conftest.PLUGIN / "samples" / "walkthrough"
STYLE = yaml.safe_load((conftest.PLUGIN / "story-styles" / "walkthrough.yaml").read_text(encoding="utf-8"))["checks"]


@pytest.fixture
def ws(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    topic = make_topic(tmp_path)
    return tmp_path, topic, topic / "courses" / "c" / "lessons" / "01-first"


def board_of(lesson: Path) -> dict:
    return teach.read_json(lesson / "storyboard.json")


def statements_of(topic: Path) -> dict:
    return teach.load_bundle(topic)["statements"]


def problems(topic: Path, lesson: Path, board: dict, cast: dict | None = None) -> list[str]:
    return storyboard.board_problems(board, lesson.name, statements_of(topic), STYLE, cast, needs_picture=True)


# ---------- the storyboard checks ----------

def test_the_fixture_storyboard_passes_its_checks_and_is_approved(ws):
    _, topic, lesson = ws
    assert storyboard.check(lesson) == []
    ok, why = storyboard.approval(lesson)
    assert ok, why
    assert "approved by Test Approver" in why


@pytest.mark.parametrize("change, expect", [
    (lambda b: b["steps"][1].pop("handover"), "step 2: no handover (a question, or \"\" when"),
    (lambda b: [b["steps"][k].update(handover="") for k in (0, 1, 2)],
     "1 of the 4 steps before the last end on a hand-over question; at least 2 must (half, rounded up)"),
    (lambda b: b["steps"][1].update(plain=""), "step 2: plain is missing"),
    (lambda b: b["steps"][1].update(plain="The agent calls `run_sync`."), "step 2: plain has backticks"),
    (lambda b: b["steps"][1].update(plain="The voice reads agent-005 aloud."), "names \"agent-005\""),
    (lambda b: b["steps"][1].update(plain="The program calls run_sync() on the agent."), "names \"run_sync\""),
    (lambda b: b["steps"][1].update(plain="The learner sees it. Then more."), "plain is 2 sentences"),
    (lambda b: b["steps"][1].update(plain=" ".join(["word"] * 26) + "."), "plain has 26 words (at most 25)"),
    (lambda b: b["steps"][1].update(illustration="yes"), "illustration is true"),
    (lambda b: b.pop("title"), "title: missing"),
    (lambda b: b["steps"][1].update(handover="What happens on retry 2?"), "states a number"),
    (lambda b: b["steps"][1].update(handover="What happens after one retry?"), "states a number"),
    (lambda b: b["steps"][1].update(handover="What does `run_sync()` return?"), "names `run_sync()`"),
    (lambda b: b["steps"][1].update(handover="What does Logfire record?"), "\"Logfire\", not in the step"),
    (lambda b: b["steps"][1].update(handover="The model answers."), "not one sentence ending in a question mark"),
    (lambda b: b["steps"][1].update(handover="Why? What now?"), "not one sentence ending in a question mark"),
    (lambda b: b["steps"][4].update(handover="And then?"), "the last step has no hand-over question"),
    (lambda b: b["steps"][1].update(pattern="without"), "is not built yet"),
    (lambda b: b["steps"][1].update(narration="x"), "unknown field \"narration\""),
    (lambda b: b.update(why="Agents retry 3 times."), "why: carries a number or an exact name"),
    (lambda b: b.update(after_this_you_can=""), "after_this_you_can: missing"),
    (lambda b: b["steps"][2].update(example="The player waits."), "does not name the carried example"),
    (lambda b: b["steps"][0].update(example=""), "step 1: no example"),
    (lambda b: b["steps"][2]["picture"].update(on_screen=["program", "agent", "model"]), "part \"messages\" arrives here"),
    (lambda b: b["steps"][3]["picture"].update(on_screen=["program", "agent", "messages"]), "part \"model\" (from step 2) is gone"),
    (lambda b: b["steps"][1]["picture"].update(new=["agent", "model", "program"]), "part \"program\" is new again"),
    (lambda b: b["steps"].pop(), "4 steps, the style walkthrough asks for 5 to 8"),
    (lambda b: b["steps"][1].update(cites=["nope-001"]), "cites unknown statement nope-001"),
    (lambda b: b.update(style_reason="One run " + chr(0x2014) + " start to end."), "long dash"),
])
def test_a_storyboard_that_breaks_a_rule_fails_its_checks(ws, change, expect):
    _, topic, lesson = ws
    board = board_of(lesson)
    change(board)
    found = problems(topic, lesson, board)
    assert any(expect in p for p in found), found


def test_parts_must_be_in_the_course_cast_or_the_lessons_own(ws):
    _, topic, lesson = ws
    board = board_of(lesson)
    cast = {"things": {"program": {}, "agent": {}, "model": {}}}
    assert any("part \"messages\" is neither in the course cast nor in own_parts" in p
               for p in problems(topic, lesson, board, cast))
    board["own_parts"] = ["messages"]
    assert problems(topic, lesson, board, cast) == []
    board["own_parts"] = ["messages", "agent"]
    assert any("\"agent\" is a cast part" in p for p in problems(topic, lesson, board, cast))


def test_a_step_that_cites_nothing_is_a_warning_not_a_failure(ws):
    _, topic, lesson = ws
    board = board_of(lesson)
    assert problems(topic, lesson, board) == []
    assert storyboard.warnings(board) == ["step 1 cites nothing; it must state no fact about the subject",
                                          "step 5 cites nothing; it must state no fact about the subject"]
    for st in board["steps"]:
        st["cites"] = []
    assert "no step cites a statement" in problems(topic, lesson, board)


@conftest.needs_pilot
def test_the_sample_storyboard_passes_against_the_pilot_statements_and_cast():
    board = json.loads((SAMPLE / "storyboard.json").read_text(encoding="utf-8"))
    cast = json.loads((conftest.TOPIC / "courses" / "how-agents-work" / "cast.json").read_text(encoding="utf-8"))
    found = storyboard.board_problems(board, "01-running-an-agent", statements_of(conftest.TOPIC), STYLE, cast, True)
    assert found == []
    md = (SAMPLE / "storyboard.md").read_bytes().decode("utf-8")
    who = next(ln for ln in md.splitlines() if ln.startswith("Who it is for: "))[len("Who it is for: "):].rstrip(".")
    assert md == storyboard.render(board, who, statements_of(conftest.TOPIC))   # as check-storyboard writes it
    assert f"Fingerprint {storyboard.fingerprint(board)}." in md.splitlines()[-1]


def test_the_sample_message_to_the_person_is_plain():
    """What the person reads: no part ids, statement ids, hand-over questions or code; one line per step."""
    board = json.loads((SAMPLE / "storyboard.json").read_text(encoding="utf-8"))
    md = (SAMPLE / "storyboard.md").read_text(encoding="utf-8")
    lines = md.splitlines()
    assert lines[0] == ('Please approve the story for "What happens when you run an agent" before it is built. '
                        "It takes about 2 minutes.")
    assert lines[-3] == 'Reply "Approve", or give the step number and what to change.'
    assert [ln.split(" - ")[0] for ln in lines if ln[:2] in {f"{i}." for i in range(1, 9)}] == [
        f"{i}. {st['title']}" for i, st in enumerate(board["steps"], 1)]
    for st in board["steps"]:
        assert not st.get("handover") or st["handover"] not in md
        assert not any(c in md for c in st["cites"])
    assert "`" not in md and "run_sync" not in md and "|" not in md
    # steps 5 and 6 cite statements of more than one topic of the pilot: the person is asked to look at them
    assert [ln for ln in lines if ln.startswith("To check:")] == [
        "To check: step 5 (Run the agent) may hold more than one idea (it draws on 2 topics: agent run, tool call "
        "loop). Keep it as one step, or say how to split it.",
        "To check: step 6 (The run ends) may hold more than one idea (it draws on 3 topics: agent, agent run, "
        "structured output). Keep it as one step, or say how to split it."]


def test_the_sample_script_tells_its_storyboard():
    """The sample follows the storyboard rules (form G11 compares every lesson with it): the reason line,
    and the hand-over question of each step that has one, as the last sentence of its body."""
    board = json.loads((SAMPLE / "storyboard.json").read_text(encoding="utf-8"))
    script = json.loads((SAMPLE / "script.json").read_text(encoding="utf-8"))
    assert storyboard.script_mismatches(board, script) == []
    assert storyboard.script_handover_problems(script) == []
    ends = [storyboard.last_body_sentence(st) for st in script["steps"]]
    assert [e for e, b in zip(ends, board["steps"]) if b.get("handover")] == [b["handover"] for b in board["steps"]
                                                                            if b.get("handover")]
    assert not ends[5].endswith("?") and not ends[7].endswith("?")


def test_the_sample_raised_to_the_new_rules_kept_every_fact_and_citation():
    """Only the reason line and six questions were added: every earlier sentence, citation and field stays."""
    script = json.loads((SAMPLE / "script.json").read_text(encoding="utf-8"))
    past = list((SAMPLE / "past").glob("script-*.json"))
    assert len(past) == 1
    old = json.loads(past[0].read_text(encoding="utf-8"))
    assert {k: v for k, v in script.items() if k not in ("why", "after_this_you_can", "steps")} == \
        {k: v for k, v in old.items() if k != "steps"}
    import facts
    for new, was in zip(script["steps"], old["steps"]):
        assert {k: v for k, v in new.items() if k != "body"} == {k: v for k, v in was.items() if k != "body"}
        said = [s for p in new["body"] for s in facts.sentences(p)]
        before = [s for p in was["body"] for s in facts.sentences(p)]
        assert said[:len(before)] == before and len(said) - len(before) in (0, 1)
        assert all(s.endswith("?") for s in said[len(before):])


@conftest.needs_pilot
def test_the_sample_script_passes_the_exact_checks_against_the_pilot():
    board = json.loads((SAMPLE / "storyboard.json").read_text(encoding="utf-8"))
    script = json.loads((SAMPLE / "script.json").read_text(encoding="utf-8"))
    lesson = conftest.TOPIC / "courses" / "how-agents-work" / "lessons" / "01-running-an-agent"
    result = teach.check_script(script, statements_of(conftest.TOPIC), STYLE, settle.course_plan(lesson), [],
                                board=board, board_required=True)
    assert result["problems"] == []
    assert sum(r["class"] == "hand-over" for r in result["classes"]) == 6


# ---------- storyboard.md and the approval ----------

def test_check_storyboard_writes_the_md_and_prints_the_exact_log_line(ws, capsys):
    root, topic, lesson = ws
    (lesson / "storyboard.md").unlink()
    teach.cmd_check_storyboard(topic, lesson, conftest.PLUGIN / "story-styles")
    out = capsys.readouterr().out
    assert "storyboard checks passed: 5 steps, 3 statements cited" in out
    assert "warning: step 1 cites nothing" in out
    assert 'storyboard approval: current (approved by Test Approver on ' in out and '(reply: "Approve")' in out
    text = (lesson / "storyboard.md").read_text(encoding="utf-8")
    assert text.startswith('Please approve the story for "First" before it is built.')
    assert f"Who it is for: {LEARNER['who']}." in text
    assert "They will be able to: Follow the dice game from a guess to its answer." in text
    assert "2. Choose a model - The learner sees step 2 of the dice game." in text
    assert HANDOVERS[0] not in text and "agent-005" not in text and "program" not in text
    assert "do not edit by hand" in text.splitlines()[-1]


def test_check_storyboard_tells_the_builder_to_send_the_text_and_wait(ws, capsys):
    _, topic, lesson = ws
    (storyboard.approval_folder(lesson) / "CHANGELOG.md").unlink()
    teach.cmd_check_storyboard(topic, lesson, conftest.PLUGIN / "story-styles")
    out = capsys.readouterr().out
    assert "STOP: send the person the text of" in out and "wait for their reply" in out
    assert '--line "reply: <the person\'s reply, word for word>"' in out
    assert '--who "<the person\'s name>"' in out


def test_an_invented_example_is_named_for_the_person(ws):
    _, topic, lesson = ws
    board = board_of(lesson)
    board["steps"][3]["illustration"] = True
    text = storyboard.render(board, LEARNER["who"])
    assert ("To check: step 4 (Retries) uses an invented example, marked on screen as invented. "
            "Is it fair to the real thing?") in text.splitlines()
    assert sum(ln.startswith("To check:") for ln in text.splitlines()) == 1


@pytest.mark.parametrize("field", ["who", "goal"])
def test_the_checks_stop_when_the_profile_does_not_say_who_and_why(ws, capsys, field):
    _, topic, lesson = ws
    profile = topic / "profile.yaml"
    data = yaml.safe_load(profile.read_text(encoding="utf-8"))
    data["learner"][field] = ""
    profile.write_text(yaml.safe_dump(data), encoding="utf-8")
    found = storyboard.check(lesson)
    assert any(f"learner.{field} is empty. STOP and ask the person" in p and "Never guess it" in p for p in found)
    (lesson / "storyboard.md").unlink()
    with pytest.raises(SystemExit, match="storyboard checks failed"):
        teach.cmd_check_storyboard(topic, lesson, conftest.PLUGIN / "story-styles")
    assert not (lesson / "storyboard.md").exists()


def test_a_failing_storyboard_writes_no_md(ws, capsys):
    _, topic, lesson = ws
    board = board_of(lesson)
    board["steps"][0]["handover"] = "Is the default 1?"
    teach.write_json(lesson / "storyboard.json", board)
    (lesson / "storyboard.md").unlink()
    with pytest.raises(SystemExit, match="storyboard checks failed"):
        teach.cmd_check_storyboard(topic, lesson, conftest.PLUGIN / "story-styles")
    assert not (lesson / "storyboard.md").exists()


def test_the_log_line_printed_records_an_approval_the_gate_accepts(ws):
    root, topic, lesson = ws
    board = board_of(lesson)
    board["style_reason"] = "A run, from question to answer."
    write_storyboard(lesson, board)
    ok, why = storyboard.approval(lesson)
    assert not ok and why.startswith("stale: storyboard.json changed after the approval")
    line = storyboard.log_command(lesson, board).replace('"${CLAUDE_PLUGIN_ROOT}', f'"{conftest.PLUGIN}')
    args = (line.split(" log ", 1)[1].replace("<the person's name>", "Pat Owner")
            .replace("<the person's reply, word for word>", "Approve, the order reads well"))
    r = subprocess.run(f'"{sys.executable}" "{conftest.SCRIPTS / "teach.py"}" log {args}', shell=True, cwd=root,
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert f"Storyboard approved: {lesson.name} (3 lines, by Pat Owner)" in r.stdout
    ok, why = storyboard.approval(lesson)
    assert ok and "approved by Pat Owner" in why and '(reply: "Approve, the order reads well")' in why


@pytest.mark.parametrize("reply", ["", "<the person's reply, word for word>", "Change step 3 to come first"])
def test_an_approval_needs_the_persons_reply_saying_approve(ws, reply):
    _, _, lesson = ws
    approve_storyboard(lesson, who="Pat Owner", reply=reply)
    ok, why = storyboard.approval(lesson)
    assert not ok and "with the person's reply word for word, saying Approve" in why


@pytest.mark.parametrize("who", ["builder", "checker", "script", ""])
def test_an_approval_by_an_agent_does_not_count(ws, who):
    _, _, lesson = ws
    approve_storyboard(lesson, who=who)
    ok, why = storyboard.approval(lesson)
    assert not ok and "not a person" in why


def test_a_hand_edited_or_missing_md_is_refused(ws):
    _, _, lesson = ws
    md = lesson / "storyboard.md"
    md.write_text(md.read_text(encoding="utf-8").replace("The story:", "The story, shortened:"), encoding="utf-8")
    ok, why = storyboard.approval(lesson)
    assert not ok and "was not written from this storyboard.json and profile" in why
    md.unlink()
    assert "is missing" in storyboard.approval(lesson)[1]


def test_the_md_is_the_same_bytes_on_every_system(ws):
    _, _, lesson = ws
    assert b"\r\n" not in (lesson / "storyboard.md").read_bytes()


def test_an_approval_logged_for_another_lesson_does_not_count(ws):
    _, _, lesson = ws
    course = storyboard.approval_folder(lesson)
    (course / "CHANGELOG.md").unlink()
    teach.changelog(course, storyboard.APPROVED + "02-other",
                    [storyboard.FINGERPRINT_LINE + storyboard.fingerprint(board_of(lesson))], "Pat Owner")
    ok, why = storyboard.approval(lesson)
    assert not ok and f"no \"Storyboard approved: {lesson.name}\" entry" in why


# ---------- the script against the storyboard ----------

def test_the_script_must_tell_the_approved_story(ws):
    _, topic, lesson = ws
    script = teach.read_json(lesson / "script.json")
    board = board_of(lesson)
    assert storyboard.script_mismatches(board, script) == []
    script["steps"][1]["title"] = "Pick a model"                       # a reworded title: no new approval
    script["steps"][1]["body"][-1] = "So what does the agent send on?"    # a reworded hand-over: no new approval
    assert storyboard.script_mismatches(board, script) == []
    script["steps"][2]["cites"] = ["agent-005"]
    script["steps"][3]["illustration"] = "Imagine the dice game asks twice."
    board["steps"][4]["illustration"] = True
    script["why"] = "Something else."
    found = storyboard.script_mismatches(board, script)
    assert [f.split(" (")[0] for f in found] == [
        "why differs from the approved storyboard",
        "step 3: cites ['agent-005'], the storyboard ['loop-001']",
        "step 4: the script has an illustration, the storyboard marks none",
        "step 5: the script has no illustration, the storyboard marks one"]
    way = "change script.json to match storyboard.json, or change storyboard.json, run teach.py check-storyboard and get it approved again"
    assert all(way in f for f in found)
    script = teach.read_json(lesson / "script.json")
    script["steps"].pop(2)
    assert storyboard.script_mismatches(board_of(lesson), script)[0].startswith(
        "the script has 4 steps, the approved storyboard 5")


def test_most_steps_of_the_script_end_on_a_hand_over_question(ws):
    _, topic, lesson = ws
    script = teach.read_json(lesson / "script.json")
    assert storyboard.script_handover_problems(script) == []
    for k in (0, 1):   # two of four is half: still enough
        script["steps"][k]["body"] = script["steps"][k]["body"][:-1]
    assert storyboard.script_handover_problems(script) == []
    script["steps"][2]["body"] = script["steps"][2]["body"][:-1]
    assert storyboard.script_handover_problems(script)[0].startswith(
        "1 of the 4 steps before the last end on a hand-over question; at least 2 must")
    script = teach.read_json(lesson / "script.json")
    script["steps"][4]["body"].append("What comes next?")
    assert storyboard.script_handover_problems(script) == [
        "step 5, the last step, ends on a question; it answers the opening question instead"]
    result = teach.check_script(script, statements_of(topic), STYLE, None, [], board=board_of(lesson), board_required=True)
    assert "storyboard: step 5, the last step, ends on a question; it answers the opening question instead" in result["problems"]


def test_check_script_needs_a_storyboard_when_one_is_required(ws):
    _, topic, lesson = ws
    script = teach.read_json(lesson / "script.json")
    statements = statements_of(topic)
    result = teach.check_script(script, statements, STYLE, None, [], board=None, board_required=True)
    assert any(p.startswith("storyboard: no storyboard.json") for p in result["problems"])
    result = teach.check_script(script, statements, STYLE, None, [], board=board_of(lesson), board_required=True)
    assert not [p for p in result["problems"] if p.startswith("storyboard")]


# ---------- hand-over sentences ----------

def test_a_hand_over_question_is_closed_by_script_and_never_sent_as_a_fact(ws):
    _, topic, lesson = ws
    rows = {r["id"]: r for r in settle.run(lesson)}
    assert rows["1.3"]["class"] == "hand-over" and rows["1.3"]["text"] == HANDOVERS[0] and not rows["1.3"]["problems"]
    assert rows["5.2"]["class"] != "hand-over"   # the last step has none
    forms.cmd_stage("grounding", lesson, None)
    folder = forms.checks_dir("grounding", lesson)
    closed = teach.read_json(folder / "closed.json")
    for uid in ("1.3", "2.4", "3.4", "4.3"):
        assert closed[uid]["by"] == "script: hand-over question, checked by the question rules"
        assert closed[uid]["answers"]["G1"] == "no"
    sent = [u["id"] for u in teach.read_json(folder / "run-1" / "answer.json")["units"]]
    assert not {"1.3", "2.4", "3.4", "4.3"} & set(sent)


def test_a_question_mark_alone_does_not_make_a_hand_over(ws):
    _, topic, lesson = ws
    script = teach.read_json(lesson / "script.json")
    script["steps"][1]["body"][0] = "Does an agent have a default LLM model? The dice game names its model."
    rows = {r["id"]: r for r in settle.classify(script, statements_of(topic), None, [], story=True)}
    assert rows["2.2"]["class"] != "hand-over"       # a question in the middle of a step is classed as before
    script["steps"][4]["body"].append("What comes next?")
    rows = {r["id"]: r for r in settle.classify(script, statements_of(topic), None, [], story=True)}
    assert rows["5.3"]["class"] != "hand-over"       # the last step has none: its question is judged as before
    rows = {r["id"]: r for r in settle.classify(script, statements_of(topic), None, [], story=False)}
    assert rows["2.4"]["class"] != "hand-over"       # no storyboard: no hand-over class at all


def test_a_question_that_asserts_a_fact_is_a_script_failure_not_a_loophole(ws):
    _, topic, lesson = ws
    script = teach.read_json(lesson / "script.json")
    board = board_of(lesson)
    bad = "Why is the retry count 1?"
    script["steps"][1]["body"][-1] = bad     # the script's own question, reworded from the storyboard's
    rows = {r["id"]: r for r in settle.classify(script, statements_of(topic), None, [], story=True)}
    assert rows["2.4"]["class"] == "hand-over"
    assert any("states a number" in p for p in rows["2.4"]["problems"])
    result = teach.check_script(script, statements_of(topic), STYLE, None, [], board=board, board_required=True)
    assert any("hand-over question states a number" in p for p in result["problems"])


# ---------- the gates ----------

def test_staging_refuses_without_a_current_approval(ws, capsys):
    _, topic, lesson = ws
    (storyboard.approval_folder(lesson) / "CHANGELOG.md").unlink()
    assert forms.cmd_stage("grounding", lesson, None) == 1
    out = capsys.readouterr().out
    assert "script: storyboard: no \"Storyboard approved: 01-first\" entry" in out and "NOT STAGED" in out
    assert not forms.checks_dir("grounding", lesson).exists()
    assert forms.cmd_stage("reader", lesson, None) == 1


def test_staging_refuses_a_storyboard_changed_after_its_approval(ws, capsys):
    _, topic, lesson = ws
    board = board_of(lesson)
    board["steps"][0]["idea"] = "A guess waits for a verdict."
    write_storyboard(lesson, board)
    assert forms.cmd_stage("grounding", lesson, None) == 1
    assert "script: storyboard: stale: storyboard.json changed after the approval" in capsys.readouterr().out


def test_a_staging_records_the_storyboard_it_was_staged_against(ws):
    _, _, lesson = ws
    forms.cmd_stage("grounding", lesson, None)
    stage = teach.read_json(forms.checks_dir("grounding", lesson) / "stage.json")
    assert stage["storyboard"] == storyboard.fingerprint(board_of(lesson))
    assert not storyboard.legacy(lesson) and storyboard.required(lesson)


def test_verify_write_script_fails_without_the_approval(ws):
    _, _, lesson = ws
    (storyboard.approval_folder(lesson) / "CHANGELOG.md").unlink()
    rows = {name: (ok, detail) for ok, name, detail in verify_stage.verify("write-script", lesson).rows}
    ok, detail = rows["storyboard approved by a person and current"]
    assert not ok and "no \"Storyboard approved: 01-first\" entry" in detail


def test_the_scene_form_waits_for_the_storyboard(ws, monkeypatch):
    import rank
    import rules
    _, _, lesson = ws
    monkeypatch.setattr(rank, "load_kit", lambda additions=None: [])
    monkeypatch.setattr(teach, "check_scene_plan", lambda plan, script, kit: [])
    monkeypatch.setattr(rules, "run", lambda stage, target: [])
    monkeypatch.setattr(forms, "layout_failures", lambda lesson: [])   # tested in test_titles_and_moves.py
    teach.write_json(lesson / "scene-plan.json", {"steps": []})
    assert forms.script_failures("scene", lesson) == []
    (storyboard.approval_folder(lesson) / "CHANGELOG.md").unlink()
    failures = forms.script_failures("scene", lesson)
    assert len(failures) == 1 and failures[0].startswith('storyboard: no "Storyboard approved: 01-first"')


# ---------- lessons from before the storyboard ----------

def make_legacy(lesson: Path) -> None:
    """A lesson as the example topics hold them: its grounding staged before storyboards, no storyboard."""
    folder = forms.checks_dir("grounding", lesson)
    stage = teach.read_json(folder / "stage.json")
    stage.pop("storyboard")
    teach.write_json(folder / "stage.json", stage)
    (lesson / "storyboard.json").unlink()
    (lesson / "storyboard.md").unlink()


def test_a_lesson_staged_before_storyboards_keeps_its_gate_until_staged_again(ws, capsys):
    _, topic, lesson = ws
    forms.cmd_stage("grounding", lesson, None)
    make_legacy(lesson)
    assert storyboard.legacy(lesson) and not storyboard.required(lesson)
    rows = {name: (ok, detail) for ok, name, detail in verify_stage.verify("write-script", lesson).rows}
    assert rows["storyboard approved by a person and current"][0] is True
    assert "not required" in rows["storyboard approved by a person and current"][1]
    capsys.readouterr()
    assert forms.cmd_stage("grounding", lesson, None) == 1   # staging again needs a storyboard
    assert "script: storyboard: no " in capsys.readouterr().out
    write_storyboard(lesson)                                  # writing one opts the lesson in
    assert storyboard.required(lesson)


def test_a_lesson_never_staged_needs_a_storyboard(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    topic = make_topic(tmp_path)
    lesson = topic / "courses" / "c" / "lessons" / "01-first"
    (lesson / "storyboard.json").unlink()
    assert not storyboard.legacy(lesson) and storyboard.required(lesson)


# ---------- A6 and the form version ----------

def test_g9_is_blocking_and_the_new_story_questions_ask_only_storyboard_lessons():
    form = forms.get_form("grounding")
    q = {x["id"]: x for x in form["questions"]}
    assert form["version"] == 8
    assert q["G9"]["severity"] == "blocking"
    assert (q["G13"]["scope"], q["G14"]["scope"], q["G15"]["scope"]) == ("step", "step", "once")
    assert q["G13"]["only_when"] in forms.PRESENT and q["G15"]["only_when"] in forms.PRESENT
    past = forms.past_questions("grounding", 4)
    v4 = {x["id"]: x for x in past}
    assert v4["G9"]["severity"] == "advisory" and "G13" not in v4
    # reworded to ask less (decided 2026-12-06): a limit or cost only where a cited statement states one
    assert forms.relaxed_since(q["G9"]) == 4 and forms.question_view(q["G9"]) != forms.question_view(v4["G9"])
    assert "only when a statement the lesson cites states it" in q["G9"]["question"]
    assert "must not invent one" in q["G9"]["fail"]


def test_step_units_ask_g13_and_g14_from_step_two_and_the_lesson_g15(ws):
    _, _, lesson = ws
    forms.cmd_stage("grounding", lesson, None)
    units = {u["id"]: u for u in teach.read_json(forms.checks_dir("grounding", lesson) / "skeleton.json")}
    assert "step 1" not in units
    assert set(units["step 2"]["answers"]) == {"G13", "G14"}
    assert {"G9", "G15"} <= set(units["lesson"]["answers"]) and "G13" not in units["lesson"]["answers"]


def test_a_changed_step_sends_the_step_after_it_too(ws):
    _, topic, lesson = ws
    forms.cmd_stage("grounding", lesson, None)
    assert answer_runs("grounding", lesson, {}) == 0
    script = teach.read_json(lesson / "script.json")
    script["steps"][2]["body"][0] = "The agent sends the prompts to the LLM, including the user's message. The dice game waits a moment."
    teach.write_json(lesson / "script.json", script)
    teach.cmd_check_script(topic, lesson, conftest.PLUGIN / "story-styles")
    assert forms.cmd_stage("grounding", lesson, None) == 0
    folder = forms.checks_dir("grounding", lesson)
    sent = [u["id"] for u in teach.read_json(folder / "run-1" / "answer.json")["units"]]
    assert sent == ["3.3", "step 3", "step 4"]
    pack = teach.read_json(folder / "run-1" / "pack.json")
    assert [st["step"] for st in pack["steps"]] == [2, 3, 4]   # step 2 is the step before step 3


def raise_g9_in_the_record(lesson: Path) -> Path:
    """The recorded result as version 4 left it: staged when G9 was advisory."""
    folder = forms.checks_dir("grounding", lesson)
    for name in ("stage.json", "result.json"):
        data = teach.read_json(folder / name)
        data["version"] = 4
        teach.write_json(folder / name, data)
    form = folder / "run-1" / "form.md"
    form.write_text(form.read_text(encoding="utf-8").replace("G9 Story style [blocking, once]",
                                                             "G9 Story style [advisory, once]"), encoding="utf-8")
    return folder


def test_a_result_with_g9_yes_stands_after_g9_became_blocking(ws):
    _, _, lesson = ws
    forms.cmd_stage("grounding", lesson, None)
    assert answer_runs("grounding", lesson, {}) == 0
    raise_g9_in_the_record(lesson)
    ok, why, _ = forms.result_status("grounding", lesson)
    assert ok, why


def test_a_result_with_a_g9_flag_goes_stale_when_g9_becomes_blocking(ws):
    _, _, lesson = ws
    forms.cmd_stage("grounding", lesson, None)
    assert answer_runs("grounding", lesson, {}) == 0
    folder = raise_g9_in_the_record(lesson)
    result = teach.read_json(folder / "result.json")
    result["advisory"].append({"unit": "lesson", "question": "G9", "title": "Story style"})
    teach.write_json(folder / "result.json", result)
    ok, why, _ = forms.result_status("grounding", lesson)
    assert not ok and why == "checked with form version 4, the form is now version 8"


def test_a_version_4_result_with_no_run_folder_is_read_against_the_kept_copy(ws):
    """Every unit closed by script or kept: no run folder holds the form, so the copy of version 4 in
    checklists/past is what it was staged with (harness lessons 2 and 5)."""
    _, _, lesson = ws
    forms.cmd_stage("grounding", lesson, None)
    assert answer_runs("grounding", lesson, {}) == 0
    folder = forms.checks_dir("grounding", lesson)
    make_legacy(lesson)
    for name in ("stage.json", "result.json"):
        data = teach.read_json(folder / name)
        data["version"] = 4
        teach.write_json(folder / name, data)
    stage = teach.read_json(folder / "stage.json")
    (folder / "run-1" / "form.md").unlink()
    assert forms.asks_the_same("grounding", folder, stage, lesson)
    result = teach.read_json(folder / "result.json")
    result["advisory"].append({"unit": "lesson", "question": "G9", "title": "Story style"})
    teach.write_json(folder / "result.json", result)
    assert not forms.asks_the_same("grounding", folder, stage, lesson)


# ---------- the reason line on the way to the learner ----------

def test_the_reason_line_reaches_the_checker_pack_and_the_reader(ws):
    _, topic, lesson = ws
    script = teach.read_json(lesson / "script.json")
    pack = packs.grounding_pack(script, statements_of(topic))
    assert pack["why"] == script["why"] and pack["after_this_you_can"] == script["after_this_you_can"]
    view = packs.reader_view(script)
    assert f"Why: {script['why']}" in view and view.index("Why:") < view.index("Step 1.")
    del script["why"], script["after_this_you_can"]
    assert "why" not in packs.grounding_pack(script, statements_of(topic)) and "Why:" not in packs.reader_view(script)


def test_a_written_note_shows_the_reason_line(ws, monkeypatch):
    _, topic, lesson = ws
    import importlib.util
    spec = importlib.util.spec_from_file_location("plugin_site", conftest.SCRIPTS / "site.py")
    plugin_site = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(plugin_site)
    note = topic / "notes" / "n"
    note.mkdir(parents=True)
    script = teach.read_json(lesson / "script.json")
    script["id"] = "n"
    teach.write_json(note / "script.json", script)
    monkeypatch.setattr(plugin_site, "gates_ok", lambda folder, kind: True)
    monkeypatch.setattr(plugin_site, "sources_checked", lambda *a: "today")
    out = topic.parent / "site"
    plugin_site.build_note(topic, {"title": "T", "source_name": "S"}, note, out, statements_of(topic))
    html = (out / topic.name / "notes" / "n.html").read_text(encoding="utf-8")
    assert "<strong>Why:</strong> Your program will ask a model for answers." in html
    assert "<strong>After this you can:</strong> Follow the dice game" in html


# ---------- bridges ----------

def test_a_card_ending_on_its_hand_over_takes_no_bridge_on_that_link():
    cards = ["Step one. What comes next?", "Step two. Then what?", "Step three, the end."]
    found = page_voice.bridges_problems({1: {"after": "Next, the second step."},
                                         2: {"before": "We saw the first step."},
                                         3: {"after": "That is the end of this lesson."}}, cards)
    assert found == [
        "bridge step 1 after: step 1 ends on its hand-over question, which replaces this bridge; remove the line",
        "bridge step 2 before: step 1 ends on its hand-over question, which replaces this bridge; remove the line"]
    assert page_voice.bridges_problems({2: {"after": "Next, the third step."}}, cards)[0].startswith("bridge step 2 after: step 2 ends")


def test_cards_without_a_hand_over_keep_their_bridges():
    cards = ["Step one. It starts.", "Step two. It goes on.", "Step three, the end."]
    assert page_voice.bridges_problems({1: {"after": "Next, the agent waits."},
                                         2: {"before": "We saw the agent wait."}}, cards) == []
    # a step with no hand-over question (most steps have one, not all) keeps its bridges beside one that has
    cards = ["Step one. What comes next?", "Step two. It goes on.", "Step three, the end."]
    assert page_voice.bridges_problems({2: {"after": "Next, the agent waits."},
                                         3: {"before": "We saw the agent wait."}}, cards) == []


def test_a_lesson_from_before_storyboards_keeps_its_bridges_on_a_question():
    cards = ["Step one. What comes next?", "Step two. It goes on.", "Step three, the end."]
    assert page_voice.bridges_problems({1: {"after": "Next, the agent waits."}}, cards, story=False) == []
    assert page_voice.bridges_problems({1: {"after": "Next, the agent waits."}}, cards, story=True) != []


def test_the_fixture_storyboard_is_what_storyboard_of_makes(ws):
    _, _, lesson = ws
    assert board_of(lesson) == storyboard_of(teach.read_json(lesson / "script.json"))


def test_a_version_4_run_form_with_the_old_g9_words_stands_when_g9_was_not_answered_no(ws):
    """G9 was reworded to ask less ("Relaxed since: version 4"): a yes to the stricter words is a yes."""
    _, _, lesson = ws
    forms.cmd_stage("grounding", lesson, None)
    assert answer_runs("grounding", lesson, {}) == 0
    folder = raise_g9_in_the_record(lesson)
    make_legacy(lesson)   # a lesson from version 4 has no storyboard, so G13 to G15 ask nothing of it
    v4 = (conftest.PLUGIN / "checklists" / "past" / "grounding-v4.md").read_text(encoding="utf-8")
    (folder / "run-1" / "form.md").write_text(v4, encoding="utf-8")
    ok, why, _ = forms.result_status("grounding", lesson)
    assert ok, why


def test_a_reworded_question_not_marked_relaxed_sends_the_result_back(ws, monkeypatch):
    _, _, lesson = ws
    forms.cmd_stage("grounding", lesson, None)
    assert answer_runs("grounding", lesson, {}) == 0
    folder = raise_g9_in_the_record(lesson)
    real = forms.get_form

    def reworded(name):
        form = real(name)
        if name == "grounding":
            form = {**form, "questions": [{**q, "question": q["question"] + " Read it twice."} if q["id"] == "G10"
                                          else q for q in form["questions"]]}
        return form
    monkeypatch.setattr(forms, "get_form", reworded)
    ok, why, _ = forms.result_status("grounding", lesson)
    assert not ok and why == "checked with form version 4, the form is now version 8"


# ---------- the storyboard decides the steps, the checkers the sentences (decided 2026-12-06) ----------

def with_topics(topic: Path, topics: dict[str, str]) -> dict:
    statements = {k: dict(v) for k, v in statements_of(topic).items()}
    for sid, concept in topics.items():
        statements[sid]["concept"] = concept
    return statements


def test_a_step_drawing_on_more_than_one_topic_is_a_point_for_the_person(ws):
    _, topic, lesson = ws
    board = board_of(lesson)
    statements = with_topics(topic, {"agent-005": "agent", "retry-003": "output-retries"})
    board["steps"][3]["cites"] = ["agent-005", "retry-003"]
    assert problems(topic, lesson, board) == []                     # a warning, never a failure
    why = "may hold more than one idea (it draws on 2 topics: agent, output retries)"
    assert storyboard.review_points(board, statements) == [(4, why)]
    assert f"step 4: {why}" in storyboard.warnings(board, statements)
    assert (f"To check: step 4 (Retries) {why}. Keep it as one step, or say how to split it."
            in storyboard.render(board, LEARNER["who"], statements).splitlines())


def test_one_topic_is_no_point_and_the_wording_of_the_idea_line_is_not_read(ws):
    """One signal only (decided 2026-12-06): the joiner words (", and", ";", " then") no longer count."""
    _, topic, lesson = ws
    board = board_of(lesson)
    statements = with_topics(topic, {"agent-005": "agent", "retry-003": "agent"})
    board["steps"][3]["cites"] = ["agent-005", "retry-003"]
    board["steps"][3]["idea"] = "Retries have a default, and the dice game uses it; then it stops."
    assert storyboard.review_points(board, statements) == []
    assert storyboard.review_points(board) == []                    # no statements, no points


def test_the_last_step_is_never_a_point(ws):
    _, topic, lesson = ws
    board = board_of(lesson)
    statements = with_topics(topic, {"agent-005": "agent", "retry-003": "output-retries"})
    board["steps"][-1]["cites"] = ["agent-005", "retry-003"]
    assert storyboard.review_points(board, statements) == []


def test_the_proof_lesson_storyboard_names_steps_3_and_7():
    """The citations of the proof lesson's storyboard (make-video-story, 2026-12-06): step 7 cites two
    plugin-overview statements and one page-and-video statement; step 8, the last, cites three topics."""
    cites = [[], ["grounding-003", "grounding-004"], ["checkers-003", "grounding-008"], ["checkers-001", "checkers-004"],
             ["done-gates-001", "done-gates-002"], ["done-gates-009"],
             ["plugin-overview-001", "plugin-overview-007", "page-and-video-006"],
             ["grounding-003", "done-gates-001", "page-and-video-008"]]
    statements = {c: {"concept": c.rsplit("-", 1)[0]} for step in cites for c in step}
    board = {"steps": [{"cites": c} for c in cites]}
    assert storyboard.review_points(board, statements) == [
        (3, "may hold more than one idea (it draws on 2 topics: checkers, grounding)"),
        (7, "may hold more than one idea (it draws on 2 topics: page and video, plugin overview)")]


def test_a_step_with_an_invented_example_and_two_topics_gets_one_to_check_line(ws):
    _, topic, lesson = ws
    board = board_of(lesson)
    statements = with_topics(topic, {"agent-005": "agent", "retry-003": "output-retries"})
    board["steps"][3].update(cites=["agent-005", "retry-003"], illustration=True)
    lines = [ln for ln in storyboard.render(board, LEARNER["who"], statements).splitlines() if ln.startswith("To check:")]
    assert lines == ["To check: step 4 (Retries) uses an invented example, marked on screen as invented. Is it fair "
                     "to the real thing? It also may hold more than one idea (it draws on 2 topics: agent, output "
                     "retries). Keep it as one step, or say how to split it."]


def test_check_storyboard_puts_the_points_in_the_message_and_the_approval_reads_the_same(ws, capsys, monkeypatch):
    _, topic, lesson = ws
    statements = with_topics(topic, {"agent-005": "agent", "retry-003": "output-retries"})
    monkeypatch.setattr(storyboard, "topic_statements", lambda _lesson: statements)
    board = board_of(lesson)
    board["steps"][3]["cites"] = ["agent-005", "retry-003"]
    write_storyboard(lesson, board)
    teach.cmd_check_storyboard(topic, lesson, conftest.PLUGIN / "story-styles")
    out = capsys.readouterr().out
    assert "warning: step 4: may hold more than one idea (it draws on 2 topics: agent, output retries)" in out
    assert "To check: step 4 (Retries) may hold more than one idea" in (lesson / "storyboard.md").read_text(encoding="utf-8")
    approve_storyboard(lesson)
    ok, why = storyboard.approval(lesson)
    assert ok, why


@conftest.needs_pilot
def test_the_sample_storyboard_names_steps_5_and_6_for_the_person():
    board = json.loads((SAMPLE / "storyboard.json").read_text(encoding="utf-8"))
    assert storyboard.review_points(board, statements_of(conftest.TOPIC)) == [
        (5, "may hold more than one idea (it draws on 2 topics: agent run, tool call loop)"),
        (6, "may hold more than one idea (it draws on 3 topics: agent, agent run, structured output)")]


def test_g11_leaves_the_step_structure_of_a_storyboard_lesson_to_the_person():
    q = {x["id"]: x for x in forms.get_form("grounding")["questions"]}["G11"]
    assert q["severity"] == "blocking" and forms.relaxed_since(q) == 4
    assert "a person approved the number of steps, their order and which idea sits in which step" in q["question"]
    assert "never answer no to ask for a step to be split, merged or moved" in q["question"]
    v5 = {x["id"]: x for x in forms.past_questions("grounding", 5)}["G11"]
    assert "split" not in v5["question"]


def test_a_g11_no_from_version_5_is_asked_again_and_a_yes_stands(ws):
    _, _, lesson = ws
    forms.cmd_stage("grounding", lesson, None)
    assert answer_runs("grounding", lesson, {}) == 0
    folder = forms.checks_dir("grounding", lesson)
    for name in ("stage.json", "result.json"):
        data = teach.read_json(folder / name)
        data["version"] = 5
        teach.write_json(folder / name, data)
    v5 = (conftest.PLUGIN / "checklists" / "past" / "grounding-v5.md").read_text(encoding="utf-8")
    (folder / "run-1" / "form.md").write_text(v5, encoding="utf-8")
    ok, why, _ = forms.result_status("grounding", lesson)
    assert ok, why
    result = teach.read_json(folder / "result.json")
    result["blocking"].append({"unit": "lesson", "question": "G11", "title": "As good as the sample"})
    teach.write_json(folder / "result.json", result)
    ok, why, _ = forms.result_status("grounding", lesson)
    assert not ok and why == "checked with form version 5, the form is now version 8"


# ---------- a form change starts a fresh budget ----------

def spend_the_budget_under(lesson: Path, version: int, record_version: bool = True) -> None:
    ledger = forms.read_ledger("grounding", lesson)
    ledger["rounds"] = forms.BUDGET
    if record_version:
        ledger["form_version"] = version
    else:
        ledger.pop("form_version", None)
    teach.write_json(forms.ledger_path("grounding", lesson), ledger)
    folder = forms.checks_dir("grounding", lesson)
    stage = teach.read_json(folder / "stage.json")
    stage["version"] = version
    teach.write_json(folder / "stage.json", stage)


@pytest.mark.parametrize("record_version", [True, False])
def test_a_newer_form_starts_a_fresh_budget_recorded_as_a_form_change(ws, capsys, record_version):
    _, topic, lesson = ws
    forms.cmd_stage("grounding", lesson, None)
    spend_the_budget_under(lesson, 5, record_version)
    capsys.readouterr()
    assert forms.cmd_stage("grounding", lesson, None) == 0
    out = capsys.readouterr().out
    assert "form grounding 01-first: form changed (version 5 to 8); the round budget starts again" in out
    assert "The count started again because the form changed (version 5 to 8)" in out
    ledger = forms.read_ledger("grounding", lesson)
    assert ledger["rounds"] == 1 and ledger["form_version"] == 8 and "resets" not in ledger
    change = [h for h in ledger["history"] if "form changed" in h]
    assert change == [{"form changed": "version 5 to 8", "date": change[0]["date"], "after_rounds": forms.BUDGET}]
    kinds = [x["kind"] for x in teach.read_json(lesson / "cost.json")["forms"]["grounding"]["rounds"]]
    assert "form changed (version 5 to 8)" in kinds and not any("reset" in k for k in kinds)
    capsys.readouterr()
    forms.cmd_budget("grounding", lesson, False, "")
    assert "1 of 2 checker rounds used" in capsys.readouterr().out


def test_the_same_form_keeps_a_spent_budget_spent(ws, capsys):
    _, _, lesson = ws
    forms.cmd_stage("grounding", lesson, None)
    spend_the_budget_under(lesson, forms.get_form("grounding")["version"])
    capsys.readouterr()
    assert forms.cmd_stage("grounding", lesson, None) == 1
    assert "the budget of 2 checker rounds is spent" in capsys.readouterr().out


# ---------- an earlier sample, kept ----------

def test_a_result_compared_with_a_kept_earlier_sample_stands_and_any_other_sample_does_not(ws):
    import hashlib
    _, _, lesson = ws
    forms.cmd_stage("grounding", lesson, None)
    assert answer_runs("grounding", lesson, {}) == 0
    folder = forms.checks_dir("grounding", lesson)
    kept = next((SAMPLE / "past").glob("script-*.json"))

    def staged_against(print_):
        for name in ("stage.json", "result.json"):
            data = teach.read_json(folder / name)
            data["inputs"]["samples/script.json"] = print_
            teach.write_json(folder / name, data)
    staged_against(hashlib.sha256(kept.read_bytes()).hexdigest())
    ok, why, _ = forms.result_status("grounding", lesson)
    assert ok, why
    staged_against("0" * 64)
    ok, why, _ = forms.result_status("grounding", lesson)
    assert not ok and why == "inputs changed since the checkers ran: samples/script.json"


def test_an_approval_of_an_older_message_goes_stale_when_a_to_check_line_is_added(ws, capsys, monkeypatch):
    """The same storyboard.json, but the message now asks the person about a step (a rule added after their
    approval): they never saw that line, so they are asked again."""
    _, topic, lesson = ws
    board = board_of(lesson)
    board["steps"][3]["cites"] = ["agent-005", "retry-003"]
    write_storyboard(lesson, board)                 # the message as it was: one topic per step, no To check line
    approve_storyboard(lesson)
    assert storyboard.approval(lesson)[0]
    statements = with_topics(topic, {"agent-005": "agent", "retry-003": "output-retries"})
    monkeypatch.setattr(storyboard, "topic_statements", lambda _lesson: statements)
    teach.cmd_check_storyboard(topic, lesson, conftest.PLUGIN / "story-styles")
    out = capsys.readouterr().out
    assert "storyboard approval: not yet" in out
    ok, why = storyboard.approval(lesson)
    assert not ok and why.startswith("stale: storyboard.md is not the message the person approved")


def test_a_lesson_spent_under_version_5_is_staged_again_as_the_builder_is_told(ws, capsys, monkeypatch):
    """The proof run: a storyboard lesson staged under form version 5, G11 failed 3 of 3, the budget spent.
    The builder's commands: check-storyboard, check-script, stage. A fresh budget, and what is sent."""
    _, topic, lesson = ws
    real = forms.get_form
    v5_text = (conftest.PLUGIN / "checklists" / "past" / "grounding-v5.md").read_text(encoding="utf-8")
    v5 = {**real("grounding"), "version": 5, "text": v5_text, "questions": forms.parse_questions(v5_text)}
    monkeypatch.setattr(forms, "get_form", lambda name: v5 if name == "grounding" else real(name))
    forms.cmd_stage("grounding", lesson, None)
    assert answer_runs("grounding", lesson, {}) == 0    # verdicts kept under version 5
    monkeypatch.undo()
    folder = forms.checks_dir("grounding", lesson)
    assert teach.read_json(folder / "stage.json")["version"] == 5
    result = teach.read_json(folder / "result.json")
    result["blocking"].append({"unit": "lesson", "question": "G11", "title": "As good as the sample"})
    teach.write_json(folder / "result.json", result)
    spend_the_budget_under(lesson, 5)
    assert not forms.result_status("grounding", lesson)[0]
    capsys.readouterr()
    teach.cmd_check_storyboard(topic, lesson, conftest.PLUGIN / "story-styles")
    assert "storyboard approval: current" in capsys.readouterr().out
    teach.cmd_check_script(topic, lesson, conftest.PLUGIN / "story-styles")
    capsys.readouterr()
    assert forms.cmd_stage("grounding", lesson, None) == 0
    out = capsys.readouterr().out
    assert "form changed (version 5 to 8); the round budget starts again" in out and "round 1 of 2" in out
    sent = [u["id"] for u in teach.read_json(folder / "run-1" / "answer.json")["units"]]
    units = teach.read_json(folder / "skeleton.json")
    closed = teach.read_json(folder / "closed.json")
    # every verdict kept under version 5 is set aside: the whole lesson goes back, less what scripts close
    assert len(sent) == len(units) - len(closed) and "lesson" in sent
    assert all(c["by"].startswith("script") for c in closed.values())


# ---------- a course term is explained in a body sentence; a background line is general knowledge ----------

def script_with(lesson: Path, change) -> dict:
    script = teach.read_json(lesson / "script.json")
    change(script)
    return script


def exact(topic: Path, lesson: Path, script: dict) -> dict:
    return teach.check_script(script, statements_of(topic), STYLE, None, [], **teach.storyboard_args(lesson))


def test_a_background_line_that_uses_a_term_of_the_subject_fails_and_names_the_right_place(ws):
    _, topic, lesson = ws

    def change(s):
        s["terms"] = [{"term": "retry count", "step": 4}]
        s["steps"][3]["background"] = "A retry count is how many times something is tried again."
    result = exact(topic, lesson, script_with(lesson, change))
    assert ("story: the background in step 4 uses 'retry count', a term of the subject (`terms`, step 4): explain "
            "it in a body sentence of step 4 that cites the statement defining it; a background line is general "
            "knowledge only. If 'retry count' is general knowledge, take it out of `terms`") in result["problems"]


def test_a_general_background_line_and_a_term_explained_in_the_body_pass(ws):
    _, topic, lesson = ws

    def change(s):
        s["terms"] = [{"term": "retry count", "step": 4}]
        s["steps"][3]["background"] = "Trying something again after it fails is common in programs."
    result = exact(topic, lesson, script_with(lesson, change))
    assert not [p for p in result["problems"] if "background in step" in p]
    # a word in no `terms` entry may be explained in a background line
    result = exact(topic, lesson, script_with(lesson, lambda s: s["steps"][3].update(
        background="A retry count is how many times something is tried again.")))
    assert not [p for p in result["problems"] if "background in step" in p]


# ---------- a step title that drops a qualifier: an advisory before any checker ----------

def test_a_title_that_drops_a_qualifier_of_its_cited_statement_is_a_warning(ws):
    _, topic, lesson = ws
    script = script_with(lesson, lambda s: s["steps"][1].update(title="A default LLM model for the agent"))
    lines = settle.title_qualifiers(script, statements_of(topic))
    assert lines and all(ln.startswith('step 2 title "A default LLM model for the agent" may drop "') for ln in lines)
    assert any('may drop "optional" from agent-005' in ln for ln in lines)
    result = exact(topic, lesson, script)
    assert any("may drop \"optional\"" in w for w in result["warnings"])
    assert not any("may drop" in p for p in result["problems"])    # advisory: a title is a label
    kept = script_with(lesson, lambda s: s["steps"][1].update(title="An agent can have an optional default model"))
    assert settle.title_qualifiers(kept, statements_of(topic)) == []
    assert settle.title_qualifiers(teach.read_json(lesson / "script.json"), statements_of(topic)) == []


# ---------- a staging no checker used is not a round ----------

def rounds_of(lesson: Path) -> list[dict]:
    return teach.read_json(lesson / "cost.json")["forms"]["grounding"]["rounds"]


def test_a_staging_replaced_before_any_checker_answered_gives_its_round_back(ws, capsys):
    _, _, lesson = ws
    assert forms.cmd_stage("grounding", lesson, None) == 0
    first = teach.read_json(forms.checks_dir("grounding", lesson) / "stage.json")["staging"]
    capsys.readouterr()
    assert forms.cmd_stage("grounding", lesson, None) == 0          # staged again on changed text, say
    out = capsys.readouterr().out
    assert (f"staging {first} (round 1) was replaced before any checker answered or any tokens were recorded, so "
            "it does not count as a round") in out
    assert "round 1 of 2" in out and f"Staging {first} was replaced unused, so it does not count." in out
    ledger = forms.read_ledger("grounding", lesson)
    assert ledger["rounds"] == 1
    assert {"unused staging": first, "date": forms.today(), "round given back": 1} in ledger["history"]
    replaced = [x for x in rounds_of(lesson) if x.get("staging") == first]
    assert replaced and replaced[0]["unused"] == forms.UNUSED          # kept as the record, marked
    totals = teach.read_json(lesson / "cost.json")["forms"]["grounding"]["totals"]
    assert totals["rounds"] == 1 and totals["checker_runs"] == 1


def test_a_spent_budget_whose_last_staging_no_checker_used_can_be_staged_again(ws, capsys):
    _, _, lesson = ws
    forms.cmd_stage("grounding", lesson, None)
    forms.cmd_tokens("grounding", lesson, 1, 1000, False)          # round 1: a checker ran
    forms.cmd_stage("grounding", lesson, None)                      # round 2, never started
    assert forms.read_ledger("grounding", lesson)["rounds"] == 2
    capsys.readouterr()
    assert forms.cmd_stage("grounding", lesson, None) == 0
    assert "round 2 of 2" in capsys.readouterr().out
    assert forms.read_ledger("grounding", lesson)["rounds"] == 2


@pytest.mark.parametrize("used", ["answered", "tokens"])
def test_a_staging_a_checker_used_keeps_its_round(ws, capsys, used):
    _, _, lesson = ws
    forms.cmd_stage("grounding", lesson, None)
    folder = forms.checks_dir("grounding", lesson)
    if used == "answered":                   # a checker filled an answer and nobody ran forms.py check yet
        path = folder / "run-1" / "answer.json"
        answer = teach.read_json(path)
        answer["units"][0]["answers"] = {"G1": "yes"}
        teach.write_json(path, answer)
    else:
        forms.cmd_tokens("grounding", lesson, 1, 1000, False)
    capsys.readouterr()
    forms.cmd_stage("grounding", lesson, None)
    assert "does not count as a round" not in capsys.readouterr().out
    assert forms.read_ledger("grounding", lesson)["rounds"] == 2


def test_tokens_recorded_later_for_a_staging_given_back_make_it_count_again(ws, capsys):
    _, _, lesson = ws
    forms.cmd_stage("grounding", lesson, None)
    first = teach.read_json(forms.checks_dir("grounding", lesson) / "stage.json")["staging"]
    forms.cmd_stage("grounding", lesson, None)
    assert forms.read_ledger("grounding", lesson)["rounds"] == 1
    capsys.readouterr()
    forms.cmd_tokens("grounding", lesson, 1, 1000, False, staging=first)
    assert f"staging {first} had a checker after all; it counts as a round again (2 of 2 used)" in capsys.readouterr().out
    ledger = forms.read_ledger("grounding", lesson)
    assert ledger["rounds"] == 2 and ledger["history"][-1]["unused staging counted again"] == first
    assert not [x for x in rounds_of(lesson) if x.get("unused")]


# ---------- plain restating (RULES.md rule 13, decided by the owner 2026-12-06) ----------

def test_g3_allows_plain_words_and_asks_for_no_more_and_no_stronger():
    q = {x["id"]: x for x in forms.get_form("grounding")["questions"]}["G3"]
    assert q["severity"] == "blocking" and forms.relaxed_since(q) == 4
    assert "say the same as its statements, no more and no stronger" in q["question"]
    assert "Plain words for the learner are fine when the meaning is the same" in q["question"]
    assert 'When `pack.json` has `"wording": "source"`' in q["question"]
    v6 = {x["id"]: x for x in forms.past_questions("grounding", 6)}["G3"]
    assert "Plain words" not in v6["question"]


@pytest.mark.parametrize("flag", [False, True])
def test_a_version_6_result_stands_unless_it_flagged_g3(ws, flag):
    _, _, lesson = ws
    forms.cmd_stage("grounding", lesson, None)
    assert answer_runs("grounding", lesson, {}) == 0
    folder = forms.checks_dir("grounding", lesson)
    for name in ("stage.json", "result.json"):
        data = teach.read_json(folder / name)
        data["version"] = 6
        teach.write_json(folder / name, data)
    v6 = (conftest.PLUGIN / "checklists" / "past" / "grounding-v6.md").read_text(encoding="utf-8")
    (folder / "run-1" / "form.md").write_text(v6, encoding="utf-8")
    if flag:
        result = teach.read_json(folder / "result.json")
        result["blocking"].append({"unit": "2.1", "question": "G3", "title": "Meaning"})
        teach.write_json(folder / "result.json", result)
    ok, why, _ = forms.result_status("grounding", lesson)
    assert ok is not flag, why
    if flag:
        assert why == "checked with form version 6, the form is now version 8"


def set_wording(topic: Path, value: str) -> None:
    profile = yaml.safe_load((topic / "profile.yaml").read_text(encoding="utf-8"))
    profile.setdefault("grounding", {})["wording"] = value
    (topic / "profile.yaml").write_text(yaml.safe_dump(profile), encoding="utf-8")


def test_the_wording_setting_is_plain_by_default_and_checked(ws):
    _, topic, lesson = ws
    assert settle.wording(lesson) == "plain"
    assert "wording" not in forms.checker_pack(teach.read_json(lesson / "script.json"), statements_of(topic),
                                               settle.wording(lesson))
    set_wording(topic, "source")
    assert settle.wording(lesson) == "source"
    set_wording(topic, "loose")
    with pytest.raises(SystemExit, match='grounding.wording is "loose"; it is one of plain, source'):
        settle.wording(lesson)


def test_a_plain_restatement_passes_and_the_source_wording_setting_refuses_it(ws):
    _, topic, lesson = ws
    plain = "An agent can have an optional default LLM model, and you can also pick it when running the agent."
    script = script_with(lesson, lambda s: s["steps"][1].update(
        body=[f"{plain} The dice game names its model.", HANDOVERS_OF(s)[1]]))
    rows = settle.classify(script, statements_of(topic), None, [], story=True)
    row = next(r for r in rows if r["text"] == plain)
    assert row["class"] == "judge" and row["drawn"] and not row["problems"]
    assert settle.wording_problems(rows, "plain") == []
    assert (f"step 2 says agent-005 in other words in \"{plain[:70]}\"; this topic keeps the source's wording "
            "(profile.yaml grounding.wording: source): use the statement's own words") in settle.wording_problems(rows, "source")
    set_wording(topic, "source")
    result = teach.check_script(script, statements_of(topic), STYLE, None, [], **teach.storyboard_args(lesson))
    assert any("this topic keeps the source's wording" in p for p in result["problems"])
    pack = forms.checker_pack(script, statements_of(topic), settle.wording(lesson))
    assert pack["wording"] == "source"
    # the statement's own words, with the example around them, pass either way
    own = script_with(lesson, lambda s: s["steps"][1].update(body=[
        "In the dice game, an agent can have an optional default LLM model, and the model can also be specified "
        "when running the agent.", s["steps"][1]["body"][-1]]))
    assert not any("step 2 says" in p for p in exact(topic, lesson, own)["problems"])


def HANDOVERS_OF(script: dict) -> list[str]:
    return [st["body"][-1] for st in script["steps"]]


def test_added_certainty_is_a_warning_before_any_checker(ws):
    _, topic, lesson = ws
    script = script_with(lesson, lambda s: s["steps"][3].update(
        body=["The default retry count is always 1 in the dice game.", s["steps"][3]["body"][-1]]))
    result = exact(topic, lesson, script)
    assert ("step 4 \"The default retry count is always 1 in the dice game.\" says 'always', which no statement "
            "the step cites says: a plain restatement says the same, no stronger (G3)") in result["warnings"]
    assert not any("'always'" in p for p in result["problems"])
    # a word the cited statement itself uses is not an addition
    assert settle.added_certainty(settle.classify(teach.read_json(lesson / "script.json"), statements_of(topic), None, []),
                                  statements_of(topic)) == []
