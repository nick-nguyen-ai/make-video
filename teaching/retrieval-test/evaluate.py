"""Measure retrieval on the test cases: top-1 and top-3, then switch off one field at a time.

Usage: python evaluate.py cases-lessons.json [more case files] [--show] [--split tune|held]
A case is right at top-1 when the first pick is in "answer"; lenient counts "also" as right too.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from rank_kit import WEIGHTS, Ranker, load

HERE = Path(__file__).parent


def cases(files: list[str], split: str | None) -> list[dict]:
    out = []
    for f in files:
        for c in json.loads((HERE / f).read_text(encoding="utf-8")):
            if c.get("answer") and (split is None or c.get("split", "tune") == split):
                out.append(c)
    return out


def score(r: Ranker, cs: list[dict]) -> dict:
    t1 = t3 = l1 = l3 = 0
    misses = []
    for c in cs:
        got = [x["id"] for x in r.rank(c["need"], c["kind"], c.get("level"))]
        ok = set(c["answer"]); ok_l = ok | set(c.get("also", []))
        t1 += bool(got[:1]) and got[0] in ok
        t3 += bool(ok & set(got))
        l1 += bool(got[:1]) and got[0] in ok_l
        l3 += bool(ok_l & set(got))
        if not (got[:1] and got[0] in ok):
            misses.append((c["id"], c["need"], c["answer"], got))
    n = len(cs)
    return {"n": n, "top1": t1 / n, "top3": t3 / n, "top1_lenient": l1 / n, "top3_lenient": l3 / n, "misses": misses}


def pct(x: float) -> str:
    return f"{100 * x:5.1f}%"


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    split = None
    if "--split" in sys.argv:
        split = sys.argv[sys.argv.index("--split") + 1]
        args = [a for a in args if a != split]
    cs = cases(args, split)
    entries = load(overlay="--kit-only" not in sys.argv)
    if "--compare" in sys.argv:
        for label, ents, ph in (("kit as delivered, word match only", load(overlay=False), 0),
                                ("kit as delivered, + phrase match", load(overlay=False), 6.0),
                                ("kit + proposed additions, + phrase", load(), 6.0)):
            s = score(Ranker(ents, phrase=ph), cs)
            print(f"  {label:40s} top-1 {pct(s['top1'])}  top-3 {pct(s['top3'])}")
        return
    base = score(Ranker(entries), cs)
    print(f"{base['n']} cases. All fields: top-1 {pct(base['top1'])}  top-3 {pct(base['top3'])}"
          f"  (lenient {pct(base['top1_lenient'])} / {pct(base['top3_lenient'])})")
    if "--show" in sys.argv:
        for m in base["misses"]:
            print("  MISS", m[0], "|", m[1], "| want", m[2], "| got", m[3])
    print("\nSwitch off one field (change in top-1 / top-3, negative = that field helps):")
    for f in WEIGHTS:
        if not WEIGHTS[f]:
            continue
        w = dict(WEIGHTS); w[f] = 0
        s = score(Ranker(entries, w), cs)
        print(f"  without {f:14s} top-1 {pct(s['top1'])} ({100*(s['top1']-base['top1']):+5.1f})"
              f"  top-3 {pct(s['top3'])} ({100*(s['top3']-base['top3']):+5.1f})")
    print("\nOnly these fields:")
    for keep in (["id", "name"], ["id", "name", "represents"], ["id", "name", "represents", "aliases"],
                 ["id", "name", "represents", "aliases", "known_as", "suits"],
                 ["id", "name", "represents", "aliases", "known_as", "suits", "summary"]):
        w = {f: (WEIGHTS[f] if f in keep else 0) for f in WEIGHTS}
        s = score(Ranker(entries, w), cs)
        print(f"  {'+'.join(keep):48s} top-1 {pct(s['top1'])}  top-3 {pct(s['top3'])}")


if __name__ == "__main__":
    main()
