"""Controlled change test for the closed loop (milestone 3). Deterministic.

Usage: python <plugin>/scripts/refresh_test.py <topic> <real-newer-version-dir> <work-dir> [--workspace <folder>]

It never touches the real topic. It copies the topic to <work-dir>, makes a fixture source version from
the real newer version with five planted changes, registers it, runs the freshness check and compares
what was detected with what was planted:

  1. unchanged source      -> statements stay current, their lessons are not flagged
  2. a critical fact edited -> the statement is outdated; every lesson citing it is quarantine-pending
  3. a fact removed         -> the statement is outdated; lessons citing it are flagged
  4. a section removed      -> the statement is withdrawn; lessons citing it are flagged
  5. a source unreachable   -> its statements are unchecked; lessons citing them are under-review
  6. a new section added    -> nothing existing is flagged because of it

The planted statements are picked from the topic's own bundle, the same way every time: the first
statements (by id) that lessons cite and whose quotes can be changed cleanly in the newer version.
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import teach  # noqa: E402

FIXTURE = "fixture-1"
NEW_SECTION = "\n\n## A brand new capability\n\nTools can now be grouped into named sets.\n"


def windows(text: str) -> set[str]:
    t = teach.norm(text)
    return {t[i:i + 20] for i in range(0, max(1, len(t) - 19))}


def heading_lines(text: str, heading: str) -> list[str]:
    return re.findall(r"^#+\s*" + re.escape(heading) + r"\s*$", text, re.M)


def pick(statements: dict, cited: set[str], texts: dict[str, str]) -> dict:
    """Choose what to plant. Each pick is a cited statement whose quote appears exactly once in the newer
    source; the three picks do not overlap and the two removals sit under different headings."""
    usable = [s for sid, s in sorted(statements.items())
              if sid in cited and s["source_id"] in texts and texts[s["source_id"]].count(s["locator"]["quote"]) == 1]
    chosen: list[dict] = []

    def free(s: dict) -> bool:
        return all(not (windows(s["locator"]["quote"]) & windows(c["locator"]["quote"])) for c in chosen)

    edit = next((s for s in usable if s["critical"] and re.search(r"\d+", s["locator"]["quote"])), None)
    if edit is None:
        sys.exit("refresh test: no cited critical statement with a number in its quote")
    chosen.append(edit)
    section = next((s for s in usable if free(s) and s["locator"]["heading"] != teach.PAGE_INTRO
                    and len(heading_lines(texts[s["source_id"]], s["locator"]["heading"])) == 1), None)
    if section is None:
        sys.exit("refresh test: no cited statement under a heading that appears once")
    chosen.append(section)
    fact = next((s for s in usable if free(s) and s is not section
                 and (s["source_id"], s["locator"]["heading"]) != (section["source_id"], section["locator"]["heading"])
                 and teach.has_heading(texts[s["source_id"]].replace(s["locator"]["quote"], ""), s["locator"]["heading"])),
                None)
    if fact is None:
        sys.exit("refresh test: no cited statement left whose fact can be removed")
    chosen.append(fact)
    used = {s["source_id"] for s in chosen}
    sources = sorted({statements[sid]["source_id"] for sid in cited if sid in statements} - used)
    if not sources:
        sys.exit("refresh test: no cited source left to make unreachable")
    others = sorted(set(texts) - {sources[0]})
    return {"edit": edit, "section": section, "fact": fact, "unreachable": sources[0], "new_section": others[0]}


def main(topic: Path, newer: Path, work: Path) -> int:
    if work.exists():
        shutil.rmtree(work)
    copy = work / topic.name
    shutil.copytree(topic, copy, ignore=shutil.ignore_patterns("page", "run", "history", "*.mp4"))
    before = teach.load_bundle(copy)["statements"]
    files = {r["source_id"]: r["file"] for r in teach.register_rows(copy)}
    texts = {sid: (newer / name).read_text(encoding="utf-8") for sid, name in files.items() if (newer / name).exists()}

    def citing(statement_id: str) -> set[str]:
        return {k for k, v in teach.lesson_built_from(copy).items() if statement_id in v.get("statements", {})}

    cited = {sid for v in teach.lesson_built_from(copy).values() for sid in v.get("statements", {})}
    p = pick(before, cited, texts)
    edit, section, fact = p["edit"], p["section"], p["fact"]
    edited_quote = re.sub(r"\d+", lambda m: str(int(m.group()) + 1), edit["locator"]["quote"], count=1)
    print(f"planted: edit {edit['id']}, remove fact {fact['id']}, remove section of {section['id']} "
          f"({section['locator']['heading']}), unreachable {p['unreachable']}, new section in {p['new_section']}", flush=True)
    incoming = copy / "sources" / "incoming" / FIXTURE
    incoming.mkdir(parents=True)
    for source_id, name in files.items():
        if source_id == p["unreachable"] or source_id not in texts:
            continue
        text = texts[source_id]
        if source_id == edit["source_id"]:
            text = text.replace(edit["locator"]["quote"], edited_quote)
        if source_id == fact["source_id"]:
            text = text.replace(fact["locator"]["quote"], "")
        if source_id == section["source_id"]:
            line = heading_lines(text, section["locator"]["heading"])[0]
            text = text.replace(section["locator"]["quote"], "").replace(line, line.split(" ", 1)[0] + " Section retired")
        if source_id == p["new_section"]:
            text += NEW_SECTION
        (incoming / name).write_text(text, encoding="utf-8")
    tool = str(Path(__file__).resolve().parent / "teach.py")
    for args in (["register", str(copy), "--version", FIXTURE, "--from", str(incoming)],
                 ["freshness", str(copy), "--version", FIXTURE]):
        subprocess.run([sys.executable, tool, *args], check=True)
    after = teach.load_bundle(copy)["statements"]
    report = teach.read_json(copy / "evaluation" / "freshness.json")
    lessons = report["lessons"]

    unreachable = {k for k, s in before.items() if s["source_id"] == p["unreachable"]}
    # A statement whose quote overlaps the changed or removed text is affected too, and must be detected.
    overlapping = {k for k, s in before.items() for c in (edit, fact, section)
                   if s["source_id"] == c["source_id"] and windows(s["locator"]["quote"]) & windows(c["locator"]["quote"])}
    planted = {edit["id"], fact["id"], section["id"]} | unreachable | overlapping
    checks = [
        ("edited critical fact is outdated", after[edit["id"]]["freshness"] == "outdated"),
        ("lessons citing it are quarantine-pending",
         bool(citing(edit["id"])) and all(lessons[k]["state"] == "quarantine-pending" for k in citing(edit["id"]))),
        ("removed fact is outdated", after[fact["id"]]["freshness"] == "outdated"),
        ("removed section makes its statement withdrawn", after[section["id"]]["freshness"] == "withdrawn"),
        ("unreachable source makes its statements unchecked",
         all(after[k]["freshness"] == "unchecked" for k in unreachable)),
        ("every other statement stays current",
         all(s["freshness"] == "current" for k, s in after.items() if k not in planted)),
        ("unchanged statements moved to the new version without a new revision",
         all(s["source_version"] == FIXTURE and s["revision"] == before[k]["revision"]
             for k, s in after.items() if k not in planted)),
        ("exactly the lessons citing a planted statement are flagged",
         {k for k, v in lessons.items() if v["state"] != "current"}
         == {k for sid in planted for k in citing(sid)}),
        ("a clean lesson's sources-checked date moved to the check",
         all(v.get("checked") == report["checked"] for v in lessons.values() if v["state"] == "current")),
        ("the changelog recorded the check",
         "Freshness checked against " + FIXTURE in (copy / "CHANGELOG.md").read_text(encoding="utf-8")),
    ]
    width = max(len(name) for name, _ in checks)
    for name, ok in checks:
        print(f"{name.ljust(width)}  {'PASS' if ok else 'FAIL'}")
    print("\nlesson states:")
    for k, v in sorted(lessons.items()):
        print(f"  {k}: {v['state']}" + (f"  ({', '.join(v['changed'] + v['unchecked'])})" if v["state"] != "current" else ""))
    return 0 if all(ok for _, ok in checks) else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("topic", type=Path)
    ap.add_argument("newer", type=Path, help="the real newer source version folder")
    ap.add_argument("work", type=Path, help="scratch folder; it is emptied first")
    ap.add_argument("--workspace", type=Path, help="folder holding the topic (default: the current folder)")
    a = ap.parse_args()
    if a.workspace:
        os.chdir(a.workspace)
    sys.exit(main(a.topic.resolve(), a.newer.resolve(), a.work.resolve()))
