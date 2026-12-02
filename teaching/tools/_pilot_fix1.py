"""One-off pilot edit, kept for the record: add a statement the grounding checker found missing."""
import json
import pathlib

p = pathlib.Path("pydantic-ai/knowledge/_draft/output-validation.json")
d = json.loads(p.read_text(encoding="utf-8"))
if not any(s["id"] == "output-validation-008" for s in d["statements"]):
    d["statements"].append({
        "id": "output-validation-008",
        "text": "On the tool output path, used for structured outputs, the output retry budget is the default per-tool limit.",
        "source_id": "docs-agent",
        "heading": "How output retries are enforced",
        "quote": "structured outputs): the output retry budget is the *default per-tool limit*.",
        "critical": False,
    })
    p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

n = pathlib.Path("pydantic-ai/notes/function-tools/script.json")
d = json.loads(n.read_text(encoding="utf-8"))
d["prerequisite"] = "For readers who already know what an agent and a language model (LLM) are, and who can read Python."
n.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

s = pathlib.Path("pydantic-ai/courses/how-agents-work/lessons/03-reliable-answers/scene-plan.json")
d = json.loads(s.read_text(encoding="utf-8"))
d["steps"][5] = {
    "point": "Retries are a budget, and the default budget is 1.",
    "on_screen": ["program", "agent", "model", "shape", "validator", "retries"],
    "connections": [],
    "change": "The retry tray appears with a single cell holding a single cube. An error packet labelled 'ModelRetry' travels validator to agent, then agent to model labelled 'try again', and the cube is removed (count goes from 1 to 0). Do NOT show any exception name in this step: the script names one only for the text output path, which is not the support agent's case.",
    "focus": "retries",
    "notes": [{"on": "retries", "text": "defaults to 1"}],
    "pictured_facts": [
        {"fact": "the tray holds exactly 1 cube: the output retry budget defaults to 1", "cites": ["output-validation-006"]},
        {"fact": "each ModelRetry consumes a unit of the budget", "cites": ["output-validation-005"]},
    ],
}
s.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print("ok")
