"""Faults found in the run of 2026-12-02 and 03 ("how the plugin works", plan note 13): a crashed staging
that used a round, the reader prompt that kept {LEVEL}, the agents whose tokens had no place in cost.json,
a silent changelog command, a cast made from one lesson, and token records that were ambiguous across
rounds. Each test failed before its fix."""
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

import conftest
import forms
import teach
import verify_stage
from test_cost import edit_script
from test_picture import plan as sample_plan
from test_quality import answer_runs, make_topic, stage_grounding


@pytest.fixture
def ws(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    topic = make_topic(tmp_path)
    return tmp_path, topic, topic / "courses" / "c" / "lessons" / "01-first"


def change_a_sentence(lesson: Path) -> None:
    edit_script(lesson, lambda s: s["steps"][4].update(body=["The dice game shows the answer to the player."]))


# ---------- 1. a staging that crashes uses no round ----------

@pytest.mark.parametrize("where", ["start_lines", "write_run"])
def test_a_staging_that_crashes_uses_no_round_and_keeps_the_last_result(ws, monkeypatch, where):
    _, _, lesson = ws
    stage_grounding(lesson)
    assert answer_runs("grounding", lesson, {}) == 0          # round 1 passes: a later change gets a fresh budget
    change_a_sentence(lesson)
    folder = forms.checks_dir("grounding", lesson)
    ledger = forms.ledger_path("grounding", lesson).read_bytes()
    cost = forms.cost_path("grounding", lesson).read_bytes()
    result = (folder / "result.json").read_bytes()

    def crash(*a, **k):
        raise OSError("disk full")
    monkeypatch.setattr(forms, where, crash)   # late (after every file is written) or early (the first run folder)
    with pytest.raises(OSError):
        forms.cmd_stage("grounding", lesson, None)
    monkeypatch.undo()
    assert forms.ledger_path("grounding", lesson).read_bytes() == ledger    # no round used
    assert forms.cost_path("grounding", lesson).read_bytes() == cost        # no cost entry for a checker never started
    assert (folder / "result.json").read_bytes() == result                  # the last result is still there
    assert not folder.with_name(folder.name + forms.SET_ASIDE).exists()


def test_after_a_crash_the_next_staging_is_round_one(ws, monkeypatch, capsys):
    _, _, lesson = ws
    monkeypatch.setattr(forms, "start_lines", lambda *a, **k: (_ for _ in ()).throw(UnicodeEncodeError("cp1252", "", 0, 1, "x")))
    with pytest.raises(UnicodeEncodeError):
        forms.cmd_stage("grounding", lesson, None)
    monkeypatch.undo()
    assert "no round was used" in capsys.readouterr().out
    assert forms.read_ledger("grounding", lesson)["rounds"] == 0
    assert forms.cmd_stage("grounding", lesson, None) == 0
    assert "round 1 of 2" in capsys.readouterr().out


def test_a_dispute_staging_that_crashes_leaves_run_one_as_it_was(ws, monkeypatch):
    _, _, lesson = ws
    folder = stage_grounding(lesson)
    from test_quality import fill
    path = folder / "run-1" / "answer.json"
    teach.write_json(path, fill(teach.read_json(path), {"3.3": ("G3", "The agent sends the prompts to the LLM")}))
    assert forms.cmd_check("grounding", lesson) == 1
    stage = (folder / "stage.json").read_bytes()
    cost = forms.cost_path("grounding", lesson).read_bytes()
    monkeypatch.setattr(forms, "start_lines", lambda *a, **k: (_ for _ in ()).throw(OSError("x")))
    with pytest.raises(OSError):
        forms.cmd_stage("grounding", lesson, None, dispute=True)
    monkeypatch.undo()
    assert (folder / "stage.json").read_bytes() == stage and forms.cost_path("grounding", lesson).read_bytes() == cost
    assert not (folder / "run-2").exists() and (folder / "run-1" / "answer.json").exists()


# ---------- 2. the reader prompt carries the level ----------

def test_the_reader_prompt_names_the_level_from_the_profile(ws):
    _, topic, lesson = ws
    from test_quality import LEARNER   # the storyboard is checked against who the learner is and why
    (topic / "profile.yaml").write_text(f"learner:\n  level: intermediate\n  who: {LEARNER['who']}\n"
                                        f"  goal: {LEARNER['goal']}\n", encoding="utf-8")
    import packs
    packs.build(topic, [lesson])
    assert forms.cmd_stage("reader", lesson, None) == 0
    text = (forms.checks_dir("reader", lesson) / "prompt-run-1.md").read_text(encoding="utf-8")
    assert "{LEVEL}" not in text and "intermediate" in text


def test_the_reader_level_falls_back_to_the_lesson_when_the_profile_has_none(ws):
    _, topic, lesson = ws
    assert forms.reader_level(lesson) == "beginner"   # make_topic writes no profile.yaml; the script says beginner


def test_no_checker_prompt_keeps_a_placeholder(tmp_path):
    for form in forms.PROMPTS:
        run = tmp_path / form / "checks" / form / "run-1"
        run.mkdir(parents=True)
        out = forms.checker_prompt(form, run, level="beginner")
        assert out is not None and not re.search(r"\{[A-Z]+\}", out.read_text(encoding="utf-8")), form


# ---------- 3. the tokens of the evaluate stage's other agents ----------

def test_the_question_writer_and_the_answering_agents_count_in_the_evaluate_cost(ws, capsys):
    _, topic, _ = ws
    assert not forms.cost_path("judgments", topic).exists()   # the writer runs before anything is staged
    forms.cmd_tokens("question-writer", topic, None, 80000, False, model="sonnet")
    forms.cmd_tokens("question-writer", topic, None, 60000, False)   # a second writer, sent the failures: adds
    forms.cmd_tokens("answerer", topic, None, 50000, False)
    forms.cmd_tokens("planted-answerer", topic, None, 40000, False)
    assert "question-writer: agent 2" in capsys.readouterr().out
    data = teach.read_json(forms.cost_path("judgments", topic))
    agents = data["agents"]["evaluate"]
    assert [a["role"] for a in agents] == ["question-writer", "question-writer", "answerer", "planted-answerer"]
    line = verify_stage.cost_line("evaluate", topic)
    assert "4 other agent(s) (answerer 1, planted-answerer 1, question-writer 2)" in line
    assert "230000 tokens" in line and "$" in line


def test_an_agent_role_has_no_repair_and_no_run(ws):
    _, topic, _ = ws
    with pytest.raises(SystemExit):
        forms.cmd_tokens("question-writer", topic, None, 100, True)


def test_the_evaluate_cost_line_says_when_no_other_agent_was_recorded(ws):
    _, topic, _ = ws
    assert "other agents: none recorded" in verify_stage.cost_line("evaluate", topic)


# ---------- 4. teach.py log says what it wrote, once ----------

def run_teach(*args, cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(conftest.SCRIPTS / "teach.py"), *args], cwd=cwd,
                          capture_output=True, text=True, encoding="utf-8")


def test_log_prints_one_line_and_refuses_the_same_entry_twice(tmp_path):
    args = ("log", "t", "--title", "Question set approved", "--line", "25 questions", "--who", "Owner Name")
    (tmp_path / "t").mkdir()
    first = run_teach(*args, cwd=tmp_path)
    assert first.returncode == 0 and first.stdout.strip().splitlines() == [
        f"logged in {Path('t') / 'CHANGELOG.md'}: {teach.today()} - Question set approved (1 line, by Owner Name)"]
    again = run_teach(*args, cwd=tmp_path)
    assert again.returncode == 0 and "not logged again" in again.stdout
    assert (tmp_path / "t" / "CHANGELOG.md").read_text(encoding="utf-8").count("## ") == 1
    other = run_teach("log", "t", "--title", "Question set approved", "--line", "26 questions", "--who", "Owner Name", cwd=tmp_path)
    assert other.returncode == 0 and (tmp_path / "t" / "CHANGELOG.md").read_text(encoding="utf-8").count("## ") == 2


# ---------- 5. a cast from one lesson ----------

def test_a_cast_from_one_lesson_writes_no_file_and_says_why(tmp_path):
    course = tmp_path / "c"
    (course / "lessons" / "01-a").mkdir(parents=True)
    (course / "lessons" / "01-a" / "scene-plan.json").write_text(json.dumps(sample_plan()), encoding="utf-8")
    (course / "course.json").write_text(json.dumps({"lessons": ["01-a"]}), encoding="utf-8")
    r = run_teach("cast", "c", "--from-lessons", cwd=tmp_path)
    assert r.returncode == 1 and not (course / "cast.json").exists()
    assert "1 scene plan" in r.stdout + r.stderr and "two or more" in r.stdout + r.stderr
    assert "plan-course" in r.stdout + r.stderr


# ---------- 6. tokens across rounds ----------

def test_tokens_go_to_the_round_now_staged_not_to_an_earlier_one(ws, capsys):
    _, _, lesson = ws
    flag = {"3.3": ("G3", "The agent sends the prompts to the LLM")}
    forms.cmd_stage("grounding", lesson, None)
    out = capsys.readouterr().out
    assert f"forms.py tokens grounding {lesson} --run 1 --tokens <n>" in out   # the exact command
    forms.cmd_tokens("grounding", lesson, 1, 1000, False)
    answer_runs("grounding", lesson, {1: flag, 2: flag, 3: flag})            # round 1 fails
    forms.cmd_tokens("grounding", lesson, 2, 300, False)
    forms.cmd_tokens("grounding", lesson, 3, 200, False)
    forms.cmd_stage("grounding", lesson, None)                               # round 2: its own run-1
    forms.cmd_tokens("grounding", lesson, 1, 900, False)
    rounds = teach.read_json(lesson / "cost.json")["forms"]["grounding"]["rounds"]
    firsts = [r for r in rounds if r["kind"] == "first"]
    assert [r["runs"]["run-1"]["tokens"] for r in firsts] == [1000, 900]     # round 1 kept, round 2 added
    totals = teach.read_json(lesson / "cost.json")["forms"]["grounding"]["totals"]
    assert (totals["rounds"], totals["checker_runs"], totals["tokens"]) == (2, 4, 2400)


def test_recording_the_same_run_twice_is_refused_and_a_restarted_checker_adds(ws, capsys):
    _, _, lesson = ws
    forms.cmd_stage("grounding", lesson, None)
    forms.cmd_tokens("grounding", lesson, 1, 1000, False)
    with pytest.raises(SystemExit) as e:
        forms.cmd_tokens("grounding", lesson, 1, 1000, False)
    assert "already recorded" in str(e.value)
    forms.cmd_reset("grounding", lesson, 1)                                  # a NEW checker on the same run
    forms.cmd_tokens("grounding", lesson, 1, 700, False)
    slot = teach.read_json(lesson / "cost.json")["forms"]["grounding"]["rounds"][-1]["runs"]["run-1"]
    assert slot["tokens"] == 1000 and slot["restarts"] == 1 and slot["again"] == [700]
    totals = teach.read_json(lesson / "cost.json")["forms"]["grounding"]["totals"]
    assert (totals["checker_runs"], totals["tokens"]) == (2, 1700)
    forms.cmd_tokens("grounding", lesson, 1, 750, False, replace=True)       # a wrong number is corrected, not added
    assert teach.read_json(lesson / "cost.json")["forms"]["grounding"]["totals"]["tokens"] == 1750


def test_an_earlier_staging_is_named_by_its_number(ws, capsys):
    _, _, lesson = ws
    forms.cmd_stage("grounding", lesson, None)
    first = teach.read_json(forms.checks_dir("grounding", lesson) / "stage.json")["staging"]
    change_a_sentence(lesson)
    forms.cmd_stage("grounding", lesson, None)                               # staged again before recording
    assert f"--staging {first}" in capsys.readouterr().out                   # it says how to record the old one
    forms.cmd_tokens("grounding", lesson, 1, 1000, False, staging=first)
    rounds = teach.read_json(lesson / "cost.json")["forms"]["grounding"]["rounds"]
    assert [r["runs"]["run-1"]["tokens"] for r in rounds if r.get("runs")] == [1000, None]


def test_a_cost_json_written_before_staging_numbers_still_records(ws):
    _, _, lesson = ws
    forms.cmd_stage("grounding", lesson, None)
    path = lesson / "cost.json"
    data = teach.read_json(path)
    for r in data["forms"]["grounding"]["rounds"]:
        r.pop("staging", None)
    teach.write_json(path, data)
    stage_file = forms.checks_dir("grounding", lesson) / "stage.json"
    stage = teach.read_json(stage_file)
    stage.pop("staging")
    teach.write_json(stage_file, stage)
    forms.cmd_tokens("grounding", lesson, 1, 500, False)
    assert teach.read_json(path)["forms"]["grounding"]["rounds"][-1]["runs"]["run-1"]["tokens"] == 500


# ---------- 7. the round line says when the count started again ----------

def test_the_round_line_says_when_the_count_started_again_after_a_pass(ws, capsys):
    _, _, lesson = ws
    assert forms.cmd_stage("grounding", lesson, None) == 0
    out = capsys.readouterr().out
    assert "round 1 of 2" in out and "uses one round of the budget" in out and "started again" not in out
    assert answer_runs("grounding", lesson, {}) == 0                         # round 1 passes
    change_a_sentence(lesson)
    assert forms.cmd_stage("grounding", lesson, None) == 0
    out = capsys.readouterr().out
    assert "round 1 of 2" in out and "The count started again after the last PASS or a budget reset" in out
