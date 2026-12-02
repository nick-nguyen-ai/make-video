"""Rebuild lesson 2's picks from the new kit: every thing, line and packet in its scene plan.

Step 1 (default): write check/cards-l02.json, the top three per need with full guidance, for a chooser agent.
Step 2 (--compare): read check/choice-l02.json and write rebuild-l02.md, old pick next to new pick.
"""
import json
import sys
from pathlib import Path

from rank_kit import Ranker, load

HERE = Path(__file__).parent
NEEDS = [
    # (key, kind, need, old pick, what the old pick was drawn as)
    ("program", "component", "Your Python program, the dice game.", "client"),
    ("agent", "component", "The agent. It runs tools and keeps the loop going.", "service"),
    ("model", "component", "The language model. It decides which tool to ask for.", "external"),
    ("roll", "component", "The dice tool, a Python function that does real work.", "worker"),
    ("name", "component", "A second tool, a Python function.", "worker"),
    ("messages", "component", "The messages of this run, growing with each turn of the loop.", "queue"),
    ("retries", "component", "The tool retry count, a small budget of one retry.", "tray"),
    ("program-agent", "connection", "Your program calls the agent and waits for the output.", "link"),
    ("agent-model", "connection", "The agent sends the messages to the hosted language model and waits for its reply.", "link"),
    ("agent-tool", "connection", "The agent runs a tool, a function inside our own program, and gets its result back.", "link"),
    ("p-prompt", "packet", "The prompts and the user's message travelling from the agent to the model.", "req"),
    ("p-description", "packet", "The tool's description, sent to the model so it knows what the tool is for.", "event"),
    ("p-call", "packet", "The model asking the agent to call roll_dice().", "event"),
    ("p-result", "packet", "The tool's result, the number 4, coming back to the agent.", "res"),
    ("p-return", "packet", "The tool return, the result passed from the agent back to the model.", "res"),
    ("p-final", "packet", "The model's final response coming back to the agent.", "res"),
    ("p-retry", "packet", "The agent tells the model the arguments were invalid so it retries.", "bad"),
]


def main() -> None:
    entries = load()
    by_id = {e["id"]: e for e in entries}
    r = Ranker(entries)
    if "--compare" not in sys.argv:
        out = []
        for key, kind, need, _ in NEEDS:
            top = [x["id"] for x in r.rank(need, kind, "beginner", top=3)]
            out.append({"case": key, "kind": kind, "need": need, "candidates": [
                {"id": i, "summary": by_id[i]["summary"], "not_for": by_id[i]["not_for"],
                 "versus": [f'{d["id"]}: choose {i} when {d["choose_this_when"]}' for d in by_id[i]["confused_with"]]}
                for i in top]})
        (HERE / "check" / "cards-l02.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
        print("cards written:", len(out))
        return
    picks = {x["case"]: x for x in json.loads((HERE / "check" / "choice-l02.json").read_text(encoding="utf-8"))}
    lines = ["# Lesson 2 rebuilt from the new kit", "",
             "Old pick: what the current lesson uses (12-part library). New pick: chosen by a Haiku agent from the ranker's top three, guidance cards only.", "",
             "| Thing | Need | Old | Ranked top three | New pick | Base shape | Why |", "|---|---|---|---|---|---|---|"]
    for key, kind, need, old in NEEDS:
        top = [x["id"] for x in r.rank(need, kind, "beginner", top=3)]
        p = picks.get(key, {})
        new = p.get("pick")
        base = by_id[new].get("base", "line" if kind == "connection" else "packet") if new else "-"
        lines.append(f"| {key} | {need} | {old} | {', '.join(top)} | **{new}** | {base} | {p.get('why', '')} |")
    (HERE / "rebuild-l02.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
