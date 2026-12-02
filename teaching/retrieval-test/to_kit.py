"""Make the kit version of a course lesson: copy its lesson.js and change only the drawing choices.

Usage: python to_kit.py 01|02|03
Text, steps and positions stay as they are. The picks come from the retrieval test (RESULTS.md):
ranked by the kit metadata, chosen by an agent, answers settled by the independent check.
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
LESSONS = HERE.parent / "pydantic-ai" / "courses" / "how-agents-work" / "lessons"
SKILL = Path(r"D:\Project\make-video\system-lessons\skills\system-lessons\scripts")

PLANS = {
    "01": {
        "src": "01-running-an-agent",
        "nodes": {"program": "service", "agent": "agent", "model": "language-model",
                  "instructions": "instructions", "messages": "model-trace"},
        "links": {("program", "agent"): "call-and-reply", ("agent", "model"): "external-call"},
        "event_is": "request",
    },
    "02": {
        "src": "02-using-tools",
        "nodes": {"program": "service", "agent": "agent", "model": "language-model",
                  "roll": "tool", "name": "tool", "messages": "model-trace", "retries": "retry"},
        "links": {("program", "agent"): "call-and-reply", ("agent", "model"): "external-call",
                  ("agent", "roll"): "call-and-reply", ("agent", "name"): "call-and-reply"},
        "move": {"messages": {"x": 11.6}},
        "event_is": "request",
    },
    "03": {
        "src": "03-reliable-answers",
        # the two budgets stay classic trays: the kit has no part that shows a count (a kit gap)
        "nodes": {"program": "service", "agent": "agent", "model": "language-model",
                  "shape": "schema", "validator": "guardrail"},
        "links": {("program", "agent"): "call-and-reply", ("agent", "model"): "external-call",
                  ("agent", "validator"): "call-and-reply"},
        # the schema drawing sat close to the program-agent path: one row further back
        "move": {"shape": {"x": "AX - 4.6", "y": -5.4}},
        # step 8: the program's note goes left, so the error label beside the path has room
        "replace": [("text: 'gets an error,\\nnot a guess', tone: 'bad' }", "text: 'gets an error,\\nnot a guess', tone: 'bad', side: 'left' }"),
                    # the budget trays one row forward, so the label under the program-agent path fits beside it
                    ("const retryY = 5;", "const retryY = 6.2;")],
        "event_is": "request",
    },
}


def convert(key: str) -> Path:
    plan = PLANS[key]
    out = HERE / f"l{key}-kit"
    s = (LESSONS / plan["src"] / "page" / "lesson.js").read_text(encoding="utf-8")
    for node, kind in plan["nodes"].items():
        # the node's kind, and drop the classic size fields: a kit drawing has a fixed size
        m = re.search(rf"(\n\s*{node}: \{{ kind: )'[a-z]+'([^\n]*)", s)
        assert m, node
        rest = re.sub(r", (hx|hy|h|cols|rows): [^,}]+", "", m.group(2))
        s = s[: m.start()] + f"{m.group(1)}'{kind}'{rest}" + s[m.end():]
    # kit drawings differ in size from the classic ones: a few nodes move so nothing overlaps
    for node, where in plan.get("move", {}).items():
        m = re.search(rf"(\n\s*{node}: \{{[^\n]*)", s)
        assert m, node
        line = m.group(1)
        for k, v in where.items():
            line, n = re.subn(rf"\b{k}: [^,}}]+", f"{k}: {v}", line, count=1)
            assert n == 1, (node, k)
        s = s[: m.start(1)] + line + s[m.end(1):]
    s = s.replace("theme: 'player'", "theme: 'kit'")
    for old, new in plan.get("replace", []):
        assert old in s, old
        s = s.replace(old, new)
    # only inside the links list: flows elsewhere use the same from/to pairs
    m = re.search(r"\n\s*links: \[(.*?)\n\s*\],", s, re.S)
    assert m, "links"
    links = m.group(1)
    for (a, b), style in plan["links"].items():
        links, n = re.subn(rf"\{{ from: '{a}', to: '{b}'(, style: '[a-z]+')?", f"{{ from: '{a}', to: '{b}', style: '{style}'", links, count=1)
        assert n == 1, (a, b)
    s = s[: m.start(1)] + links + s[m.end(1):]
    s = s.replace("kind: 'event'", f"kind: '{plan['event_is']}'")
    s = s.replace("kind: 'req'", "kind: 'request'").replace("kind: 'res'", "kind: 'response'").replace("kind: 'error'", "kind: 'failure'")
    # the kit's lane shows no count of waiting messages
    s = re.sub(r"\n\s*queues: \{[^}]*\},", "", s)
    if out.exists():
        subprocess.run([sys.executable, str(SKILL / "new_lesson.py"), str(out), "--force"], check=True, capture_output=True)
    else:
        subprocess.run([sys.executable, str(SKILL / "new_lesson.py"), str(out)], check=True, capture_output=True)
    (out / "lesson.js").write_text(s, encoding="utf-8", newline="\n")
    return out


if __name__ == "__main__":
    for key in sys.argv[1:]:
        print("kit lesson:", convert(key))
