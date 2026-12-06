"""The cost leaks of the first full course run (harness-engineering, 2026-12-01), one test or more per fix:
kept verdicts for the scene and visual forms keyed on their inputs (never the PNG bytes), a dispute round
on flagged units only, page checks by script instead of a checker with a browser, reader results that
depend only on what the reader used, verdicts kept when a flag is conceded, `forms.py ready` before a
checker starts, and the exact cost from the token split."""
import json
import shutil
import struct
import zlib
from pathlib import Path

import pytest

import conftest
import forms
import look
import teach
import verify_stage
from test_quality import HANDOVERS, fill, make_topic


@pytest.fixture
def ws(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    topic = make_topic(tmp_path)
    lesson = topic / "courses" / "c" / "lessons" / "01-first"
    teach.write_json(lesson / "scene-plan.json", {
        "lesson": "01-first", "things": {"agent": {"what": "the agent", "component": "agent", "label": "Agent",
                                                   "reason": "it acts and loops"}},
        "steps": [{"point": f"Point {i}: the dice game.", "on_screen": ["agent"]} for i in range(1, 6)]})
    # the exact scene checks need the component kit; these tests are about what happens after they pass
    monkeypatch.setattr(forms, "script_failures", lambda name, target: [])
    return tmp_path, topic, lesson


def edit(path: Path, change) -> None:
    data = teach.read_json(path)
    change(data)
    teach.write_json(path, data)


def sent(form: str, target: Path) -> list[str]:
    run = forms.checks_dir(form, target) / "run-1" / "answer.json"
    return [u["id"] for u in teach.read_json(run)["units"]] if run.exists() else []


def answer(form: str, target: Path, run: int = 1, flags: dict | None = None) -> None:
    path = forms.checks_dir(form, target) / f"run-{run}" / "answer.json"
    data = fill(teach.read_json(path), flags or {})
    for u in data["units"]:
        if u["scope"] == "picture":
            u["seen"] = "The dice game picture shows the Agent block with its label"
    teach.write_json(path, data)


# ---------- 1 and 6. scene: verdicts kept by fingerprint, never sent again while unchanged ----------

def test_a_scene_unit_kept_by_fingerprint_is_never_sent_again(ws):
    _, _, lesson = ws
    assert forms.cmd_stage("scene", lesson, None) == 0
    assert len(sent("scene", lesson)) == 6   # five steps and the lesson
    answer("scene", lesson)
    assert forms.cmd_check("scene", lesson) == 0
    assert forms.cmd_stage("scene", lesson, None) == 0
    assert sent("scene", lesson) == []   # nothing changed: no checker
    edit(lesson / "script.json", lambda s: s["steps"][2].update(body=["The agent sends the prompts to the LLM, "
                                                                      "including the user's message. The dice game waits a moment."]))
    assert forms.cmd_stage("scene", lesson, None) == 0
    assert sent("scene", lesson) == ["step 3"]   # only the step whose words changed
    answer("scene", lesson)
    assert forms.cmd_check("scene", lesson) == 0
    for _ in range(3):   # and from then on, never again while nothing changes
        assert forms.cmd_stage("scene", lesson, None) == 0
        assert sent("scene", lesson) == []
        assert forms.cmd_check("scene", lesson) == 0
    edit(lesson / "scene-plan.json", lambda p: p["steps"][4].update(point="Point 5: the answer."))
    assert forms.cmd_stage("scene", lesson, None) == 0
    assert sent("scene", lesson) == ["step 5"]   # a plan edit of one step re-sends that step, not all


def test_a_scene_verdict_follows_the_question_words_not_the_form_version(ws, monkeypatch):
    _, _, lesson = ws
    forms.cmd_stage("scene", lesson, None)
    answer("scene", lesson)
    forms.cmd_check("scene", lesson)
    real = forms.load_forms

    def reworded():
        found = real()
        for q in found["scene"]["questions"]:
            if q["id"] == "S4":
                q["question"] += " Name the hits you compared."
        return found
    monkeypatch.setattr(forms, "load_forms", reworded)
    forms.cmd_stage("scene", lesson, None)
    assert sent("scene", lesson) == ["lesson"]   # only the unit whose question changed


# ---------- 1. a dispute round on flagged units only; 4. conceding a flag keeps the other passes ----------

def test_a_scene_flag_goes_to_two_more_checkers_with_only_that_unit(ws):
    _, _, lesson = ws
    forms.cmd_stage("scene", lesson, None)
    answer("scene", lesson, flags={"step 2": ("S3", "Point 2: the dice game.")})
    assert forms.cmd_check("scene", lesson) == 1   # DISPUTE
    assert forms.cmd_stage("scene", lesson, None, dispute=True) == 0
    folder = forms.checks_dir("scene", lesson)
    for k in (2, 3):
        assert [u["id"] for u in teach.read_json(folder / f"run-{k}" / "answer.json")["units"]] == ["step 2"]
    answer("scene", lesson, 2)                                                 # runs 2 and 3 pass it
    answer("scene", lesson, 3)
    assert forms.cmd_check("scene", lesson) == 0   # one of three: not blocking (a single run's flip)


def test_conceding_a_flag_keeps_the_runs_other_verdicts(ws):
    _, _, lesson = ws
    forms.cmd_stage("scene", lesson, None)
    answer("scene", lesson, flags={"step 2": ("S3", "Point 2: the dice game.")})
    assert forms.cmd_check("scene", lesson) == 1   # DISPUTE: the builder concedes instead
    edit(lesson / "scene-plan.json", lambda p: p["steps"][1].update(point="Point 2: the dice game, fixed."))
    assert forms.cmd_stage("scene", lesson, None) == 0
    assert sent("scene", lesson) == ["step 2"]   # the four other steps and the lesson stand


def test_conceding_a_grounding_flag_keeps_the_runs_other_verdicts(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    topic = make_topic(tmp_path)
    lesson = topic / "courses" / "c" / "lessons" / "01-first"
    forms.cmd_stage("grounding", lesson, None)
    first = sent("grounding", lesson)
    answer("grounding", lesson, flags={"2.3": ("G2", "The dice game names its model.")})
    assert forms.cmd_check("grounding", lesson) == 1   # DISPUTE
    edit(lesson / "script.json", lambda s: s["steps"][1].update(
        body=["An agent can have an optional default LLM model. The dice game names its model clearly.", HANDOVERS[1]]))
    teach.cmd_check_script(topic, lesson, conftest.PLUGIN / "story-styles")
    assert forms.cmd_stage("grounding", lesson, None) == 0
    # only the changed sentence and the step units that read step 2 (its own and step 3's pick-up)
    assert len(first) > 3 and sent("grounding", lesson) == ["2.3", "step 2", "step 3"]


# ---------- 1. visual: fingerprints of what makes the picture, never of the PNG bytes ----------

def png(path: Path, w: int, h: int, salt: int = 0) -> None:
    raw = b"".join(b"\x00" + bytes([salt % 256, 0, 0]) * w for _ in range(h))
    chunk = lambda kind, data: struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))  # noqa: E731
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def fake_look(lesson: Path, own: dict[int, str], salt: int) -> None:
    """A look.json as look.py writes it, pictures taken again (new bytes) every call."""
    (lesson / "page").mkdir(exist_ok=True)
    (lesson / "page" / "lesson.js").write_text("window.LESSON = {};\n", encoding="utf-8")
    shots = []
    for want in look.expected_shots(5):
        f = lesson / want["file"]
        png(f, 8, 8, salt)
        shots.append({**want, "sha256": forms.sha256_file(f),
                      "input_sha256": forms.sha256_json(["base", own[want["step"]], want["width"], want["height"], want["theme"]])})
    teach.write_json(lesson / "look.json", {"shots": shots, "lesson_input_sha256": "base", "dist": [],
                                            "page_checks": [{"name": "next", "passed": True}]})


def test_a_visual_verdict_survives_a_new_capture_and_only_a_changed_step_is_sent(ws):
    _, _, lesson = ws
    own = {i: f"step {i} card" for i in range(1, 6)}
    fake_look(lesson, own, salt=1)
    assert forms.cmd_stage("visual", lesson, None) == 0
    assert len(sent("visual", lesson)) == 21   # 20 pictures and the lesson (V9)
    answer("visual", lesson)
    assert forms.cmd_check("visual", lesson) == 0
    fake_look(lesson, own, salt=2)   # the same page pictured again: every PNG differs
    assert forms.result_status("visual", lesson)[0]   # still current: the inputs did not move
    assert forms.cmd_stage("visual", lesson, None) == 0
    assert sent("visual", lesson) == []
    own[3] = "step 3 card, one sentence changed"
    fake_look(lesson, own, salt=3)
    assert forms.cmd_stage("visual", lesson, None) == 0
    assert sorted(sent("visual", lesson)) == sorted(f"pictures/{d}/step-03{'-dark' if 'dark' in d else ''}.png"
                                                    for d in ("1440x900-light", "1440x900-dark", "1280x720-light", "1280x720-dark"))
    run = forms.checks_dir("visual", lesson) / "run-1"
    assert sorted(p.name for p in (run / "pictures").rglob("*.png")) == ["step-03-dark.png"] * 2 + ["step-03.png"] * 2
    assert not (run / "samples").exists() and not (run / "controls.txt").exists()   # V9 is not asked again


def test_a_visual_stage_waits_for_the_page_checks(ws):
    _, _, lesson = ws
    fake_look(lesson, {i: "x" for i in range(1, 6)}, salt=1)
    edit(lesson / "look.json", lambda r: r.update(page_checks=[{"name": "replay", "passed": False,
                                                                 "detail": "nothing in the diagram was drawn again"}]))
    assert forms.page_check_failures(lesson) == ["page check replay: nothing in the diagram was drawn again"]
    edit(lesson / "look.json", lambda r: r.pop("page_checks"))
    assert "run look.py again" in forms.page_check_failures(lesson)[0]


# ---------- 2. the page checks run by script, in a headless browser ----------

def browser():
    import importlib.util
    import scene_to_lesson
    eng = scene_to_lesson.default_engine().parent.parent / "scripts" / "snapshot.py"
    if not eng.exists() or not shutil.which("node"):
        return None
    spec = importlib.util.spec_from_file_location("snap", eng)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.find_browser()


@pytest.mark.skipif(browser() is None, reason="no engine, node or browser")
def test_the_page_checks_click_every_control_and_try_phone_width():
    import subprocess
    page = conftest.PLUGIN / "samples" / "walkthrough" / "page" / "page.html"
    r = subprocess.run(["node", str(conftest.SCRIPTS / "page_checks.mjs"), browser(), str(page)],
                       capture_output=True, text=True, encoding="utf-8", timeout=240)
    found = json.loads(r.stdout.strip().splitlines()[-1])
    assert found["error"] is None
    names = {c["name"]: c for c in found["checks"]}
    assert set(names) == {"next", "back", "replay", "play all", "theme toggle", "no sideways scroll at 375 px",
                          "every part reachable at 1280x720", "every part reachable at 375 px",
                          "labels readable at 1280x720"}
    assert all(c["passed"] for c in found["checks"]), found["checks"]
    assert "smallest text" in names["labels readable at 1280x720"]["detail"]


@pytest.mark.skipif(browser() is None, reason="no engine, node or browser")
def test_small_diagram_text_fails_the_label_check(tmp_path):
    """Parts spread far apart shrink every word; under 9 px at 1280x720 the page check fails."""
    import subprocess
    html = (conftest.PLUGIN / "samples" / "walkthrough" / "page" / "page.html").read_text(encoding="utf-8")
    page = tmp_path / "page.html"
    page.write_text(html.replace("</head>", "<style>#scene text { font-size: 5px !important; }</style></head>"),
                    encoding="utf-8")
    r = subprocess.run(["node", str(conftest.SCRIPTS / "page_checks.mjs"), browser(), str(page)],
                       capture_output=True, text=True, encoding="utf-8", timeout=240)
    names = {c["name"]: c for c in json.loads(r.stdout.strip().splitlines()[-1])["checks"]}
    check = names["labels readable at 1280x720"]
    assert not check["passed"] and "text under 9 px" in check["detail"] and "step 1" in check["detail"]
    assert "the text itself is drawn small" in check["detail"]          # not a spread problem


@pytest.mark.skipif(browser() is None, reason="no engine, node or browser")
def test_a_wide_spread_says_which_axis_and_how_far_to_bring_it_in(tmp_path):
    """Sonnet learned by trial that the text shrinks with the spread of x - y; the message says so."""
    import subprocess
    html = (conftest.PLUGIN / "samples" / "walkthrough" / "page" / "page.html").read_text(encoding="utf-8")
    stretch = ("<script>(() => { let v; Object.defineProperty(window, 'LESSON', { configurable: true, get: () => v,"
               " set: (x) => { for (const n of Object.values(x.nodes || {})) n.x *= 3; v = x; } }); })();</script>")
    page = tmp_path / "page.html"
    page.write_text(html.replace("</head>", stretch + "</head>", 1), encoding="utf-8")
    r = subprocess.run(["node", str(conftest.SCRIPTS / "page_checks.mjs"), browser(), str(page)],
                       capture_output=True, text=True, encoding="utf-8", timeout=240)
    names = {c["name"]: c for c in json.loads(r.stdout.strip().splitlines()[-1])["checks"]}
    detail = names["labels readable at 1280x720"]["detail"]
    assert not names["labels readable at 1280x720"]["passed"]
    assert "left to right on screen, which is x - y" in detail and "bring that spread to" in detail


@pytest.mark.skipif(browser() is None, reason="no engine, node or browser")
def test_a_lesson_without_packets_passes_replay_hidden_by_the_engine(tmp_path):
    """The engine hides Replay when no step moves a packet; that is not a broken control."""
    import subprocess
    html = (conftest.PLUGIN / "samples" / "walkthrough" / "page" / "page.html").read_text(encoding="utf-8")
    hide = "<script>document.addEventListener('DOMContentLoaded', () => { document.querySelector('#replay').hidden = true; });</script>"
    page = tmp_path / "page.html"
    page.write_text(html.replace("</body>", hide + "</body>"), encoding="utf-8")
    r = subprocess.run(["node", str(conftest.SCRIPTS / "page_checks.mjs"), browser(), str(page)],
                       capture_output=True, text=True, encoding="utf-8", timeout=240)
    names = {c["name"]: c for c in json.loads(r.stdout.strip().splitlines()[-1])["checks"]}
    assert names["replay"]["passed"] and "hides Replay" in names["replay"]["detail"]


# ---------- 3. a reader result depends on its lesson and the earlier terms it uses ----------

def two_lessons(topic: Path) -> tuple[Path, Path]:
    import packs
    course = topic / "courses" / "c"
    first = course / "lessons" / "01-first"
    edit(first / "script.json", lambda s: s.update(terms=[{"term": "dice game", "step": 1}]))
    second = course / "lessons" / "02-second"
    shutil.copytree(first, second)
    edit(second / "script.json", lambda s: s.update(id="02-second", title="Second", terms=[],
                                                    assumed_terms=["dice game"],
                                                    prerequisite="You have read the first lesson: dice game."))
    edit(course / "course.json", lambda c: c.update(lessons=["01-first", "02-second"]))
    packs.build(topic, [first, second])
    return first, second


def test_a_reader_folder_holds_its_lesson_and_the_earlier_terms_it_uses(ws):
    _, topic, _ = ws
    first, second = two_lessons(topic)
    forms.cmd_stage("reader", second, None)
    run = forms.checks_dir("reader", second) / "run-1"
    assert sorted(p.name for p in (run / "lessons").iterdir()) == ["2-02-second.txt"]
    earlier = (run / "earlier.txt").read_text(encoding="utf-8")
    assert '"dice game" (lesson 1, step 1): A player has made a guess in the dice game.' in earlier
    assert "Before you start: You can read Python." in earlier   # the reader's level, from lesson 1


def test_an_edit_elsewhere_in_an_earlier_lesson_leaves_a_reader_result_current(ws):
    import packs
    _, topic, _ = ws
    first, second = two_lessons(topic)
    forms.cmd_stage("reader", second, None)
    stage = teach.read_json(forms.checks_dir("reader", second) / "stage.json")
    edit(first / "script.json", lambda s: s["steps"][4].update(body=["The dice game shows the answer at last."]))
    packs.build(topic, [first, second])
    assert forms.moved_inputs("reader", second, stage) == []   # lesson 1 changed, but not what lesson 2 uses
    edit(first / "script.json", lambda s: s["steps"][0].update(body=["A player has guessed in the dice game."]))
    packs.build(topic, [first, second])
    assert forms.moved_inputs("reader", second, stage) == ["earlier terms"]   # the term's explanation changed


def test_a_reader_round_staged_before_the_new_scheme_is_judged_as_then(ws):
    _, topic, _ = ws
    first, second = two_lessons(topic)
    forms.cmd_stage("reader", second, None)
    folder = forms.checks_dir("reader", second)
    stage = teach.read_json(folder / "stage.json")
    stage.pop("scheme")
    stage["inputs"] = forms.legacy_reader_prints(second)
    assert forms.moved_inputs("reader", second, stage) == []


# ---------- 5. ready: inputs edited between staging and the checker's start ----------

def test_ready_fails_fast_when_an_input_changed_after_staging(ws, capsys):
    _, _, lesson = ws
    forms.cmd_stage("scene", lesson, None)
    assert forms.cmd_ready("scene", lesson) == 0
    assert "OK" in capsys.readouterr().out
    edit(lesson / "scene-plan.json", lambda p: p["steps"][0].update(point="Point 1: changed."))
    assert forms.cmd_ready("scene", lesson) == 1
    assert "NOT READY" in capsys.readouterr().out


def test_ready_fails_when_a_run_folder_was_touched(ws, capsys):
    _, _, lesson = ws
    forms.cmd_stage("scene", lesson, None)
    (forms.checks_dir("scene", lesson) / "run-1" / "notes.md").write_text("hint", encoding="utf-8")
    assert forms.cmd_ready("scene", lesson) == 1
    assert "run-1/notes.md changed since staging" in capsys.readouterr().out


# ---------- the staged form: a checklist edit never breaks a round that is out ----------

def test_a_round_is_checked_with_the_form_it_was_staged_with(ws, monkeypatch):
    _, _, lesson = ws
    forms.cmd_stage("scene", lesson, None)
    answer("scene", lesson)
    real = forms.load_forms

    def without_s4():
        found = real()
        found["scene"]["questions"] = [q for q in found["scene"]["questions"] if q["id"] != "S4"]
        return found
    monkeypatch.setattr(forms, "load_forms", without_s4)
    assert forms.cmd_check("scene", lesson) == 0   # S4 is still a question of the staged round


def test_a_result_stands_when_the_form_only_drops_questions(ws, monkeypatch):
    _, _, lesson = ws
    forms.cmd_stage("scene", lesson, None)
    answer("scene", lesson)
    assert forms.cmd_check("scene", lesson) == 0
    real = forms.load_forms

    def newer(drop=(), reword=()):
        def load():
            found = real()
            found["scene"]["version"] += 1
            found["scene"]["questions"] = [q for q in found["scene"]["questions"] if q["id"] not in drop]
            for q in found["scene"]["questions"]:
                if q["id"] in reword:
                    q["question"] += " Say which."
            return found
        return load
    monkeypatch.setattr(forms, "load_forms", newer(drop=("S2",)))
    assert forms.result_status("scene", lesson)[0]   # S2 dropped, the rest asked in the same words
    monkeypatch.setattr(forms, "load_forms", newer(reword=("S1",)))
    ok, why, _ = forms.result_status("scene", lesson)
    assert not ok and "version" in why


def test_only_a_changed_steps_card_moves_its_picture_print(tmp_path, monkeypatch):
    page = tmp_path / "page"
    (page / "engine").mkdir(parents=True)
    (page / "engine" / "player.js").write_text("// engine", encoding="utf-8")
    eng = tmp_path / "eng"
    eng.mkdir()
    lesson = {"title": "T", "nodes": {"a": {"kind": "agent"}},
              "steps": [{"title": f"S{i}", "add": ["a"] if i == 1 else [], "body": f"<p>Body {i}</p>"} for i in (1, 2, 3)]}
    monkeypatch.setattr(look, "lesson_data", lambda p: json.loads(json.dumps(lesson)))
    base, own = look.input_prints(tmp_path, page, eng)
    lesson["steps"][1]["body"] = "<p>Body 2, changed.</p>"
    base2, own2 = look.input_prints(tmp_path, page, eng)
    assert base2 == base and own2[1] == own[1] and own2[3] == own[3] and own2[2] != own[2]
    lesson["steps"][1]["add"] = ["a"]   # a change that can move the layout moves every picture
    assert look.input_prints(tmp_path, page, eng)[0] != base
    (page / "engine" / "player.js").write_text("// engine, new button", encoding="utf-8")
    lesson["steps"][1]["add"] = []
    assert look.input_prints(tmp_path, page, eng)[0] != base   # so does an engine change


# ---------- 7. exact cost from the token split; a range without it ----------

def test_prices_come_from_the_rules_table():
    table = forms.prices()
    assert table["sonnet"] == {"input": 2.0, "output": 10.0, "cache_read": 0.1, "cache_write": 2.5}
    assert table["opus"]["input"] == 4.0 and table["opus"]["output"] == 20.0 and table["opus"]["cache_read"] == 0.2


def test_cost_is_exact_with_the_split_and_a_range_without(ws, capsys):
    _, _, lesson = ws
    forms.cmd_stage("scene", lesson, None)
    forms.cmd_tokens("scene", lesson, 1, None, False, {"input": 10_000, "output": 5_000, "cache_read": 60_000,
                                                       "cache_write": None}, "sonnet")
    t = teach.read_json(forms.cost_path("scene", lesson))["forms"]["scene"]["totals"]
    assert t["tokens"] == 75_000 and t["split_known_for"] == "1 of 1 turns"
    assert t["dollars_low"] == t["dollars_high"] == pytest.approx(0.02 + 0.05 + 0.006)
    line = verify_stage.cost_line("plan-scenes", lesson)
    assert "$0.08 exact" in line
    forms.cmd_tokens("scene", lesson, 1, 2_000, True)   # a repair with only its total
    t = teach.read_json(forms.cost_path("scene", lesson))["forms"]["scene"]["totals"]
    assert t["dollars_low"] == pytest.approx(0.076 + 0.004) and t["dollars_high"] == pytest.approx(0.076 + 0.0072)
    line = verify_stage.cost_line("plan-scenes", lesson)
    assert "$0.08 to $0.08 at list prices (split unknown for some runs" in line
