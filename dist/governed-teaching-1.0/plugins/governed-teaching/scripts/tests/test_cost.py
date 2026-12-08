"""The run-cost rules (owner decision, 2026-12-01): scripts settle first, one checker first and three only
on a dispute, re-check only what changed, a hard budget of two rounds, form robustness, cost.json, and
the checks removed because another check already guarantees them (each removal has a test here)."""
import json
from pathlib import Path

import pytest

import conftest
import forms
import gates
import html_to_text
import rules
import settle
import teach
import verify_stage
from test_quality import HANDOVERS, QUOTES, answer_runs, fill, make_topic, stage_grounding, statement  # noqa: F401


@pytest.fixture
def ws(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    topic = make_topic(tmp_path)
    return tmp_path, topic, topic / "courses" / "c" / "lessons" / "01-first"


def edit_script(lesson: Path, change) -> None:
    script = teach.read_json(lesson / "script.json")
    change(script)
    teach.write_json(lesson / "script.json", script)


# ---------- 1. scripts settle first ----------

def cited(*ids):
    return [settle.statement_view(statement(i)) for i in ids]


def test_a_statements_own_words_are_settled_and_a_reworded_sentence_is_judged():
    plan = {"lessons": ["a", "b"], "text": "", "gaps": "", "lesson_text": {}}
    own = settle.classify_sentence("The agent sends the prompts to the LLM, including the user's message.",
                                   cited("loop-001"), plan, [])
    assert own["class"] == "settled" and own["statement"] == "loop-001"
    swapped = settle.classify_sentence("The LLM sends the prompts to the agent, including the user's message.",
                                       cited("loop-001"), plan, [])
    assert swapped["class"] == "judge"
    added = settle.classify_sentence("The agent always sends the prompts to the LLM, including the user's message.",
                                     cited("loop-001"), plan, [])
    assert added["class"] == "judge"   # an added word that carries meaning is never settled


def test_a_dropped_qualifier_is_a_script_failure():
    found = settle.classify_sentence("An agent has a default LLM model, and the model can also be specified when "
                                     "running the agent.", cited("agent-005"), None, [])
    assert any('drops "optional"' in p for p in found["problems"])
    no_can = settle.classify_sentence("Instructions are defined via the instructions parameter.",
                                      [{"id": "i-2", "text": "Instructions can be defined via the instructions parameter.",
                                        "quote": ""}], None, [])
    assert any('drops "can"' in p for p in no_can["problems"])
    kept = settle.classify_sentence("An agent can have an optional default LLM model.", cited("agent-005"), None, [])
    assert not kept["problems"]
    # the reach stops at a comma: "default" belongs to the first part only
    second = settle.classify_sentence("The model can also be specified when running the agent.", cited("agent-005"), None, [])
    assert not second["problems"]


def test_a_topic_scope_phrase_is_a_qualifier():
    s = {"id": "so-008", "text": "Structured outputs use Pydantic to validate the data returned by the model.", "quote": ""}
    found = settle.classify_sentence("Pydantic validates the data returned by the model.", [s], None, ["structured outputs"])
    assert any('drops "structured outputs"' in p for p in found["problems"])
    assert not settle.classify_sentence("Pydantic validates the data returned by the model.", [s], None, [])["problems"]


def test_course_meta_is_checked_against_the_plan_and_never_sent():
    plan = {"lessons": ["01", "02", "03"], "text": "agents run tools", "gaps": "| What happens when retries run out | Left out |",
            "lesson_text": {1: "What happens when you run an agent", 2: "How an agent uses a tool; the loop", 3: "limits"}}
    ok = settle.classify_sentence("The second lesson shows this loop turning.", [], plan, [])
    assert ok["class"] == "course-meta" and not ok["problems"]
    assert settle.classify_sentence("The fifth lesson shows retries.", [], plan, [])["problems"]
    assert not settle.classify_sentence("This course does not cover what happens when retries run out.", [], plan, [])["problems"]
    assert settle.classify_sentence("This course does not cover streaming.", [], plan, [])["problems"]
    # a sentence that only mentions a lesson on the way is about the subject: it is judged
    assert settle.classify_sentence("The dice game reads it as the output, as in the last lesson.", [], plan, [])["class"] == "judge"


@conftest.needs_pilot
def test_no_planted_error_is_settled_or_taken_as_course_meta(monkeypatch):
    """The script must never take an error away from the checker: in every planted copy of the
    calibration, the planted sentence is judged or fails a script check."""
    monkeypatch.chdir(conftest.WORKSPACE)
    out = Path("pydantic-ai/evaluation/calibration")
    statements = teach.load_bundle(Path("pydantic-ai"))["statements"]
    leaked = []
    for m in teach.read_json(out / "manifest.json")["copies"]:
        if m["type"] in ("clean", "control"):
            continue
        script = teach.read_json(out / "copies" / m["id"] / "script.json")
        rows = settle.classify(script, statements, None, [])
        target = set(settle.tokens(m["target"]))   # the planted sentence, also when a caveat was dropped
        for r in rows:
            words = set(settle.tokens(r["text"]))
            if (r["step"] == m["step"] and len(words & target) >= 0.8 * max(len(words), len(target))
                    and r["class"] != "judge" and not r["problems"]):
                leaked.append((m["id"], r["text"]))
    assert not leaked


# ---------- 2. one checker first; 6. cheap first ----------

def test_a_failing_script_check_stops_the_stage_before_any_checker(ws):
    _, _, lesson = ws
    edit_script(lesson, lambda s: s["steps"][1].update(body=["An agent has an optional default LLM model, and the model "
                                                             "is also specified when running the agent. The dice game names its model.",
                                                             HANDOVERS[1]]))
    assert forms.cmd_stage("grounding", lesson, None) == 1
    assert not forms.checks_dir("grounding", lesson).exists()
    assert not forms.ledger_path("grounding", lesson).exists()   # no round was spent


# ---------- 3. re-check only what changed ----------

def test_a_second_round_sends_only_the_changed_sentence(ws):
    _, topic, lesson = ws
    stage_grounding(lesson)
    assert answer_runs("grounding", lesson, {}) == 0
    edit_script(lesson, lambda s: s["steps"][2].update(body=["The agent sends the prompts to the LLM, including the "
                                                             "user's message. The dice game waits for the reply.", HANDOVERS[2]]))
    teach.cmd_check_script(topic, lesson, conftest.PLUGIN / "story-styles")
    assert forms.cmd_stage("grounding", lesson, None) == 0
    folder = forms.checks_dir("grounding", lesson)
    sent = [u["id"] for u in teach.read_json(folder / "run-1" / "answer.json")["units"]]
    # the lesson unit is kept: step order and last step did not change. With a storyboard, the step
    # units of step 3 and of step 4 (whose pick-up follows step 3) are asked G13 and G14 again.
    assert sent == ["3.3", "step 3", "step 4"]
    pack = teach.read_json(folder / "run-1" / "pack.json")
    assert [s["step"] for s in pack["steps"]] == [2, 3, 4]   # those steps and the one each picks up from
    assert answer_runs("grounding", lesson, {}) == 0
    judged = teach.read_json(topic / "evaluation" / "grounding-judgement.json")["01-first"]
    assert gates.judgement_verdict(judged, teach.read_json(lesson / "script.json"))["passed"]


def test_the_lesson_questions_go_back_when_the_last_step_changes(ws):
    _, topic, lesson = ws
    stage_grounding(lesson)
    answer_runs("grounding", lesson, {})
    edit_script(lesson, lambda s: s["steps"][4].update(body=["The dice game shows the answer to the player."]))
    forms.cmd_stage("grounding", lesson, None)
    sent = [u["id"] for u in teach.read_json(forms.checks_dir("grounding", lesson) / "run-1" / "answer.json")["units"]]
    assert "lesson" in sent and "5.2" in sent and "2.2" not in sent


# ---------- 4. the budget ----------

def test_two_rounds_then_an_owner_list_and_no_third_round(ws):
    tmp, _, lesson = ws
    flag = {"3.3": ("G3", "The agent sends the prompts to the LLM")}
    for _ in range(2):
        assert forms.cmd_stage("grounding", lesson, None) == 0
        assert answer_runs("grounding", lesson, {1: flag, 2: flag, 3: flag}) == 1
    open_list = tmp / "_review" / "01-first-open.md"
    assert open_list.exists() and "3.3" in open_list.read_text(encoding="utf-8")
    assert forms.cmd_stage("grounding", lesson, None) == 1   # no third round
    assert forms.cmd_budget("grounding", lesson, True, "builder", "why") == 1   # only a person resets it
    assert forms.cmd_budget("grounding", lesson, True, "Owner Name") == 1      # and only with a reason
    assert forms.cmd_budget("grounding", lesson, True, "Owner Name", "the checker misread G3") == 0
    assert forms.cmd_stage("grounding", lesson, None) == 0
    reset = forms.read_ledger("grounding", lesson)["resets"][-1]
    assert reset["reason"] == "the checker misread G3" and reset["after"] == 2 and reset["by"] == "Owner Name"
    log = (forms.reset_log_folder(lesson) / "CHANGELOG.md").read_text(encoding="utf-8")
    assert f"Round budget reset: grounding {lesson.resolve().name}" in log
    assert "- reason: the checker misread G3" in log and "- By: Owner Name" in log
    lines = forms.reset_lines(["grounding", "reader"], lesson)
    assert len(lines) == 1 and lines[0].endswith("the checker misread G3")


def test_a_reset_from_before_reasons_shows_as_such(ws):
    _, _, lesson = ws
    ledger = forms.read_ledger("grounding", lesson)
    ledger["resets"] = [{"by": "Owner", "date": "2026-12-06", "after": 2}]
    forms.write_json(forms.ledger_path("grounding", lesson), ledger)
    assert forms.reset_lines(["grounding"], lesson) == [
        "2026-12-06 grounding by Owner after 2 round(s): no reason recorded (before 1.0.6)"]


def test_a_pass_gives_a_later_change_a_fresh_budget(ws):
    _, _, lesson = ws
    flag = {"3.3": ("G3", "The agent sends the prompts to the LLM")}
    forms.cmd_stage("grounding", lesson, None)
    answer_runs("grounding", lesson, {1: flag, 2: flag, 3: {}})   # round 1 fails
    forms.cmd_stage("grounding", lesson, None)
    assert answer_runs("grounding", lesson, {}) == 0               # round 2 passes
    edit_script(lesson, lambda s: s["steps"][4].update(body=["The dice game shows the answer to the player."]))
    assert forms.cmd_stage("grounding", lesson, None) == 0         # a later edit is not locked out


def test_the_reader_result_does_not_go_stale_on_text_the_reader_never_sees(ws):
    _, topic, lesson = ws
    import packs
    packs.build(topic, [lesson])
    forms.cmd_stage("reader", lesson, None)
    folder = forms.checks_dir("reader", lesson)
    teach.write_json(folder / "run-1" / "answer.json", fill(teach.read_json(folder / "run-1" / "answer.json"), {}))
    lesson_unit = teach.read_json(folder / "run-1" / "answer.json")
    for u in lesson_unit["units"]:
        if u["id"] == "lesson":
            u["opening_answer"], u["check_answers"] = "The agent asks the model.", ["1"]
            u["quotes"] = {q: "How does the dice game get an answer?" for q in u["quotes"]}
    teach.write_json(folder / "run-1" / "answer.json", lesson_unit)
    assert forms.cmd_check("reader", lesson) == 0
    edit_script(lesson, lambda s: s["steps"][1].update(narration="An agent can have an optional default LLM model."))
    assert forms.result_status("reader", lesson)[0]   # narration is not in the reader's files
    edit_script(lesson, lambda s: s["steps"][4].update(body=["The dice game shows the answer to the player."]))
    packs.build(topic, [lesson])
    assert not forms.result_status("reader", lesson)[0]   # the text it reads changed


# ---------- 7. form robustness ----------

def test_a_script_fills_what_it_can_and_accepts_quote_pieces(ws):
    _, _, lesson = ws
    folder = stage_grounding(lesson)
    path = folder / "run-1" / "answer.json"
    data = fill(teach.read_json(path), {})
    unit = next(u for u in data["units"] if u["id"] == "2.2")
    unit["answers"]["G12"] = "no"   # advisory, no problem entry: the script adds one quoting the sentence
    unit["statement"] = ""          # the step cites one statement: the script names it
    title = next(u for u in data["units"] if u["id"] == "2.3")
    title["answers"]["G3"] = "no"   # a quote of two pieces joined with "..." is accepted piece by piece
    title["problems"].append({"q": "G3", "quote": "An agent can have ... The dice game names its model.", "fix": "x"})
    teach.write_json(path, data)
    assert forms.cmd_check("grounding", lesson) == 1   # G3 is blocking: a dispute, not a rejection
    filled = teach.read_json(path)
    assert filled["filled_by_script"] and not (folder / "run-1" / "fix.md").exists()
    unit = next(u for u in filled["units"] if u["id"] == "2.2")
    assert unit["statement"] == "agent-005" and unit["problems"][0]["q"] == "G12"


def test_a_rejected_run_gets_an_exact_fix_list(ws):
    _, _, lesson = ws
    folder = stage_grounding(lesson)
    path = folder / "run-1" / "answer.json"
    data = fill(teach.read_json(path), {})
    data["units"][2]["answers"]["G4"] = "no"
    teach.write_json(path, data)
    assert forms.cmd_check("grounding", lesson) == 1
    fix = (folder / "run-1" / "fix.md").read_text(encoding="utf-8")
    assert '"q": "G4"' in fix and "or set G4 to yes" in fix


# ---------- 8. the cost report ----------

def test_cost_json_counts_rounds_runs_units_and_tokens(ws, capsys):
    _, _, lesson = ws
    stage_grounding(lesson)
    flag = {"3.3": ("G3", "The agent sends the prompts to the LLM")}
    answer_runs("grounding", lesson, {1: flag, 2: {}, 3: {}})
    for k, n in ((1, 1000), (2, 300), (3, 200)):
        forms.cmd_tokens("grounding", lesson, k, n, False)
    forms.cmd_tokens("grounding", lesson, 1, 50, True)
    totals = teach.read_json(lesson / "cost.json")["forms"]["grounding"]["totals"]
    assert (totals["rounds"], totals["checker_runs"], totals["repairs"], totals["tokens"]) == (1, 3, 1, 1550)
    # closed: 1 settled sentence, 4 hand-over questions and 5 approved titles; sent: 11 units in run 1, the
    # flagged one twice
    assert totals["closed_by_script_or_kept"] == 10 and totals["units_sent"] == 11 + 2 * 1
    line = verify_stage.cost_line("write-script", lesson)
    assert "3 checker run(s)" in line and "1550 tokens" in line


# ---------- 5. checks removed, each with its proof ----------

def test_verify_reads_the_recorded_exact_checks_while_their_inputs_are_unchanged(ws):
    _, topic, lesson = ws
    teach.cmd_check_script(topic, lesson, conftest.PLUGIN / "story-styles")
    rows = {n: (ok, d) for ok, n, d in verify_stage.verify("write-script", lesson).rows}
    assert "exact checks (recorded by check-script; inputs unchanged)" in rows
    # the record is what the checks would give again: same inputs, same deterministic code
    report = teach.read_json(lesson / "grounding-report.json")
    script = teach.read_json(lesson / "script.json")
    import yaml
    _, _, plan, quals = settle.load(lesson)
    style = yaml.safe_load((conftest.PLUGIN / "story-styles" / "walkthrough.yaml").read_text(encoding="utf-8"))["checks"]
    again = teach.check_script(script, teach.load_bundle(topic)["statements"], style, plan, quals)
    assert again["problems"] == report["exact_checks"]["problems"]
    edit_script(lesson, lambda d: d["steps"][3].update(body=["The default retry count is 7 in the dice game."]))
    rows = {n: (ok, d) for ok, n, d in verify_stage.verify("write-script", lesson).rows}
    name = next(n for n in rows if n.startswith("exact checks"))
    assert "run again now" in name and not rows[name][0]   # a changed input means the checks run again


def test_checks_moved_out_of_check_script_are_still_made_by_script_rules(ws):
    _, topic, lesson = ws
    script = teach.read_json(lesson / "script.json")
    statements = teach.load_bundle(topic)["statements"]
    bad = json.loads(json.dumps(script))
    bad["question"] = ""
    bad["steps"][0].update(title="A game", body=["A player has made a guess."])   # the example is not introduced
    bad["check_questions"][0]["cites"] = ["nope-001"]
    found = rules.script_rules(bad, "01-first", statements)
    assert "script has no question" in found
    assert any("carried example" in p for p in found)
    assert any("cites unknown statement nope-001" in p for p in found)


def test_page_text_is_compared_once_per_verify_run(ws, monkeypatch):
    _, _, lesson = ws
    gates._page_text_mismatches.cache_clear()
    script = teach.read_json(lesson / "script.json")
    for _ in range(3):
        gates.page_text_mismatches(script, "const page = 'nothing';")
    info = gates._page_text_mismatches.cache_info()
    assert (info.misses, info.hits) == (1, 2)


def test_the_page_check_is_read_from_its_record_while_page_and_statements_are_unchanged(ws):
    _, topic, lesson = ws
    page = lesson / "page"
    page.mkdir()
    (page / "lesson.js").write_text("const t = 'The default retry count is 1.';\n", encoding="utf-8")
    teach.cmd_check_scene(topic, lesson)
    statements = teach.load_bundle(topic)["statements"]
    assert teach.scene_check_status(lesson, statements) == ([], True)
    (page / "lesson.js").write_text("const t = 'The default retry count is 9.';\n", encoding="utf-8")
    found, recorded = teach.scene_check_status(lesson, statements)
    assert not recorded and any("number 9" in p for p in found)


def test_the_page_check_record_is_the_same_on_every_run(ws):
    """The recorded fingerprint must not depend on set order, which changes with each new Python process."""
    import os
    import subprocess
    import sys
    tmp, topic, lesson = ws
    assert len({c for st in teach.read_json(lesson / "script.json")["steps"] for c in st.get("cites", [])}) > 2
    page = lesson / "page"
    page.mkdir()
    (page / "lesson.js").write_text("const t = 'The default retry count is 1.';\n", encoding="utf-8")
    code = ("import sys, json; from pathlib import Path; import teach; "
            "teach.cmd_check_scene(Path(sys.argv[1]), Path(sys.argv[2])); "
            "print(json.dumps(teach.read_json(Path(sys.argv[2]) / 'grounding-report.json')['scene_checks']['inputs']))")
    scripts = str(Path(teach.__file__).resolve().parent)
    seen = set()
    for seed in range(6):
        env = dict(os.environ, PYTHONHASHSEED=str(seed), PYTHONPATH=scripts)
        out = subprocess.run([sys.executable, "-c", code, str(topic), str(lesson)], cwd=tmp, env=env,
                             capture_output=True, text=True, check=True).stdout.strip().splitlines()[-1]
        seen.add(out)
    assert len(seen) == 1


# ---------- 9. sources from HTML ----------

PAGE = """<!doctype html><html><head><title>Writing tools | Example</title><script>var x = 1;</script>
<style>p{}</style></head><body><nav><a href="/">Home</a> <a href="/blog">Blog</a></nav>
<header class="site-header">Site</header><main><article>
<h1>Writing tools</h1><p>A tool is a <code>function</code> the agent may call.</p>
<h2>Why it matters</h2><ul><li>Fewer errors</li><li>Clearer &amp; shorter</li></ul>
<div><div><h4>Plain text</h4><button>Copy</button></div><code><pre><div><span>1</span><div>def f():</div></div><div><span>2</span><div>    return 1</div></div></pre></code></div>
<p>Done.<br>Really.</p></article></main><footer>Copyright</footer></body></html>"""


def test_html_to_text_keeps_the_article_and_drops_the_page_furniture():
    md = html_to_text.convert(PAGE)
    assert md.startswith("# Writing tools\n")
    assert "## Why it matters" in md and "- Fewer errors" in md and "- Clearer & shorter" in md
    assert "A tool is a `function` the agent may call." in md
    assert "```\ndef f():\n    return 1\n```" in md
    for gone in ("Home", "Blog", "Copyright", "var x", "Plain text", "Copy", "Site"):
        assert gone not in md, gone
