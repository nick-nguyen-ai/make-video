"""The storyboard: a lesson's story, one line per step, reviewed by a person before any checker runs.

A builder writes <lesson>/storyboard.json before script.json (skill write-script, step 2). This file
checks it by script, writes storyboard.md (generated: never edit it by hand), the short plain message a
person reads and answers, finds the person's approval in the changelog, and compares script.json with the
approved storyboard.

    python <plugin>/scripts/storyboard.py md <folder> --who "<who it is for>" [--topic <topic>]
        write <folder>/storyboard.md from storyboard.json (no checks; for the sample, which has no topic of
        its own: --topic names the topic whose statements it cites, for the "To check" lines)

The builder's command is `teach.py check-storyboard T --lesson L`: the checks, then storyboard.md, then
the exact `teach.py log` line that records the approval.

storyboard.json (the builder's; part names, statement ids and hand-over questions stay here, the person
sees only `title`, the profile's learner, `after_this_you_can`, each step's title and `plain` line, and
the steps with an invented example):
    {"id": "<folder name>", "title": "the lesson's title", "question": "...", "story_style": "walkthrough",
     "style_reason": "why this style fits the material", "why": "why this learner needs it (from the profile)",
     "after_this_you_can": "one thing the learner can do or explain afterwards",
     "carried_example": "dice game", "own_parts": ["instructions"],
     "steps": [{"title": "...", "idea": "the one new idea",
                "plain": "one plain sentence for the person: what the learner sees and hears",
                "picture": {"on_screen": ["program", "model"], "new": ["model"], "moves": "..."},
                "example": "what has happened to the carried example" or "" (nothing, after step 1),
                "handover": "a question?" or "",
                "illustration": false, "cites": ["statement-id"]}]}

Hand-over questions: at least half of the steps before the last (rounded up) end on one; the last step has
none. A step with "handover": "" is linked by the next step's pick-up.

The topic's profile.yaml must say who the learner is (`learner.who`) and what they need the topic for
(`learner.goal`): the reason line is written from them. When either is empty the checks fail and the
builder asks the person; it never guesses them.

Approval: an entry "Storyboard approved: <id>" in the CHANGELOG.md of the course folder (the topic
folder for a note), written by `teach.py log` after the person replied, with the lines
"reply: <their reply, word for word>" and "storyboard.json fingerprint <fp>" and the person's name. The
fingerprint is a hash of storyboard.json's content (not its bytes, so line endings do not matter): any
change after the approval makes it stale.

Which lessons need one: every lesson, intro and note whose script is staged from now on. A lesson whose
grounding form was staged before storyboards existed (its checks/grounding/stage.json has no
"storyboard" record, which forms.py writes at every staging now) and that has no storyboard.json is
exempt; its recorded evidence stands as it is. Staging the grounding or reader form again always needs
an approved, current storyboard.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from facts import name_supported, names_in, numbers_in, sentences  # noqa: E402

PLUGIN = Path(__file__).resolve().parent.parent
LONG_DASH = chr(0x2014)
TOP_KEYS = {"id", "title", "question", "story_style", "style_reason", "why", "after_this_you_can", "carried_example",
            "own_parts", "steps"}
STEP_KEYS = {"title", "idea", "plain", "picture", "example", "handover", "illustration", "cites"}
PICTURE_KEYS = {"on_screen", "new", "moves"}
# One line each: a person reads the whole storyboard in two or three minutes.
WORDS = {"title": 10, "question": 25, "style_reason": 25, "why": 30, "after_this_you_can": 20, "idea": 15,
         "plain": 25, "example": 20, "moves": 20, "handover": 15}
APPROVED = "Storyboard approved: "
FINGERPRINT_LINE = "storyboard.json fingerprint "
REPLY_LINE = "reply: "
# The message the person read (storyboard.md): its own fingerprint, so a "To check" line added later (a new
# rule, the profile's `who` changed) makes the approval stale even when storyboard.json is the same.
MESSAGE_LINE = "storyboard.md fingerprint "
# A statement id as the bundle writes them (agent-run-003), or any word with an underscore, a dot or brackets
# (run_sync, agent.run, run_sync()): not plain words for a person.
ID_LIKE = re.compile(r"\b[a-z][\w-]*-\d{2,}\b|\b\w*_\w*\b|\b\w+\.\w+\b|\w\(\)")


# ---------- files ----------

def path(lesson: Path) -> Path:
    return lesson / "storyboard.json"


def md_path(lesson: Path) -> Path:
    return lesson / "storyboard.md"


def load(lesson: Path) -> dict | None:
    p = path(lesson)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def fingerprint(board: dict) -> str:
    """A hash of the storyboard's content: the same JSON with other spacing or line endings is the same."""
    return hashlib.sha256(json.dumps(board, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:16]


# ---------- which lessons need one ----------

def legacy(lesson: Path) -> bool:
    """The lesson's grounding form was staged before storyboards: its stage.json has no storyboard record."""
    stage = lesson / "checks" / "grounding" / "stage.json"
    if not stage.exists():
        return False
    try:
        return "storyboard" not in json.loads(stage.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False


def required(lesson: Path) -> bool:
    """A storyboard is needed unless the lesson is legacy and has none. Writing one opts a legacy lesson in."""
    return path(lesson).exists() or not legacy(lesson)


# ---------- who it is for ----------

def profile_path(lesson: Path) -> Path:
    import rules
    return rules.topic_of(lesson) / "profile.yaml"


def learner(lesson: Path) -> dict:
    """The profile's learner: `who` (in plain words) and `goal` (what they need the topic for)."""
    import yaml
    p = profile_path(lesson)
    data = (yaml.safe_load(p.read_text(encoding="utf-8")) or {}) if p.exists() else {}
    return data.get("learner") or {}


def learner_problems(lesson: Path) -> list[str]:
    """The reason line and the message to the person are written from the profile, so both fields must be
    there. The builder asks the person; it never guesses them."""
    found, who = [], learner(lesson)
    asks = {"who": "who the learner is, in plain words (for example: branch staff and team leaders, not engineers)",
            "goal": "what the learner needs this topic for, in one line"}
    for k, ask in asks.items():
        if not str(who.get(k) or "").strip():
            found.append(f"{profile_path(lesson)}: learner.{k} is empty. STOP and ask the person {ask}; write "
                         f"their answer there and run this again. Never guess it")
    return found


def handovers_needed(steps: int) -> int:
    """At least half of the steps before the last end on a hand-over question, rounded up."""
    return -(-max(steps - 1, 0) // 2)


# ---------- the checks ----------

def words(text: str) -> int:
    return len(str(text or "").split())


def technical_words(text: str) -> list[str]:
    """Capitalised or technical words after the first word: a capital after the first letter, an acronym or
    a digit. They name something, so a question may use them only where its step's sources do."""
    out = []
    for k, w in enumerate(re.findall(r"[A-Za-z0-9][\w'-]*", re.sub(r"`[^`]*`", " ", text))):
        rest = w if k else w[1:]
        if any(c.isupper() or c.isdigit() for c in rest) or (k and w[:1].isupper()):
            out.append(w)
    return out


def question_problems(question: str, cited: list[dict], own_words: str) -> list[str]:
    """A hand-over question states no fact: one sentence ending in a question mark, at most WORDS words, no
    number (digits, number and counting words), every exact name (backticked) in the step's cited
    statements, and every capitalised word in the step's own words or its cited statements."""
    q = str(question or "").strip()
    found = []
    if not q:
        return ["is empty"]
    if not q.endswith("?") or len(sentences(q)) != 1:
        found.append("is not one sentence ending in a question mark")
    if words(q) > WORDS["handover"]:
        found.append(f"has {words(q)} words (at most {WORDS['handover']})")
    if numbers_in(q):
        found.append(f"states a number ({', '.join(sorted(numbers_in(q)))}): a question states no fact")
    support = " ".join(f"{s.get('text', '')} {(s.get('locator') or {}).get('quote', s.get('quote', ''))}" for s in cited)
    for name in sorted(names_in(q)):
        if not name_supported(name, support):
            found.append(f"names `{name}`, which no statement the step cites has")
    allowed = set(re.findall(r"[\w'-]+", f"{own_words} {support}"))
    new = [w for w in technical_words(q) if w not in allowed]
    if new:
        found.append("has " + ", ".join(f'"{w}"' for w in new) + ", not in the step or its cited statements")
    if LONG_DASH in q:
        found.append("uses the long dash")
    return found


def reason_problems(where: str, text: str, limit: int) -> list[str]:
    """why and after_this_you_can: one sentence each, shown to the learner, so no number and no exact name
    (like a background line: they are not cited)."""
    found = []
    if not str(text or "").strip():
        return [f"{where}: missing"]
    if len(sentences(text)) != 1:
        found.append(f"{where}: is {len(sentences(text))} sentences, the rule is one")
    if words(text) > limit:
        found.append(f"{where}: has {words(text)} words (at most {limit})")
    if numbers_in(text) or names_in(text):
        found.append(f"{where}: carries a number or an exact name; it is not cited, so it states no fact")
    return found


def plain_problems(text: str, ids: set[str]) -> list[str]:
    """A step's plain line, read by the person: one sentence, at most WORDS words, no backticks, no statement
    or part id and nothing that reads like code."""
    t = str(text or "").strip()
    if not t:
        return ["is missing"]
    found = []
    if len(sentences(t)) != 1:
        found.append(f"is {len(sentences(t))} sentences, the rule is one")
    if words(t) > WORDS["plain"]:
        found.append(f"has {words(t)} words (at most {WORDS['plain']})")
    return found + code_problems(t, ids)


def code_problems(text: str, ids: set[str]) -> list[str]:
    """Text the person reads (a plain line, a move): no backticks, no statement or part id, no code."""
    t = str(text or "")
    found = []
    if "`" in t:
        found.append("has backticks; write it in plain words")
    named = sorted({w for w in re.findall(r"[\w.()-]+", t) if w.strip(".()") in ids and not w.strip(".()").isalpha()}
                   | {m.group(0) for m in ID_LIKE.finditer(t)})
    if named:
        found.append("names " + ", ".join(f'"{w}"' for w in named) + "; ids and code stay in storyboard.json")
    return found


def board_problems(board: dict, folder_name: str, statements: dict, style_checks: dict | None,
                   cast: dict | None, needs_picture: bool) -> list[str]:
    """The script checks on a storyboard, run before a person is asked. Empty when it passes."""
    p: list[str] = []
    if not isinstance(board, dict):
        return ["storyboard.json is not an object"]
    for k in sorted(set(board) - TOP_KEYS):
        p.append(f"unknown field \"{k}\" (fields: {', '.join(sorted(TOP_KEYS))})")
    if board.get("id") != folder_name:
        p.append(f"id \"{board.get('id')}\" is not the folder name \"{folder_name}\"")
    for k in ("title", "question", "story_style", "style_reason", "carried_example"):
        if not str(board.get(k) or "").strip():
            p.append(f"{k}: missing")
    for k in ("title", "question", "style_reason"):
        if words(board.get(k)) > WORDS[k]:
            p.append(f"{k}: has {words(board.get(k))} words (at most {WORDS[k]})")
    p += reason_problems("why", board.get("why"), WORDS["why"])
    p += reason_problems("after_this_you_can", board.get("after_this_you_can"), WORDS["after_this_you_can"])
    if style_checks is None:
        p.append(f"story_style \"{board.get('story_style')}\" has no file in story-styles/")
    steps = board.get("steps") if isinstance(board.get("steps"), list) else []
    if not steps:
        p.append("steps: missing")
    elif style_checks:
        lo, hi = style_checks["steps"]
        if not lo <= len(steps) <= hi:
            p.append(f"{len(steps)} steps, the style {board.get('story_style')} asks for {lo} to {hi}")
    example = str(board.get("carried_example") or "").lower()
    cast_ids = set((cast or {}).get("things") or {})
    own = board.get("own_parts") or []
    if not isinstance(own, list):
        p.append("own_parts: a list of part ids")
        own = []
    for part in own:
        if part in cast_ids:
            p.append(f"own_parts: \"{part}\" is a cast part; use the cast's part, not a copy")
    seen: dict[str, int] = {}
    ids = set(statements) | cast_ids | set(own) | {part for st in steps if isinstance(st, dict)
                                                   for part in ((st.get("picture") or {}).get("on_screen") or [])
                                                   if isinstance(st.get("picture"), dict)}
    with_handover = 0
    for i, st in enumerate(steps, 1):
        if not isinstance(st, dict):
            p.append(f"step {i}: not an object")
            continue
        for k in sorted(set(st) - STEP_KEYS):
            if k == "pattern":
                p.append(f"step {i}: \"pattern\" (the without-and-with pattern, plan 14 A4) is not built yet")
            else:
                p.append(f"step {i}: unknown field \"{k}\" (fields: {', '.join(sorted(STEP_KEYS))})")
        title = str(st.get("title") or "")
        if not title.strip():
            p.append(f"step {i}: no title")
        elif style_checks and words(title) > style_checks["max_title_words"]:
            p.append(f"step {i}: title has {words(title)} words (at most {style_checks['max_title_words']})")
        for k in ("idea", "example"):
            if not str(st.get(k) or "").strip():
                # a step where nothing happens to the carried example has `"example": ""` (note 20), but step 1
                # introduces it
                if k == "idea" or i == 1 or st.get(k) != "":
                    p.append(f"step {i}: no {k}")
            elif words(st.get(k)) > WORDS[k]:
                p.append(f"step {i}: {k} has {words(st.get(k))} words (at most {WORDS[k]})")
        for problem in plain_problems(st.get("plain"), ids):
            p.append(f"step {i}: plain {problem}")
        if not isinstance(st.get("illustration", False), bool):
            p.append(f"step {i}: illustration is true (the step uses an invented example) or false")
        if example and str(st.get("example") or "").strip() and example not in str(st.get("example")).lower():
            p.append(f"step {i}: the example line does not name the carried example \"{board.get('carried_example')}\"")
        cites = st.get("cites") if isinstance(st.get("cites"), list) else None
        if cites is None:
            p.append(f"step {i}: cites must be a list of statement ids")
            cites = []
        cited = []
        for cid in cites:
            s = statements.get(cid)
            if s is None:
                p.append(f"step {i}: cites unknown statement {cid}")
            elif s.get("verification") != "verified" or s.get("freshness") != "current":
                p.append(f"step {i}: cites {cid}, which is {s.get('verification')}/{s.get('freshness')}")
            else:
                cited.append(s)
        own_words = " ".join(str(st.get(k) or "") for k in ("title", "idea", "example")) + " " + str(board.get("carried_example") or "")
        if "handover" not in st and i < len(steps):
            p.append(f"step {i}: no handover (a question, or \"\" when the next step picks up without one)")
        elif i < len(steps) and str(st.get("handover") or "").strip():
            with_handover += 1
            for problem in question_problems(st.get("handover"), cited, own_words):
                p.append(f"step {i}: the hand-over question {problem}")
        elif i == len(steps) and str(st.get("handover") or "").strip():
            p.append(f"step {i}: the last step has no hand-over question; it answers the opening question")
        pic = st.get("picture")
        if pic is None:
            if needs_picture:
                p.append(f"step {i}: no picture (on_screen, new, moves)")
            continue
        if not isinstance(pic, dict):
            p.append(f"step {i}: picture is an object with on_screen, new and moves")
            continue
        for k in sorted(set(pic) - PICTURE_KEYS):
            p.append(f"step {i}: picture: unknown field \"{k}\" (fields: {', '.join(sorted(PICTURE_KEYS))})")
        on = pic.get("on_screen") if isinstance(pic.get("on_screen"), list) else None
        new = pic.get("new") if isinstance(pic.get("new"), list) else None
        if not on:
            p.append(f"step {i}: picture.on_screen lists the parts on screen")
            continue
        if new is None:
            p.append(f"step {i}: picture.new lists the parts new in this step ([] for none)")
            new = []
        if words(pic.get("moves")) > WORDS["moves"]:
            p.append(f"step {i}: picture.moves has {words(pic.get('moves'))} words (at most {WORDS['moves']})")
        for problem in code_problems(pic.get("moves"), ids):   # the person reads it: "On screen:" in storyboard.md
            p.append(f"step {i}: picture.moves {problem}")
        if cast is not None:
            for part in on:
                if part not in cast_ids and part not in own:
                    p.append(f"step {i}: part \"{part}\" is neither in the course cast nor in own_parts")
        for part in new:
            if part not in on:
                p.append(f"step {i}: new part \"{part}\" is not in on_screen")
            elif part in seen:
                p.append(f"step {i}: part \"{part}\" is new again; it arrived in step {seen[part]}")
        for part in on:
            if part not in seen and part not in new:
                p.append(f"step {i}: part \"{part}\" arrives here; list it in new")
        for part, first in seen.items():
            if part not in on:
                p.append(f"step {i}: part \"{part}\" (from step {first}) is gone; parts stay to the end, dimmed if need be")
        for part in on:
            seen.setdefault(part, i)
    if steps and with_handover < handovers_needed(len(steps)):
        p.append(f"{with_handover} of the {len(steps) - 1} steps before the last end on a hand-over question; "
                 f"at least {handovers_needed(len(steps))} must (half, rounded up)")
    if steps and not any(isinstance(st, dict) and st.get("cites") for st in steps):
        p.append("no step cites a statement")
    text = json.dumps(board, ensure_ascii=False)
    if LONG_DASH in text:
        p.append("uses the long dash; use a plain hyphen")
    return p


def warnings(board: dict, statements: dict | None = None) -> list[str]:
    """Lines to look at that do not fail: a step that cites nothing must state no fact (as in check-script),
    and every review point the person is asked about in storyboard.md (review_points)."""
    return ([f"step {i} cites nothing; it must state no fact about the subject"
             for i, st in enumerate(board.get("steps") or [], 1) if isinstance(st, dict) and not st.get("cites")]
            + [f"step {i}: {why}" for i, why in review_points(board, statements)])


# A step that cites statements from more than this many topics (concepts) of the knowledge base may hold more
# than one idea (plan 14, decided 2026-12-06: the person decides the steps at the storyboard, so the script
# names such a step for them to look at). One signal only: the wording of the idea line is not read.
TOPICS_PER_STEP = 1


def step_topics(step: dict, statements: dict) -> list[str]:
    """The topics (statement concepts) a step's citations come from, in plain words."""
    return sorted({str(statements[c]["concept"]).replace("-", " ") for c in step.get("cites") or []
                   if c in statements and statements[c].get("concept")})


def review_points(board: dict, statements: dict | None = None) -> list[tuple[int, str]]:
    """(step, reason) for each step but the last that cites statements from more than TOPICS_PER_STEP topics
    of the knowledge base: it may hold more than one idea. The last step answers the question and draws the
    lesson together, so it is not asked about. No statements, no points. They do not fail: storyboard.md asks
    the person to look at each one (one line per step), and their approval settles it."""
    if not statements:
        return []
    steps = board.get("steps") or []
    out = []
    for i, st in enumerate(steps[:-1], 1):
        if not isinstance(st, dict):
            continue
        topics = step_topics(st, statements)
        if len(topics) > TOPICS_PER_STEP:
            out.append((i, f"may hold more than one idea (it draws on {len(topics)} topics: {', '.join(topics)})"))
    return out


def check(lesson: Path) -> list[str]:
    """board_problems for a lesson as it stands: its topic's statements, its story style, its course cast."""
    import rules
    import teach
    import yaml
    board = load(lesson)
    if board is None:
        return [f"no {path(lesson)}: write it first (skill write-script, step 2)"]
    style_file = PLUGIN / "story-styles" / f"{board.get('story_style')}.yaml"
    style = yaml.safe_load(style_file.read_text(encoding="utf-8"))["checks"] if style_file.exists() else None
    course = rules.course_folder(lesson)
    cast = teach.read_json(course / "cast.json") if course and (course / "cast.json").exists() else None
    statements = teach.load_bundle(rules.topic_of(lesson))["statements"]
    return (learner_problems(lesson)
            + board_problems(board, lesson.name, statements, style, cast, needs_picture=course is not None))


# ---------- the script against the storyboard ----------

def last_body_sentence(step: dict) -> str:
    said = [s for para in step.get("body", []) for s in sentences(para)]
    return said[-1] if said else ""


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", str(text or "")).strip()


def script_mismatches(board: dict, script: dict) -> list[str]:
    """script.json must tell the approved story: the same steps in the same order with the same cited
    statements, an `illustration` on exactly the steps the storyboard marks, and the same style, reason line
    and carried example. A reworded title or hand-over question needs no new approval (check-script holds
    the script's own questions to the hand-over rules). Each line names both ways out."""
    out = []
    way = ("change script.json to match storyboard.json, or change storyboard.json, run teach.py "
           "check-storyboard and get it approved again")
    for k in ("story_style", "why", "after_this_you_can"):
        if norm(script.get(k)) != norm(board.get(k)):
            out.append(f"{k} differs from the approved storyboard ({way})")
    if board.get("carried_example") and board["carried_example"] not in (script.get("carried_example") or []):
        out.append(f"carried_example does not list \"{board['carried_example']}\" from the storyboard ({way})")
    bs, ss = board.get("steps") or [], script.get("steps") or []
    if len(bs) != len(ss):
        out.append(f"the script has {len(ss)} steps, the approved storyboard {len(bs)} ({way})")
    for i, (b, s) in enumerate(zip(bs, ss), 1):
        if sorted(b.get("cites") or []) != sorted(s.get("cites") or []):
            out.append(f"step {i}: cites {sorted(s.get('cites') or [])}, the storyboard {sorted(b.get('cites') or [])} ({way})")
        if bool(b.get("illustration")) != bool(str(s.get("illustration") or "").strip()):
            has = "has an illustration" if s.get("illustration") else "has no illustration"
            marks = "marks one" if b.get("illustration") else "marks none"
            out.append(f"step {i}: the script {has}, the storyboard {marks} ({way})")
    return out


def ends_on_question(step: dict) -> bool:
    return last_body_sentence(step).rstrip().endswith("?")


def script_handover_problems(script: dict) -> list[str]:
    """The script's own hand-over questions (plan 14, A3, as decided 2026-12-06): at least half of the steps
    before the last end on one, rounded up, and the last step does not. Their wording is held to the
    question rules sentence by sentence (settle.classify, class hand-over)."""
    steps = script.get("steps") or []
    out = []
    ending = [i for i, st in enumerate(steps[:-1], 1) if ends_on_question(st)]
    need = handovers_needed(len(steps))
    if len(ending) < need:
        out.append(f"{len(ending)} of the {len(steps) - 1} steps before the last end on a hand-over question; at "
                   f"least {need} must (half, rounded up). End a step's body on a short question the next step answers")
    if steps and ends_on_question(steps[-1]):
        out.append(f"step {len(steps)}, the last step, ends on a question; it answers the opening question instead")
    return out


# ---------- approval ----------

def approval_folder(lesson: Path) -> Path:
    """Where the approval is logged: the course folder (a lesson or the intro), else the topic (a note)."""
    if lesson.parent.name == "lessons" and (lesson.parent.parent / "course.json").exists():
        return lesson.parent.parent
    if (lesson.parent / "course.json").exists():
        return lesson.parent
    return next((p for p in [lesson.resolve(), *lesson.resolve().parents] if (p / "topic.yaml").exists()), lesson.parent)


def entries(folder: Path) -> list[dict]:
    """Every changelog entry of folder, newest first: date, title, lines and by."""
    p = folder / "CHANGELOG.md"
    if not p.exists():
        return []
    out = []
    for block in re.split(r"^## ", p.read_text(encoding="utf-8"), flags=re.M)[1:]:
        head, *rest = block.splitlines()
        date, _, title = head.partition(" - ")
        lines = [ln[2:].strip() for ln in rest if ln.startswith("- ")]
        by = next((ln[len("By:"):].strip() for ln in lines if ln.startswith("By:")), "")
        out.append({"date": date.strip(), "title": title.strip(), "by": by,
                    "lines": [ln for ln in lines if not ln.startswith("By:")]})
    return out


def is_person(who: str) -> bool:
    from forms import PEOPLE_NOT   # the same names the question set approval refuses (verify_stage)
    return who.strip().lower() not in PEOPLE_NOT


def message_fingerprint(text: str) -> str:
    return hashlib.sha256(text.replace("\r\n", "\n").encode("utf-8")).hexdigest()[:16]


def log_command(lesson: Path, board: dict) -> str:
    folder = approval_folder(lesson)
    md = md_path(lesson)
    seen = message_fingerprint(md.read_text(encoding="utf-8")) if md.exists() else "<run teach.py check-storyboard first>"
    return (f"python \"${{CLAUDE_PLUGIN_ROOT}}/scripts/teach.py\" log {folder.as_posix()} --title "
            f"\"{APPROVED}{lesson.name}\" --line \"{REPLY_LINE}<the person's reply, word for word>\" "
            f"--line \"{FINGERPRINT_LINE}{fingerprint(board)}\" --line \"{MESSAGE_LINE}{seen}\" "
            f"--who \"<the person's name>\"")


def reply_of(entry: dict) -> str:
    return next((ln[len(REPLY_LINE):].strip() for ln in entry["lines"] if ln.startswith(REPLY_LINE)), "")


def approval(lesson: Path) -> tuple[bool, str]:
    """(ok, why): the newest "Storyboard approved: <id>" entry is by a person and has the current fingerprint,
    and storyboard.md was written from this storyboard."""
    board = load(lesson)
    if board is None:
        return False, (f"no {path(lesson)}: write it (skill write-script, step 2), run teach.py check-storyboard, "
                       "and send the person the text of storyboard.md")
    found = check(lesson)
    if found:
        return False, (f"the storyboard checks fail ({len(found)}: {'; '.join(found[:3])}"
                       f"{'; ...' if len(found) > 3 else ''}): run teach.py check-storyboard")
    fp = fingerprint(board)
    md = md_path(lesson)
    who = str(learner(lesson).get("who") or "")
    if not md.exists() or md.read_text(encoding="utf-8").replace("\r\n", "\n") != render(board, who, topic_statements(lesson)):
        return False, (f"{md} is missing or was not written from this storyboard.json and profile: run teach.py "
                       "check-storyboard")
    folder = approval_folder(lesson)
    found = [e for e in entries(folder) if e["title"] == APPROVED + lesson.name]   # newest first
    if not found:
        return False, (f"no \"{APPROVED}{lesson.name}\" entry in {folder / 'CHANGELOG.md'}: send the person the "
                       f"text of storyboard.md; when they reply \"Approve\", run {log_command(lesson, board)}")
    newest = found[0]
    if not is_person(newest["by"]):
        return False, (f"the newest \"{APPROVED}{lesson.name}\" entry ({newest['date']}) is by \"{newest['by']}\", "
                       "not a person: a person approves the storyboard")
    reply = reply_of(newest)
    if not reply or reply.startswith("<") or not re.search(r"\bapprove", reply, re.I):
        return False, (f"the newest \"{APPROVED}{lesson.name}\" entry ({newest['date']}) has no \"{REPLY_LINE}...\" "
                       "line with the person's reply word for word, saying Approve: record it only after they "
                       f"replied, with their own words: {log_command(lesson, board)}")
    if FINGERPRINT_LINE + fp not in newest["lines"]:
        return False, (f"stale: storyboard.json changed after the approval of {newest['date']} by {newest['by']}; "
                       f"send the person the text of storyboard.md again; when they reply \"Approve\", run "
                       f"{log_command(lesson, board)}")
    if MESSAGE_LINE + message_fingerprint(md.read_text(encoding="utf-8")) not in newest["lines"]:
        return False, (f"stale: storyboard.md is not the message the person approved on {newest['date']} (a line "
                       "was added or changed, such as a new \"To check\" line); send the person the text of "
                       f"storyboard.md again; when they reply \"Approve\", run {log_command(lesson, board)}")
    return True, f"approved by {newest['by']} on {newest['date']} (reply: \"{reply}\"), fingerprint {fp}"


# ---------- storyboard.md ----------

def topic_statements(lesson: Path) -> dict:
    import rules
    import teach
    return teach.load_bundle(rules.topic_of(lesson))["statements"]


def render(board: dict, who: str, statements: dict | None = None) -> str:
    """The message a person reads and answers: who the lesson is for, what they will be able to do, one plain
    line per step (ending "On screen: <moves>." when the step has a move), at most one "To check" line per
    step (a step with an invented example, a step that may hold more than one idea: review_points; a step with both gets one line that asks both), and how to answer. Part
    names, statement ids and hand-over questions stay in storyboard.json. One small line at the bottom ties it
    to the storyboard."""
    def one(text) -> str:
        return re.sub(r"\s+", " ", str(text or "")).strip()

    def sentence(text) -> str:
        text = one(text)
        return text if text[-1:] in ".?!" else text + "."

    steps = [st for st in board.get("steps") or [] if isinstance(st, dict)]
    lines = [f"Please approve the story for \"{one(board.get('title')) or board.get('id', '')}\" before it is built. "
             "It takes about 2 minutes.", "",
             f"Who it is for: {sentence(who)}",
             f"They will be able to: {sentence(board.get('after_this_you_can'))}", "",
             "The story:"]
    # what moves is shown too, so the person approves the movements the page must draw (delegate, 2026-12-07)
    lines += [f"{i}. {one(st.get('title'))} - {sentence(st.get('plain'))}"
              + (f" On screen: {sentence(moves)}" if (moves := one((st.get('picture') or {}).get('moves'))) else "")
              for i, st in enumerate(steps, 1)]
    lines += ["", TITLES_LINE]
    points = dict(review_points(board, statements))
    checks = []
    for i, st in enumerate(steps, 1):
        asks = []   # at most one "To check" line per step: what to look at, in this order
        if st.get("illustration") is True:
            asks.append(("uses an invented example, marked on screen as invented. Is it fair to the real thing?"))
        if i in points:
            asks.append(f"{points[i]}. Keep it as one step, or say how to split it.")
        absolute = absolute_words(st.get("title"))
        if absolute:
            asks.append(f"has an absolute word in its title ({', '.join(repr(w) for w in absolute)}). The title is "
                        "kept as written and is not fact-checked later. Keep it, or change it.")
        if asks:
            checks.append(f"To check: step {i} ({one(st.get('title'))}) " + asks[0]
                          + "".join(f" It also {a}" for a in asks[1:]))
    if checks:
        lines.append("")
        lines += checks
    lines += ["", 'Reply "Approve", or give the step number and what to change.', "",
              f"(storyboard.md, written by script from storyboard.json; do not edit by hand. Fingerprint "
              f"{fingerprint(board)}.)"]
    return "\n".join(lines) + "\n"


# Step titles are the person's: kept as approved and not fact-checked later (decided 2026-12-07, RULES.md
# rule 11a). The message says so, and names a title with an absolute word, which only the person can let stand.
TITLES_LINE = ("The step titles are kept as you approve them and are not fact-checked later, so their wording is "
               "yours; the sentences under them are checked against the sources.")
ABSOLUTE = re.compile(r"\b(nothing|never|every|always|all|only)\b", re.I)


# Words that only say how or where something moves; a move is judged by what travels and between which parts.
MOTION = {"between", "through", "until", "wait", "back", "into", "onto", "toward", "across", "along", "around",
          "loop", "travel", "move", "goes", "come", "pass", "carry", "send", "sent", "return"}


def absolute_words(title) -> list[str]:
    return list(dict.fromkeys(w.lower() for w in ABSOLUTE.findall(str(title or ""))))


def approved_titles(board: dict | None) -> dict[int, str]:
    """step -> its title as the storyboard has it (the person approves the storyboard with these titles)."""
    return {i: re.sub(r"\s+", " ", str(st.get("title") or "")).strip()
            for i, st in enumerate((board or {}).get("steps") or [], 1) if isinstance(st, dict)}


def moves_advisories(board: dict, statements: dict, labels: list[str]) -> list[str]:
    """Advisory: a word of a step's `picture.moves` that neither the step's cited statements nor a part's label
    say. A packet the page draws must be something the cited statements say travels (scene form S3), so a move
    no statement backs is one the scene checker will block after the person approved it."""
    from facts import content_words
    names = content_words(" ".join(labels) + " " + str(board.get("carried_example") or ""))
    out = []
    for i, st in enumerate(board.get("steps") or [], 1):
        moves = str(((st or {}).get("picture") or {}).get("moves") or "") if isinstance(st, dict) else ""
        if not moves.strip():
            continue
        parts = content_words(" ".join(str(p).replace("-", " ") for p in (st.get("picture") or {}).get("on_screen") or []))
        said = content_words(" ".join(statements[c].get("text", "") + " " + statements[c].get("locator", {}).get("quote", "")
                                      for c in st.get("cites") or [] if c in statements))
        known = said | names | parts | MOTION
        # the stemmer leaves "respons" from "responses" and "response" from "response": a shared start counts
        missing = sorted(w for w in content_words(moves) - known
                         if not any(len(k) >= 4 and (k.startswith(w) or w.startswith(k)) for k in known))
        # name the words as the move writes them, not their stems
        missing = list(dict.fromkeys(w for w in re.findall(r"[A-Za-z][A-Za-z_'-]*", moves)
                                     if content_words(w) & set(missing))) or missing
        if missing:
            out.append(f"step {i}: picture.moves \"{moves}\" uses {', '.join(missing)}, which neither the step's "
                       "cited statements nor a part's label say; the scene checker passes a packet only when the "
                       "cited statements say it travels (S3): reword the move, or cite the statement that says it")
    return out


def cast_labels(lesson: Path) -> list[str]:
    """The labels (and general labels) of the lesson's course cast, empty for a lesson outside a course."""
    import rules
    import teach
    course = rules.course_folder(lesson)
    cast = teach.read_json(course / "cast.json") if course and (course / "cast.json").exists() else {}
    return [str(t.get(k)) for t in (cast.get("things") or {}).values() if isinstance(t, dict)
            for k in ("label", "general_label") if t.get(k)]


def write_md(lesson: Path, board: dict, who: str, statements: dict | None = None) -> Path:
    md_path(lesson).write_bytes(render(board, who, statements).encode("utf-8"))   # the same bytes on every system
    return md_path(lesson)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["md"])
    ap.add_argument("folder", type=Path)
    ap.add_argument("--who", required=True, help="who the lesson is for, in plain words (a topic's learner.who)")
    ap.add_argument("--topic", type=Path, help="the topic whose statements the storyboard cites")
    a = ap.parse_args()
    board = load(a.folder)
    if board is None:
        print(f"no {path(a.folder)}")
        return 1
    statements = None
    if a.topic:
        import teach
        statements = teach.load_bundle(a.topic)["statements"]
    print(f"wrote {write_md(a.folder, board, a.who, statements)} (fingerprint {fingerprint(board)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
