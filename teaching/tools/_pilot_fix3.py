"""One-off pilot edit, kept for the record: fixes from the second grounding judgement."""
import json
import pathlib

base = pathlib.Path("pydantic-ai/courses/how-agents-work")


def edit(path, fn):
    d = json.loads(path.read_text(encoding="utf-8"))
    fn(d)
    path.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def lesson3(d):
    d["steps"][4]["body"][0] = (
        "Some checks are inconvenient or impossible in Pydantic validators, in particular when the validation "
        "requires IO and is asynchronous. For the support agent, validation functions can be added with the "
        "`agent.output_validator` decorator.")
    d["steps"][5]["body"] = [
        "The output retry budget defaults to `1`, and it can be set on the agent.",
        "Tool retries are tracked per tool. On the tool output path, used for structured outputs like the support "
        "agent's, the output retry budget is the default per-tool limit. On the text output path (text-only "
        "outputs), an exhausted budget raises `UnexpectedModelBehavior`.",
    ]


def lesson2(d):
    d["steps"][7]["body"][1] = ("So the dice game gets a real roll: the model asks, the agent runs the tool. "
                                "The model's decisions are stochastic, which compounds through the loop.")


def intro(d):
    covers = ("This course shows how an agent does that, how it uses tools, and how it returns an answer your "
              "program can rely on.")
    d["steps"][0]["body"] = ["Your program has a question for a language model. Something has to carry it there "
                             "and bring an answer back. " + covers]
    d["steps"][0]["narration"] = ("Your program has a question for a language model. Something has to carry it "
                                  "there, and bring an answer back. " + covers)
    d["steps"][2]["narration"] = (
        "Function tools provide a mechanism for models to perform actions, and retrieve extra information. "
        "The model decides to use a tool, and asks the agent to call it. The agent runs the tool, and sends the "
        "result back. The second lesson shows this loop turning.")
    d["steps"][3]["narration"] = (
        "You can give the agent an output type. If validation of the output fails, the agent is prompted to try "
        "again. And a run that hits a limit raises an error, instead of returning a result. The last lesson shows "
        "how these guards work, and what they cost.")


edit(base / "lessons/03-reliable-answers/script.json", lesson3)
edit(base / "lessons/02-using-tools/script.json", lesson2)
edit(base / "intro/script.json", intro)
print("ok")
