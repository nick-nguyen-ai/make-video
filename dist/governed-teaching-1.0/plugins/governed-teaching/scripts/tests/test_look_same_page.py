"""look.same_page: when look.py runs again, does the earlier look.json still describe the pictures? A new
sound for the voice changes the built page but no picture, so the visual verdicts stay; a picture that
changed does not."""
import conftest  # noqa: F401  (puts the scripts on the path)
import look


def record(dist="d1", js="j1", shots=(("look/a/step-01.png", "p1"), ("look/a/step-02.png", "p2")), missing=()):
    return {"lesson_js_sha256": js, "dist": [{"file": "page/dist/page.html", "sha256": dist}],
            "shots": [{"file": f, "sha256": s} for f, s in shots], "missing": list(missing)}


def test_the_same_build_is_the_same_page():
    assert look.same_page(record(), record())


def test_a_new_voice_with_the_same_pictures_is_the_same_page():
    assert look.same_page(record(dist="d1"), record(dist="d2"))


def test_a_changed_picture_is_a_new_page():
    assert not look.same_page(record(dist="d1"), record(dist="d2", shots=(("look/a/step-01.png", "p1"),
                                                                           ("look/a/step-02.png", "p9"))))


def test_a_missing_picture_is_a_new_page():
    assert not look.same_page(record(dist="d1"), record(dist="d2", shots=(("look/a/step-01.png", "p1"),),
                                                         missing=("look/a/step-02.png: missing",)))


def test_a_changed_lesson_is_a_new_page():
    assert not look.same_page(record(), record(js="j2"))
    assert not look.same_page({}, record())
