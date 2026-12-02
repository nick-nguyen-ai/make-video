"""One-off pilot edit, kept for the record: reader round 3 fixes (lesson 3 step 6, note step 3)."""
import json
import pathlib


def edit(path, fn):
    path = pathlib.Path(path)
    d = json.loads(path.read_text(encoding="utf-8"))
    fn(d)
    path.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def lesson3(d):
    d["steps"][5]["body"] = [
        "For the support agent, each `ModelRetry` raised in an output validator consumes a unit of the run's "
        "output retry budget, which defaults to `1` and can be set on the agent.",
        "So with the default, a single retry uses up the budget. How an exhausted budget is handled differs by "
        "kind of output; this course leaves that to the documentation.",
    ]
    d["steps"][5]["cites"] = ["output-validation-005", "output-validation-006"]


def note(d):
    d["steps"][2]["body"] = [
        "Pydantic AI can provide data and services, called dependencies, to your tools. They are accessed through "
        "the `RunContext` type, and to pass `RunContext` to a tool you use the `tool` decorator.",
        "`@agent.tool` is considered the default decorator, since in the majority of cases tools need access to "
        "the agent context. Tools that do not can use `@agent.tool_plain`.",
    ]
    d["steps"][2]["cites"] = ["dependencies-001", "dependencies-005", "dependencies-007", "function-tools-010",
                              "function-tools-003"]


edit("pydantic-ai/courses/how-agents-work/lessons/03-reliable-answers/script.json", lesson3)
edit("pydantic-ai/notes/function-tools/script.json", note)
print("ok")
