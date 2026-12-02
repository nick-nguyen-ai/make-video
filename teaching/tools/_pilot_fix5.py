"""One-off pilot edit, kept for the record: the checker's corrected sentence for lesson 3 step 8."""
import json
import pathlib

p = pathlib.Path("pydantic-ai/courses/how-agents-work/lessons/03-reliable-answers/script.json")
d = json.loads(p.read_text(encoding="utf-8"))
d["steps"][7]["body"][0] = ("The support program now gets a `SupportOutput`, not text it must guess at. A run that "
                            "hits a limit raises `UsageLimitExceeded` instead of returning a result.")
d["answer"] = ("Give the agent an output type so the reply is validated, add your own validator where needed, and "
               "rely on the request limit to stop a run that goes on too long.")
p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print("ok")
