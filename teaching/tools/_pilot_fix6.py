"""One-off pilot edit, kept for the record: two background lines after reader round 4, and merge the
final grounding judgement of the two rewritten steps into the main judgement file."""
import json
import pathlib


def edit(path, fn):
    path = pathlib.Path(path)
    d = json.loads(path.read_text(encoding="utf-8"))
    fn(d)
    path.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def lesson3(d):
    d["steps"][4]["background"] = "To raise an exception is how Python code signals a problem to the code that called it."


def note(d):
    d["steps"][4]["background"] = ("JSON is a common text format for data. To serialize data is to turn it into "
                                   "such text. To validate data is to check that it has the expected form.")


def merge(d):
    r4 = json.loads(pathlib.Path("pydantic-ai/evaluation/r4/judgement.json").read_text(encoding="utf-8"))
    for lesson_id, verdict in r4.items():
        verdict["notes"] = (verdict.get("notes", "") + " [Final round: the steps rewritten after round 3 were "
                            "judged again by a fresh checker; this entry is that judgement. Lesson 3 step 8 uses "
                            "the corrected sentence given by the round 3 checker.]").strip()
        d[lesson_id] = verdict


edit("pydantic-ai/courses/how-agents-work/lessons/03-reliable-answers/script.json", lesson3)
edit("pydantic-ai/notes/function-tools/script.json", note)
edit("pydantic-ai/evaluation/grounding-judgement.json", merge)
print("ok")
