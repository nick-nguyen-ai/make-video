"""Beats: a step's changes timed to the sentences of its card (plan/12-voice-synced-motion.md).

The scene plan's beats and how scene_to_lesson writes or refuses them; the calm rules of rules.py; the
voice's sentence times and their check; the scene form's beat question; look.py's beat pictures and its
"beats follow the voice" check; and the engine's own beat helpers, run in Node.js. The plan and script
are the walkthrough sample's (plugin/samples/walkthrough), so these run in an installed copy too."""
import copy
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

import conftest  # noqa: F401  (puts the scripts on the path)
from conftest import PLUGIN, WORKSPACE

import forms
import look
import page_voice
import rules
import scene_to_lesson as s2l

SAMPLE = PLUGIN / "samples" / "walkthrough"
ENGINE = next((p for p in [WORKSPACE.parent / s2l.ENGINE_IN_SKILL, *s2l.engine_places()] if (p / "shapes.js").exists()), None)
needs_engine = pytest.mark.skipif(ENGINE is None or not (ENGINE / "kit.js").exists(), reason="needs the system-lessons engine")
needs_node = pytest.mark.skipif(not shutil.which("node"), reason="needs Node.js")
if ENGINE is not None:
    os.environ.setdefault("LESSON_ENGINE_DIR", str(ENGINE))


def sample():
    script = json.loads((SAMPLE / "script.json").read_text(encoding="utf-8"))
    plan = json.loads((SAMPLE / "scene-plan.json").read_text(encoding="utf-8"))
    return script, plan


def build(script, plan):
    return s2l.build(script, plan)


def manifest(script, times):
    """A voice manifest for the script whose body sentence n of step i starts at times[i][n - 1]."""
    steps = []
    for i, st in enumerate(script["steps"], 1):
        card = page_voice.spoken_text(page_voice.spoken_parts(st))
        said = [{"part": "title", "text": st["title"], "start": 0.0, "end": 1.0}]
        for n, (x, t) in enumerate(zip(page_voice.body_sentences(st), times.get(i, [])), 1):
            said.append({"part": "body", "n": n, "text": x, "start": t, "end": t + 0.5})
        steps.append({"step": i, "text": card, "sentences": said, "duration": 40.0})
    return {"steps": steps}


def spaced(script, gap=3.0):
    return {i: [1.5 + gap * k for k in range(len(page_voice.body_sentences(st)))] for i, st in enumerate(script["steps"], 1)}


# ---------- the scene plan's beats, through scene_to_lesson ----------

@needs_engine
def test_the_sample_beats_reach_the_page():
    script, plan = sample()
    lesson = build(script, plan)
    assert lesson["steps"][4]["beats"] == [{"sentence": 1, "action": "send", "flow": 0},
                                          {"sentence": 2, "action": "send", "flow": 1},
                                          {"sentence": 3, "action": "reveal", "node": "messages"}]
    assert lesson["steps"][0]["beats"][2] == {"sentence": 3, "action": "note", "note": 0}


@needs_engine
@pytest.mark.parametrize("beat, problem", [
    ({"sentence": 9, "action": "focus", "target": "program"}, "sentence 9 does not exist"),
    ({"sentence": 0, "action": "focus", "target": "program"}, "sentence 0 does not exist"),
    ({"sentence": 1, "action": "focus", "target": "database"}, "not a thing of the scene plan"),
    ({"sentence": 1, "action": "focus", "target": "agent"}, "not on screen in this step"),
    ({"sentence": 1, "action": "glow", "target": "program"}, "not one of focus, reveal"),
    ({"sentence": 1, "action": "note", "target": "program", "label": "has an answer"}, "no note on"),
    ({"sentence": 1, "action": "send", "target": "program>model"}, "no packet program -> model"),
    ({"sentence": 1, "action": "state", "target": "model"}, "no status, count or total"),
    ({"sentence": 1, "action": "focus", "target": "program", "label": "a brand new idea"}, "not words of the script"),
])
def test_a_bad_beat_is_refused(beat, problem):
    script, plan = sample()
    plan["steps"][0]["beats"] = [beat]
    with pytest.raises(s2l.PlanError, match=problem):
        build(script, plan)


@needs_engine
def test_reveal_needs_a_part_the_step_adds_and_focus_a_lit_part():
    script, plan = sample()
    plan["steps"][3]["beats"] = [{"sentence": 1, "action": "reveal", "target": "model"}]
    with pytest.raises(s2l.PlanError, match="does not add"):
        build(script, plan)
    script, plan = sample()
    plan["steps"][3]["beats"] = [{"sentence": 1, "action": "focus", "target": "agent"}]
    with pytest.raises(s2l.PlanError, match="does not light"):
        build(script, plan)


@needs_engine
def test_a_label_is_never_its_own_source():
    """A beat label passes only when the words are elsewhere in the script or the plan."""
    script, plan = sample()
    plan["steps"][0]["beats"][0]["label"] = "Dice game"   # the thing's label: in the plan
    build(script, plan)
    plan["steps"][0]["beats"][0]["label"] = "a never seen phrase"
    with pytest.raises(s2l.PlanError, match="not words of the script or the scene plan"):
        build(script, plan)


@needs_engine
def test_beats_go_in_sentence_order_and_hold_one_thing_once():
    script, plan = sample()
    plan["steps"][0]["beats"] = [{"sentence": 2, "action": "reveal", "target": "model"},
                                 {"sentence": 1, "action": "focus", "target": "program"}]
    with pytest.raises(s2l.PlanError, match="order of their sentences"):
        build(script, plan)
    script, plan = sample()
    plan["steps"][0]["beats"] = [{"sentence": 1, "action": "focus", "target": "program"},
                                 {"sentence": 2, "action": "state", "target": "program"}]
    with pytest.raises(s2l.PlanError, match="already holds back"):
        build(script, plan)


@needs_engine
def test_a_plan_without_beats_writes_none():
    script, plan = sample()
    for sp in plan["steps"]:
        sp.pop("beats", None)
    assert all("beats" not in s for s in build(script, plan)["steps"])


# ---------- the calm rules ----------

@needs_engine
def test_the_sample_passes_the_calm_rules():
    script, plan = sample()
    assert rules.beat_rules(plan, script, manifest(script, spaced(script))) == []


def test_a_plan_without_beats_has_no_calm_rules():
    script, plan = sample()
    for sp in plan["steps"]:
        sp.pop("beats", None)
    assert rules.beat_rules(plan, script, None) == []


@needs_engine
def test_one_beat_a_sentence():
    script, plan = sample()
    plan["steps"][0]["beats"][1]["sentence"] = 1
    found = rules.beat_rules(plan, script, manifest(script, spaced(script)))
    assert any("more than one beat on sentence(s) [1]" in p for p in found)


@needs_engine
def test_at_most_four_beats_a_step():
    script, plan = sample()
    plan["steps"][4]["beats"] = plan["steps"][4]["beats"] + [{"sentence": 3, "action": "note", "target": "messages"}] * 2
    found = rules.beat_rules(plan, script, manifest(script, spaced(script)))
    assert any("5 beats; at most 4" in p for p in found)


@needs_engine
def test_beats_closer_than_two_and_a_half_seconds_fail():
    script, plan = sample()
    times = spaced(script)
    times[1] = [1.5, 3.0, 9.0]   # step 1's sentences 1 and 2 begin 1.5 s apart
    found = rules.beat_rules(plan, script, manifest(script, times))
    assert any("step 1: the beats on sentences 1 and 2 are 1.5 s apart (voice)" in p for p in found)


@needs_engine
def test_spacing_falls_back_to_reading_pace_without_a_voice():
    script, plan = sample()
    found = rules.beat_rules(plan, script, None)
    assert all("(reading pace)" in p for p in found if "apart" in p)


@needs_engine
def test_a_voice_made_from_other_words_is_not_used():
    script, plan = sample()
    data = manifest(script, {i: [0.1] * 5 for i in range(1, 9)})
    data["steps"][0]["text"] = "Some other words."
    found = rules.beat_rules(plan, script, data)
    assert not any(p.startswith("step 1:") and "(voice)" in p for p in found)


@needs_engine
def test_every_step_moves_after_its_first_second_unless_still():
    script, plan = sample()
    plan["steps"][2].pop("beats")
    found = rules.beat_rules(plan, script, manifest(script, spaced(script)))
    assert any(p.startswith("step 3: no beat after its first second") for p in found)
    plan["steps"][2]["still"] = True
    assert rules.beat_rules(plan, script, manifest(script, spaced(script))) == []
    plan["steps"][5].pop("beats")
    plan["steps"][5]["still"] = True
    assert any("at most 1 still step" in p for p in rules.beat_rules(plan, script, manifest(script, spaced(script))))


@needs_engine
def test_beats_all_in_the_first_second_fail():
    script, plan = sample()
    times = spaced(script)
    times[3] = [0.4, 4.0, 8.0, 12.0]
    found = rules.beat_rules(plan, script, manifest(script, times))
    assert any(p.startswith("step 3: every beat lands in the first second") for p in found)


@needs_engine
def test_no_beat_on_a_bridge():
    script, plan = sample()
    data = manifest(script, spaced(script))
    data["steps"][0]["sentences"][1]["bridge"] = True
    found = rules.beat_rules(plan, script, data)
    assert any("a beat on a bridge line" in p for p in found)


# ---------- the voice's sentence times ----------

def test_spoken_pieces_number_the_body_sentences_and_keep_bridges_apart():
    step = {"title": "Run the agent", "body": ["Now `agent.run_sync()` runs. It returns.", "The run ends."]}
    pieces = page_voice.spoken_pieces(step, {"before": "We just saw the model.", "after": "Next, the end."})
    assert [(x["part"], x.get("n"), x.get("bridge", False)) for x in pieces] == [
        ("before", None, True), ("title", None, False), ("body", 1, False), ("body", 2, False),
        ("body", 3, False), ("after", None, True)]
    assert pieces[2]["text"] == "Now agent.run_sync() runs." and pieces[3]["gap"] == page_voice.SENTENCE_GAP
    assert pieces[4]["gap"] == page_voice.GAP and page_voice.body_sentences(step)[2] == "The run ends."


def good_entry():
    return {"text": "Run the agent. It runs. It ends.", "duration": 5.0, "sentences": [
        {"part": "title", "text": "Run the agent", "start": 0.0, "end": 1.0},
        {"part": "body", "n": 1, "text": "It runs.", "start": 1.35, "end": 2.4},
        {"part": "body", "n": 2, "text": "It ends.", "start": 2.6, "end": 4.9}]}


def test_good_sentence_times_pass_and_an_old_voice_needs_none():
    assert page_voice.sentence_problems(good_entry()) == []
    old = good_entry()
    del old["sentences"]
    assert page_voice.sentence_problems(old) == []


@pytest.mark.parametrize("change, problem", [
    (lambda e: e["sentences"][1].update(text="It walks."), "do not say the step's text"),
    (lambda e: e["sentences"][2].update(start=1.0), "has times"),
    (lambda e: e["sentences"][2].update(end=9.0), "after the sound"),
    (lambda e: e["sentences"][2].update(n=3), "not numbered 1, 2, 3"),
    (lambda e: e["sentences"][0].update(part="before"), "not marked as a bridge"),
])
def test_bad_sentence_times_are_caught(change, problem):
    entry = good_entry()
    change(entry)
    assert any(problem in p for p in page_voice.sentence_problems(entry))


def test_the_voice_key_changes_with_the_timing():
    """A voice made before sentence times is made again (its key named no timing)."""
    assert page_voice.TIMING == "sentences-1"


# ---------- the scene form ----------

def test_the_beat_question_is_asked_only_of_steps_with_beats():
    form = forms.get_form("scene")
    s5 = next(q for q in form["questions"] if q["id"] == "S5")
    assert s5["severity"] == "blocking" and s5["scope"] == "step"
    units = forms.make_units(form, [{"id": "step 1", "scope": "step", "has": {"beats": True}},
                                    {"id": "step 2", "scope": "step", "has": {"beats": False}}])
    assert "S5" in units[0]["answers"] and "S5" not in units[1]["answers"]
    assert "has" not in units[0]


def test_each_beat_is_shown_beside_its_sentence():
    script, plan = sample()
    lines = forms.beat_lines(plan["steps"][4]["beats"], script["steps"][4])
    assert lines[1] == ('sentence 2: "The agent sends the prompts to the LLM, including the user\'s message." '
                        '-> send agent>model "prompts + user message"')


# ---------- look.py: beat pictures and the sync check ----------

def test_beat_pictures_are_added_and_the_step_pictures_stay():
    plain = look.expected_shots(8)
    with_beats = look.expected_shots(8, {1: 3, 7: 1})
    assert with_beats[:len(plain)] == plain
    added = [s["file"] for s in with_beats[len(plain):]]
    assert added == ["look/beats-1280x720-light/step-01-beat-0.png", "look/beats-1280x720-light/step-01-beat-1.png",
                     "look/beats-1280x720-light/step-01-beat-2.png", "look/beats-1280x720-light/step-07-beat-0.png"]


def test_sync_check_passes_within_tolerance_and_fails_past_it():
    ok = {"voice": True, "beats": [{"step": 1, "beat": 1, "offset": 0.04}, {"step": 2, "beat": 1, "offset": -0.29}]}
    assert look.sync_check(ok, None)["passed"]
    late = {"voice": True, "beats": [{"step": 1, "beat": 1, "offset": 0.31}]}
    assert not look.sync_check(late, None)["passed"]
    never = {"voice": True, "beats": [{"step": 3, "beat": 2, "offset": None}]}
    assert "never landed" in look.sync_check(never, None)["detail"]
    assert not look.sync_check(None, "no built page")["passed"]
    assert look.sync_check({"voice": False, "beats": []}, None)["passed"]


# ---------- the engine's helpers ----------

ENGINE_JS = r"""
const fs = require('fs');
global.window = { matchMedia: () => ({ matches: false }) };
new Function('window', 'document', fs.readFileSync(process.argv[1] + '/shapes.js', 'utf8'))(window, {});
const NS = window.Lessons, input = JSON.parse(fs.readFileSync(0, 'utf8'));
const hold = NS.beatHold(input.beats, 1);
process.stdout.write(JSON.stringify({
  sentences: input.steps.map((s) => NS.bodySentences(s.body)),
  read: input.steps.map((s) => NS.readTimes(s)),
  hold: { nodes: [...hold.nodes], status: [...hold.status], notes: [...hold.notes], flows: [...hold.flows] },
}));
"""


@needs_engine
@needs_node
def test_the_engine_splits_and_times_sentences_as_the_scripts_do():
    script, plan = sample()
    lesson = build(script, plan)
    steps = [{"title": s["title"], "body": s["body"], "beats": s.get("beats", [])} for s in lesson["steps"]]
    beats = [{"action": "reveal", "node": "a"}, {"action": "focus", "node": "b"}, {"action": "note", "note": 0},
             {"action": "send", "flow": 2}]
    r = subprocess.run(["node", "-e", ENGINE_JS, str(ENGINE)], input=json.dumps({"steps": steps, "beats": beats}),
                       capture_output=True, text=True, encoding="utf-8", check=True)
    got = json.loads(r.stdout)
    # the engine keeps the code marks (`name`) it split by; the voice drops them before speaking
    assert [[x.replace("`", "") for x in s] for s in got["sentences"]] == [page_voice.body_sentences(st) for st in script["steps"]]
    for i, (st, sp) in enumerate(zip(script["steps"], plan["steps"])):
        want, _ = rules.beat_times(st, sp.get("beats", []), None)
        assert [t / 1000 for t in got["read"][i]] == pytest.approx(want)
    assert got["hold"] == {"nodes": [], "status": ["b"], "notes": [0], "flows": [2]}



@needs_engine
@needs_node
def test_the_engine_check_refuses_a_beat_on_a_missing_sentence(tmp_path):
    import importlib.util
    spec = importlib.util.spec_from_file_location("engine_build", ENGINE.parent.parent / "scripts" / "build.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    script, plan = sample()
    lesson = build(script, plan)
    bad = copy.deepcopy(lesson)
    bad["steps"][0]["beats"] = [{"sentence": 7, "action": "focus", "node": "program"}]
    for name, data in (("good", lesson), ("bad", bad)):
        (tmp_path / f"{name}.js").write_text(s2l.render(data, "test"), encoding="utf-8")
    run = lambda name: subprocess.run(["node", "-e", mod.CHECK_JS, str(tmp_path / f"{name}.js"), str(ENGINE)],  # noqa: E731
                                      capture_output=True, text=True, encoding="utf-8")
    assert run("good").returncode == 0
    r = run("bad")
    assert r.returncode == 1 and "sentence 7 is not one of the card's 4 body sentences" in r.stdout   # with its hand-over question


FILM_JS = r"""
const fs = require('fs');
global.window = { matchMedia: () => ({ matches: false }) };
new Function('window', 'document', fs.readFileSync(process.argv[1] + '/shapes.js', 'utf8'))(window, {});
const input = JSON.parse(fs.readFileSync(0, 'utf8'));
Object.assign(window, input);
try {
  new Function('window', 'globalThis', fs.readFileSync(process.argv[2], 'utf8'))(window, window);
  const s = window.PLAN.steps[0];
  process.stdout.write(JSON.stringify({ enter: s.enter, notes: s.notes.map((n) => n.at), flows: s.flows.map((f) => f.t0),
                                        status: s.status.map((x) => [x.at, x.map]), cues: s.scene.cues.map((c) => c.start) }));
} catch (e) { process.stdout.write(JSON.stringify({ error: String(e.message) })); }
"""


@needs_engine
@needs_node
def test_the_video_plays_the_lesson_beats_at_their_sentences():
    """The video template's schedule.js times a step's beats from its narration phrases (body sentence n is
    phrase n - 1), with the engine's own beatHold: the opening picture, then each held thing on its phrase."""
    schedule = ENGINE.parent.parent / "video" / "template" / "assets" / "schedule.js"
    body = "<p>The program starts. Then it calls the model. The model replies.</p>"
    step = {"title": "One", "body": body, "add": ["program", "model"], "status": {"program": "active", "model": "ok"},
            "notes": [{"node": "program", "text": "starts"}, {"node": "model", "text": "replies"}],
            "flows": [{"from": "program", "to": "model", "label": "call", "dur": 1000}],
            "beats": [{"sentence": 2, "action": "reveal", "node": "model"}, {"sentence": 3, "action": "send", "flow": 0}]}
    phrases = ["The program starts.", "Then it calls the model.", "The model replies."]
    vo = {"s01": {"file": "x.wav", "duration": 9.0,
                  "cues": [{"text": t, "start": 3.0 * k, "end": 3.0 * k + 2.5} for k, t in enumerate(phrases)]}}

    def film(lesson_step, beats_entry=None, cues=None):
        v = copy.deepcopy(vo)
        if cues:
            v["s01"]["cues"] = cues
        r = subprocess.run(["node", "-e", FILM_JS, str(ENGINE), str(schedule)], capture_output=True, text=True, encoding="utf-8",
                           input=json.dumps({"VO": v, "LESSON": {"steps": [lesson_step]}, "BEATS": [beats_entry or {}]}), check=True)
        return json.loads(r.stdout)

    got = film(step)
    lead = got["cues"][0]
    assert got["enter"] == {"program": 0, "model": got["cues"][1]}             # the program opens the step
    assert got["notes"] == [0, got["cues"][1]]                                 # a note on a revealed part lands with it
    assert got["flows"] == [got["cues"][2]]                                    # the sent packet leaves on its phrase
    assert got["status"] == [[0, {"program": "active", "model": "ok"}]]        # no beat holds a status here
    assert lead > 0
    focus = dict(step, beats=[{"sentence": 2, "action": "focus", "node": "program"}])
    assert film(focus)["status"] == [[0, {"model": "ok"}], [got["cues"][1], {"model": "ok", "program": "active"}]]
    # the narration must be the card's sentences, one phrase each; and beats.js may not time the step too
    assert "word for word" in film(step, cues=[{"text": "Something else.", "start": 0, "end": 1}])["error"]
    assert "remove \"enter\"" in film(step, {"enter": {"model": {"cue": 0}}})["error"]


def test_a_result_from_before_the_beat_question_stands_for_a_lesson_without_beats(tmp_path, monkeypatch):
    """The scene form's S5 was added (version 4). A result checked with version 3 still stands for a
    lesson whose steps have no beats, and is stale for one that has beats."""
    form = forms.get_form("scene")
    then = dict(form, questions=[q for q in form["questions"] if q["id"] != "S5"])
    (tmp_path / "run-1").mkdir()
    (tmp_path / "run-1" / "form.md").write_text("old form", encoding="utf-8")
    monkeypatch.setattr(forms, "staged_form", lambda name, folder, stage: then)
    no_beats = [{"id": "step 1", "scope": "step", "has": {"beats": False}}, {"id": "lesson", "scope": "once"}]
    with_beats = [{"id": "step 1", "scope": "step", "has": {"beats": True}}, {"id": "lesson", "scope": "once"}]
    monkeypatch.setattr(forms, "stage_inputs", lambda name, target, ids: ({}, no_beats, {}, {}))
    assert forms.asks_the_same("scene", tmp_path, {}, tmp_path)
    assert not forms.asks_the_same("scene", tmp_path, {})          # no target: cannot tell, so stale
    monkeypatch.setattr(forms, "stage_inputs", lambda name, target, ids: ({}, with_beats, {}, {}))
    assert not forms.asks_the_same("scene", tmp_path, {}, tmp_path)
