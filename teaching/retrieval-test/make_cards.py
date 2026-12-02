"""Write the choice-step cards: for each need, the ranker's top three and what an agent may read about them.

full: summary, not_for, confused_with (the guidance meant for choosing)
bare: summary only (tests whether the choosing fields earn their place)
Answers are never written into the cards.
"""
import json
from pathlib import Path

from rank_kit import Ranker, load

HERE = Path(__file__).parent
entries = load()
by_id = {e["id"]: e for e in entries}
r = Ranker(entries)

cases = []
for f in ("cases-lessons.json", "cases-blind.json"):
    cases += json.loads((HERE / f).read_text(encoding="utf-8"))

for mode in ("full", "bare"):
    out = []
    for c in cases:
        top = [x["id"] for x in r.rank(c["need"], c["kind"], c.get("level"), top=3)]
        cards = []
        for i in top:
            e = by_id[i]
            card = {"id": i, "summary": e["summary"]}
            if mode == "full":
                card["not_for"] = e["not_for"]
                card["versus"] = [f'{d["id"]}: choose {i} when {d["choose_this_when"]}' for d in e["confused_with"]]
            cards.append(card)
        out.append({"case": c["id"], "kind": c["kind"], "need": c["need"], "candidates": cards})
    (HERE / "check" / f"cards-{mode}.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(mode, len(out))
