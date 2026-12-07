"""Settle sentences by script before any checker reads them. Standard library only, no model.

Every sentence of a script (title, paragraphs, key idea) gets one class:

  settled         a near-verbatim match of one clause of a cited statement: the same words, numbers,
                  names and qualifiers. No checker reads it.
  course-meta     a sentence about the course itself ("The first lesson shows ...", "This course does
                  not cover ..."). Checked against the course plan here. No checker reads it.
  judge           everything else. Only these go to a checker.

Qualifier rule (a script failure): when a sentence is drawn mainly from one clause of a cited
statement, every qualifier in that clause ("by default", "can", "if specified", a scope phrase the
topic lists in profile.yaml `grounding.qualifiers`) must be in the sentence too.

  python <plugin>/scripts/settle.py <lesson-dir> [--json]      print the class of every sentence

The fingerprint of a unit (fingerprints()) is what forms.py uses to keep a verdict until the unit
changes: a sentence is its normalised text plus its step's cited statements; a step is its text,
background and narration (course-meta sentences left out); the lesson is its question, the order of
its steps and its last step.
"""
from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from facts import content_words, name_supported, names_in, numbers_in, sentences  # noqa: E402

SETTLED_COVER = 0.9        # share of the sentence's words found, in order, in one statement clause
SETTLED_CLAUSE = 0.85      # share of that clause's words the sentence keeps
SETTLED_EXTRA = 2          # at most this many sentence words that are not in the clause
DRAWN_COVER = 0.6          # a sentence is "drawn from" a clause above this share (the qualifier rule fires)
DRAWN_MIN = 4              # ... and with at least this many matched words
# The only words a settled sentence may add to its clause: words that carry no fact of their own.
FILLER = set("a an the this that these those it its they their and also".split())
REACH = 4                  # qualifier words this far before or after the matched words still belong to them

# One row per qualifier: (name, the spellings that find it in a statement clause, the spellings that
# keep it in the sentence). Earlier rows win: "if" inside "if specified" is not found a second time.
QUALIFIER_GROUPS = [
    ("by default", ("by default", "default", "defaults"), ("by default", "default", "defaults", "defaulting")),
    # "if specified" is kept by any word that marks the thing as optional or as given in this case.
    ("if specified", ("if specified", "if provided"),
     ("if specified", "if provided", "if given", "optional", "can", "may", "given", "specified")),
    ("can", ("can", "may", "might", "could"), ("can", "may", "might", "could", "able")),
    ("optional", ("optional", "optionally"), ("optional", "optionally")),
    ("if", ("if", "unless"), ("if", "unless", "when")),
    ("only", ("only",), ("only", "just", "solely")),
    ("virtually", ("virtually",), ("virtually", "almost", "nearly")),
    ("usually", ("usually", "typically", "generally", "often"), ("usually", "typically", "generally", "often")),
]
# "in the example" is not in the list: the documentation ends many general statements with
# "in the example `x()`", and whether dropping it misleads is a judgement (form question G4).

META_START = re.compile(
    r"^(?:in |by )?(?:this|the|each|every|our|that|a) "
    r"(?:(?:first|second|third|fourth|fifth|next|last|previous|earlier|later|final) )?(?:course|lesson)s?\b"
    r"|^every (?:fact|step|statement|sentence) in (?:this|the) (?:course|lesson)\b"
    r"|^(?:this|the) (?:course|lesson)'s\b")
ORDINALS = {"first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5}
META_WORDS = set("""course lesson lessons show shows teach teaches cover covers follow follows turning leave leaves
documentation begin let how what tie tied passage exact version built list lists source sources
first second third fourth fifth next last final previous earlier later""".split())
NEGATIVE = re.compile(r"\b(?:does not|do not|doesn't|don't|will not|won't) (?:cover|teach|show)|\bleaves? .* to the documentation|\bnot taught\b")


# ---------- words ----------

def flat(text: str) -> str:
    text = str(text or "").replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    text = re.sub(r"[`*]", "", text)
    return re.sub(r"\s+", " ", text).strip().lower()


def tokens(text: str) -> list[str]:
    """Lower-case words; a name such as result.output or run_sync() stays one token."""
    return re.findall(r"[a-z0-9@]+(?:['_.][a-z0-9]+)*(?:\(\))?", flat(text))


def sha(data) -> str:
    return hashlib.sha256(json.dumps(data, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def norm_sentence(text: str) -> str:
    return " ".join(tokens(text))


# ---------- clauses and matching ----------

def clauses(statement: dict) -> list[str]:
    """The sentences of a statement's text and of its quote (a statement is one or two of them)."""
    out = []
    for part in (statement.get("text", ""), statement.get("quote", "")):
        out += [s for s in sentences(re.sub(r"\s+", " ", part)) if tokens(s)]
    return out


def match(sentence: str, clause: str) -> dict:
    a, b = tokens(sentence), tokens(clause)
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    blocks = [m for m in sm.get_matching_blocks() if m.size]
    got = sum(m.size for m in blocks)
    kept = {i for m in blocks for i in range(m.a, m.a + m.size)}
    return {"cover": got / len(a) if a else 0.0, "clause_cover": got / len(b) if b else 0.0,
            "matched": got, "extra": len(a) - got, "a": a, "b": b,
            "extra_words": [w for i, w in enumerate(a) if i not in kept],
            "span": (blocks[0].b, blocks[-1].b + blocks[-1].size) if blocks else (0, 0)}


def best_clause(sentence: str, cited: list[dict]) -> tuple[dict | None, str, dict]:
    best = (None, "", {"cover": 0.0, "matched": 0})
    for s in cited:
        for c in clauses(s):
            m = match(sentence, c)
            if (m["cover"], m["matched"]) > (best[2]["cover"], best[2]["matched"]):
                best = (s, c, m)
    return best


def has_phrase(words: list[str], phrase: str) -> bool:
    p = phrase.split()
    return any(words[i:i + len(p)] == p for i in range(len(words) - len(p) + 1))


def dropped_qualifiers(sentence: str, clause: str, m: dict, extra: list[str]) -> list[str]:
    """Qualifiers in the clause near the matched words that the sentence does not keep."""
    lo, hi = m["span"]
    # The reach stops at a comma, semicolon or colon: "an optional default model, and the model can also be
    # specified when running" does not put "default" on the second part.
    starts, k = [], 0
    for piece in re.split(r"[,;:]", flat(clause)):
        starts.append(k)
        k += len(tokens(piece))
    seg_lo = max(s for s in starts if s <= lo)
    seg_hi = min([s for s in starts if s >= hi] + [len(m["b"])])
    window = m["b"][max(seg_lo, lo - REACH): min(seg_hi, hi + REACH)]
    said = m["a"]
    out, used = [], set()
    for q in (q.lower() for q in extra):   # a topic's scope phrase covers its whole clause
        if has_phrase(m["b"], q) and not has_phrase(said, q):
            out.append(q)
    for name, finds, keeps in QUALIFIER_GROUPS:
        spans = {(i, i + len(f.split())) for f in finds for i in range(len(window))
                 if window[i:i + len(f.split())] == f.split()}
        spans = {s for s in spans if not used & set(range(*s))}
        if not spans:
            continue
        used.update(j for s in spans for j in range(*s))
        if not any(has_phrase(said, k) for k in keeps):
            out.append(name)
    return out


# ---------- course-meta ----------

def is_meta(sentence: str) -> bool:
    text = flat(sentence)
    return bool(META_START.match(text)) and not numbers_in(re.sub(r"\b(?:first|second|third|fourth|fifth)\b", "", text)) \
        and not names_in(sentence)


def meta_problems(sentence: str, plan: dict) -> list[str]:
    """A course-meta sentence must name a lesson that exists and say what the plan says about it."""
    text = flat(sentence)
    n = len(plan.get("lessons", []))
    out = []
    for word, k in ORDINALS.items():
        if re.search(rf"\b{word} lesson\b", text) and k > n:
            out.append(f"names the {word} lesson; the course has {n}")
    words = content_words(text) - META_WORDS
    if not words:
        return out
    if NEGATIVE.search(text):
        support = plan.get("gaps", "")
        if len(words & content_words(support)) < min(2, len(words)):
            out.append("says the course leaves something out, and the plan's gaps do not list it")
        return out
    k = next((v for w, v in ORDINALS.items() if re.search(rf"\b{w} lesson\b", text)), None)
    if re.search(r"\b(?:last|final) lesson\b", text):
        k = n
    support = plan.get("lesson_text", {}).get(k, "") if k else plan.get("text", "")
    if not words & content_words(support):
        out.append(f"shares no word with what the plan says of {'lesson ' + str(k) if k else 'the course'}")
    return out


def course_plan(lesson: Path) -> dict:
    """What a course-meta sentence is checked against: the course plan and the course's lesson scripts."""
    course = lesson.parent.parent if lesson.parent.name == "lessons" else lesson.parent
    plan_md = course / "course-plan.md"
    meta = json.loads((course / "course.json").read_text(encoding="utf-8")) if (course / "course.json").exists() else {}
    text = plan_md.read_text(encoding="utf-8") if plan_md.exists() else ""
    gaps = text[text.lower().find("gaps"):] if "gaps" in text.lower() else ""
    lesson_text = {}
    for k, slug in enumerate(meta.get("lessons", []), 1):
        rows = [ln for ln in text.splitlines() if re.match(rf"\|\s*{k}\s*\|", ln) or re.search(rf"\blesson {k}\b", ln, re.I)]
        script = course / "lessons" / slug / "script.json"
        extra = []
        if script.exists():
            d = json.loads(script.read_text(encoding="utf-8"))
            extra = [d.get("title", ""), d.get("question", ""), d.get("answer", "")] + [s.get("title", "") for s in d.get("steps", [])]
        lesson_text[k] = "\n".join(rows + extra)
    return {"lessons": meta.get("lessons", []), "text": text + "\n" + "\n".join(lesson_text.values()),
            "gaps": gaps, "lesson_text": lesson_text}


# ---------- classify ----------

def classify_sentence(sentence: str, cited: list[dict], plan: dict | None, extra_qualifiers: list[str]) -> dict:
    if is_meta(sentence):
        problems = meta_problems(sentence, plan) if plan is not None else []
        return {"class": "course-meta", "problems": [f"course-meta: {p}" for p in problems]}
    s, clause, m = best_clause(sentence, cited)
    out = {"class": "judge", "problems": [], "statement": s["id"] if s else "", "cover": round(m["cover"], 2)}
    if s is None:
        return out
    out["drawn"] = m["cover"] >= DRAWN_COVER and m["matched"] >= DRAWN_MIN
    out["kept"] = round(m["clause_cover"], 2)   # share of the clause's words the sentence keeps, in order
    if out["drawn"]:
        dropped = dropped_qualifiers(sentence, clause, m, extra_qualifiers)
        if dropped:
            out["problems"].append(f"qualifier: drops \"{', '.join(dropped)}\" from {s['id']} (\"{clause[:90]}\")")
    support = s.get("text", "") + " " + s.get("quote", "")
    if (not out["problems"] and m["cover"] >= SETTLED_COVER and m["clause_cover"] >= SETTLED_CLAUSE
            and m["extra"] <= SETTLED_EXTRA and set(m["extra_words"]) <= FILLER
            and numbers_in(sentence) <= numbers_in(clause)
            and all(name_supported(n, support) for n in names_in(sentence))):
        out["class"] = "settled"
    return out


TITLE_MIN = 2   # a step title is "drawn from" a clause when it keeps at least this many of its words in order,
# not counting these small words
TITLE_SMALL = FILLER | set("is are be was for of to in on at by with or as".split())


def title_qualifiers(script: dict, statements: dict, extra_qualifiers: list[str] | None = None,
                     titles: dict[int, str] | None = None) -> list[str]:
    """A step title is a short label, so the sentence rule (DRAWN_MIN matched words) rarely reaches it. A title
    that keeps TITLE_MIN or more words of a cited statement's clause, near a qualifier of that clause it does
    not keep, may claim more than the statement (form question G4). Advisory: a label may leave a condition to
    the step's body. A title the person approved with the storyboard (titles) is theirs and is skipped."""
    out = []
    for i, step in enumerate(script.get("steps", []), 1):
        title = step.get("title", "")
        if titles and re.sub(r"\s+", " ", title).strip() == titles.get(i):
            continue
        seen = set()
        for s in (statement_view(statements[c]) for c in step.get("cites", []) if c in statements):
            for clause in clauses(s):
                m = match(title, clause)
                kept = [w for k, w in enumerate(m["a"]) if w not in m["extra_words"] and w not in TITLE_SMALL]
                if len(kept) < TITLE_MIN:
                    continue
                for q in dropped_qualifiers(title, clause, m, extra_qualifiers or []):
                    if (s["id"], q) not in seen:
                        seen.add((s["id"], q))
                        out.append(f"step {i} title \"{title}\" may drop \"{q}\" from {s['id']} (\"{clause[:80]}\"); "
                                   "keep it in the title, or word the title so it claims no more (G4)")
    return out


def statement_view(s: dict) -> dict:
    return {"id": s["id"], "text": s["text"], "quote": s.get("locator", {}).get("quote", s.get("quote", ""))}


def lesson_units(script: dict) -> list[dict]:
    """The sentence units, in the order and with the ids forms.py gives them (step.n). The last sentence
    of a step's body is marked `last_body` (where a hand-over question stands)."""
    out = []
    for i, step in enumerate(script["steps"], 1):
        texts = [step["title"]] + step["body"] + ([step["note"]["text"]] if step.get("note") else [])
        body_count = sum(len(sentences(p)) for p in step["body"])
        last = len(sentences(step["title"])) + body_count
        n = 0
        for t in texts:
            for sentence in sentences(t):
                n += 1
                out.append({"id": f"{i}.{n}", "step": i, "text": sentence, "cites": step.get("cites", []),
                            **({"last_body": True} if body_count and n == last else {})})
    return out


def handover_row(u: dict, step: dict, cited: list[dict]) -> dict:
    """A hand-over question (plan 14, A3): in a lesson with a storyboard, the last body sentence of a step
    before the last, when it is a question. It states no fact, so no checker reads it as one; the script
    holds it to the question rules (storyboard.question_problems) against the rest of the step and its cited
    statements, and the step after it is asked whether it picks the question up (G13)."""
    import storyboard
    said = [s for p in step["body"] for s in sentences(p)][:-1]
    own = " ".join([step.get("title", "")] + said)
    return {"class": "hand-over", "statement": "",
            "problems": [f"hand-over question {p}" for p in storyboard.question_problems(u["text"], cited, own)]}


def is_approved_title(unit: dict, script: dict, titles: dict[int, str] | None) -> bool:
    """The unit is its step's title, word for word the title of that step in the storyboard (decided 2026-12-07)."""
    if not titles or unit["id"] != f"{unit['step']}.1":
        return False
    own = re.sub(r"\s+", " ", str(script["steps"][unit["step"] - 1].get("title") or "")).strip()
    return bool(own) and own == titles.get(unit["step"]) and unit["text"].strip() == own


def classify(script: dict, statements: dict, plan: dict | None, extra_qualifiers: list[str] | None = None,
             story: bool = False, titles: dict[int, str] | None = None) -> list[dict]:
    """story: the lesson has a storyboard. Then the last body sentence of a step before the last is class
    `hand-over` when it ends in a question mark; any other sentence, a question or not, is classed as
    before."""
    rows = []
    last_step = len(script["steps"])
    for u in lesson_units(script):
        cited = [statement_view(statements[c]) for c in u["cites"] if c in statements]
        if story and u.get("last_body") and u["step"] < last_step and u["text"].rstrip().endswith("?"):
            rows.append({**u, **handover_row(u, script["steps"][u["step"] - 1], cited)})
            continue
        if is_approved_title(u, script, titles):
            # RULES.md rule 11a: the person approved this title with the storyboard; it is their label for the
            # step, kept as written and not fact-checked (no number or exact name, as for any title: teach.py)
            rows.append({**u, "class": "title", "statement": "", "problems": []})
            continue
        rows.append({**u, **classify_sentence(u["text"], cited, plan, extra_qualifiers or [])})
    for i, step in enumerate(script["steps"], 1):   # narration: only its course-meta sentences are classed
        for sentence in sentences(step.get("narration") or ""):
            if is_meta(sentence):
                rows.append({"id": f"step {i} narration", "step": i, "text": sentence, "cites": step.get("cites", []),
                             "class": "course-meta", "problems": [f"course-meta: {p}" for p in meta_problems(sentence, plan)]
                             if plan is not None else []})
    return rows


def strip_meta(text: str | None) -> str | None:
    """Narration as a checker sees it: course-meta sentences left out."""
    if not text:
        return text
    return " ".join(s for s in sentences(text) if not is_meta(s))


# ---------- fingerprints ----------

def cited_print(cited: list[dict]) -> str:
    return sha([[c.get("id"), c.get("text"), c.get("quote")] for c in cited])


def fingerprints(pack: dict, extra_prints: dict | None = None) -> dict[str, str]:
    """unit id -> fingerprint, from a grounding pack (packs.grounding_pack). The pack holds each step's
    cited statements with their text and quote, so a changed statement changes the print too."""
    out = {}
    steps = pack["steps"]
    # A storyboard lesson (its pack has the reason line) asks of every step but the first how it follows the
    # step before (G13 hand-over and pick-up, G14 the example moves): that step's words are in its print too.
    story = pack.get("why") is not None
    by_step = {st["step"]: st for st in steps}
    for st in steps:
        i, cp = st["step"], cited_print(st.get("cited", []))
        texts = [st["title"]] + st["body"] + ([st["note"]["text"]] if st.get("note") else [])
        n = 0
        for t in texts:
            for sentence in sentences(t):
                n += 1
                out[f"{i}.{n}"] = sha(["sentence", norm_sentence(sentence), cp])
        step = ["step", [norm_sentence(t) for t in texts], norm_sentence(st.get("background") or ""),
                norm_sentence(strip_meta(st.get("narration")) or ""), cp]
        if story and i > 1:
            prev = by_step.get(i - 1)
            step.append([norm_sentence(t) for t in [prev["title"]] + prev["body"]] if prev else None)
        out[f"step {i}"] = sha(step)
    last = steps[-1] if steps else {}
    lesson = ["lesson", norm_sentence(pack.get("question", "")), [norm_sentence(s["title"]) for s in steps],
              [norm_sentence(t) for t in ([last.get("title", "")] + last.get("body", []))], extra_prints or {}]
    if story:   # the reason line (G15)
        lesson += [norm_sentence(pack.get("why", "")), norm_sentence(pack.get("after_this_you_can", ""))]
    out["lesson"] = sha(lesson)
    return out


# ---------- command line ----------

WORDINGS = ("plain", "source")
# Words that make a claim more certain or wider. A sentence that adds one that no statement its step cites
# says may state more than the statement (form G3, RULES.md rule 13): an advisory line before any checker.
CERTAINTY = re.compile(r"\b(always|never|must|cannot|can't|impossible|only|every|nothing|guarantees?|guaranteed|"
                       r"certainly|definitely)\b", re.I)


def profile_of(lesson: Path) -> dict:
    topic = next(p for p in [lesson.resolve(), *lesson.resolve().parents] if (p / "topic.yaml").exists())
    profile = topic / "profile.yaml"
    if not profile.exists():
        return {}
    import yaml
    return yaml.safe_load(profile.read_text(encoding="utf-8")) or {}


def wording(lesson: Path) -> str:
    """`grounding.wording` in the topic's profile (RULES.md rule 13): "plain" (the default) lets a sentence say
    its cited statement in plain words for the learner; "source" keeps the source's wording (policy or
    regulation text)."""
    value = str((profile_of(lesson).get("grounding") or {}).get("wording") or "plain").strip().lower()
    if value not in WORDINGS:
        raise SystemExit(f"profile.yaml: grounding.wording is \"{value}\"; it is one of {', '.join(WORDINGS)}")
    return value


def wording_problems(rows: list[dict], how: str) -> list[str]:
    """With `grounding.wording: source`, a sentence drawn from a clause of a cited statement (the qualifier
    rule's reach) must keep that clause's own words: at least SETTLED_CLAUSE of them, in order. Words it adds
    around them (the example) are judged as always (G2, G3). A sentence drawn from no clause (the example, a
    link) goes to the checker, which is told the topic keeps the source's wording (G3)."""
    if how != "source":
        return []
    return [f"step {r['step']} says {r['statement']} in other words in \"{r['text'][:70]}\"; this topic keeps the "
            f"source's wording (profile.yaml grounding.wording: source): use the statement's own words"
            for r in rows if r.get("class") == "judge" and r.get("drawn") and not r["problems"]
            and r.get("kept", 0) < SETTLED_CLAUSE]


def added_certainty(rows: list[dict], statements: dict) -> list[str]:
    """Advisory: a judged sentence that uses a word of CERTAINTY that no statement its step cites uses."""
    out = []
    for r in rows:
        if r.get("class") != "judge" or not r.get("cites"):
            continue
        support = " ".join(statements[c]["text"] + " " + statements[c]["locator"]["quote"]
                           for c in r["cites"] if c in statements).lower()
        added = sorted({w.lower() for w in CERTAINTY.findall(r["text"])
                        if not re.search(r"\b" + re.escape(w.lower()) + r"\b", support)})
        if added:
            out.append(f"step {r['step']} \"{r['text'][:70]}\" says {', '.join(repr(w) for w in added)}, which no "
                       "statement the step cites says: a plain restatement says the same, no stronger (G3)")
    return out


def load(lesson: Path) -> tuple[dict, dict, dict, list[str]]:
    import teach
    topic = next(p for p in [lesson.resolve(), *lesson.resolve().parents] if (p / "topic.yaml").exists())
    script = teach.read_json(lesson / "script.json")
    statements = teach.load_bundle(topic)["statements"]
    profile = topic / "profile.yaml"
    extra = []
    if profile.exists():
        import yaml
        extra = ((yaml.safe_load(profile.read_text(encoding="utf-8")) or {}).get("grounding") or {}).get("qualifiers") or []
    return script, statements, course_plan(lesson), extra


def run(lesson: Path) -> list[dict]:
    import storyboard
    script, statements, plan, extra = load(lesson)
    board = storyboard.load(lesson)
    return classify(script, statements, plan, extra, story=board is not None, titles=storyboard.approved_titles(board))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("lesson", type=Path)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    rows = run(a.lesson)
    if a.json:
        print(json.dumps(rows, indent=2, ensure_ascii=False))
    else:
        for r in rows:
            print(f"{r['id']:>18} {r['class']:<11} {r['text'][:80]}")
            for p in r["problems"]:
                print(f"{'':>18} FAIL {p}")
    count = {c: sum(r["class"] == c for r in rows) for c in ("settled", "course-meta", "hand-over", "title", "judge")}
    bad = [p for r in rows for p in r["problems"]]
    print(f"settle {a.lesson}: {count['settled']} settled, {count['course-meta']} course-meta, "
          + (f"{count['hand-over']} hand-over, " if count["hand-over"] else "")
          + (f"{count['title']} approved title(s), " if count["title"] else "")
          + f"{count['judge']} need judgement; {'PASS' if not bad else f'FAIL ({len(bad)} script failures)'}")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
