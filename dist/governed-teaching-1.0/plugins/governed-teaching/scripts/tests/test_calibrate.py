import json
import sys
from pathlib import Path

import pytest

from conftest import HAS_PILOT, TOPIC  # noqa: E402

import calibrate  # noqa: E402
import teach  # noqa: E402

if not HAS_PILOT:
    pytest.skip("needs the pilot workspace (pydantic-ai)", allow_module_level=True)
OUT = TOPIC / "evaluation" / "calibration"
CAT = calibrate.load_catalogue(OUT / "catalogue.json")
# The scripts as they were judged; the live ones have since had owner-approved wording changes.
SCRIPTS = calibrate.load_scripts(CAT, OUT / "judged")
STATEMENTS = teach.load_bundle(TOPIC)["statements"]


def make(seed=7):
    return calibrate.make_copies(CAT, SCRIPTS, seed, per_type=6, n_clean=9)


def test_same_seed_gives_same_copies():
    a, b = make(7), make(7)
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def test_different_seed_gives_different_ids():
    assert {c["id"] for c in make(7)} != {c["id"] for c in make(8)}


def test_counts_per_type():
    copies = make()
    for t in calibrate.TYPES:
        assert sum(c["entry"]["type"] == t for c in copies) == 6
    assert sum(c["entry"]["type"] == "clean" for c in copies) == 9
    assert sum(c["entry"]["type"] == "control" for c in copies) == 3


def test_each_copy_differs_only_at_the_manifest_place():
    for c in make():
        diff = calibrate.leaf_diff(SCRIPTS[c["entry"]["lesson"]], c["script"])
        if c["entry"]["type"] == "control":
            assert diff == []
            continue
        assert diff == [tuple(c["change"]["path"])], c["entry"]["key"]
        node = c["script"]
        for k in c["change"]["path"]:
            node = node[k]
        assert node == c["change"]["after"] != c["change"]["before"]


def test_every_catalogue_plant_applies_exactly_once():
    for entry in CAT["plants"]:
        calibrate.plant(SCRIPTS[entry["lesson"]], entry)   # raises if the text is missing or repeated


def test_plant_refuses_ambiguous_text():
    entry = {"key": "x", "type": "clean", "lesson": "l", "step": 1, "field": "body", "para": 0,
             "find": "a", "replace": "b"}
    script = {"steps": [{"body": ["a and a"], "cites": []}]}
    with pytest.raises(ValueError):
        calibrate.plant(script, entry)
    with pytest.raises(ValueError):
        calibrate.plant(script, {**entry, "find": "zzz"})


STYLE = {"steps": [5, 8], "max_words": 60, "max_title_words": 6}


def new_problems(lesson: str, copy: dict) -> list[str]:
    """Problems of a copy that the unmodified lesson does not have."""
    base = {calibrate.problem_key(p) for p in teach.check_script(SCRIPTS[lesson], STATEMENTS, STYLE)["problems"]}
    return [p for p in teach.check_script(copy, STATEMENTS, STYLE)["problems"] if calibrate.problem_key(p) not in base]


def test_clean_copies_change_no_fact():
    for entry in (p for p in CAT["plants"] if p["type"] == "clean"):
        copy, change = calibrate.plant(SCRIPTS[entry["lesson"]], entry)
        assert change["path"][2] == "body"   # never the citations
        assert calibrate.clean_change_problems(change["before"], change["after"]) == [], entry["key"]
        assert new_problems(entry["lesson"], copy) == [], entry["key"]


def test_planting_never_trips_a_story_rule():
    """So that any exact-check catch is a grounding catch, not a word count. A story problem the lesson has
    before any planting (pydantic 02: its background line explains `docstring`, listed in `terms`, which
    RULES.md rule 12 made a failure on 2026-12-06) is not one the planting tripped."""
    for entry in CAT["plants"]:
        copy, _ = calibrate.plant(SCRIPTS[entry["lesson"]], entry)
        before = set(teach.check_script(SCRIPTS[entry["lesson"]], STATEMENTS, STYLE)["problems"])
        problems = teach.check_script(copy, STATEMENTS, STYLE)["problems"]
        assert not [p for p in problems if p.startswith("story:") and p not in before], (entry["key"], problems)


def test_plant_evidence_is_real():
    """Each plant names the statement words it contradicts, or words no statement contains."""
    bundle = " ".join(s["text"] + " " + s["locator"]["quote"] for s in STATEMENTS.values()).lower()
    for entry in CAT["plants"]:
        if entry["type"] == "clean":
            continue
        if entry["type"] == "unsupported_claim":
            assert entry["absent"] and all(w.lower() not in bundle for w in entry["absent"]), entry["key"]
            continue
        v = entry["violates"]
        assert v["words"] in STATEMENTS[v["statement"]]["text"], entry["key"]
        if entry["field"] == "cites":
            assert entry["replace"] in STATEMENTS and STATEMENTS[entry["replace"]]["verification"] == "verified"


# The script's loopholes found by calibration (RESULTS.md): pooled numbers, a number word inside a
# compound, an ordinal, names matched as substrings, and citation swaps with no number or name.
# L3-s6-second-retry ("a second retry") is no longer a script catch: ordinals are left to the model
# checker (owner decision 2026-12-01).
LOOPHOLES = {"L2-s8-retry-4", "L2-s5-roll-6", "L1-s7-data-attribute",
             "L2-s3-tool-decorator", "L3-s7-usage-limit", "L1-s3-cite-swap", "L1-s7-cite-swap",
             "L2-s3-cite-swap", "L3-s7-cite-swap"}


def test_the_script_catches_what_it_caught_before_and_the_loopholes():
    for entry in (p for p in CAT["plants"] if p["type"] in calibrate.TYPES):
        copy, _ = calibrate.plant(SCRIPTS[entry["lesson"]], entry)
        caught = any(f"step {entry['step']} " in p for p in new_problems(entry["lesson"], copy))
        if not entry["evades_script"] or entry["key"] in LOOPHOLES:
            assert caught, entry["key"]


def test_local_readers_match_teach():
    text = "The `request_limit` is 50, one retry, six-sided die, 2.5 and `x()`."
    assert calibrate.numbers_in(text) == teach.numbers_in(text)
    assert calibrate.names_in(text) == teach.names_in(text)


def test_attribution_needs_the_step_and_the_sentence():
    target = "The default retry count is 3."
    assert calibrate.attributed([{"step": 8, "sentence": "The default retry count is 3."}], 8, target)
    assert not calibrate.attributed([{"step": 7, "sentence": "The default retry count is 3."}], 8, target)
    assert not calibrate.attributed([{"step": 8, "sentence": "Stochastic decisions compound."}], 8, target)


def test_wilson_bounds():
    lo, hi = calibrate.wilson(6, 6)
    assert 0.5 < lo < 0.7 and hi > 0.999
    assert calibrate.wilson(0, 0) == (0.0, 0.0)


def test_source_excerpt_holds_each_cited_quote():
    """The checker must see the paragraph the quote really comes from, not a look-alike sentence."""
    for sid, s in STATEMENTS.items():
        lines = (TOPIC / "sources" / "snapshots" / s["source_id"] / f"{s['source_version']}.md") \
            .read_text(encoding="utf-8").splitlines()
        span = calibrate.quote_span(lines, s["locator"]["quote"])
        assert span, sid
        first = next(q.strip() for q in s["locator"]["quote"].splitlines() if q.strip())
        excerpt = "\n".join(lines[span[0]:span[1] + 1])
        whole = "\n".join(lines)
        longest = next(first[:n] for n in (len(first), 120, 80, 50) if first[:n] in whole)
        assert longest in excerpt, sid


def test_checker_prompt_hides_the_purpose():
    p = calibrate.checker_prompt(Path("X:/review/abc123")).lower()
    for word in ("calibrat", "planted", "manifest", "original"):
        assert word not in p
    assert "judge" in p or "checker" in p
