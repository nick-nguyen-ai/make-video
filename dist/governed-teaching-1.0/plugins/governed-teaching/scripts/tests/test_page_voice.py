"""The page voice's text check: the spoken text equals the step card word for word, and the manifest,
its hashes, its files and voice.js agree. No voice is synthesised here."""
import json
import shutil

import pytest

import conftest  # noqa: F401  (puts the scripts on the path)
import page_voice

pytestmark = pytest.mark.skipif(not shutil.which("node"), reason="node reads page/lesson.js")

STEPS = [
    {"title": "Fix the failing tests", "body": ["Your project has failing tests.", "Run `pytest` and read the code."],
     "background": "Claude is a language model."},
    {"title": "Meet the harness", "body": ["A harness runs tools & returns results."]},
]


def lesson_js(steps):
    def body(s):
        html = "".join("<p>" + page_voice.html.escape(p, quote=False).replace("`pytest`", "<code>pytest</code>") + "</p>"
                       for p in s["body"])
        if s.get("background"):
            html += '<p class="background"><em>General background:</em> ' + s["background"] + "</p>"
        return html
    data = {"title": "T", "nodes": {}, "steps": [{"title": s["title"], "body": body(s)} for s in steps]}
    return "window.LESSON = " + json.dumps(data) + ";\n"


def make_lesson(tmp_path, steps=STEPS, spoken=None):
    """A lesson folder with a page and a voice manifest as page_voice.make writes it (sound files are stand-ins)."""
    page = tmp_path / "page"
    (page / "voice").mkdir(parents=True)
    (page / "lesson.js").write_text(lesson_js(steps), encoding="utf-8")
    entries = []
    for i, s in enumerate(spoken or steps, 1):
        text = page_voice.spoken_text(page_voice.spoken_parts(s))
        (page / "voice" / f"step-{i:02d}.mp3").write_bytes(b"ID3")
        entries.append({"step": i, "title": s["title"], "text": text, "file": f"voice/step-{i:02d}.mp3",
                        "duration": 3.0, "sha256": page_voice.text_hash(text)})
    data = {"steps": entries}
    (page / "voice" / "voice.json").write_text(json.dumps(data), encoding="utf-8")
    (page / "voice" / "voice.js").write_text(page_voice.voice_js(data), encoding="utf-8")
    return tmp_path


def rewrite(lesson, change):
    path = lesson / "page" / "voice" / "voice.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    change(data)
    path.write_text(json.dumps(data), encoding="utf-8")
    (lesson / "page" / "voice" / "voice.js").write_text(page_voice.voice_js(data), encoding="utf-8")


def test_spoken_text_is_title_then_body_without_background_or_code_marks():
    text = page_voice.spoken_text(page_voice.spoken_parts(STEPS[0]))
    assert text == "Fix the failing tests. Your project has failing tests. Run pytest and read the code."
    assert "language model" not in text


def test_matching_voice_passes(tmp_path):
    assert page_voice.mismatches(make_lesson(tmp_path)) == []


def test_lesson_without_voice_has_nothing_to_check(tmp_path):
    (tmp_path / "page").mkdir()
    assert page_voice.mismatches(tmp_path) == []


def test_tampered_text_is_caught(tmp_path):
    lesson = make_lesson(tmp_path)

    def tamper(d):
        d["steps"][1]["text"] = d["steps"][1]["text"].replace("returns", "gives")
        d["steps"][1]["sha256"] = page_voice.text_hash(d["steps"][1]["text"])
    rewrite(lesson, tamper)
    found = page_voice.mismatches(lesson)
    assert len(found) == 1 and found[0].startswith("step 2:") and '"gives results"' in found[0]


def test_a_dropped_word_is_caught(tmp_path):
    spoken = [STEPS[0], {"title": "Meet the harness", "body": ["A harness runs tools & results."]}]
    found = page_voice.mismatches(make_lesson(tmp_path, spoken=spoken))
    assert any(f.startswith("step 2:") for f in found)


def test_reading_the_background_line_is_caught(tmp_path):
    spoken = [{**STEPS[0], "body": STEPS[0]["body"] + [STEPS[0]["background"]]}, STEPS[1]]
    found = page_voice.mismatches(make_lesson(tmp_path, spoken=spoken))
    assert any(f.startswith("step 1:") for f in found)


def test_wrong_hash_is_caught(tmp_path):
    lesson = make_lesson(tmp_path)
    rewrite(lesson, lambda d: d["steps"][0].update(sha256="0" * 64))
    assert page_voice.mismatches(lesson) == ["step 1: the text hash in voice.json does not match its text"]


def test_missing_file_is_caught(tmp_path):
    lesson = make_lesson(tmp_path)
    (lesson / "page" / "voice" / "step-02.mp3").unlink()
    assert page_voice.mismatches(lesson) == ["step 2: sound file voice/step-02.mp3 is missing"]


def test_missing_step_is_caught(tmp_path):
    lesson = make_lesson(tmp_path)
    rewrite(lesson, lambda d: d["steps"].pop())
    assert any("the page has 2" in f for f in page_voice.mismatches(lesson))


def test_stale_voice_js_is_caught(tmp_path):
    lesson = make_lesson(tmp_path)
    (lesson / "page" / "voice" / "voice.js").write_text("window.LESSON_VOICE = {};\n", encoding="utf-8")
    assert page_voice.mismatches(lesson) == ["voice/voice.js does not match voice.json: run page_voice.py make again"]


BRIDGES = {1: {"after": "Next, we meet the harness."},
           2: {"before": "We just saw the failing tests.", "after": "That's the end of this lesson."}}


def with_bridges(tmp_path, bridges=BRIDGES, spoken_bridges=None):
    """A lesson whose voice says each step's before line, its card, then its after line, as make writes it."""
    lesson = make_lesson(tmp_path)
    (lesson / "page" / "voice" / "bridges.json").write_text(json.dumps(
        {"steps": [{"step": k, **v} for k, v in bridges.items()]}), encoding="utf-8")
    said = bridges if spoken_bridges is None else spoken_bridges

    def add(d):
        for e in d["steps"]:
            b = said.get(e["step"], {})
            card = e["text"]
            e["text"] = " ".join(x for x in (b.get("before"), card, b.get("after")) if x)
            e["sha256"] = page_voice.text_hash(e["text"])
            e.update({k: b[k] for k in ("before", "after") if k in b}, card=card)
    rewrite(lesson, add)
    return lesson


def test_voice_with_bridges_passes(tmp_path):
    assert page_voice.mismatches(with_bridges(tmp_path)) == []


def test_bridges_are_not_card_words(tmp_path):
    """The card text recorded in the manifest is the card alone; the bridges sit apart from it."""
    lesson = with_bridges(tmp_path)
    e = json.loads((lesson / "page" / "voice" / "voice.json").read_text(encoding="utf-8"))["steps"][1]
    assert e["text"] == e["before"] + " " + e["card"] + " " + e["after"]
    assert "We just saw" not in e["card"]


def test_an_edited_bridge_is_caught(tmp_path):
    lesson = with_bridges(tmp_path)
    path = lesson / "page" / "voice" / "bridges.json"
    path.write_text(path.read_text(encoding="utf-8").replace("meet the harness", "meet the loop"), encoding="utf-8")
    found = page_voice.mismatches(lesson)
    assert any(f.startswith("step 1: the after line") for f in found)
    assert any(f.startswith("step 1: the voice says") for f in found)


def test_a_voice_without_its_bridges_is_caught(tmp_path):
    found = page_voice.mismatches(with_bridges(tmp_path, spoken_bridges={}))
    assert any("not the one in bridges.json" in f for f in found)


def test_a_before_line_on_the_first_step_is_caught(tmp_path):
    bridges = {1: {"before": "We just saw the harness.", "after": "Next, we meet the harness."}}
    found = page_voice.mismatches(with_bridges(tmp_path, bridges=bridges))
    assert "bridge step 1 before: the first step has nothing to recall" in found


CARD = "Meet the harness A harness runs tools & returns results, and Claude reads them."


@pytest.mark.parametrize("line, problem", [
    ("Next, we meet the harness. Then the loop.", "is not one sentence"),
    ("Next, we meet the harness " + chr(0x2014) + " the loop.", "em dash"),
    ("Next, we see " + "the harness and " * 8 + "more.", "words (at most 25)"),
    ("Next, we see 2 harnesses.", "has a digit"),
    ("Next, we see three harnesses.", 'number word "three"'),
    ("First, the harness runs tools.", 'number word "First"'),
    ("Next, a two-step harness.", 'number word "two-step"'),
    ("Next, we call `run_tools` here.", "code-shaped"),
    ("Next, we see the toolRunner at work.", "code-shaped"),
    ("Next, we see what the SDK returns.", '"SDK", not in the step it refers to'),
    ("Next, we see what Anthropic built.", '"Anthropic", not in the step it refers to'),
])
def test_a_bad_bridge_line_is_caught(line, problem):
    assert any(problem in p for p in page_voice.bridge_problems(line, CARD)), page_voice.bridge_problems(line, CARD)


def test_a_good_bridge_line_passes():
    assert page_voice.bridge_problems("Next, we see how Claude reads what the harness returns.", CARD) == []
    assert page_voice.bridge_problems("That's the end of this lesson.", None) == []


def test_a_closing_line_may_name_nothing():
    assert page_voice.bridge_problems("That's the end of the Claude lesson.", None) == [
        'has "Claude", not in a closing line (which refers to no step)']


def test_words_ignore_punctuation_and_tags_only():
    assert page_voice.words("<p>Tools, and <code>bash</code>: 50% &amp; more.</p>") == ["Tools", "and", "bash", "50%", "more"]
    assert page_voice.words("Fix the tests.") == page_voice.words("Fix the tests")
    assert page_voice.words("fix the tests") != page_voice.words("Fix the tests")
