"""forms.py forget: a run that passed the format check but was only a screen (the checker said so) must
not keep its verdicts, or the next stage closes every unchanged unit as kept and sends nothing.
Added in the first harness-engineering run, 2026-12-01."""
from pathlib import Path

import forms


def test_forget_drops_every_kept_verdict_and_records_who(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    target = Path("topic")
    (target / "evaluation" / "checks" / "statements").mkdir(parents=True)
    forms.write_json(forms.ledger_path("statements", target),
                     {"verdicts": {"fp1": {"unit": "a-001", "answers": {"K1": "yes"}},
                                   "fp2": {"unit": "a-002", "answers": {"K1": "yes"}}}, "rounds": 0, "history": []})
    units = [{"id": "a-001", "answers": {"K1": ""}}, {"id": "a-002", "answers": {"K1": ""}}]
    prints = {"a-001": "fp1", "a-002": "fp2"}
    assert len(forms.closed_units("statements", target, units, prints, forms.read_ledger("statements", target))) == 2

    assert forms.cmd_forget("statements", target, "builder under owner delegation") == 0

    ledger = forms.read_ledger("statements", target)
    assert ledger["verdicts"] == {}
    assert ledger["forgotten"][0]["verdicts"] == 2
    assert ledger["forgotten"][0]["by"] == "builder under owner delegation"
    assert forms.closed_units("statements", target, units, prints, ledger) == {}


def test_forget_needs_a_name(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    target = Path("topic")
    (target / "evaluation" / "checks" / "statements").mkdir(parents=True)
    assert forms.cmd_forget("statements", target, "  ") == 1
