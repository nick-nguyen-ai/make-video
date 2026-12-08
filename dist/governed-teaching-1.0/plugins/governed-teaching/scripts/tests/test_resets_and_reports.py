"""1.0.6: a build report must be of this build (the pilot of 2026-12-07 passed the gate with a report
left from an earlier round)."""
import json

import forms
import verify_stage


def lesson_with(tmp_path, report: dict, shots: int = 4):
    lesson = tmp_path / "courses" / "c" / "lessons" / "01-x"
    folder = forms.checks_dir("visual", lesson)
    folder.mkdir(parents=True)
    (folder / "result.json").write_text(json.dumps({"form": "visual", "passed": True}), encoding="utf-8")
    (lesson / "look.json").write_text(json.dumps({"shots": [{"file": f"s{i}.png"} for i in range(shots)]}), encoding="utf-8")
    (lesson / "build-report.json").write_text(json.dumps(report), encoding="utf-8")
    return lesson


def test_a_report_of_this_build_passes(tmp_path):
    lesson = lesson_with(tmp_path, {})
    report = {"visual_result": forms.result_id("visual", lesson), "steps": 2, "snapshots_reviewed": 4, "could_not_do": []}
    (lesson / "build-report.json").write_text(json.dumps(report), encoding="utf-8")
    assert len(forms.result_id("visual", lesson)) == 12
    assert verify_stage.build_report_stale(report, lesson, 2) == []


def test_a_report_from_an_earlier_round_fails(tmp_path):
    lesson = lesson_with(tmp_path, {})
    old = {"visual_result": "0123456789ab", "steps": 2, "snapshots_reviewed": 4}
    found = verify_stage.build_report_stale(old, lesson, 2)
    assert len(found) == 1 and "the current visual result is " + forms.result_id("visual", lesson) in found[0]
    missing = verify_stage.build_report_stale({"steps": 2, "snapshots_reviewed": 4}, lesson, 2)
    assert "visual_result is missing" in missing[0]


def test_counts_that_are_not_this_builds_fail(tmp_path):
    lesson = lesson_with(tmp_path, {}, shots=41)
    report = {"visual_result": forms.result_id("visual", lesson), "steps": 7, "snapshots_reviewed": 32}
    found = verify_stage.build_report_stale(report, lesson, 8)
    assert "steps is 7, the script has 8" in found
    assert "snapshots_reviewed is 32, look.py took 41 pictures" in found
