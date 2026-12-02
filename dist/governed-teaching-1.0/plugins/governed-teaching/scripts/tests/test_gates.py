"""The calibration loopholes, the checker's blocking/advisory split, the reader rule, the scene plan
check and the freshness date. Examples are the calibration's own (pydantic-ai/evaluation/calibration)."""
import json

import conftest  # noqa: F401  (puts the scripts on the path)
import facts
import gates
import teach

STYLE = {"steps": [1, 8], "max_words": 60, "max_title_words": 6}


def st(sid, text, quote=None, **over):
    base = {"id": sid, "revision": 1, "text": text, "source_id": "docs-x", "source_version": "v1",
            "locator": {"heading": "H", "quote": quote or text}, "critical": True,
            "verification": "verified", "freshness": "current"}
    return {**base, **over}


def one_step(body, cites, **extra):
    return {"id": "l1", "question": "How?", "steps": [{"title": "A step", "body": body, "cites": cites, **extra}]}


def problems(script, statements):
    return teach.check_script(script, statements, STYLE)["problems"]


# ---------- numbers ----------

DICE = st("tools-dice", "In the dice example the roll_dice tool returns a random number such as 4.")
RETRY = st("tool-retries-003", "The default retry count for a tool is 1.")


def test_numbers_are_matched_per_sentence_not_pooled_per_step():
    """f862a3: "The default retry count is 4." passed because the dice statement in the step has a 4."""
    body = ["In the dice game the roll returns 4. The default retry count is 4."]
    found = problems(one_step(body, ["tools-dice", "tool-retries-003"]), {s["id"]: s for s in (DICE, RETRY)})
    assert len(found) == 1 and "number 4" in found[0] and "retry count" in found[0]
    body = ["In the dice game the roll returns 4. The default retry count is 1."]
    assert problems(one_step(body, ["tools-dice", "tool-retries-003"]), {s["id"]: s for s in (DICE, RETRY)}) == []


def test_a_number_word_inside_a_compound_is_not_a_number():
    """351b2d: the quote says "six-sided", which made a planted tool return of "6" look supported."""
    assert facts.numbers_in("a six-sided die") == set()
    assert facts.numbers_in("six sides") == {"6"}
    die = st("die", "The tool rolls a six-sided die and returns the roll, for example 4.")
    found = problems(one_step(['In the dice game the tool return is "6".'], ["die"]), {"die": die})
    assert any("number 6" in p for p in found)


def test_counting_words_are_numbers_but_ordinals_are_not():
    """Owner decision 2026-12-01: ordinals give an order, which the model checker judges, so
    "a second retry" (828bf0) is left to it. Counting words still state a count; "a single" is the
    allowed stand-in (note 11)."""
    assert facts.numbers_in("a second retry uses up the budget") == set()
    assert facts.numbers_in("The first lesson shows the loop") == set()
    assert facts.numbers_in("it is retried twice") == {"2"}
    assert facts.numbers_in("a single retry uses up the budget") == set()
    budget = st("budget", "The output retry budget defaults to 1.")
    ok = problems(one_step(["With the default retry budget, a single retry uses up the budget."], ["budget"]),
                  {"budget": budget})
    bad = problems(one_step(["With the default retry budget, the run retries twice."], ["budget"]),
                   {"budget": budget})
    assert ok == [] and any("number 2" in p for p in bad)


# ---------- names ----------

RESULT = st("agent-run-011", "The output is in `result.output`, and you can access other data about the run.")


def test_a_plain_word_name_must_be_code_in_the_statement():
    """5860f0: `data` matched the prose "other data"."""
    assert problems(one_step(["The game reads the result's `output` attribute."], ["agent-run-011"]),
                    {"agent-run-011": RESULT}) == []
    found = problems(one_step(["The game reads the result's `data` attribute."], ["agent-run-011"]),
                     {"agent-run-011": RESULT})
    assert any("`data`" in p for p in found)


def test_names_match_whole_tokens_only():
    """e71f26 and the `@agent.tool` plant: a name inside a longer name is not that name."""
    assert not facts.name_supported("usage_limit", "Pass `usage_limits=UsageLimits(request_limit=50)`.")
    assert facts.name_supported("usage_limits", "Pass `usage_limits=UsageLimits(request_limit=50)`.")
    assert not facts.name_supported("@agent.tool", "The `@agent.tool_plain` decorator registers tools.")
    assert facts.name_supported("@agent.tool_plain", "The `@agent.tool_plain` decorator registers tools.")
    assert facts.name_supported("output", "Read `result.output` at the end.")


# ---------- citations ----------

def test_a_cited_statement_must_share_meaningful_words_with_its_step():
    """3a43e4: instructions-001 swapped for agent-005; the step has no number or name to catch it."""
    filler = [st(f"f-{i}", "The agent and the model run a tool and return output.") for i in range(10)]
    bundle = {s["id"]: s for s in filler}
    bundle["instructions-001"] = st("instructions-001", "Instructions are a set of instructions for the LLM, "
                                                         "written by the developer.")
    bundle["agent-005"] = st("agent-005", "Models can be swapped by passing a different string, "
                                          "such as openai:gpt-5.2 or anthropic:claude-sonnet-4-6.")
    body = ["Instructions are a set of instructions for the LLM, written by the developer."]
    assert problems(one_step(body, ["instructions-001"]), bundle) == []
    found = problems(one_step(body, ["agent-005"]), bundle)
    assert any("cites agent-005" in p and "wrong or unused citation" in p for p in found)


def test_narration_says_the_same_numbers_as_the_step():
    stm = {"tool-retries-003": RETRY}
    ok = one_step(["The default retry count for a tool is 1."], ["tool-retries-003"],
                  narration="By default a tool is retried 1 time.")
    assert problems(ok, stm) == []
    bad = one_step(["The default retry count for a tool is 1."], ["tool-retries-003"],
                   narration="By default a tool is retried 3 times.")
    assert any("narration" in p for p in problems(bad, stm))


# ---------- the checker's judgement ----------

SCRIPT = {"id": "l1", "steps": [{"title": "t", "body": ["b"], "cites": ["a-1"]}]}


def test_only_blocking_problems_fail_and_advisory_ones_are_recorded():
    j = {"problems": [{"step": 1, "severity": "advisory", "dimension": "STORY", "sentence": "b"}],
         "support": [{"step": 1, "sentence": "b", "statement": "a-1"}]}
    v = gates.judgement_verdict(j, SCRIPT)
    assert v["passed"] and len(v["advisory"]) == 1 and v["blocking"] == []
    j["problems"].append({"step": 1, "severity": "blocking", "dimension": "MEANING", "sentence": "b"})
    assert not gates.judgement_verdict(j, SCRIPT)["passed"]


def test_a_problem_without_severity_blocks_and_an_old_judgement_does_not_pass():
    traced = [{"step": 1, "sentence": "b", "statement": "a-1"}]
    assert not gates.judgement_verdict({"problems": [{"step": 1}], "support": traced}, SCRIPT)["passed"]
    old = gates.judgement_verdict({"passed": True, "problems": []}, SCRIPT)
    assert not old["passed"] and "incomplete" in old["result"]
    assert not gates.judgement_verdict({}, SCRIPT)["passed"]


def test_an_empty_support_list_does_not_pass_a_step_that_cites():
    v = gates.judgement_verdict({"problems": [], "support": []}, SCRIPT)
    assert not v["passed"] and "no sentence of it is traced" in v["blocking"][0]["problem"]


def test_support_list_must_name_a_statement_the_step_cites():
    """46d481: a sentence true to the source paragraph, but stated by no cited statement."""
    for sid in (None, "other-9"):
        v = gates.judgement_verdict({"problems": [], "support": [{"step": 1, "sentence": "b", "statement": sid}]},
                                    SCRIPT)
        assert not v["passed"] and v["blocking"][0]["dimension"] == "CITATION"


# ---------- the first-time reader ----------

def lesson_files(tmp_path, reader, judgement_ok=True, assumed=("Python",)):
    topic = tmp_path / "t"
    lesson = topic / "notes" / "n1"
    lesson.mkdir(parents=True)
    script = {"id": "n1", "assumed_terms": list(assumed), "steps": [{"title": "t", "body": ["b"], "cites": ["a-1"]}]}
    teach.write_json(lesson / "script.json", script)
    teach.write_json(lesson / "grounding-report.json", {"passed_exact": True})
    teach.write_json(topic / "evaluation" / "grounding-judgement.json", {"n1": {
        "problems": [] if judgement_ok else [{"step": 1, "severity": "blocking"}],
        "support": [{"step": 1, "sentence": "b", "statement": "a-1"}]}})
    teach.write_json(topic / "evaluation" / "reader" / "reader-report.json", {"1-n1.txt": reader})
    return topic, lesson


def test_the_reader_is_required_for_the_script_gate(tmp_path):
    topic, lesson = lesson_files(tmp_path, {"could_answer_opening_question": True, "blocking": []})
    assert gates.assemble(topic, lesson, "note", "1-n1.txt", "c")["script"]["passed"]
    missing = gates.assemble(topic, lesson, "note", None, "c")["script"]
    assert not missing["passed"] and "not run" in missing["first_time_reader"]
    assert not gates.assemble(topic, lesson, "note", "9-other.txt", "c")["script"]["passed"]


def test_blocking_terms_declared_as_assumed_do_not_fail_the_reader(tmp_path):
    reader = {"could_answer_opening_question": True,
              "blocking": [{"step": 2, "term": "Python"}, {"step": 3, "term": "\"decorator\" - never explained"}]}
    topic, lesson = lesson_files(tmp_path, reader)
    g = gates.assemble(topic, lesson, "note", "1-n1.txt", "c")["script"]
    assert not g["passed"] and g["reader_blocking_items"] == ["step 3: \"decorator\" - never explained"]
    assert g["reader_items_declared_assumed"] == ["step 2: Python"]
    topic, lesson = lesson_files(tmp_path / "b", reader, assumed=("Python", "decorator"))
    assert gates.assemble(topic, lesson, "note", "1-n1.txt", "c")["script"]["passed"]


# ---------- the scene plan ----------

KIT = [{"id": i, "type": "component"} for i in ("agent", "language-model", "your-program")] + [
    {"id": "call-and-reply", "type": "connection", "carries": ["request", "response", "failure"]},
    {"id": "one-way-message", "type": "connection", "carries": ["event", "batch", "failure"]},
    {"id": "request", "type": "packet"}, {"id": "response", "type": "packet"}, {"id": "event", "type": "packet"}]


def plan():
    things = {"program": {"component": "your-program", "label": "Dice game", "at": [0, 0]},
              "agent": {"component": "agent", "label": "Agent", "at": [6, 0]},
              "model": {"component": "language-model", "label": "Model", "at": [12, 0]}}
    steps = [{"on_screen": ["program", "agent"],
              "connections": [{"from": "program", "to": "agent", "style": "call-and-reply"}]},
             {"on_screen": ["program", "agent", "model"],
              "connections": [{"from": "agent", "to": "model", "style": "one-way-message"}],
              "packets": [{"from": "program", "to": "agent", "kind": "req"},
                          {"from": "agent", "to": "program", "kind": "response"},
                          {"from": "agent", "to": "model", "kind": "event"}]}]
    return {"lesson": "l1", "look": "kit", "things": things, "steps": steps}


SCENE_SCRIPT = {"id": "l1", "steps": [{}, {}]}


def test_a_valid_scene_plan_passes():
    assert teach.check_scene_plan(plan(), SCENE_SCRIPT, KIT) == []


def test_scene_plan_ids_positions_and_packets_are_checked():
    p = plan()
    p["things"]["agent"]["component"] = "spaceship"
    del p["things"]["model"]["at"]
    p["steps"][1]["packets"].append({"from": "agent", "to": "model", "kind": "request"})   # event link
    p["steps"][1]["packets"].append({"from": "program", "to": "model", "kind": "request"})  # no link
    found = teach.check_scene_plan(p, SCENE_SCRIPT, KIT)
    assert any("spaceship" in f for f in found)
    assert any("thing model: no position" in f for f in found)
    assert any("one-way-message link, which does not carry request" in f for f in found)
    assert any("no link joins them" in f for f in found)
    assert len(found) == 4


def test_scene_plan_must_match_the_script_and_use_kit_styles():
    p = plan()
    p["steps"][0]["connections"][0]["style"] = "sync"
    found = teach.check_scene_plan(p, {"id": "other", "steps": [{}]}, KIT)
    assert any("the script is \"other\"" in f for f in found)
    assert any("1 steps" in f or "has 1" in f for f in found)
    assert any("needs a kit style" in f for f in found)


def test_check_scene_plan_writes_evidence(tmp_path, monkeypatch):
    kit = tmp_path / "kit"
    kit.mkdir()
    (kit / "components.json").write_text(json.dumps(KIT), encoding="utf-8")
    lesson = tmp_path / "lesson"
    teach.write_json(lesson / "script.json", SCENE_SCRIPT)
    teach.write_json(lesson / "scene-plan.json", plan())
    teach.cmd_check_scene_plan(lesson, kit)
    report = teach.read_json(lesson / "grounding-report.json")["scene_plan_checks"]
    assert report["passed"] and report["problems"] == []


# ---------- freshness ----------

def test_a_clean_freshness_check_moves_the_lessons_checked_date(tmp_path):
    topic = tmp_path / "t"
    concept = topic / "knowledge" / "c.md"
    concept.parent.mkdir(parents=True)
    s = st("c-001", "The request limit is 50.")
    s["locator"]["heading"] = "Limits"
    s["source_id"], s["last_checked"], s["checked_by"] = "docs-a", "2000-01-01", "script"
    concept.write_text(teach.render_concept({"type": "concept", "title": "C", "description": "d",
                                             "x-teach-understand-before": [], "x-teach-statements": [s]}),
                       encoding="utf-8")
    snap = teach.snapshot_path(topic, "docs-a", "v2")
    snap.parent.mkdir(parents=True)
    snap.write_text("# Limits\n\nThe request limit is 50.\n", encoding="utf-8")
    teach.write_json(topic / "notes" / "n1" / "script.json",
                     {"id": "n1", "built_from": {"statements": {"c-001": 1}, "checked": "2000-01-01"}})
    teach.cmd_freshness(topic, "v2")
    lessons = teach.read_json(topic / "evaluation" / "freshness.json")["lessons"]
    assert lessons["notes/n1"]["state"] == "current" and lessons["notes/n1"]["checked"] == teach.today()


def test_the_page_shows_the_later_of_check_script_and_a_clean_freshness_check(tmp_path):
    import importlib.util   # "site" is also a standard library module, so load the plugin's file by path
    spec = importlib.util.spec_from_file_location("teaching_site", conftest.SCRIPTS / "site.py")
    site = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(site)
    topic = tmp_path / "t"
    lesson = topic / "notes" / "n1"
    lesson.mkdir(parents=True)
    built = {"checked": "2026-11-01"}
    assert site.sources_checked(topic, lesson, built) == "2026-11-01"
    teach.write_json(topic / "evaluation" / "freshness.json",
                     {"lessons": {"notes/n1": {"state": "current", "checked": "2026-11-20"}}})
    assert site.sources_checked(topic, lesson, built) == "2026-11-20"
    teach.write_json(topic / "evaluation" / "freshness.json",
                     {"lessons": {"notes/n1": {"state": "partly-outdated"}}})
    assert site.sources_checked(topic, lesson, built) == "2026-11-01"


def test_a_source_link_comes_from_the_template_or_from_the_sources_map():
    import importlib.util
    spec = importlib.util.spec_from_file_location("teaching_site", conftest.SCRIPTS / "site.py")
    site = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(site)
    assert site.source_link({"source_url": "https://x/{version}/{file}"}, "v1", "a.md") == "https://x/v1/a.md"
    many = {"source_url": "{url}", "sources": {"a.md": "https://a.example/a"}}
    assert site.source_link(many, "v1", "a.md") == "https://a.example/a"
    assert site.source_link(many, "v1", "b.md") == "#"
