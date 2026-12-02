import json
import sys
from pathlib import Path

import pytest

import conftest  # noqa: E402,F401  (puts the scripts on the path)
import rank  # noqa: E402


def entry(cid, kind="component", **kw):
    e = {"id": cid, "type": kind, "name": cid.replace("-", " ").title(), "status": "draft",
         "summary": "", "represents": [], "aliases": [], "suits": [], "not_for": [], "confused_with": [],
         "states": {"active": "", "dim": ""}, "level": ["beginner", "intermediate", "advanced"]}
    if kind == "component":
        e["appearance"] = {"looks": ["player"]}
    e.update(kw)
    return e


KIT = [
    entry("database", represents=["database", "store"], suits=["storing rows"],
          states={"active": "", "error": ""}, summary="Keeps rows for later."),
    entry("token-budget", represents=["count", "limit"], aliases=["usage limit"], suits=["filling up"],
          level=["intermediate", "advanced"], summary="A limit that fills up."),
    entry("old-tray", represents=["limit"], status="deprecated"),
    entry("queue", represents=["queue"], aliases=["job queue"], known_as=["SQS"],
          not_for=["a database (use database)"], summary="Jobs wait in line for a worker."),
    entry("background-worker", represents=["worker"], suits=["pulling jobs"], summary="Takes jobs and runs them."),
    entry("call-and-reply", "connection", represents=["call"], carries=["request"]),
    entry("copy", "connection", represents=["copy"]),
    entry("request", "packet", represents=["request"], carried_by=["call-and-reply"]),
]


def fresh():
    return json.loads(json.dumps(KIT))


def test_filters_by_level_look_status_and_state():
    r = rank.Ranker(fresh())
    assert [h["id"] for h in r.rank("a limit that is filling up", level="intermediate")] == ["token-budget"]
    assert r.rank("a limit that is filling up", level="beginner") == []       # level, and deprecated is out
    assert r.rank("a limit that is filling up", look="coral") == []            # the kit has only player
    assert [h["id"] for h in r.rank("a store", states=["error"])] == ["database"]
    assert r.rank("a limit", states=["error"]) == []


def test_same_request_same_answer_and_hits_carry_the_choice_fields():
    a = rank.rank("a database store", entries=fresh())
    assert a == rank.rank("a database store", entries=fresh())
    # Scores are IDF-weighted now, not the old 3 x represents + suits count, so no fixed number.
    assert a[0]["id"] == "database" and a[0]["score"] > 0
    for f in ("id", "name", "score", "represents", "summary", "aliases", "not_for", "confused_with"):
        assert f in a[0]


def test_not_for_is_not_a_ranking_signal():
    # 'database' appears only in the queue's not_for; the queue must not score from it.
    assert [h["id"] for h in rank.rank("database", entries=fresh())] == ["database"]


def test_whole_phrase_and_product_name_win():
    got = rank.rank("a job queue that a worker reads", entries=fresh())
    assert got[0]["id"] == "queue"
    assert rank.rank("an SQS thing", entries=fresh())[0]["id"] == "queue"
    assert rank.rank("the usage limit", entries=fresh())[0]["id"] == "token-budget"


def test_connections_and_packets_are_listed_whole():
    assert [c["id"] for c in rank.list_kind(fresh(), "connection")] == ["call-and-reply", "copy"]
    assert [c["id"] for c in rank.list_kind(fresh(), "packet")] == ["request"]
    assert rank.list_kind(fresh(), "connection")[0]["carries"] == ["request"]


def test_additions_merge_without_duplicates(tmp_path):
    kit = tmp_path / "kit"
    kit.mkdir()
    (kit / "components.json").write_text(json.dumps(KIT), encoding="utf-8")
    add = tmp_path / "add.json"
    add.write_text(json.dumps({"_about": "x", "queue": {"known_as": ["sqs", "RabbitMQ"]}, "nope": {"aliases": ["z"]}}),
                   encoding="utf-8")
    q = rank.get(rank.load_kit(kit, add), "queue")
    assert q["known_as"] == ["SQS", "RabbitMQ"]                                   # 'sqs' is already there
    assert rank.get(rank.load_kit(kit, None), "queue")["known_as"] == ["SQS"]


def test_missing_kit_names_the_env_var(tmp_path, monkeypatch):
    monkeypatch.setenv("LESSON_KIT_DIR", str(tmp_path / "nowhere"))
    with pytest.raises(rank.KitError, match="LESSON_KIT_DIR"):
        rank.load_kit()


def test_kit_default_order(tmp_path, monkeypatch):
    """LESSON_KIT_DIR wins; else the kit inside the plugin (the release bundle); else a lesson-kit at or
    above the workspace; else one at or above the plugin folder (the development layout)."""
    plugin = tmp_path / "root" / "plugins" / "governed-teaching"
    monkeypatch.setattr(rank, "PLUGIN", plugin)
    monkeypatch.setattr(rank, "BUNDLED_KIT", plugin / "kit")
    monkeypatch.delenv("LESSON_KIT_DIR", raising=False)
    work = tmp_path / "work"
    work.mkdir()
    monkeypatch.chdir(work)
    for kit in (tmp_path / "root" / "lesson-kit", work / "lesson-kit", plugin / "kit"):
        kit.mkdir(parents=True)
        (kit / "components.json").write_text("[]", encoding="utf-8")
        assert rank.kit_dir() == kit
    monkeypatch.setenv("LESSON_KIT_DIR", str(tmp_path / "other"))
    assert rank.kit_dir() == tmp_path / "other"


def test_engine_default_order(tmp_path, monkeypatch):
    """The bundle's sibling plugin, the development layout and an installed copy all resolve with no
    environment variable; LESSON_ENGINE_DIR still wins."""
    import scene_to_lesson as s2l
    monkeypatch.delenv("LESSON_ENGINE_DIR", raising=False)
    monkeypatch.chdir(tmp_path)

    def engine_at(folder):
        eng = folder / s2l.ENGINE_IN_SKILL
        eng.mkdir(parents=True)
        (eng / "shapes.js").write_text("", encoding="utf-8")
        return eng

    bundle = tmp_path / "bundle" / "plugins"
    monkeypatch.setattr(s2l, "PLUGIN", bundle / "governed-teaching")
    eng = engine_at(bundle)
    assert s2l.default_engine() == eng

    dev = tmp_path / "dev"
    monkeypatch.setattr(s2l, "PLUGIN", dev / "teaching" / "plugin")
    eng = engine_at(dev)
    assert s2l.default_engine() == eng

    cache = tmp_path / "cache" / "market"
    monkeypatch.setattr(s2l, "PLUGIN", cache / "governed-teaching" / "1.0.0")
    installed = {}
    for version in ("0.9.0", "1.0.0", "1.0.0-rc1"):      # newest release first; a pre-release sorts lower
        eng = cache / "system-lessons" / version / Path(*s2l.ENGINE_IN_SKILL.parts[1:])
        eng.mkdir(parents=True)
        (eng / "shapes.js").write_text("", encoding="utf-8")
        installed[version] = eng
    assert s2l.default_engine() == installed["1.0.0"]

    monkeypatch.setenv("LESSON_ENGINE_DIR", str(tmp_path / "mine"))
    assert s2l.default_engine() == tmp_path / "mine"


def test_additions_env_var(tmp_path, monkeypatch):
    monkeypatch.setenv("LESSON_KIT_ADDITIONS", "")
    assert rank.additions_path() is None
    monkeypatch.setenv("LESSON_KIT_ADDITIONS", str(tmp_path / "a.json"))
    assert rank.additions_path() == tmp_path / "a.json"


def test_command_line(tmp_path, capsys):
    kit = tmp_path / "kit"
    kit.mkdir()
    (kit / "components.json").write_text(json.dumps(KIT), encoding="utf-8")
    assert rank.main(["a database store", "--kit", str(kit), "--look", "player", "--level", "beginner"]) == 0
    assert json.loads(capsys.readouterr().out)[0]["id"] == "database"
    assert rank.main(["--kind", "packet", "--kit", str(kit)]) == 0
    assert [p["id"] for p in json.loads(capsys.readouterr().out)] == ["request"]
    assert rank.main(["x", "--kit", str(tmp_path / "missing")]) == 2
    assert "lesson kit not found" in capsys.readouterr().err


def test_page_text_must_match_script_word_for_word():
    import gates
    script = {"steps": [{"title": "Run it", "body": ["Call `agent.run_sync()` now."],
                         "note": {"title": "Key idea", "text": "It's a conversation."}}]}
    page = "for (i = 0; i < n; i++) {} title: 'Run it', body: '<p>Call <code>agent.run_sync()</code> now.</p>', key: 'It\\'s a conversation.'"
    assert gates.page_text_mismatches(script, page) == []
    assert len(gates.page_text_mismatches(script, page.replace("now.", "later."))) == 1


def test_a_level_never_silently_hides_what_a_hit_points_to():
    """Sonnet ranked "eval" for a beginner lesson: test-suite came first and its not_for line said
    "(use evaluator)", but the level filter hid evaluator. The command line and the server now list it after
    the hits, saying why; the ranking itself (the retrieval test's contract) is unchanged."""
    kit = fresh() + [entry("test-suite", represents=["test"], summary="Tests code.",
                           not_for=["scoring model output (use evaluator)"]),
                     entry("evaluator", represents=["eval", "test", "score"], summary="Scores model output.",
                           level=["intermediate", "advanced"])]
    r = rank.Ranker(kit)
    assert [h["id"] for h in r.rank("a test", level="beginner")] == ["test-suite"]
    hits = r.rank("a test", level="beginner", outside=True)
    assert [h["id"] for h in hits] == ["test-suite", "evaluator"]
    assert "not_for line of test-suite points to it" in hits[1]["outside_level"]
    assert "outside the level" in rank.brief(hits)
    better = r.rank("eval score test", level="beginner", outside=True)
    assert better[-1]["id"] == "evaluator" and "outside_level" in better[-1]
