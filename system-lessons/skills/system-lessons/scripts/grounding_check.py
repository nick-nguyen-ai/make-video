#!/usr/bin/env python3
"""Check a film's grounding table: what each spoken line rests on.

    python grounding_check.py <lesson-dir> [--docs <folder>] [--video <video-dir>] [--file grounding.md]

--docs is needed only when a row cites a documentation page (a "doc" source); a film that cites
only its code, its runs or nothing (talk) leaves it out.

<lesson-dir>/grounding.md holds one table (references/video.md, "Grounding the spoken words"):

    | Says | Claim | Source | Quote |
    |---|---|---|---|
    | 1.1 | A decorator is a function that returns another function. | doc glossary.html#term-decorator | A function returning another function |
    | 1.2, 4.2 | It prints the line first. | run step 4 | |
    | 4.1 | Now call greet again. | talk | |

- Says: the narration lines the row covers, scene.phrase, counted from 1 (narration.json "scenes");
  "-" for a claim made only in writing (a title or a card).
- Source: "doc <page>#<anchor>" (a page of the documentation saved on this machine, under --docs),
  "code step <n>" (the program step n shows), "run step <n>" (its real output, in code-runs.js) or
  "talk" (a line that claims nothing: "Now run it."). One source a row; a claim with two gets two rows.
- Quote (optional; none for talk): words copied from the source. They must be in it: the page's text
  (tags removed, spaces and quote marks evened out), the step's code, or its console output.

For each row the check finds the page and the anchor, or the code step and its output, and the quote
in it; then it checks that every line of narration.json is covered by a row.
It reads only, and runs offline. The video folder defaults to <lesson-dir>-video beside the lesson.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path

HEAD = ["says", "claim", "source", "quote"]
CELL_SPLIT = re.compile(r"(?<!\\)\|")


def norm(text: str) -> str:
    """Text as a reader sees it: entities decoded, curly quotes and dashes plain, spaces evened out."""
    text = html.unescape(text)
    text = text.translate(str.maketrans({"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"',
                                         "\u2013": "-", "\u2014": "-", "\u00a0": " ", "\u00b6": " "}))
    return re.sub(r"\s+", " ", text).strip()


def page_text(raw: str) -> str:
    raw = re.sub(r"(?is)<(script|style)\b.*?</\1\s*>", " ", raw)
    return norm(re.sub(r"<[^>]+>", "", raw))


def cells(line: str) -> list[str]:
    parts = [c.strip().replace("\\|", "|") for c in CELL_SPLIT.split(line.strip())]
    return parts[1:-1] if len(parts) >= 2 else parts


def read_table(md: str) -> tuple[list[dict], list[str]]:
    """The rows of the first table whose header is Says | Claim | Source | Quote."""
    lines = md.splitlines()
    for i, line in enumerate(lines):
        if line.lstrip().startswith("|") and [c.lower() for c in cells(line)] == HEAD:
            rows = []
            for k, row in enumerate(lines[i + 2:], start=i + 3):
                if not row.lstrip().startswith("|"):
                    break
                c = cells(row)
                if len(c) != 4:
                    return [], [f"line {k}: a row needs 4 cells (Says, Claim, Source, Quote); it has {len(c)}"]
                rows.append({"line": k, "says": c[0], "claim": c[1], "source": c[2], "quote": c[3].strip().strip('"').strip()})
            return rows, []
    return [], ["no table with the header | Says | Claim | Source | Quote | (see references/video.md, \"Grounding the spoken words\")"]


def find_narration(lesson: Path, video: Path | None) -> Path | None:
    for v in [video] if video else [lesson.parent / (lesson.name + "-video")]:
        if v and v.is_file():
            return v
        if v and (v / "narration.json").exists():
            return v / "narration.json"
    return None


def code_scenes(lesson: Path) -> list | None:
    """The code scenes of the lesson's steps (None for a step that is not code), read as the engine does."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("code_runs", Path(__file__).resolve().parent / "code_runs.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_lesson(lesson)


def run_rows(lesson: Path) -> dict[int, str] | None:
    """Step -> its console text (what code_runs.py captured), or None without code-runs.js."""
    p = lesson / "code-runs.js"
    if not p.exists():
        return None
    text = p.read_text(encoding="utf-8-sig")
    try:
        data = json.loads(text[text.find("=") + 1:].strip().rstrip(";"))
    except ValueError:
        return None
    return {r.get("step"): "\n".join(o["text"] for o in r.get("output", [])) for r in data.get("runs", [])}


def check(lesson: Path, docs: Path | None, video: Path | None = None, file: str = "grounding.md") -> tuple[list[str], str]:
    problems: list[str] = []
    gpath = lesson / file
    if not gpath.exists():
        return [f"{gpath} is missing: write the grounding table (references/video.md, \"Grounding the spoken words\")"], ""
    rows, errs = read_table(gpath.read_text(encoding="utf-8-sig"))
    if errs:
        return errs, ""
    if not rows:
        return [f"{gpath.name}: the table has no rows"], ""
    npath = find_narration(lesson, video)
    if npath is None:
        return [f"no narration.json: name the video folder with --video (looked for {lesson.name}-video beside the lesson)"], ""
    scenes = json.loads(npath.read_text(encoding="utf-8-sig"))["scenes"]
    lines = {f"{s}.{p}": text for s, sc in enumerate(scenes, 1) for p, text in enumerate(sc, 1)}
    pages: dict[Path, tuple[str, str]] = {}
    runs = run_rows(lesson)
    scenes_of: list | None = None
    covered: dict[str, list[str]] = {}
    for r in rows:
        at = f"{gpath.name} line {r['line']}"
        says = [x.strip() for x in r["says"].split(",") if x.strip() and x.strip() != "-"]
        for x in says:
            if x not in lines:
                problems.append(f"{at}: says {x}, and the narration has no line {x} ({len(scenes)} scenes; scene.phrase from 1)")
        src = r["source"].strip().strip("`")
        kind = src.split(" ", 1)[0].lower() if src else ""
        if kind == "doc":
            if docs is None:
                problems.append(f"{at}: cites {src!r}, and no documentation folder was given: add --docs <folder>")
                continue
            ref = src[4:].strip().strip("`")
            page, _, anchor = ref.partition("#")
            path = (docs / page).resolve()
            if not page or not path.is_file() or docs.resolve() not in path.parents:
                problems.append(f"{at}: no page {page!r} under {docs}")
                continue
            if path not in pages:
                raw = path.read_text(encoding="utf-8-sig", errors="replace")
                pages[path] = (raw, page_text(raw))
            raw, text = pages[path]
            if anchor and not re.search(r'\b(?:id|name)\s*=\s*["\']' + re.escape(anchor) + r'["\']', raw):
                problems.append(f"{at}: {page} has no anchor #{anchor}")
                continue
            if r["quote"] and norm(r["quote"]) not in text:
                problems.append(f"{at}: the quote \"{r['quote'][:70]}\" is not in {page} (copy the words as the page has them)")
                continue
        elif kind == "run":
            m = re.fullmatch(r"run step (\d+)", src, re.I)
            if not m:
                problems.append(f"{at}: a run source is \"run step <n>\", not {src!r}")
                continue
            if runs is None:
                problems.append(f"{at}: {src}, and {lesson / 'code-runs.js'} is missing: run code_runs.py on the lesson")
                continue
            n = int(m.group(1))
            if n not in runs:
                problems.append(f"{at}: step {n} has no program output in code-runs.js (steps with a console: {sorted(runs) or 'none'})")
                continue
            if r["quote"] and norm(r["quote"]) not in norm(runs[n]):
                problems.append(f"{at}: the quote \"{r['quote'][:70]}\" is not in step {n}'s console output")
                continue
        elif kind == "code":
            m = re.fullmatch(r"code step (\d+)", src, re.I)
            if not m:
                problems.append(f"{at}: a code source is \"code step <n>\", not {src!r}")
                continue
            if scenes_of is None:
                scenes_of = code_scenes(lesson)
            n = int(m.group(1))
            scene = scenes_of[n - 1] if 0 < n <= len(scenes_of) else None
            if not scene:
                problems.append(f"{at}: step {n} is not a code step")
                continue
            if r["quote"] and norm(r["quote"]) not in norm(" ".join(scene["lines"])):
                problems.append(f"{at}: the quote \"{r['quote'][:70]}\" is not in step {n}'s code")
                continue
        elif kind == "talk":
            if r["quote"]:
                problems.append(f"{at}: a talk row claims nothing, so it has no quote")
                continue
        else:
            problems.append(f"{at}: the source is \"doc <page>#<anchor>\", \"code step <n>\", \"run step <n>\" or \"talk\", not {src!r}")
            continue
        for x in says:
            covered.setdefault(x, []).append(kind)
    for key, text in lines.items():
        if key not in covered:
            problems.append(f"narration line {key} (\"{text[:60]}\") is in no row: add a row that says what it rests on (or talk, if it claims nothing)")
    talk = sorted(k for k, kinds in covered.items() if set(kinds) == {"talk"})
    summary = (f"{len(rows)} rows, {len(lines)} narration lines covered"
               + (f" ({len(talk)} as talk: {', '.join(talk)})" if talk else "") + f", {len(pages)} documentation page(s)")
    return problems, summary


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("lesson_dir", type=Path)
    ap.add_argument("--docs", type=Path, help="the folder of the documentation saved on this machine (needed when a row cites a doc page)")
    ap.add_argument("--video", type=Path, help="the video folder (or its narration.json); default <lesson-dir>-video")
    ap.add_argument("--file", default="grounding.md", help="the table's file in the lesson folder")
    a = ap.parse_args(argv)
    if a.docs is not None and not a.docs.is_dir():
        print(f"grounding check FAIL: no documentation folder {a.docs}")
        return 1
    problems, summary = check(a.lesson_dir.resolve(), a.docs, a.video.resolve() if a.video else None, a.file)
    for p in problems:
        print(p)
    print(f"grounding check FAIL: {len(problems)} problem(s)" if problems else f"grounding check PASS: {summary}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
