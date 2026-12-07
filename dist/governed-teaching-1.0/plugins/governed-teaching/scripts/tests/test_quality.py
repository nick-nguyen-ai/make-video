"""The quality gates that make the result independent of the model's strength: the exact rules
(rules.py), the checker forms with their vote (forms.py), the pictures record (look.py) and the done
gate (verify_stage.py). Examples come from the pilot and its calibration where they can."""
import hashlib
import json
import os
import struct
import zlib
from pathlib import Path

import pytest

import conftest
import forms
import look
import packs
import rules
import teach
import verify_stage

QUOTES = {
    "agent-005": "Optional default LLM model associated with the agent. Can also be specified when running the agent.",
    "loop-001": "The agent sends the prompts to the LLM, including the user's message, and waits for a reply.",
    "retry-003": "The default retry count for a tool is 1, and it can be changed per tool with retries.",
}
TEXTS = {
    "agent-005": "An agent can have an optional default LLM model, and the model can also be specified when running the agent.",
    "loop-001": "The agent sends the prompts to the LLM, including the user's message.",
    "retry-003": "The default retry count for a tool is 1.",
}


def statement(sid, **over):
    return {"id": sid, "revision": 1, "text": TEXTS[sid], "source_id": "docs-x", "source_version": "v1",
            "locator": {"heading": "Agents", "quote": QUOTES[sid]}, "critical": True,
            "verification": "verified", "freshness": "current", "last_checked": "2026-12-01",
            "checked_by": "checker", **over}


def make_topic(root: Path) -> Path:
    """A small topic with one course of one lesson, built the way the scripts build it."""
    topic = root / "t"
    (topic / "sources" / "snapshots" / "docs-x").mkdir(parents=True)
    (topic / "topic.yaml").write_text("title: t\n", encoding="utf-8")
    (topic / "profile.yaml").write_text(f"learner:\n  who: {LEARNER['who']}\n  goal: {LEARNER['goal']}\n",
                                        encoding="utf-8")
    (topic / "sources" / "snapshots" / "docs-x" / "v1.md").write_text(
        "# Agents\n\n" + "\n\n".join(QUOTES.values()) + "\n", encoding="utf-8")
    (topic / "knowledge").mkdir()
    fm = {"type": "concept", "title": "Agent", "description": "The agent.", "x-teach-understand-before": [],
          "x-teach-statements": [statement(s) for s in QUOTES]}
    (topic / "knowledge" / "agent.md").write_text(teach.render_concept(fm), encoding="utf-8")
    course = topic / "courses" / "c"
    lesson = course / "lessons" / "01-first"
    lesson.mkdir(parents=True)
    teach.write_json(course / "course.json", {"title": "C", "summary": "S", "level": "Beginner", "version": "1.0",
                                              "lessons": ["01-first"]})
    steps = [{"title": "A dice game", "body": ["A player has made a guess in the dice game.", HANDOVERS[0]], "cites": []},
             {"title": "Choose a model", "body": ["An agent can have an optional default LLM model. "
                                                  "The dice game names its model.", HANDOVERS[1]], "cites": ["agent-005"]},
             {"title": "Send the prompts", "body": ["The agent sends the prompts to the LLM, including the "
                                                    "user's message. The dice game waits.", HANDOVERS[2]], "cites": ["loop-001"]},
             {"title": "Retries", "body": ["The default retry count is 1 in the dice game.", HANDOVERS[3]], "cites": ["retry-003"]},
             {"title": "The answer", "body": ["The dice game shows the answer."], "cites": []}]
    teach.write_json(lesson / "script.json", {
        "id": "01-first", "title": "First", "question": "How does the dice game get an answer?",
        "answer": "The agent asks the model.", "level": "beginner", "story_style": "walkthrough",
        "why": REASON["why"], "after_this_you_can": REASON["after_this_you_can"],
        "prerequisite": "You can read Python.", "assumed_terms": ["Python"], "carried_example": ["dice game"],
        "terms": [], "steps": steps,
        "check_questions": [{"q": "What is the default retry count?", "a": "1", "cites": ["retry-003"]}]})
    write_storyboard(lesson)
    approve_storyboard(lesson)
    return topic


# The storyboard of make_topic's lesson (plan 14, part D): the same steps, titles and citations as its script,
# and the hand-over question each step but the last ends on (A3), with the reason line (A1).
HANDOVERS = ["How does the dice game reach a model?", "What travels to the model?",
             "What if the dice game asks again?", "What does the player see?"]
LEARNER = {"who": "Branch staff and team leaders, not engineers",
           "goal": "Know what happens when the bank's assistant answers a customer"}
REASON = {"why": "Your program will ask a model for answers.",
          "after_this_you_can": "Follow the dice game from a guess to its answer."}


def storyboard_of(script: dict) -> dict:
    on, steps = [], []
    parts = [["program"], ["agent", "model"], ["messages"], [], []]
    for i, st in enumerate(script["steps"]):
        on = on + parts[i]
        steps.append({"title": st["title"], "idea": f"the idea of step {i + 1}",
                      "plain": f"The learner sees step {i + 1} of the dice game.",
                      "picture": {"on_screen": list(on), "new": parts[i], "moves": ""},
                      "example": "The dice game moves on.", "illustration": False, "cites": list(st.get("cites", [])),
                      **({"handover": HANDOVERS[i]} if i < len(script["steps"]) - 1 else {})})
    return {"id": script["id"], "title": script["title"], "question": script["question"],
            "story_style": script["story_style"],
            "style_reason": "One run, followed from the question to the answer.", **REASON,
            "carried_example": "dice game", "steps": steps}


def write_storyboard(lesson: Path, board: dict | None = None) -> dict:
    """storyboard.json and its storyboard.md, as teach.py check-storyboard writes them."""
    import storyboard
    board = board or storyboard_of(teach.read_json(lesson / "script.json"))
    teach.write_json(lesson / "storyboard.json", board)
    storyboard.write_md(lesson, board, LEARNER["who"])
    return board


def approve_storyboard(lesson: Path, who: str = "Test Approver", reply: str = "Approve") -> None:
    """The person's approval, recorded as the skill says: teach.py log with their reply word for word and
    the fingerprint line."""
    import storyboard
    board = storyboard.load(lesson)
    teach.changelog(storyboard.approval_folder(lesson), storyboard.APPROVED + lesson.name,
                    [storyboard.REPLY_LINE + reply, storyboard.FINGERPRINT_LINE + storyboard.fingerprint(board),
                     storyboard.MESSAGE_LINE + storyboard.message_fingerprint(
                         storyboard.md_path(lesson).read_text(encoding="utf-8"))], who)


@pytest.fixture
def ws(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    topic = make_topic(tmp_path)
    return tmp_path, topic, topic / "courses" / "c" / "lessons" / "01-first"


def tree_digest(folder: Path) -> str:
    h = hashlib.sha256()
    for f in sorted(p for p in folder.rglob("*") if p.is_file()):
        h.update(str(f).encode() + f.read_bytes())
    return h.hexdigest()


# ---------- the forms in the checklists ----------

def test_every_form_parses_with_examples_and_a_severity():
    found = forms.load_forms()
    assert set(found) == {"statements", "judgments", "course-plan", "grounding", "reader", "scene", "visual"}
    for name, form in found.items():
        ids = [q["id"] for q in form["questions"]]
        assert len(ids) == len(set(ids)), name
        for q in form["questions"]:
            assert q["pass"] and q["fail"] and q["quote"] and q["question"], (name, q["id"])
    assert (found["grounding"]["runs"], found["grounding"]["agree"]) == (3, 2)
    assert (found["statements"]["runs"], found["statements"]["agree"]) == (3, 2)


def test_checker_facing_text_does_not_reveal_a_test():
    for name in ("grounding", "statements"):
        text = forms.get_form(name)["text"].lower()
        for word in ("calibrat", "planted", "manifest", "original"):
            assert word not in text, (name, word)


def test_skill_texts_use_no_long_dash():
    for f in list((conftest.PLUGIN / "skills").rglob("*.md")) + list((conftest.PLUGIN / "checklists").glob("*.md")):
        assert "—" not in f.read_text(encoding="utf-8"), f


# ---------- staging, validating and voting ----------

def fill(answer: dict, flags: dict[str, tuple[str, str]], statement_for=None) -> dict:
    """Answer every question yes, except flags: unit id -> (question, quote) answered no."""
    for u in answer["units"]:
        for q in u["answers"]:
            u["answers"][q] = "yes"
        if u["scope"] == "sentence":
            u["statement"] = (statement_for or {}).get(u["id"]) or (u["cites"][0] if u["cites"] else "")
            if not u["cites"]:
                u["answers"] = {q: ("no" if q == "G1" else "n/a") for q in u["answers"]}
                u["statement"] = ""
        if u["scope"] == "once":
            for q in u["quotes"]:
                u["quotes"][q] = "How does the dice game get an answer?"
        if u["id"] in flags:
            q, quote = flags[u["id"]]
            u["answers"][q] = "no"
            u["problems"].append({"q": q, "quote": quote, "fix": "say what the statement says"})
            if q == "G2":   # G12 asks only after G2 is yes, and a G2 no names no statement
                u["statement"] = ""
                if "G12" in u["answers"]:
                    u["answers"]["G12"] = "n/a"
    return answer


def stage_grounding(lesson: Path) -> Path:
    forms.cmd_stage("grounding", lesson, None)
    return forms.checks_dir("grounding", lesson)


def answer_runs(form: str, target: Path, flags: dict[int, dict], statement_for=None) -> int:
    """Fill run 1; when it flags a blocking question, stage the dispute and fill runs 2 and 3. Returns
    the last forms.py check exit code."""
    folder = forms.checks_dir(form, target)
    path = folder / "run-1" / "answer.json"
    teach.write_json(path, fill(teach.read_json(path), flags.get(1, {}), statement_for))
    code = forms.cmd_check(form, target)
    if teach.read_json(folder / "stage.json")["dispute"] is None and forms.flagged_pairs(
            forms.get_form(form), teach.read_json(path)) and forms.get_form(form)["runs"] > 1:
        assert code == 1 and not (folder / "result.json").exists()   # no result before the dispute is judged
        assert forms.cmd_stage(form, target, None, dispute=True) == 0
        for k in (2, 3):
            p = folder / f"run-{k}" / "answer.json"
            teach.write_json(p, fill(teach.read_json(p), flags.get(k, {}), statement_for))
        code = forms.cmd_check(form, target)
    return code


def test_stage_writes_one_restricted_run_with_only_the_open_sentence_units(ws):
    _, topic, lesson = ws
    folder = stage_grounding(lesson)
    runs = sorted(p.name for p in folder.glob("run-*"))
    assert runs == ["run-1"]   # one checker first; two more only on a dispute
    run = folder / "run-1"
    has_sample = (forms.sample_dir(teach.read_json(lesson / "script.json")) / "script.json").exists()
    assert sorted(p.name for p in run.iterdir()) == sorted(
        ["answer.json", "form.md", "pack.json", "sources", "style.yaml"] + (["samples"] if has_sample else []))
    units = json.loads((run / "answer.json").read_text(encoding="utf-8"))["units"]
    assert [u["id"] for u in units if u["scope"] == "sentence"][:3] == ["1.2", "2.2", "2.3"]
    assert units[-1]["id"] == "lesson" and "G10" not in units[-1]["answers"]   # no course plan here
    assert QUOTES["loop-001"] in (run / "sources" / "docs-x.md").read_text(encoding="utf-8")
    closed = teach.read_json(folder / "closed.json")   # the statement's own words: settled by script
    assert closed["3.2"]["by"] == "script: settled" and closed["3.2"]["statement"] == "loop-001"
    assert "3.2" not in [u["id"] for u in units]
    for uid in ("1.1", "2.1", "3.1", "4.1", "5.1"):   # each title is the storyboard's: the person's label
        assert closed[uid]["by"] == "script: approved title, the person's label" and closed[uid]["answers"]["G1"] == "no"


def test_two_of_three_runs_must_agree_for_a_blocking_flag(ws):
    _, topic, lesson = ws
    folder = stage_grounding(lesson)
    reversed_ = ("3.3", ("G3", "The agent sends the prompts to the LLM"))
    lonely = ("2.2", ("G4", "Optional default LLM model"))
    assert answer_runs("grounding", lesson, {1: dict([reversed_, lonely]), 2: dict([reversed_]), 3: {}}) == 1
    dispute = [u["id"] for u in teach.read_json(folder / "run-2" / "answer.json")["units"]]
    assert dispute == ["2.2", "3.3"]   # only what run 1 flagged goes to the two more checkers
    result = teach.read_json(folder / "result.json")
    assert [(b["unit"], b["question"], b["flagged_by"]) for b in result["blocking"]] == [("3.3", "G3", "2 of 3")]
    assert [(a["unit"], a["question"]) for a in result["advisory"]] == [("2.2", "G4")]
    judged = teach.read_json(topic / "evaluation" / "grounding-judgement.json")["01-first"]
    import gates
    verdict = gates.judgement_verdict(judged, teach.read_json(lesson / "script.json"))
    assert not verdict["passed"] and len(verdict["advisory"]) == 1


def test_clean_runs_pass_and_feed_gates(ws):
    _, topic, lesson = ws
    folder = stage_grounding(lesson)
    assert answer_runs("grounding", lesson, {}) == 0
    assert sorted(p.name for p in folder.glob("run-*")) == ["run-1"]   # a pass by the first checker stands
    import gates
    judged = teach.read_json(topic / "evaluation" / "grounding-judgement.json")["01-first"]
    assert gates.judgement_verdict(judged, teach.read_json(lesson / "script.json"))["passed"]
    assert {"step": 3, "sentence": "The agent sends the prompts to the LLM, including the user's message.",
            "statement": "loop-001"} in judged["support"]   # a settled sentence is traced by the script
    ok, why, _ = forms.result_status("grounding", lesson)
    assert ok, why


def test_grounding_form_v4_makes_a_plain_join_advisory():
    form = forms.get_form("grounding")
    q = {x["id"]: x for x in form["questions"]}
    assert form["version"] == 8   # versions 5 to 8 (plan 14) kept G2 and G12 as version 4 made them
    assert (q["G2"]["severity"], q["G12"]["severity"], q["G12"]["scope"]) == ("blocking", "advisory", "sentence")
    assert forms.condition(q["G12"]) == ("G2", "yes")
    approved = "The default retry count is 1, but it can be changed for the whole agent or for a specific tool."
    assert approved in q["G2"]["pass"] and approved in q["G12"]["fail"]
    assert "It does not answer yet." in q["G2"]["pass"]
    assert "The model can only write a reply." in q["G2"]["fail"]
    for word in ('"so"', '"because"', '"then"', '"when it arrives"', "condition", "generalisation", "new fact"):
        assert word in form["text"], word


def test_a_plain_join_flagged_by_every_run_is_advisory_and_the_lesson_passes(ws):
    _, topic, lesson = ws
    folder = stage_grounding(lesson)
    join = {"2.2": ("G12", "An agent can have an optional default LLM model")}
    assert answer_runs("grounding", lesson, {1: join}) == 0
    result = teach.read_json(folder / "result.json")
    assert not result["blocking"]
    assert [(a["unit"], a["question"], a["flagged_by"]) for a in result["advisory"]] == [("2.2", "G12", "1 of 1")]
    import gates
    judged = teach.read_json(topic / "evaluation" / "grounding-judgement.json")["01-first"]
    verdict = gates.judgement_verdict(judged, teach.read_json(lesson / "script.json"))
    assert verdict["passed"] and [p["dimension"] for p in verdict["advisory"]] == ["ONE STATEMENT"]


def test_an_uncited_fact_or_an_added_cause_still_blocks_on_two_runs(ws):
    _, topic, lesson = ws
    folder = stage_grounding(lesson)
    added = ("3.3", ("G2", "including the user's message"))
    flags = {1: dict([added]), 2: dict([added]), 3: {"3.3": ("G12", "including the user's message")}}
    assert answer_runs("grounding", lesson, flags) == 1
    result = teach.read_json(folder / "result.json")
    assert [(b["unit"], b["question"], b["flagged_by"]) for b in result["blocking"]] == [("3.3", "G2", "2 of 3")]
    assert [(a["unit"], a["question"]) for a in result["advisory"]] == [("3.3", "G12")]
    import gates
    judged = teach.read_json(topic / "evaluation" / "grounding-judgement.json")["01-first"]
    verdict = gates.judgement_verdict(judged, teach.read_json(lesson / "script.json"))
    assert not verdict["passed"]
    assert any(p["problem"] == "no cited statement says this" for p in verdict["blocking"])


@pytest.mark.parametrize("spoil, expected", [
    (lambda u: u["units"][2]["answers"].update(G2="no", G12="no"), "G12 must be n/a because G2 is no"),
    (lambda u: u["units"][2]["answers"].update(G12="n/a"), "G12 is n/a"),
])
def test_g12_is_asked_only_after_g2_is_yes(ws, spoil, expected):
    _, _, lesson = ws
    folder = stage_grounding(lesson)
    path = folder / "run-1" / "answer.json"
    data = fill(teach.read_json(path), {})
    spoil(data)
    teach.write_json(path, data)
    found = forms.validate_run(forms.get_form("grounding"), teach.read_json(folder / "stage.json"), folder / "run-1")
    assert any(expected in p for p in found), found


@pytest.mark.parametrize("spoil, expected", [
    (lambda u: u["units"][2]["answers"].update(G3=""), "answer yes, no or n/a"),
    (lambda u: u["units"][2]["answers"].update(G3="no"), "no problem entry quotes why"),
    (lambda u: (u["units"][2]["answers"].update(G3="no"),
                u["units"][2]["problems"].append({"q": "G3", "quote": "the model is always right", "fix": "x"})),
     "not word for word"),
    (lambda u: u["units"][2].update(text="An agent has a default LLM model."), "units were changed"),
    (lambda u: u["units"][2].update(statement="loop-001"), "statement must be one id this step cites"),
    (lambda u: u["units"][2]["answers"].update(G4="n/a"), "n/a"),
    (lambda u: u["units"].pop(), "units were changed"),
])
def test_an_incomplete_or_invented_answer_is_rejected(ws, spoil, expected):
    _, _, lesson = ws
    folder = stage_grounding(lesson)
    path = folder / "run-1" / "answer.json"
    data = fill(teach.read_json(path), {})
    assert data["units"][2]["id"] == "2.3"
    spoil(data)
    teach.write_json(path, data)
    found = forms.validate_run(forms.get_form("grounding"), teach.read_json(folder / "stage.json"), folder / "run-1")
    assert any(expected in p for p in found), found
    assert forms.cmd_check("grounding", lesson) == 1
    assert not (folder / "result.json").exists()
    assert expected in (folder / "run-1" / "fix.md").read_text(encoding="utf-8")   # the repair turn's instructions


def test_a_result_goes_stale_when_the_script_or_an_answer_changes(ws):
    _, _, lesson = ws
    folder = stage_grounding(lesson)
    answer_runs("grounding", lesson, {})
    script = teach.read_json(lesson / "script.json")
    script["built_from"] = {"checked": "2030-01-01"}   # check-script's own field does not count
    teach.write_json(lesson / "script.json", script)
    assert forms.result_status("grounding", lesson)[0]
    script["steps"][1]["body"] = ["An agent has a default LLM model. The dice game names its model."]
    teach.write_json(lesson / "script.json", script)
    ok, why, _ = forms.result_status("grounding", lesson)
    assert not ok and "inputs changed" in why
    path = folder / "run-1" / "answer.json"
    path.write_text(path.read_text(encoding="utf-8") + " ", encoding="utf-8")
    assert "answer.json changed" in forms.result_status("grounding", lesson)[1]


def test_reset_gives_a_new_checker_a_blank_answer(ws):
    _, _, lesson = ws
    folder = stage_grounding(lesson)
    path = folder / "run-1" / "answer.json"
    blank = teach.read_json(path)
    teach.write_json(path, fill(teach.read_json(path), {}))
    forms.cmd_reset("grounding", lesson, 1)
    assert teach.read_json(path) == blank


def test_statements_form_rejects_on_two_votes_and_writes_verdicts(ws):
    _, topic, _ = ws
    forms.cmd_stage("statements", topic, None)
    flag = {"agent-005": ("K3", "Optional default LLM model")}
    answer_runs("statements", topic, {1: flag, 2: flag, 3: {}})
    verdicts = teach.read_json(topic / "evaluation" / "verdicts.json")
    assert verdicts["agent-005"]["verdict"] == "rejected" and verdicts["loop-001"]["verdict"] == "verified"


def test_a_statements_dispute_folder_holds_only_the_flagged_statements(ws):
    """Found in the first harness-engineering run: each dispute checker got all 250 statements and every
    source section for 2 flagged units (about 97,000 tokens each)."""
    _, topic, _ = ws
    forms.cmd_stage("statements", topic, None)
    folder = forms.checks_dir("statements", topic)
    path = folder / "run-1" / "answer.json"
    teach.write_json(path, fill(teach.read_json(path), {"agent-005": ("K3", "Optional default LLM model")}))
    forms.cmd_check("statements", topic)
    assert forms.cmd_stage("statements", topic, None, dispute=True) == 0
    for k in (2, 3):
        shown = teach.read_json(folder / f"run-{k}" / "statements.json")
        assert [s["id"] for s in shown] == ["agent-005"]
        assert {p.name for p in (folder / f"run-{k}" / "sources").glob("*.md")} == {f"{shown[0]['source_id']}.md"}


def test_a_rejected_statement_left_uncited_lets_ingest_pass_its_form_lines(ws):
    _, topic, _ = ws
    forms.cmd_stage("statements", topic, None)
    folder = forms.checks_dir("statements", topic)
    flag = {"agent-005": ("K3", "Optional default LLM model")}
    answer_runs("statements", topic, {1: flag, 2: flag, 3: flag})
    teach.cmd_verify_apply(topic, topic / "evaluation" / "verdicts.json", "checker")
    rows = {n: ok for ok, n, _ in verify_stage.verify("ingest", topic).rows}
    assert rows["form statements"] and rows["every statement verified or rejected by the checkers"]
    assert rows["verdicts applied"]
    ids = topic / "ids.json"
    teach.write_json(ids, [{"id": "loop-001"}])
    forms.cmd_stage("statements", topic, ids)   # a re-check keeps the still unverified statement
    assert [u["id"] for u in teach.read_json(folder / "skeleton.json")] == ["agent-005", "loop-001"]
    units = teach.read_json(folder / "run-1" / "answer.json")["units"]
    assert [u["id"] for u in units] == ["agent-005"]   # loop-001 is unchanged: its verdict is kept
    assert teach.read_json(folder / "closed.json")["loop-001"]["by"].startswith("kept")


# ---------- exact rules ----------

def test_statement_rules():
    ok = statement("retry-003")
    short = statement("retry-003", locator={"heading": "Agents", "quote": "is 1"})
    extra = statement("loop-001", text="The agent sends the prompts to the LLM twice.")
    soft = statement("retry-003", critical=False)
    found = rules.statement_rules({"a": ok, "b": short, "c": extra, "d": soft})
    assert not [p for p in found if p.startswith("a:")]
    assert any(p.startswith("b:") and "characters" in p for p in found)
    assert any(p.startswith("c:") and "number(s) 2" in p for p in found)
    assert any(p.startswith("d:") and "critical" in p for p in found)


def test_question_rules_catch_a_second_copy_of_a_planted_value():
    qs = [{"id": f"q{i:02d}", "question": "?", "answer": "50", "kind": "number", "critical": True,
           "source_id": "docs-x", "source_version": "v1", "quote": "whose request_limit is 50"} for i in range(1, 20)]
    qs += [{"id": "q20", "question": "?", "answer": "not stated", "kind": "unanswerable", "critical": False}]
    planted = [{"question_id": "q01", "concept": "usage", "action": "alter", "find": "50", "replace": "35"}]
    found = rules.question_rules(qs, planted, {"usage": "request_limit is 50", "agent": "up to 50 retries"})
    assert any("also in agent" in p for p in found)
    assert any("no question of kind name" in p for p in found)


def test_judgment_rules_need_a_neutral_missing_fact():
    qs = [{"id": "q01", "answer": "UsageLimitExceeded", "kind": "name"}]
    judged = [{"id": "q01", "correct": False, "cause": "extraction"}]
    found = rules.judgment_rules(qs, [], judged, [], [{"question_id": "q01", "topic": "raises UsageLimitExceeded"}])
    assert any("gives away the answer" in p for p in found)
    assert rules.judgment_rules(qs, [], judged, [], [{"question_id": "q01", "topic": "the error a run raises at a limit"}]) == []


def test_script_rules(ws):
    _, topic, lesson = ws
    script = teach.read_json(lesson / "script.json")
    statements = teach.load_bundle(topic)["statements"]
    assert rules.script_rules(script, "01-first", statements) == []
    script["steps"][2]["body"] = ["The agent sends the prompts to the LLM — then waits."]
    script["check_questions"][0]["a"] = "2"
    script["assumed_terms"].append("decorator")
    found = rules.script_rules(script, "01-first", statements)
    assert not any("carried example" in p for p in found)   # a step may leave the example out (note 20)
    assert any("long dash" in p for p in found)
    assert any("number 2" in p for p in found)
    assert any("decorator" in p for p in found)
    assert not any("decorator" in p for p in rules.script_rules(script, "01-first", statements, "decorators"))


def test_an_answer_saved_with_a_byte_order_mark_is_read(tmp_path):
    import forms
    p = tmp_path / "answer.json"
    p.write_bytes(b"\xef\xbb\xbf" + json.dumps({"form": "scene"}).encode("utf-8"))
    assert forms.read_json(p) == {"form": "scene"}


def test_no_visual_question_needs_a_browser():
    """Controls and phone width are look.py's page checks now; the visual checker only looks at pictures,
    so no checker needs a page, a browser or a server (run-log problems 37, 39, 41)."""
    form = forms.get_form("visual")
    assert form["questions"] and all(q["scope"] in ("picture", "once") for q in form["questions"])
    assert {q["id"] for q in form["questions"]} == {"V1", "V2", "V3", "V4", "V5", "V6", "V9"}
    assert "controls.txt" not in form["text"] and "browser" not in form["text"].replace("Open no browser", "")


def test_a_number_word_in_the_question_fails_at_the_script_gate_not_first_at_build(ws):
    """The question is the page's summary line; the build's scene check holds it to the cited
    statements, so the script gate must catch it first (harness run: "from one session to the next")."""
    _, topic, lesson = ws
    script = teach.read_json(lesson / "script.json")
    statements = teach.load_bundle(topic)["statements"]
    script["question"] = "How does the dice game go through nine runs?"
    found = rules.script_rules(script, "01-first", statements)
    assert any(p.startswith("question states the number 9") for p in found)
    script["question"] = "How does the dice game go through its runs?"
    assert not any(p.startswith("question states") for p in rules.script_rules(script, "01-first", statements))


def test_a_note_needs_no_carried_example_and_no_check_questions(ws):
    _, topic, lesson = ws
    note = teach.read_json(lesson / "script.json")
    note.update(id="tools", story_style="note", carried_example=[], check_questions=[])
    found = rules.script_rules(note, "tools", teach.load_bundle(topic)["statements"], course_lesson=False)
    assert found == []
    note["story_style"] = "walkthrough"
    found = rules.script_rules(note, "tools", teach.load_bundle(topic)["statements"], course_lesson=True)
    assert any("carried_example" in p for p in found) and any("check_questions" in p for p in found)


def test_scene_rules():
    script = {"steps": [{"cites": ["retry-003"]}]}
    statements = {"retry-003": statement("retry-003")}
    plan = {"things": {"agent": {"component": "agent", "label": "Agent", "reason": ""}},
            "steps": [{"pictured_facts": [{"fact": "two retries", "cites": ["retry-003", "loop-001"]}],
                       "packets": [{"from": "agent", "to": "model"}], "counts": {"retries": 3}}]}
    other = {"02-x": {"things": {"agent": {"component": "service"}}}}
    found = rules.scene_rules(plan, script, statements, other)
    for part in ("does not cite", "number 2", "no label", "no reason", "one component per course", "number 3 is shown"):
        assert any(part in p for p in found), part


def test_release_rules_flag_loads_not_links(tmp_path):
    site = tmp_path / "site"
    site.mkdir()
    (site / "index.html").write_text('<a href="https://example.org/docs">source</a>', encoding="utf-8")
    reg = [{"source_id": "docs-x", "version": "v2.77.0", "sensitivity": "public"},
           {"source_id": "docs-x", "version": "v2.70.0", "sensitivity": "public"}]
    assert rules.release_rules(reg, {"version": "v2.77.0"}, site) == []
    (site / "page.html").write_text('<link rel="stylesheet" href="https://fonts.example.com/css">', encoding="utf-8")
    reg[0]["sensitivity"] = "internal"
    found = rules.release_rules(reg, {"version": "v2.70.0"}, site)
    assert any("reaches the network" in p for p in found)
    assert any("internal" in p for p in found)
    assert any("newest registered version is v2.77.0" in p for p in found)


def test_course_rules():
    plan = "## The question the course answers\n\n## Arc\n\n| # | Lesson |\n|---|---|\n| 1 | a |\n\n## Voice\n"
    found = rules.course_rules({"title": "C", "lessons": ["01-a", "01-a"]}, plan)
    assert any("no summary" in p for p in found) and any("listed twice" in p for p in found)
    assert any("story style" in p for p in found) and any("arc table has 1 lessons" in p for p in found)


# ---------- pictures and the done gate ----------

def png(path: Path, w: int, h: int) -> None:
    raw = b"".join(b"\x00" + b"\x00\x00\x00" * w for _ in range(h))
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))  # noqa: E731
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def test_expected_pictures_cover_every_step_size_and_theme(tmp_path):
    shots = look.expected_shots(3)
    assert len(shots) == 3 * len(look.SIZES) * len(look.THEMES)
    assert {s["file"] for s in shots} >= {"look/1440x900-light/step-01.png", "look/1280x720-dark/step-03-dark.png"}
    png(tmp_path / "a.png", 12, 7)
    assert forms.png_size(tmp_path / "a.png") == (12, 7)


def test_verify_stage_fails_without_evidence_and_writes_nothing(ws):
    _, topic, lesson = ws
    before = tree_digest(topic)
    report = verify_stage.verify("write-script", lesson)
    assert tree_digest(topic) == before
    names = {n for ok, n, _ in report.rows if not ok}
    assert {"form grounding", "form reader", "gates.json"} <= names
    assert not [n for n in names if n.startswith("exact checks")]


def test_verify_stage_passes_the_grounding_form_once_it_is_complete(ws):
    _, topic, lesson = ws
    stage_grounding(lesson)
    answer_runs("grounding", lesson, {})
    rows = {n: ok for ok, n, _ in verify_stage.verify("write-script", lesson).rows}
    assert rows["form grounding"] and rows["grounding judgement"]


def test_packs_views_are_what_build_writes(ws):
    _, topic, lesson = ws
    packs.build(topic, [lesson])
    script = teach.read_json(lesson / "script.json")
    assert (topic / "evaluation" / "reader" / "1-01-first.txt").read_text(encoding="utf-8") == packs.reader_view(script)
    pack = teach.read_json(topic / "evaluation" / "grounding-pack" / "01-first.json")
    assert pack == packs.grounding_pack(script, teach.load_bundle(topic)["statements"])


@conftest.needs_pilot
def test_verify_stage_is_read_only_on_the_pilot(monkeypatch):
    monkeypatch.chdir(conftest.WORKSPACE)
    lesson = Path("pydantic-ai/courses/how-agents-work/lessons/01-running-an-agent")
    before = tree_digest(lesson)
    for stage in ("write-script", "plan-scenes", "build"):
        verify_stage.verify(stage, lesson)
    assert tree_digest(lesson) == before


# ---------- fixes found while re-running the pilot's gates (2026-12-01) ----------

def test_stem_matches_a_double_s_word_with_its_plural(ws):
    from facts import stem
    assert stem("class") == stem("classes") == "class"
    assert stem("process") == stem("processes")
    assert stem("functions") == stem("function") == "function"
    assert stem("attributes") == stem("attribute") == "attribute"
    assert stem("types") == stem("type") and stem("boxes") == stem("box")
    _, topic, lesson = ws
    script = teach.read_json(lesson / "script.json")
    script["prerequisite"] = "You can read simple Python: functions and classes."
    script["assumed_terms"] = ["Python", "function", "class"]
    statements = teach.load_bundle(topic)["statements"]
    assert not [p for p in rules.script_rules(script, "01-first", statements) if "assumed term" in p]


def make_isolation_run(topic: Path) -> None:
    ev = topic / "evaluation"
    ev.mkdir(exist_ok=True)
    snap = topic / "sources" / "snapshots" / "docs-x" / "v1.md"
    (topic / "sources" / "register.csv").write_text(
        "source_id,version,file,sha256,registered,sensitivity\n"
        f"docs-x,v1,x.md,{teach.sha256(snap)},2026-12-01,public\n", encoding="utf-8")
    teach.write_json(ev / "questions.json", [
        {"id": "q1", "question": "What is the default retry count?", "answer": "1", "kind": "number",
         "critical": True, "source_id": "docs-x", "source_version": "v1", "quote": QUOTES["retry-003"]},
        {"id": "q2", "question": "Who sends the prompts?", "answer": "The agent", "kind": "relationship",
         "critical": False, "source_id": "docs-x", "source_version": "v1", "quote": QUOTES["loop-001"]}])
    teach.write_json(ev / "planted.json", [{"question_id": "q1", "concept": "agent", "action": "alter",
                                            "statement_id": "retry-003", "find": "is 1", "replace": "is 7",
                                            "expected": "7"}])
    teach.cmd_eval_prepare(topic)
    teach.write_json(ev / "run" / "answers.json", [{"id": "q2", "abstain": False, "answer": "The agent",
                                                    "statement_ids": ["loop-001"]}])
    teach.write_json(ev / "run" / "answers-planted.json", [{"id": "q1", "abstain": False, "answer": "7",
                                                            "statement_ids": ["retry-003"]}])


def test_judgments_stage_gives_the_judge_the_planted_copy(ws):
    _, topic, _ = ws
    make_isolation_run(topic)
    forms.cmd_stage("judgments", topic, None)
    run =forms.checks_dir("judgments", topic) / "run-1"
    planted_copy = (run / "knowledge-planted" / "agent.md").read_text(encoding="utf-8")
    assert "is 7" in planted_copy and "is 7" not in (run / "knowledge" / "agent.md").read_text(encoding="utf-8")
    assert "knowledge-planted/" in (run / "form.md").read_text(encoding="utf-8")


def test_eval_score_refuses_judgments_the_form_has_not_passed(ws):
    _, topic, _ = ws
    make_isolation_run(topic)
    teach.write_json(topic / "evaluation" / "run" / "judgments.json", [{"id": "q2", "correct": True}])
    with pytest.raises(SystemExit, match="eval-score refused"):
        teach.cmd_eval_score(topic, "checker")
    assert not (topic / "evaluation" / "result.json").exists()
