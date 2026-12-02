"""One-off pilot edit, kept for the record: reader round 2 fixes (lesson 3 steps 3 and 6, the note)."""
import json
import pathlib

p = pathlib.Path("pydantic-ai/courses/how-agents-work/lessons/03-reliable-answers/script.json")
d = json.loads(p.read_text(encoding="utf-8"))
d["steps"][2]["body"] = [
    "The support agent's output types do not include `str`. Then the model is forced to return structured data or call an output function, which this course leaves out.",
    "By default, Pydantic AI leverages the model's tool calling capability, seen last lesson: the output schema is provided to the model as the parameters schema of a special output tool.",
]
d["steps"][2]["background"] = ("Structured data is data with named fields, as opposed to free text. "
                               "A schema is a precise description of those fields.")
d["steps"][5]["body"] = [
    "The support agent cannot be asked to retry forever. The output retry budget defaults to `1`, and it can be set on the agent.",
    "Tool retries are tracked per tool. For structured outputs, like the support agent's, the output retry budget is the default per-tool limit. On the text output path (text-only outputs), an exhausted budget raises `UnexpectedModelBehavior`.",
]
d["steps"][5]["cites"] = ["output-validation-006", "output-validation-008", "output-validation-007", "tool-retries-006"]
p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

n = pathlib.Path("pydantic-ai/notes/function-tools/script.json")
d = json.loads(n.read_text(encoding="utf-8"))
if len(d["steps"]) == 4:
    d["steps"].insert(2, {
        "title": "Which decorator to pick",
        "body": [
            "To pass `RunContext` to a tool, use the `tool` decorator. Inside the function, the dependencies are read through the `.deps` attribute of `RunContext`.",
            "`@agent.tool` is considered the default decorator, since in the majority of cases tools need access to the agent context.",
        ],
        "cites": ["dependencies-007", "dependencies-006", "function-tools-010"],
    })
    d["steps"][3]["background"] = "A schema is a precise description of the fields that data must have."
n.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print("ok")
