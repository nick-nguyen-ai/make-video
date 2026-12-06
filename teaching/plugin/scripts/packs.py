"""Prepare what the checkers read. Deterministic.

Usage: python <plugin>/scripts/packs.py <topic> <lesson-dir> [<lesson-dir> ...] [--workspace <folder>]
Writes <topic>/evaluation/grounding-pack/<id>.json (script steps with their cited statements and quotes)
and <topic>/evaluation/reader/<n>-<id>.txt (the lesson as a first-time reader sees it, with no citations
and no answers). The checker for grounding reads the first; the first-time reader reads only the second.
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import teach  # noqa: E402


def reader_view(d: dict) -> str:
    """The lesson as a first-time reader sees it: no citations, no answers."""
    view = [f"LESSON: {d['title']}", "", f"Before you start: {d.get('prerequisite', 'nothing')}", "",
            f"Opening question: {d['question']}", ""]
    if d.get("why"):   # the reason line (plan 14, A1), when the lesson has one
        view[-1:-1] = [f"Why: {d['why']}", f"After this you can: {d.get('after_this_you_can', '')}"]
    for i, step in enumerate(d["steps"], 1):
        view.append(f"Step {i}. {step['title']}")
        view += step["body"]
        if step.get("background"):
            view.append(f"[General background, not from the documentation] {step['background']}")
        if step.get("note"):
            view.append(f"{step['note']['title']}: {step['note']['text']}")
        view.append("")
    if d.get("check_questions"):
        view.append("Check questions:")
        view += [f"- {q['q']}" for q in d["check_questions"]]
    return "\n".join(view) + "\n"


def grounding_pack(d: dict, statements: dict) -> dict:
    """Per step: the text, background, narration and the cited statements with their quotes."""
    pack = {"lesson": d["id"], "story_style": d["story_style"], "question": d["question"],
            "answer": d["answer"], "steps": []}
    for k in ("why", "after_this_you_can"):   # the reason line (plan 14, A1), when the lesson has one
        if d.get(k) is not None:
            pack[k] = d[k]
    for i, step in enumerate(d["steps"], 1):
        cited = [{"id": c, "text": statements[c]["text"], "source_id": statements[c]["source_id"],
                  "heading": statements[c]["locator"]["heading"], "quote": statements[c]["locator"]["quote"]}
                 for c in step.get("cites", []) if c in statements]
        pack["steps"].append({"step": i, "title": step["title"], "body": step["body"],
                              "note": step.get("note"), "background": step.get("background"),
                              "narration": step.get("narration"), "cited": cited})
    return pack


def build(topic: Path, lessons: list[Path]) -> None:
    statements = teach.load_bundle(topic)["statements"]
    reader_dir = topic / "evaluation" / "reader"
    pack_dir = topic / "evaluation" / "grounding-pack"
    for folder in (reader_dir, pack_dir):
        folder.mkdir(parents=True, exist_ok=True)
        for old in list(folder.glob("*.txt")) + list(folder.glob("*.json")):
            if old.name != "reader-report.json":
                old.unlink()
    for n, lesson in enumerate(lessons, 1):
        d = teach.read_json(lesson / "script.json")
        (reader_dir / f"{n}-{d['id']}.txt").write_text(reader_view(d), encoding="utf-8")
        teach.write_json(pack_dir / f"{d['id']}.json", grounding_pack(d, statements))
    print(f"packs written for {len(lessons)} lessons")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("topic", type=Path)
    ap.add_argument("lessons", type=Path, nargs="+", help="every lesson of the course, in reading order")
    ap.add_argument("--workspace", type=Path, help="folder holding the topic folders (default: the current folder)")
    a = ap.parse_args()
    if a.workspace:
        os.chdir(a.workspace)
    build(a.topic, a.lessons)
