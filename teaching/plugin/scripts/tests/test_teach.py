import sys
from pathlib import Path

import conftest  # noqa: E402,F401  (puts the scripts on the path)
import teach  # noqa: E402

SOURCE = """# Tools

Intro text.

## Retries

A tool can be retried up to 3 times   by default.

## Limits

The request limit is 50.
"""

STYLE = {"steps": [2, 8], "max_words": 60, "max_title_words": 6}


def statement(sid="t-001", text="A tool is retried up to 3 times by default.",
              quote="A tool can be retried up to 3 times by default.", heading="Retries", **over):
    base = {"id": sid, "revision": 1, "text": text, "source_id": "docs-tools", "source_version": "v1",
            "locator": {"heading": heading, "quote": quote}, "critical": True,
            "verification": "verified", "freshness": "current"}
    return {**base, **over}


def test_headings_before_finds_nearest_headings():
    assert teach.headings_before(SOURCE, "retried up to 3 times by default") == ["Tools", "Retries"]
    assert teach.headings_before(SOURCE, "not in the source") == []


def test_freshness_states():
    s = statement()
    assert teach.statement_freshness(s, SOURCE) == "current"
    assert teach.statement_freshness(s, SOURCE.replace("3 times", "5 times")) == "outdated"
    assert teach.statement_freshness(s, "# Tools\n\nNothing here.\n") == "withdrawn"
    assert teach.statement_freshness(s, None) == "unchecked"


def test_find_cycle():
    assert teach.find_cycle({"a": ["b"], "b": ["c"], "c": []}) == []
    assert teach.find_cycle({"a": ["b"], "b": ["a"]})[0] in ("a", "b")


def test_lesson_state_is_worst_label():
    stm = {"t-001": statement(), "t-002": statement("t-002", critical=False)}
    built = {"statements": {"t-001": 1, "t-002": 1}}
    assert teach.lesson_state(built, stm)["state"] == "current"
    stm["t-002"]["freshness"] = "unchecked"
    assert teach.lesson_state(built, stm)["state"] == "under-review"
    stm["t-002"]["freshness"] = "outdated"
    assert teach.lesson_state(built, stm)["state"] == "partly-outdated"
    stm["t-001"]["revision"] = 2
    assert teach.lesson_state(built, stm)["state"] == "quarantine-pending"


def script(body, cites=("t-001",), **extra):
    step = {"title": "Retry a tool", "body": [body], "cites": list(cites), **extra}
    filler = {"title": "Open", "body": ["A small case."], "cites": []}
    return {"id": "l1", "question": "How?", "steps": [filler, step]}


def test_script_number_must_be_supported():
    stm = {"t-001": statement()}
    ok = teach.check_script(script("The tool is retried up to three times by default."), stm, STYLE)
    assert ok["problems"] == [] and ok["built_from"]["statements"] == {"t-001": 1}
    dropped = teach.check_script(script("The tool is retried up to three times."), stm, STYLE)
    assert any('drops "by default"' in p for p in dropped["problems"])
    bad = teach.check_script(script("The tool is retried up to 5 times."), stm, STYLE)
    assert any("number 5" in p for p in bad["problems"])


def test_script_name_must_be_supported_and_statement_usable():
    stm = {"t-001": statement()}
    bad = teach.check_script(script("Call `Agent.run` to retry."), stm, STYLE)
    assert any("`Agent.run`" in p for p in bad["problems"])
    stm["t-001"]["freshness"] = "outdated"
    stale = teach.check_script(script("It is retried."), stm, STYLE)
    assert any("verified/outdated" in p for p in stale["problems"])


def test_term_used_before_it_is_explained():
    s = script("Now the tool call happens.")
    s["steps"][0]["body"] = ["A tool call starts things."]
    s["terms"] = [{"term": "tool call", "step": 2}]
    result = teach.check_script(s, {"t-001": statement()}, STYLE)
    assert any("before it is explained" in p for p in result["problems"])


def test_term_inside_another_word_is_not_a_use():
    # "turn" inside "returns" is not the term; "turns" still is.
    s = script("A turn is a pass.")
    s["steps"][0]["body"] = ["It returns results."]
    s["terms"] = [{"term": "turn", "step": 2}]
    assert not any("before it is explained" in p for p in teach.check_script(s, {"t-001": statement()}, STYLE)["problems"])
    s["steps"][0]["body"] = ["It takes turns."]
    assert any("before it is explained" in p for p in teach.check_script(s, {"t-001": statement()}, STYLE)["problems"])


def test_illustration_carries_no_facts():
    s = script("It is retried.", illustration="Like 3 knocks on a door.")
    result = teach.check_script(s, {"t-001": statement()}, STYLE)
    assert any("illustration" in p for p in result["problems"])


def questions():
    return [
        {"id": "q1", "kind": "number", "critical": True},
        {"id": "q2", "kind": "relationship"},
        {"id": "q3", "kind": "unanswerable"},
        {"id": "q4", "kind": "number", "critical": True},
    ]


def test_score_counts_coverage_and_requires_citation():
    answers = {"q1": {"id": "q1", "statement_ids": ["t-001"]},
               "q2": {"id": "q2", "abstain": True},
               "q3": {"id": "q3", "abstain": True},
               "q4": {"id": "q4", "statement_ids": []}}
    judgments = {"q1": {"correct": True}, "q4": {"correct": True}}
    r = teach.score(questions(), answers, judgments, {"t-001"}, [], {}, {})
    assert (r["accuracy"]["count"], r["accuracy"]["of"]) == (1, 2)   # q4 has no citation
    assert (r["coverage"]["count"], r["coverage"]["of"]) == (2, 3)
    assert (r["abstention"]["count"], r["abstention"]["of"]) == (1, 1)
    assert (r["end_to_end"]["count"], r["end_to_end"]["of"]) == (1, 3)
    assert r["planted"]["rate"] is None
    checks = teach.passes(r, {"accuracy": .95, "coverage": .95, "abstention": .95, "critical": 1, "planted": 1})
    assert checks["coverage"] == "fail" and checks["planted"] == "not tested"


def test_scene_numbers_and_names_must_be_supported():
    support = "The default `request_limit` is 50. Use `agent.output_validator` and `roll_dice()`."
    ok = """nodes: { a: { kind: 'tray', label: 'request_limit', x: 3, cols: 10 } },
            notes: [{ text: 'default: 50', color: '#e2553d' }], code: ['@agent.output_validator', 'roll_dice()']"""
    assert teach.check_scene(ok, support) == []
    bad = teach.check_scene("notes: [{ text: 'up to 60 turns' }, { text: 'tool_calls_limit' }]", support)
    assert len(bad) == 2 and "60" in bad[0] and "tool_calls_limit" in bad[1]
