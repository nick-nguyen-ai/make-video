"""Score the choice step: did the agent's pick from the top three match the settled answer?

Reads check/choice-full-a.json + choice-full-b.json (full guidance) and check/choice-bare.json (summary only).
A null pick is right only when the case has no answer.
"""
import json
from pathlib import Path

HERE = Path(__file__).parent
cases = {}
for f in ("cases-lessons.json", "cases-blind.json"):
    for c in json.loads((HERE / f).read_text(encoding="utf-8")):
        cases[c["id"]] = c


def load(*names):
    out = {}
    for n in names:
        p = HERE / "check" / n
        if p.exists():
            for x in json.loads(p.read_text(encoding="utf-8")):
                out[x["case"]] = x
    return out


def score(picks, label):
    if not picks:
        print(label, "- not run yet"); return
    right = lenient = in_top = 0
    wrong = []
    cards = {x["case"]: [c["id"] for c in x["candidates"]] for x in json.loads((HERE / "check" / "cards-full.json").read_text(encoding="utf-8"))}
    for cid, c in cases.items():
        p = picks.get(cid, {}).get("pick")
        ok = set(c["answer"]); ok_l = ok | set(c.get("also", []))
        reachable = bool(ok & set(cards[cid])) or (not ok)
        in_top += reachable
        hit = (p in ok) if ok else (p is None)
        right += hit
        lenient += hit or (p in ok_l)
        if not hit:
            wrong.append(f"  {cid:4s} pick {p} | want {c['answer'] or 'none'} | right one in top three: {reachable} | {picks.get(cid, {}).get('why', '')}")
    n = len(cases)
    print(f"{label}: {right}/{n} right ({100*right/n:.0f}%), lenient {100*lenient/n:.0f}%; right answer was in the top three for {in_top}/{n}")
    print("\n".join(wrong))


score(load("choice-full-a.json", "choice-full-b.json"), "Full guidance (summary + not_for + versus)")
print()
score(load("choice-bare.json"), "Summary only")
