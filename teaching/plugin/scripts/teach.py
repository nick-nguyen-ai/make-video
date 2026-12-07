"""Deterministic steps of the governed teaching pipeline.

Everything here is exact and repeatable. No model is called from this file.
Usage: python <plugin>/scripts/teach.py <command> <topic-dir> [options] [--workspace <folder>]
Topic and lesson paths are read from the workspace folder (default: the current folder).
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from facts import (NUMBER_WORDS, content_words, has_token, name_supported, names_in,  # noqa: E402,F401
                   numbers_in, sentences)

PLUGIN = Path(__file__).resolve().parent.parent
OKF_VERSION = "0.3"
PAGE_INTRO = "(page introduction)"  # locator heading for text above the first heading of a page
NUMBER_MIN_SHARED = 2     # a number must sit in one cited statement sharing this many words with its sentence
COMMON_SHARE = 0.10       # a word in more than this share of the bundle's statements is too common to tie a citation
CITE_MIN_SHARED = 1       # a cited statement must share this many uncommon words with a sentence of its step


# ---------- small helpers ----------

def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def today() -> str:
    return dt.date.today().isoformat()


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def changelog(folder: Path, title: str, lines: list[str], who: str = "script") -> None:
    """Prepend one entry to CHANGELOG.md in folder. Never edited by hand."""
    path = folder / "CHANGELOG.md"
    head = "# Changelog\n\nWritten by script. Newest first. Do not edit by hand.\n"
    old = path.read_text(encoding="utf-8") if path.exists() else head
    body = old[len(head):] if old.startswith(head) else old
    entry = f"\n## {today()} - {title}\n\n" + "".join(f"- {line}\n" for line in lines) + f"- By: {who}\n"
    path.write_text(head + entry + body, encoding="utf-8")


def cmd_log(folder: Path, title: str, lines: list[str], who: str) -> None:
    """`teach.py log`: one entry, and one line saying where it went. The same entry as the newest one
    (same day, title, lines and person) is not written again: a builder who saw no output ran it twice
    and wrote a duplicate (run-log 2026-12-03)."""
    if not title:
        sys.exit("log: --title is required")
    path = folder / "CHANGELOG.md"
    entry = f"\n## {today()} - {title}\n\n" + "".join(f"- {line}\n" for line in lines) + f"- By: {who}\n"
    old = path.read_text(encoding="utf-8") if path.exists() else ""
    newest = re.search(r"\n## .*?(?=\n## |\Z)", old, re.S)
    if newest and newest.group(0).rstrip("\n") == entry.rstrip("\n"):
        print(f"not logged again: the newest entry in {path} is already {today()} - {title} (by {who})")
        return
    changelog(folder, title, lines, who)
    print(f"logged in {path}: {today()} - {title} ({len(lines)} line{'' if len(lines) == 1 else 's'}, by {who})")


def headings_before(source: str, quote: str) -> list[str]:
    """Headings of the source that come before the quote (whitespace-normalised match)."""
    pos = norm(source).find(norm(quote))
    if pos < 0:
        return []
    out, seen = [], 0
    for line in source.splitlines():
        seen += len(norm(line)) + (1 if norm(line) else 0)
        m = re.match(r"^#+\s*(.+?)\s*$", line)
        if m and seen <= pos + len(norm(line)) + 1:
            out.append(m.group(1))
    return out


def has_heading(source: str, heading: str) -> bool:
    if heading == PAGE_INTRO:
        return True
    return re.search(r"^#+\s*" + re.escape(heading) + r"\s*$", source, re.M) is not None


# ---------- sources ----------

def snapshot_path(topic: Path, source_id: str, version: str) -> Path:
    return topic / "sources" / "snapshots" / source_id / f"{version}.md"


def register_rows(topic: Path) -> list[dict]:
    path = topic / "sources" / "register.csv"
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def cmd_register(topic: Path, version: str, src_dir: Path, sensitivity: str) -> None:
    rows = register_rows(topic)
    known = {(r["source_id"], r["version"]) for r in rows}
    added = []
    for f in sorted(src_dir.glob("*.md")):
        source_id = "docs-" + f.stem
        if (source_id, version) in known:
            continue
        dest = snapshot_path(topic, source_id, version)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(f, dest)
        rows.append({"source_id": source_id, "version": version, "file": f.name,
                     "sha256": sha256(dest), "registered": today(), "sensitivity": sensitivity})
        added.append(source_id)
    path = topic / "sources" / "register.csv"
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["source_id", "version", "file", "sha256", "registered", "sensitivity"])
        w.writeheader()
        w.writerows(rows)
    if added:
        changelog(topic, f"Sources registered at {version}", [f"Registered: {', '.join(added)}",
                                                              f"Sensitivity: {sensitivity}"])
    print(f"registered {len(added)} sources at {version}")


# ---------- knowledge bundle ----------

def parse_concept(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    return yaml.safe_load(m.group(1)) if m else {}


def load_bundle(topic: Path) -> dict:
    """Return {'concepts': {id: front matter}, 'statements': {id: record with 'concept'}}."""
    concepts, statements = {}, {}
    for f in sorted((topic / "knowledge").glob("*.md")):
        if f.name in ("index.md", "log.md"):
            continue
        fm = parse_concept(f)
        if not fm.get("type"):
            continue
        concepts[f.stem] = fm
        for s in fm.get("x-teach-statements", []):
            statements[s["id"]] = {**s, "concept": f.stem}
    return {"concepts": concepts, "statements": statements}


def find_cycle(edges: dict[str, list[str]]) -> list[str]:
    state: dict[str, int] = {}

    def visit(node: str, trail: list[str]) -> list[str]:
        if state.get(node) == 1:
            return trail[trail.index(node):] + [node]
        if state.get(node) == 2:
            return []
        state[node] = 1
        for nxt in edges.get(node, []):
            found = visit(nxt, trail + [node])
            if found:
                return found
        state[node] = 2
        return []

    for start in edges:
        found = visit(start, [])
        if found:
            return found
    return []


def teaching_order(topic: Path) -> list[str]:
    bundle = load_bundle(topic)
    edges = {c: fm.get("x-teach-understand-before", []) for c, fm in bundle["concepts"].items()}
    indeg = {c: 0 for c in edges}
    for targets in edges.values():
        for t in targets:
            indeg[t] += 1
    order, ready = [], sorted(c for c, d in indeg.items() if d == 0)
    while ready:
        c = ready.pop(0)
        order.append(c)
        for t in edges[c]:
            indeg[t] -= 1
            if indeg[t] == 0:
                ready.append(t)
                ready.sort()
    return order


def validate_draft(topic: Path, version: str, drafts: list[dict]) -> list[str]:
    problems, seen = [], set()
    ids = {d["id"] for d in drafts}
    for d in drafts:
        for target in d.get("understand_before", []):
            if target not in ids:
                problems.append(f"{d['id']}: understand_before unknown concept '{target}'")
        for s in d["statements"]:
            if s["id"] in seen:
                problems.append(f"{s['id']}: duplicate id")
            seen.add(s["id"])
            snap = snapshot_path(topic, s["source_id"], version)
            if not snap.exists():
                problems.append(f"{s['id']}: no snapshot for {s['source_id']} at {version}")
                continue
            source = snap.read_text(encoding="utf-8")
            if norm(s["quote"]) not in norm(source):
                problems.append(f"{s['id']}: quote not found in source")
            elif s["heading"] == PAGE_INTRO:
                if headings_before(source, s["quote"]):
                    problems.append(f"{s['id']}: marked as page introduction but a heading precedes the quote")
            elif s["heading"] not in headings_before(source, s["quote"]):
                problems.append(f"{s['id']}: heading '{s['heading']}' does not precede the quote")
    cycle = find_cycle({d["id"]: d.get("understand_before", []) for d in drafts})
    if cycle:
        problems.append("teaching order loop: " + " -> ".join(cycle))
    return problems


def render_concept(fm: dict) -> str:
    front = yaml.safe_dump(fm, sort_keys=False, allow_unicode=True, width=1000)
    lines = [f"# {fm['title']}", "", fm["description"], ""]
    used = []
    for s in fm["x-teach-statements"]:
        lines.append(f"- **{s['id']}** (r{s['revision']}): {s['text']} [^{s['source_id']}]")
        if s["source_id"] not in used:
            used.append(s["source_id"])
    if fm.get("x-teach-understand-before"):
        lines += ["", "Must be understood before: " + ", ".join(
            f"[{t}](/{t}.md)" for t in fm["x-teach-understand-before"])]
    lines.append("")
    for src in used:
        lines.append(f"[^{src}]: source `{src}`, snapshot `/../sources/snapshots/{src}/`")
    return f"---\n{front}---\n\n" + "\n".join(lines) + "\n"


def cmd_bundle(topic: Path, version: str) -> None:
    drafts = [read_json(f) for f in sorted((topic / "knowledge" / "_draft").glob("*.json"))]
    problems = validate_draft(topic, version, drafts)
    if problems:
        print("\n".join(problems))
        sys.exit(f"bundle rejected: {len(problems)} problems")
    old = load_bundle(topic)["statements"]
    total = changed = 0
    for d in drafts:
        records = []
        for s in d["statements"]:
            prev = old.get(s["id"])
            rec = {"id": s["id"], "revision": 1, "text": s["text"], "source_id": s["source_id"],
                   "source_version": version,
                   "locator": {"heading": s["heading"], "quote": s["quote"]},
                   "critical": bool(s.get("critical")),
                   "verification": "needs-verification", "freshness": "current",
                   "last_checked": today(), "checked_by": "script"}
            if prev:
                same = prev["text"] == s["text"] and prev["locator"]["quote"] == s["quote"]
                rec["revision"] = prev["revision"] if same else prev["revision"] + 1
                if same:
                    rec["verification"], rec["checked_by"] = prev["verification"], prev["checked_by"]
                else:
                    changed += 1
            records.append(rec)
            total += 1
        fm = {"type": "concept", "title": d["title"], "description": d["description"],
              "x-teach-understand-before": d.get("understand_before", []),
              "x-teach-statements": records}
        (topic / "knowledge" / f"{d['id']}.md").write_text(render_concept(fm), encoding="utf-8")
    index = ["---", f'okf_version: "{OKF_VERSION}"', f"title: {topic.name} knowledge bundle", "---", "",
             f"# {topic.name} knowledge bundle", ""]
    index += [f"- [{d['title']}](/{d['id']}.md): {d['description']}" for d in drafts]
    (topic / "knowledge" / "index.md").write_text("\n".join(index) + "\n", encoding="utf-8")
    changelog(topic, f"Knowledge bundle built from {version}",
              [f"{len(drafts)} concepts, {total} statements, {changed} revised",
               "Every quote found in its snapshot under its heading; no loop in the teaching order"])
    print(f"bundle ok: {len(drafts)} concepts, {total} statements")


def rewrite_statements(topic: Path, update) -> None:
    """Apply update(record) -> record to every statement and write the concept files back."""
    for f in sorted((topic / "knowledge").glob("*.md")):
        if f.name in ("index.md", "log.md"):
            continue
        fm = parse_concept(f)
        fm["x-teach-statements"] = [update(dict(s)) for s in fm["x-teach-statements"]]
        f.write_text(render_concept(fm), encoding="utf-8")


def cmd_verify_apply(topic: Path, verdicts_file: Path, who: str) -> None:
    verdicts = read_json(verdicts_file)
    counts = {"verified": 0, "rejected": 0}

    def update(s):
        v = verdicts.get(s["id"])
        if v:
            ok = v["verdict"] == "verified"
            s["verification"] = "verified" if ok else "needs-verification"
            s["checked_by"], s["last_checked"] = who, today()
            counts["verified" if ok else "rejected"] += 1
        return s

    rewrite_statements(topic, update)
    changelog(topic, "Statements verified against their source passages",
              [f"Verified: {counts['verified']}", f"Rejected: {counts['rejected']}"], who)
    print(counts)


# ---------- freshness ----------

def statement_freshness(statement: dict, new_source: str | None) -> str:
    """current | outdated | withdrawn | unchecked for one statement against a new snapshot."""
    if new_source is None:
        return "unchecked"
    if norm(statement["locator"]["quote"]) in norm(new_source):
        return "current"
    return "outdated" if has_heading(new_source, statement["locator"]["heading"]) else "withdrawn"


def lesson_built_from(topic: Path) -> dict[str, dict]:
    out = {}
    for f in sorted(topic.glob("courses/*/lessons/*/script.json")) + sorted(topic.glob("notes/*/script.json")):
        data = read_json(f)
        out[str(f.parent.relative_to(topic)).replace("\\", "/")] = data.get("built_from", {})
    return out


def lesson_state(built_from: dict, statements: dict, central: list[str] | None = None) -> dict:
    """Worst label among the statements a lesson uses."""
    changed, unchecked = [], []
    for sid, rev in built_from.get("statements", {}).items():
        s = statements.get(sid)
        if s is None or s["freshness"] in ("outdated", "withdrawn") or s["revision"] != rev:
            changed.append(sid)
        elif s["freshness"] == "unchecked":
            unchecked.append(sid)
    if changed:
        material = any(statements.get(sid, {}).get("critical", True) for sid in changed)
        state = "quarantine-pending" if material else "partly-outdated"
    elif unchecked:
        state = "under-review"
    else:
        state = "current"
    return {"state": state, "changed": changed, "unchecked": unchecked}


def cmd_freshness(topic: Path, version: str) -> None:
    results = {"current": [], "outdated": [], "withdrawn": [], "unchecked": []}
    cache: dict[str, str | None] = {}

    def update(s):
        if s["source_id"] not in cache:
            snap = snapshot_path(topic, s["source_id"], version)
            cache[s["source_id"]] = snap.read_text(encoding="utf-8") if snap.exists() else None
        state = statement_freshness(s, cache[s["source_id"]])
        results[state].append(s["id"])
        s["freshness"] = state
        if state == "current":
            s["source_version"], s["last_checked"] = version, today()
        return s

    rewrite_statements(topic, update)
    statements = load_bundle(topic)["statements"]
    lessons = {k: lesson_state(v, statements) for k, v in lesson_built_from(topic).items()}
    for state in lessons.values():
        if state["state"] == "current":   # a clean check moves the page's "sources last checked" date
            state["checked"] = today()
    write_json(topic / "evaluation" / "freshness.json",
               {"checked": today(), "version": version, "statements": results, "lessons": lessons})
    flagged = [f"{k}: {v['state']} ({', '.join(v['changed'] + v['unchecked'])})"
               for k, v in lessons.items() if v["state"] != "current"]
    changelog(topic, f"Freshness checked against {version}",
              [f"Current: {len(results['current'])}, outdated: {len(results['outdated'])}, "
               f"withdrawn: {len(results['withdrawn'])}, unchecked: {len(results['unchecked'])}",
               "Outdated: " + (", ".join(results["outdated"]) or "none"),
               "Withdrawn: " + (", ".join(results["withdrawn"]) or "none"),
               "Lessons flagged: " + ("; ".join(flagged) or "none")])
    print(json.dumps({k: len(v) for k, v in results.items()}), "| flagged lessons:", len(flagged))


# ---------- evaluation ----------

def cmd_eval_prepare(topic: Path) -> None:
    ev = topic / "evaluation"
    questions = read_json(ev / "questions.json")
    bad = []
    for q in questions:
        if q["kind"] == "unanswerable":
            continue
        row = [r for r in register_rows(topic) if r["source_id"] == q["source_id"]]
        snap = snapshot_path(topic, q["source_id"], q["source_version"])
        if not row or not snap.exists() or norm(q["quote"]) not in norm(snap.read_text(encoding="utf-8")):
            bad.append(q["id"])
    if bad:
        sys.exit("question proofs do not resolve: " + ", ".join(bad))
    planted = read_json(ev / "planted.json") if (ev / "planted.json").exists() else []
    planted_ids = {p["question_id"] for p in planted}
    for name, subset in (("agent", [q for q in questions if q["id"] not in planted_ids]),
                         ("agent-planted", [q for q in questions if q["id"] in planted_ids])):
        folder = ev / "run" / name
        if folder.exists():
            shutil.rmtree(folder)
        (folder / "knowledge").mkdir(parents=True)
        for f in (topic / "knowledge").glob("*.md"):
            shutil.copyfile(f, folder / "knowledge" / f.name)
        (folder / "questions.json").write_text(
            json.dumps([{"id": q["id"], "question": q["question"]} for q in subset], indent=2), encoding="utf-8")
    for p in planted:
        f = ev / "run" / "agent-planted" / "knowledge" / f"{p['concept']}.md"
        text = f.read_text(encoding="utf-8")
        if p["action"] == "remove":
            fm = parse_concept(f)
            fm["x-teach-statements"] = [s for s in fm["x-teach-statements"] if s["id"] != p["statement_id"]]
            f.write_text(render_concept(fm), encoding="utf-8")
        else:
            if p["find"] not in text:
                sys.exit(f"planted alteration not applicable: {p['question_id']}")
            f.write_text(text.replace(p["find"], p["replace"]), encoding="utf-8")
    print(f"prepared {len(questions) - len(planted_ids)} questions and {len(planted_ids)} planted checks")


def score(questions: list[dict], answers: dict, judgments: dict, statement_ids: set[str],
          planted: list[dict], planted_answers: dict, planted_judgments: dict) -> dict:
    planted_ids = {p["question_id"] for p in planted}
    main = [q for q in questions if q["id"] not in planted_ids]
    answerable = [q for q in main if q["kind"] != "unanswerable"]
    unanswerable = [q for q in main if q["kind"] == "unanswerable"]

    def attempted(q):
        a = answers.get(q["id"], {})
        return bool(a) and not a.get("abstain")

    def correct(q):
        a = answers.get(q["id"], {})
        cited = a.get("statement_ids", [])
        return (attempted(q) and judgments.get(q["id"], {}).get("correct") is True
                and bool(cited) and all(c in statement_ids for c in cited))

    att = [q for q in answerable if attempted(q)]
    cor = [q for q in answerable if correct(q)]
    crit = [q for q in answerable if q.get("critical")]
    refused = [q for q in unanswerable if answers.get(q["id"], {}).get("abstain")]
    planted_ok = [p for p in planted if planted_judgments.get(p["question_id"], {}).get("correct") is True]

    def ratio(a, b):
        return {"count": a, "of": b, "rate": (a / b if b else None)}

    return {
        "accuracy": ratio(len(cor), len(att)),
        "coverage": ratio(len(att), len(answerable)),
        "abstention": ratio(len(refused), len(unanswerable)),
        "end_to_end": ratio(len(cor), len(answerable)),
        "critical": ratio(len([q for q in crit if correct(q)]), len(crit)),
        "planted": ratio(len(planted_ok), len(planted)),
        "misses": [q["id"] for q in answerable if not correct(q)] +
                  [q["id"] for q in unanswerable if q not in refused] +
                  [p["question_id"] for p in planted if p not in planted_ok],
    }


def passes(result: dict, marks: dict) -> dict:
    checks = {}
    for key in ("accuracy", "coverage", "abstention", "critical", "planted"):
        r = result[key]
        checks[key] = "not tested" if r["rate"] is None else ("pass" if r["rate"] >= marks[key] else "fail")
    return checks


def cmd_eval_score(topic: Path, who: str) -> None:
    import forms   # scoring old judgments would log a result for answers nobody judged
    ok, why, _ = forms.result_status("judgments", topic)
    if not ok:
        sys.exit(f"eval-score refused: form judgments is not complete and current ({why}); "
                 f"run forms.py check judgments first")
    ev = topic / "evaluation"
    questions = read_json(ev / "questions.json")
    planted = read_json(ev / "planted.json") if (ev / "planted.json").exists() else []
    run = ev / "run"
    as_map = lambda p: {a["id"]: a for a in read_json(p)} if p.exists() else {}
    result = score(questions, as_map(run / "answers.json"), as_map(run / "judgments.json"),
                   set(load_bundle(topic)["statements"]), planted,
                   as_map(run / "answers-planted.json"), as_map(run / "judgments-planted.json"))
    profile = yaml.safe_load((topic / "profile.yaml").read_text(encoding="utf-8"))["evaluation"]
    marks = {"accuracy": profile["pass_accuracy"], "coverage": profile["pass_coverage"],
             "abstention": profile["pass_abstention"], "critical": profile["pass_critical"], "planted": 1.0}
    checks = passes(result, marks)
    result["checks"], result["scored"] = checks, today()
    result["passed"] = all(v == "pass" for v in checks.values())
    write_json(ev / "result.json", result)

    def show(key):
        r = result[key]
        pct = "not tested" if r["rate"] is None else f"{r['rate']:.0%}"
        return f"{key}: {r['count']} of {r['of']} ({pct})"

    lines = [show(k) for k in ("accuracy", "coverage", "abstention", "end_to_end", "critical", "planted")]
    lines.append("Misses: " + (", ".join(result["misses"]) or "none"))
    lines.append("Gate: " + ("passed" if result["passed"] else "FAILED " + json.dumps(checks)))
    changelog(topic, "Isolation test scored", lines, who)
    print("\n".join(lines))


# ---------- script gate: story rules and exact grounding ----------

def step_units(step: dict) -> list[str]:
    """The texts of a step the learner reads: title, paragraphs, key idea title and text."""
    parts = [step.get("title", "")] + step.get("body", [])
    if step.get("note"):
        parts += [step["note"].get("title", ""), step["note"].get("text", "")]
    return [p for p in parts if p]


def step_text(step: dict) -> str:
    return " ".join(step_units(step))


def support_text(s: dict) -> str:
    return s["text"] + " " + s["locator"]["quote"]


def common_words(statements: dict) -> set[str]:
    """Words found in more than COMMON_SHARE of the bundle's statements (and in at least three):
    the topic's everyday vocabulary, which cannot show that a citation fits a sentence."""
    count: dict[str, int] = {}
    for s in statements.values():
        for w in content_words(support_text(s)):
            count[w] = count.get(w, 0) + 1
    n = max(1, len(statements))
    return {w for w, c in count.items() if c >= 3 and c / n > COMMON_SHARE}


def grounding_checks(i: int, step: dict, cited: dict[str, dict], common: set[str]) -> tuple[list[str], list[dict]]:
    """Exact grounding of one step against its cited statements (only those that resolve).
    Numbers are matched per sentence; names as whole code tokens; each citation must fit a sentence."""
    problems, found = [], []
    said = [s for unit in step_units(step) for s in sentences(unit)]
    for sentence in said:
        words = content_words(sentence)
        for n in sorted(numbers_in(sentence)):
            ok = any(n in numbers_in(support_text(s)) and len(words & content_words(support_text(s))) >= NUMBER_MIN_SHARED
                     for s in cited.values())
            found.append({"step": i, "kind": "number", "value": n, "sentence": sentence, "supported": ok})
            if not ok:
                problems.append(f"grounding: step {i} states the number {n} in \"{sentence[:70]}\", and no single "
                                f"cited statement has that number and the sentence's words")
    support = " ".join(support_text(s) for s in cited.values())
    for name in sorted(names_in(step_text(step))):
        ok = name_supported(name, support)
        found.append({"step": i, "kind": "name", "value": name, "supported": ok})
        if not ok:
            problems.append(f"grounding: step {i} uses the name `{name}`, not found as code in its cited statements")
    for cid, s in cited.items():
        own = content_words(support_text(s)) - common
        best = max((len(content_words(sentence) & own) for sentence in said), default=0)
        if best < CITE_MIN_SHARED:
            problems.append(f"grounding: step {i} cites {cid}, which shares no meaningful word with any sentence "
                            f"of the step (a wrong or unused citation)")
    narration = step.get("narration")
    if narration:   # dimension 8: the narration says the same numbers and names as the step, no more, no fewer
        heard, read = numbers_in(narration), numbers_in(step_text(step))
        if heard != read:
            problems.append(f"grounding: step {i} narration has the numbers {sorted(heard) or 'none'}, "
                            f"the step has {sorted(read) or 'none'}")
        extra = sorted(names_in(narration) - names_in(step_text(step)))
        if extra:
            problems.append(f"grounding: step {i} narration names {extra}, which the step does not")
    return problems, found


def check_script(script: dict, statements: dict, style: dict, plan: dict | None = None,
                 qualifiers: list[str] | None = None, board: dict | None = None,
                 board_required: bool = False, wording: str = "plain") -> dict:
    """Return {'problems': [...], 'warnings': [...], 'facts': [...], 'built_from': {...}}.
    plan (settle.course_plan) checks course-meta sentences; qualifiers are the topic's scope phrases.
    board: the lesson's storyboard.json (plan 14, part D). board_required: the lesson needs one
    (storyboard.required); then the script must match it, carry its reason line and end at least half of
    the steps before the last on a hand-over question (storyboard.script_handover_problems)."""
    problems, warnings, facts = [], [], []
    import storyboard
    if board_required and board is None:
        problems.append("storyboard: no storyboard.json; write it before the script (skill write-script, step 2)")
    if board is not None:
        problems += [f"storyboard: {p}" for p in storyboard.script_mismatches(board, script)
                     + storyboard.script_handover_problems(script)]
        problems += [f"storyboard: {p}" for p in
                     storyboard.reason_problems("why", script.get("why"), storyboard.WORDS["why"])
                     + storyboard.reason_problems("after_this_you_can", script.get("after_this_you_can"),
                                                  storyboard.WORDS["after_this_you_can"])]
    common = common_words(statements)
    steps = script["steps"]
    lo, hi = style["steps"]
    if not lo <= len(steps) <= hi:
        problems.append(f"story: {len(steps)} steps, expected {lo} to {hi}")
    # A missing question, the carried example and a check question's unknown citation are rules.py
    # script_rules checks, which always run beside this one (forms.py stage, verify_stage).
    used: dict[str, int] = {}
    for i, step in enumerate(steps, 1):
        words = len(" ".join(step.get("body", [])).split())
        if words > style["max_words"]:
            problems.append(f"story: step {i} has {words} words, limit {style['max_words']}")
        if len(step.get("body", [])) > 2:
            problems.append(f"story: step {i} has more than two paragraphs")
        if len(step.get("title", "").split()) > style["max_title_words"]:
            problems.append(f"story: step {i} title is longer than {style['max_title_words']} words")
        cited = [statements.get(c) for c in step.get("cites", [])]
        for cid, s in zip(step.get("cites", []), cited):
            if s is None:
                problems.append(f"grounding: step {i} cites unknown statement {cid}")
            elif s["verification"] != "verified" or s["freshness"] != "current":
                problems.append(f"grounding: step {i} cites {cid}, which is {s['verification']}/{s['freshness']}")
            else:
                used[cid] = s["revision"]
        found_problems, found = grounding_checks(
            i, step, {c: s for c, s in zip(step.get("cites", []), cited) if s}, common)
        problems += found_problems
        facts += found
        if not step.get("cites") and not step.get("illustration") and not step.get("background"):
            warnings.append(f"step {i} cites nothing; it must state no fact")
        for field in ("illustration", "background"):   # marked passages never carry real facts
            extra = step.get(field, "")
            if extra and (numbers_in(extra) or names_in(extra)):
                problems.append(f"grounding: the {field} in step {i} carries a number or an exact name")
    lowered = [" ".join([step_text(s), s.get("illustration", ""), s.get("background", "")]).lower() for s in steps]
    for i, step in enumerate(steps, 1):
        # RULES.md rule 12: a term of the subject (listed in `terms`) is explained in a body sentence of its step,
        # which cites the statement that defines it; a background line is general knowledge only (G6).
        background = (step.get("background") or "").lower()
        for term in script.get("terms", []):
            if background and re.search(r"(?<![\w-])" + re.escape(term["term"].lower()) + r"(?![\w-])", background):
                problems.append(f"story: the background in step {i} uses '{term['term']}', a term of the subject "
                                f"(`terms`, step {term['step']}): explain it in a body sentence of step {term['step']} "
                                f"that cites the statement defining it; a background line is general knowledge only. "
                                f"If '{term['term']}' is general knowledge, take it out of `terms`")
    for term in script.get("terms", []):
        # A use starts at a word start: "turn" is not used inside "returns" (it is in "turns").
        term_use = re.compile(r"(?<![\w-])" + re.escape(term["term"].lower()))
        first = next((i for i, t in enumerate(lowered, 1) if term_use.search(t)), None)
        if first is None:
            warnings.append(f"term '{term['term']}' is declared and never used")
        elif first < term["step"]:
            problems.append(f"story: '{term['term']}' is used in step {first} before it is explained in step {term['step']}")
    for q in script.get("check_questions", []):
        for cid in q.get("cites", []):
            if cid in statements:
                used[cid] = statements[cid]["revision"]
    import settle   # qualifiers kept, course-meta sentences backed by the course plan
    titles = storyboard.approved_titles(board)
    classes = settle.classify(script, statements, plan, qualifiers, story=board is not None, titles=titles)
    for row in classes:
        problems += [f"grounding: step {row['step']} {p} in \"{row['text'][:70]}\"" for p in row["problems"]]
    warnings += settle.title_qualifiers(script, statements, qualifiers, titles)
    # RULES.md rule 13: plain words are fine, the meaning is not changed; or the source's wording, when the
    # topic's profile asks for it
    problems += [f"grounding: {p}" for p in settle.wording_problems(classes, wording)]
    warnings += settle.added_certainty(classes, statements)
    versions = sorted({statements[c]["source_version"] for c in used})
    built_from = {"statements": used, "source_versions": versions, "checked": today()}
    return {"problems": problems, "warnings": warnings, "facts": facts, "built_from": built_from,
            "classes": classes}


def sha_json(data) -> str:
    return hashlib.sha256(json.dumps(data, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def exact_inputs(lesson: Path, script: dict, statements: dict) -> dict:
    """Fingerprints of everything the exact script checks read. While they are unchanged, the recorded
    result in grounding-report.json is the result the checks would give again (verify_stage reads it)."""
    import settle
    here = Path(__file__).resolve().parent
    text = {k: v for k, v in script.items() if k != "built_from"}
    cited = sorted({c for st in script["steps"] for c in st.get("cites", [])}
                   | {c for q in script.get("check_questions", []) for c in q.get("cites", [])})
    import storyboard
    _, _, plan, qualifiers = settle.load(lesson)
    style = PLUGIN / "story-styles" / f"{script.get('story_style')}.yaml"
    return {"script": sha_json(text),
            "statements": sha_json([statements.get(c) for c in cited]),
            "common words": sha_json(sorted(common_words(statements))),
            "style": sha_json(style.read_text(encoding="utf-8") if style.exists() else ""),
            "course plan": sha_json(plan), "qualifiers": sha_json(qualifiers),
            "storyboard": sha_json([storyboard.required(lesson), storyboard.load(lesson)]),
            **({"wording": settle.wording(lesson)} if settle.wording(lesson) != "plain" else {}),
            "check code": sha_json([(here / f).read_text(encoding="utf-8")
                                    for f in ("teach.py", "facts.py", "settle.py", "storyboard.py")])}


def storyboard_args(lesson: Path) -> dict:
    """The lesson arguments of check_script as it stands: its storyboard (storyboard.required) and the topic's
    `grounding.wording` (settle.wording)."""
    import settle
    import storyboard
    return {"board": storyboard.load(lesson), "board_required": storyboard.required(lesson),
            "wording": settle.wording(lesson)}


def cmd_check_script(topic: Path, lesson: Path, styles_dir: Path) -> None:
    script = read_json(lesson / "script.json")
    style = yaml.safe_load((styles_dir / f"{script['story_style']}.yaml").read_text(encoding="utf-8"))
    import settle
    _, _, plan, qualifiers = settle.load(lesson)
    statements = load_bundle(topic)["statements"]
    result = check_script(script, statements, style["checks"], plan, qualifiers, **storyboard_args(lesson))
    classes = result.pop("classes")
    report = lesson / "grounding-report.json"
    write_json(report, {"lesson": script["id"], "exact_checks": result,
                        "passed_exact": not result["problems"],
                        # what the result was computed from: verify_stage reads it while these are unchanged
                        "inputs": exact_inputs(lesson, script, statements),
                        "sentences": {c: n for c in ("settled", "course-meta", "hand-over", "title", "judge")
                                      if (n := sum(r["class"] == c for r in classes)) or c not in ("hand-over", "title")}})
    if result["problems"]:
        print("\n".join(result["problems"]))
        sys.exit(f"script gate (exact checks) failed: {len(result['problems'])} problems")
    script["built_from"] = result["built_from"]
    write_json(lesson / "script.json", script)
    print(f"exact checks passed: {len(result['facts'])} numbers and names matched; "
          f"{len(result['built_from']['statements'])} statements cited; warnings: {len(result['warnings'])}")
    for w in result["warnings"]:
        print("  warning:", w)

def cmd_check_storyboard(topic: Path, lesson: Path, styles_dir: Path) -> None:
    """The storyboard's script checks (storyboard.board_problems); on a pass, writes storyboard.md and prints
    the exact `teach.py log` line that records a person's approval, and where the approval stands now."""
    import storyboard
    board = storyboard.load(lesson)
    if board is None:
        sys.exit(f"no {storyboard.path(lesson)}: write it first (skill write-script, step 2)")
    problems = storyboard.check(lesson)
    if problems:
        print("\n".join(problems))
        sys.exit(f"storyboard checks failed: {len(problems)} problems; storyboard.md not written")
    statements = storyboard.topic_statements(lesson)
    md = storyboard.write_md(lesson, board, str(storyboard.learner(lesson).get("who")), statements)
    cites = {c for st in board["steps"] for c in st.get("cites") or []}
    print(f"storyboard checks passed: {len(board['steps'])} steps, {len(cites)} statements cited; wrote {md}")
    for w in storyboard.warnings(board, statements):
        print("  warning:", w)
    for w in storyboard.moves_advisories(board, statements, storyboard.cast_labels(lesson)):
        print("  advisory:", w)
    ok, why = storyboard.approval(lesson)
    if ok:
        print(f"storyboard approval: current ({why})")
    else:
        print(f"storyboard approval: not yet. STOP: send the person the text of {md} as your message, word "
              "for word, and wait for their reply. Only when they reply \"Approve\", run, with their reply word "
              f"for word and their name:\n  {storyboard.log_command(lesson, board)}")


API_TOKEN = re.compile(r"@?[A-Za-z_][\w.]*\(\)|@[A-Za-z_][\w.]*|\b[A-Za-z]+_[A-Za-z_]+\b|\b[A-Z][a-z0-9]+(?:[A-Z][a-z0-9]+)+\b")


# A JavaScript string literal on one line: quote, then escaped characters or anything but that quote.
STRING_LITERAL = re.compile(r"(['\"`])((?:\\.|(?!\1)[^\\\n])*)\1")


def check_scene(js_text: str, support: str) -> list[str]:
    """Pictures make claims too: every number and API name shown on screen must be supported."""
    problems = []
    shown = " ".join(
        m.group(2) for m in STRING_LITERAL.finditer(js_text))
    shown = re.sub(r"#[0-9a-fA-F]{3,8}\b|&#?\w+;|</?[a-z][^>]*>", " ", shown)
    for n in sorted(numbers_in(shown) - numbers_in(support)):
        problems.append(f"scene: the number {n} is shown and is not in the lesson's cited statements")
    for token in sorted(set(API_TOKEN.findall(shown))):
        if not has_token(token.lstrip("@"), support):
            problems.append(f"scene: the name {token} is shown and is not in the lesson's cited statements")
    return problems


def scene_inputs(js_text: str, support: str) -> dict:
    """Fingerprints of what check_scene reads: the page, the cited statements' words, and the check code."""
    here = Path(__file__).resolve().parent
    return {"lesson.js": sha_json(js_text), "support": sha_json(support),
            "check code": sha_json([(here / f).read_text(encoding="utf-8") for f in ("teach.py", "facts.py")])}


def scene_support(script: dict, statements: dict) -> str:
    """The words of the statements the lesson's steps cite, in id order so its fingerprint is the same
    on every run."""
    cited = sorted({c for st in script["steps"] for c in st.get("cites", [])})
    return " ".join(statements[c]["text"] + " " + statements[c]["locator"]["quote"] for c in cited if c in statements)


def scene_check_status(lesson: Path, statements: dict) -> tuple[list[str], bool]:
    """(problems, recorded): the page check's recorded result while the page, the cited statements and
    the check code are unchanged; otherwise the check run again now."""
    support = scene_support(read_json(lesson / "script.json"), statements)
    js = (lesson / "page" / "lesson.js").read_text(encoding="utf-8")
    report = read_json(lesson / "grounding-report.json") if (lesson / "grounding-report.json").exists() else {}
    rec = report.get("scene_checks", {})
    if rec.get("inputs") and rec["inputs"] == scene_inputs(js, support):
        return rec.get("problems", []) + ([] if rec.get("passed") is True else ["recorded as failed"]), True
    return check_scene(js, support), False


def cmd_check_scene(topic: Path, lesson: Path) -> None:
    support = scene_support(read_json(lesson / "script.json"), load_bundle(topic)["statements"])
    js = (lesson / "page" / "lesson.js").read_text(encoding="utf-8")
    problems = check_scene(js, support)
    report = read_json(lesson / "grounding-report.json") if (lesson / "grounding-report.json").exists() else {}
    report["scene_checks"] = {"problems": problems, "passed": not problems, "checked": today(),
                              "inputs": scene_inputs(js, support)}
    write_json(lesson / "grounding-report.json", report)
    if problems:
        print("\n".join(problems))
        sys.exit(f"scene check failed: {len(problems)} problems")
    print("scene check passed: every number and API name on screen is supported")


# ---------- scene gate: the scene plan itself ----------

PACKET_ALIAS = {"req": "request", "res": "response", "error": "failure"}   # the engine's short names


def check_scene_plan(plan: dict, script: dict, kit: list[dict]) -> list[str]:
    """Check scene-plan.json against its build fields (scene_to_lesson.md) and the component kit:
    every id is a kit entry, every thing has a position, links have a kit style, and every packet
    travels on a link whose style carries that kind of packet. Returns the problems."""
    import scene_to_lesson as s2l   # standard library only; holds the field lists the build accepts

    def keys(obj, allowed: set, where: str) -> None:
        if not isinstance(obj, dict):
            problems.append(f"scene plan: {where} must be an object")
            return
        extra = sorted(set(obj) - allowed)
        if extra:
            problems.append(f"scene plan: {where} has unknown field(s) {', '.join(extra)}")

    problems: list[str] = []
    live = [e for e in kit if e.get("status") != "deprecated"]
    components = {e["id"] for e in live if e.get("type") == "component"} | set(s2l.KIT_BORROWS)
    connections = {e["id"]: set(e.get("carries") or []) for e in live if e.get("type") == "connection"}
    packets = {e["id"] for e in live if e.get("type") == "packet"}
    keys(plan, s2l.PLAN_KEYS, "the plan")
    if plan.get("lesson") != script.get("id"):
        problems.append(f"scene plan: it is for \"{plan.get('lesson')}\", the script is \"{script.get('id')}\"")
    steps = plan.get("steps") or []
    if len(steps) != len(script.get("steps", [])):
        problems.append(f"scene plan: {len(steps)} steps, the script has {len(script.get('steps', []))}")
    things = plan.get("things") or {}
    if not things:
        problems.append("scene plan: no things")
    for tid, t in things.items():
        where = f"thing {tid}"
        keys(t, s2l.THING_KEYS, where)
        if not isinstance(t, dict):
            continue
        if t.get("component") not in components:
            problems.append(f"scene plan: {where}: component \"{t.get('component')}\" is not in the component kit")
        elif t.get("shape") and t["component"] not in s2l.KIT_BORROWS:
            problems.append(f"scene plan: {where}: a kit component has a fixed size; shape is not allowed")
        if not t.get("label"):
            problems.append(f"scene plan: {where}: no label")
        at = t.get("at")
        if not (isinstance(at, list) and len(at) == 2 and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in at)):
            problems.append(f"scene plan: {where}: no position (at: [x, y] in grid units)")
    links: dict[tuple[str, str], str | None] = {}
    for i, sp in enumerate(steps, 1):
        at = f"step {i}"
        keys(sp, s2l.STEP_KEYS, at)
        if not isinstance(sp, dict):
            continue
        on = set(sp.get("on_screen", []))
        for tid in sorted(on - set(things)):
            problems.append(f"scene plan: {at}: on_screen names \"{tid}\", which is not a thing")

        def shown(tid, what: str) -> bool:
            if tid not in on:
                problems.append(f"scene plan: {at}: {what} names \"{tid}\", which is not on screen in this step")
                return False
            return True

        for item in sp.get("connections", []):
            try:
                link = s2l.parse_link(item, at)
            except s2l.PlanError as e:
                problems.append(f"scene plan: {e}")
                continue
            ends = shown(link["from"], "a connection") & shown(link["to"], "a connection")
            style = link.get("style")
            if style not in connections:
                problems.append(f"scene plan: {at}: connection {link['from']} - {link['to']} needs a kit style "
                                f"({', '.join(sorted(connections))}), not \"{style}\"")
            if ends:
                links[(link["from"], link["to"])] = style
        for tid in ([sp["focus"]] if sp.get("focus") else []) + list(sp.get("status", {})):
            shown(tid, "focus or status")
        for n in sp.get("notes", []):
            keys(n, s2l.NOTE_KEYS, f"{at} note")
            if isinstance(n, dict):
                shown(n.get("on"), "a note")
        for p in sp.get("packets", []):
            keys(p, s2l.PACKET_KEYS, f"{at} packet")
            if not isinstance(p, dict):
                continue
            kind = PACKET_ALIAS.get(p.get("kind", "req"), p.get("kind", "req"))
            if kind not in packets:
                problems.append(f"scene plan: {at}: packet kind \"{p.get('kind')}\" is not a kit packet "
                                f"({', '.join(sorted(packets))})")
                continue
            if p.get("burst"):
                shown(p["burst"], "a burst")
                continue
            a, b = p.get("from"), p.get("to")
            if not (shown(a, "a packet") & shown(b, "a packet")):
                continue
            # a packet travels along a link drawn so far, in either direction (a reply goes back)
            style = links.get((a, b), links.get((b, a), "no link"))
            if style == "no link":
                problems.append(f"scene plan: {at}: a {kind} packet goes {a} -> {b}, and no link joins them")
            elif kind not in connections.get(style, set()):
                problems.append(f"scene plan: {at}: a {kind} packet goes {a} -> {b} on a {style} link, "
                                f"which does not carry {kind}")
    return problems


def cmd_check_scene_plan(lesson: Path, kit_path: Path | None) -> None:
    import rank   # standard library only
    script = read_json(lesson / "script.json")
    plan_file = lesson / "scene-plan.json"
    try:
        kit = rank.load_kit(kit_path, additions=None) if kit_path else rank.load_kit(additions=None)
    except rank.KitError as e:
        sys.exit(f"scene plan check cannot run: {e}")
    problems = (check_scene_plan(read_json(plan_file), script, kit) if plan_file.exists()
                else [f"scene plan: {plan_file} does not exist"])
    report = read_json(lesson / "grounding-report.json") if (lesson / "grounding-report.json").exists() else {}
    report["scene_plan_checks"] = {"problems": problems, "passed": not problems, "checked": today(),
                                   "kit_entries": len(kit)}
    write_json(lesson / "grounding-report.json", report)
    if problems:
        print("\n".join(problems))
        sys.exit(f"scene plan check failed: {len(problems)} problems")
    print("scene plan check passed: kit ids, positions, link styles and packets are valid")


def course_plans(course: Path) -> list[tuple[str, Path]]:
    """(folder name, folder) of the course intro and every lesson of course.json, in course order, that
    has a scene plan."""
    meta = read_json(course / "course.json") if (course / "course.json").exists() else {}
    folders = sorted(p.parent for p in course.glob("*/scene-plan.json"))
    folders += [course / "lessons" / slug for slug in meta.get("lessons", [])]
    return [(f.name, f) for f in folders if (f / "scene-plan.json").exists()]


def cast_problems(cast: dict, components: set[str], lessons: set[str], styles: set[str] | None = None) -> list[str]:
    """The cast file's own shape: each thing has a label, a kit component and a place; each course line
    joins two cast things with a kit connection style; kept entries name a lesson of the course and a cast
    thing or line."""
    import rules
    problems = []
    things = cast.get("things")
    if not isinstance(things, dict) or not things:
        return ["cast.json: no things (each recurring thing: {\"label\", \"component\", \"at\"})"]
    extra = sorted(set(cast) - {"layout", "things", "kept", "made_by", "lines", "kept_lines"})
    if extra:
        problems.append(f"cast.json: unknown field(s) {', '.join(extra)}")
    for tid, t in things.items():
        if not isinstance(t, dict):
            problems.append(f"cast.json: thing {tid} must be an object")
            continue
        unknown = sorted(set(t) - set(rules.CAST_FIELDS) - {"what", "general_label"})
        if "general_label" in t and not str(t.get("general_label", "")).strip():
            problems.append(f"cast.json: thing {tid} has an empty general_label")
        if unknown:
            problems.append(f"cast.json: thing {tid} has unknown field(s) {', '.join(unknown)}")
        if not str(t.get("label", "")).strip():
            problems.append(f"cast.json: thing {tid} has no label")
        if t.get("component") not in components:
            problems.append(f"cast.json: thing {tid}: component \"{t.get('component')}\" is not in the component kit")
        at = t.get("at")
        if not (isinstance(at, list) and len(at) == 2 and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in at)):
            problems.append(f"cast.json: thing {tid} has no place (at: [x, y] in grid units)")
    pairs = set()
    for k, ln in enumerate(cast.get("lines") or [], 1):
        if not isinstance(ln, dict) or ln.get("from") not in things or ln.get("to") not in things:
            problems.append(f"cast.json: line {k} must join two cast things ({{\"from\", \"to\", \"style\"}})")
            continue
        if styles is not None and ln.get("style") not in styles:
            problems.append(f"cast.json: line {ln['from']} - {ln['to']}: style \"{ln.get('style')}\" is not a kit connection")
        pairs.add(frozenset((ln["from"], ln["to"])))
    for lesson, kept_pairs in (cast.get("kept_lines") or {}).items():
        if lesson not in lessons:
            problems.append(f"cast.json: kept_lines entry for {lesson}, which is not a lesson of the course")
        for pair in kept_pairs or []:
            if not (isinstance(pair, list) and frozenset(pair) in pairs):
                problems.append(f"cast.json: kept_lines {lesson}: {pair} is not a course line")
    for lesson, entries in (cast.get("kept") or {}).items():
        if lesson not in lessons:
            problems.append(f"cast.json: kept entry for {lesson}, which is not a lesson of the course")
        for tid in entries or {}:
            if tid not in things:
                problems.append(f"cast.json: kept entry {lesson}/{tid} is not a cast thing")
    return problems


# How far apart the parts of one step can stand with text of at least 9 px at 1280x720 on the kit look,
# in grid units on the two screen axes (left to right is x - y, top to bottom is x + y), measured on the
# harness lessons with short notes (2026-12-02): a box of about 18 by 30.
ROOM_ACROSS, ROOM_UPDOWN = 18, 30


def cast_room(cast: dict) -> list[str]:
    """Advice on the cast's spread: what is left, on each screen axis, for a lesson's own parts when the
    lesson shows the whole cast. A cast that fills the room leaves its lessons nowhere to put a part."""
    at = [t["at"] for t in (cast.get("things") or {}).values()
          if isinstance(t, dict) and isinstance(t.get("at"), list) and len(t["at"]) == 2]
    if not at:
        return []
    across = [x - y for x, y in at]
    updown = [x + y for x, y in at]
    a, u = max(across) - min(across), max(updown) - min(updown)
    line = (f"the cast spreads {a:g} grid units left to right (x - y, {min(across):g} to {max(across):g}) and {u:g} top "
            f"to bottom (x + y, {min(updown):g} to {max(updown):g}); a step keeps 9 px text within about "
            f"{ROOM_ACROSS} by {ROOM_UPDOWN}")
    if a > ROOM_ACROSS - 6 or u > ROOM_UPDOWN - 6:
        return [line + ": a lesson that shows the whole cast has room for its own parts only at free places "
                "inside that spread; to leave a free column or row, stand the cast closer (about 6 apart instead of 7)"]
    return []


def generate_cast(course: Path) -> tuple[dict, list[str]]:
    """A cast from the course's existing scene plans: every thing id used by two or more of them, with
    the label, component and place most of them give it (a tie: the first lesson to draw it). A lesson whose
    scene form passed before the cast existed keeps its own values, recorded in `kept`; any other lesson
    must change to match. Returns (cast, lines to print)."""
    import forms
    plans = [(name, folder, read_json(folder / "scene-plan.json")) for name, folder in course_plans(course)]
    uses: dict[str, list[tuple[str, tuple]]] = {}
    for name, _, plan in plans:
        for tid, t in (plan.get("things") or {}).items():
            if isinstance(t, dict):
                uses.setdefault(tid, []).append((name, (t.get("label"), t.get("component"), tuple(t.get("at") or []))))
    things, kept, notes = {}, {}, []
    for tid, rows in uses.items():
        if len(rows) < 2:
            continue
        values = [v for _, v in rows]
        best = max(range(len(values)), key=lambda k: (values.count(values[k]), -k))   # most common, then the first
        label, component, at = values[best]
        things[tid] = {"label": label, "component": component, "at": list(at)}
    passed = {}
    for name, folder, _ in plans:
        ok, _, result = forms.result_status("scene", folder)
        passed[name] = ok and not result.get("blocking")
    for name, folder, plan in plans:
        for tid, want in things.items():
            t = (plan.get("things") or {}).get(tid)
            if not isinstance(t, dict):
                continue
            differ = {f: t.get(f) for f in ("label", "component", "at") if t.get(f) != want[f]}
            if not differ:
                continue
            if passed[name]:
                kept.setdefault(name, {})[tid] = differ
            else:
                notes.append(f"{name}: {tid} differs from the cast in {', '.join(differ)}; its scene form has not "
                             f"passed, so the lesson must change to match")
    cast = {"made_by": f"teach.py cast --from-lessons, {today()}", "things": dict(sorted(things.items()))}
    if kept:
        cast["kept"] = kept
    lines, kept_lines, line_notes = generate_lines(course, cast["things"])
    if lines:
        cast["lines"] = lines
    if kept_lines:
        cast["kept_lines"] = kept_lines
    return cast, notes + line_notes


def plan_lines(plan: dict) -> dict[frozenset, tuple[str, str, str]]:
    """The lines a scene plan draws: {the pair of ends: (from, to, style)}, from every step."""
    out = {}
    for sp in plan.get("steps") or []:
        for c in (sp.get("connections") or []) if isinstance(sp, dict) else []:
            if isinstance(c, dict) and c.get("from") and c.get("to"):
                out.setdefault(frozenset((c["from"], c["to"])), (c["from"], c["to"], c.get("style", "sync")))
            elif isinstance(c, str) and " - " in c:
                a, b = [x.strip() for x in c.split(" - ", 1)]
                out.setdefault(frozenset((a, b)), (a, b, "sync"))
    return out


def together(plan: dict, a: str, b: str) -> int | None:
    """The first step (1-based) with both a and b on screen, or None."""
    for i, sp in enumerate(plan.get("steps") or [], 1):
        on = sp.get("on_screen") or [] if isinstance(sp, dict) else []
        if a in on and b in on:
            return i
    return None


def generate_lines(course: Path, things: dict) -> tuple[list[dict], dict, list[str]]:
    """The course's standard lines: every pair of cast things that two or more lessons join, with the
    direction and style most of them give it (a tie: the first lesson). A lesson whose scene form passed
    before the lines existed and shows both ends without the line (or in another style) keeps that, in
    `kept_lines`; any other lesson must draw it. Returns (lines, kept_lines, lines to print)."""
    import forms
    plans = [(name, folder, read_json(folder / "scene-plan.json")) for name, folder in course_plans(course)]
    uses: dict[frozenset, list[tuple[str, str, str]]] = {}
    for _, _, plan in plans:
        for pair, ln in plan_lines(plan).items():
            if pair <= set(things):
                uses.setdefault(pair, []).append(ln)
    lines = []
    for pair, rows in uses.items():
        if len(rows) >= 2:
            best = max(range(len(rows)), key=lambda k: (rows.count(rows[k]), -k))
            a, b, style = rows[best]
            lines.append({"from": a, "to": b, "style": style})
    lines.sort(key=lambda ln: (ln["from"], ln["to"]))
    kept, notes = {}, []
    for name, folder, plan in plans:
        drawn = plan_lines(plan)
        for ln in lines:
            pair = frozenset((ln["from"], ln["to"]))
            if together(plan, ln["from"], ln["to"]) is None or (pair in drawn and drawn[pair][2] == ln["style"]):
                continue
            ok, _, result = forms.result_status("scene", folder)
            if ok and not result.get("blocking"):
                kept.setdefault(name, []).append(sorted(pair))
            else:
                notes.append(f"{name}: shows {ln['from']} and {ln['to']} without the course line between them "
                             f"({ln['style']}); its scene form has not passed, so the lesson must draw it")
    return lines, kept, notes


def cmd_cast(course: Path, from_lessons: bool, kit_path: Path | None, lines_from_lessons: bool = False) -> None:
    """Check the course's cast.json and how each lesson's scene plan matches it; with --from-lessons,
    write it first from the lessons that exist (refused when it already exists)."""
    import rank
    import rules
    import scene_to_lesson as s2l
    path = course / "cast.json"
    if lines_from_lessons:
        if not path.exists():
            sys.exit(f"cast: no {path} to add lines to; write it first")
        cast = read_json(path)
        if cast.get("lines"):
            sys.exit(f"cast: {path} has lines; edit them there")
        lines, kept_lines, notes = generate_lines(course, cast.get("things") or {})
        cast["lines"] = lines
        if kept_lines:
            cast["kept_lines"] = kept_lines
        write_json(path, cast)
        print(f"wrote {path}: {len(lines)} course line(s), kept_lines for {len(kept_lines)} lesson(s)")
        for line in notes:
            print(f"  {line}")
    if from_lessons:
        if path.exists():
            sys.exit(f"cast: {path} exists; edit it, or delete it to make it again from the lessons")
        cast, notes = generate_cast(course)
        if not cast["things"]:
            # a cast part is one that recurs: drawn by two or more scene plans. With fewer plans, or none
            # shared, there is nothing to take, and an empty cast.json would only fail the check below
            n = len(course_plans(course))
            sys.exit(f"cast: wrote nothing: --from-lessons takes a part only when two or more scene plans draw it, "
                     f"and this course has {n} scene plan{'' if n == 1 else 's'}"
                     + (" with no part in common" if n > 1 else "")
                     + f". Write {path} yourself with the parts the course's lessons will share (skill plan-course, "
                       f"step 4, \"The cast\"), then run teach.py cast {course}")
        write_json(path, cast)
        print(f"wrote {path}: {len(cast['things'])} things, kept entries for {len(cast.get('kept', {}))} lesson(s)")
        for line in notes:
            print(f"  {line}")
    if not path.exists():
        sys.exit(f"cast: no {path}; write it (skill plan-course, \"The cast\")")
    try:
        kit = rank.load_kit(kit_path, additions=None) if kit_path else rank.load_kit(additions=None)
    except rank.KitError as e:
        sys.exit(f"cast check cannot run: {e}")
    components = {e["id"] for e in kit if e.get("type") == "component" and e.get("status") != "deprecated"}
    components |= set(s2l.KIT_BORROWS)
    styles = {e["id"] for e in kit if e.get("type") == "connection"}
    cast = read_json(path)
    plans = course_plans(course)
    problems = cast_problems(cast, components, {name for name, _ in plans}, styles)
    for line in problems:
        print(line)
    differ = 0
    for name, folder in plans:
        found = rules.cast_rules(read_json(folder / "scene-plan.json"), name, cast, rules.other_plans(folder))
        differ += bool(found)
        for line in found:
            print(f"  {name}: {line}")
    for line in cast_room(cast):
        print(f"advisory: {line}")
    print(f"cast {course.name}: {'FAIL' if problems else 'PASS'} ({len(cast.get('things') or {})} things, "
          f"{len(cast.get('lines') or [])} line(s); "
          f"{len(plans) - differ} of {len(plans)} lesson plans match it)")
    if problems:
        sys.exit(1)


def cmd_order(topic: Path) -> None:
    print(" -> ".join(teaching_order(topic)))


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("register", "bundle", "verify-apply", "freshness", "eval-prepare", "eval-score",
                 "check-storyboard", "check-script", "check-scene", "check-scene-plan", "order", "log", "cast"):
        s = sub.add_parser(name)
        s.add_argument("topic", type=Path)
        s.add_argument("--version")
        s.add_argument("--from", dest="src", type=Path)
        s.add_argument("--sensitivity", default="public")
        s.add_argument("--file", type=Path)
        s.add_argument("--who", default="script")
        s.add_argument("--lesson", type=Path)
        s.add_argument("--folder", type=Path)
        s.add_argument("--title")
        s.add_argument("--line", action="append", default=[])
        s.add_argument("--styles", type=Path, default=PLUGIN / "story-styles")
        s.add_argument("--kit", type=Path, help="check-scene-plan: kit folder (default: LESSON_KIT_DIR, then the nearest "
                                                "lesson-kit at or above the workspace)")
        s.add_argument("--workspace", type=Path, help="folder holding the topic folders (default: the current folder)")
        s.add_argument("--from-lessons", action="store_true", help="cast: write cast.json from the course's existing "
                                                                   "scene plans first")
        s.add_argument("--lines-from-lessons", action="store_true", help="cast: add the course lines (pairs of cast "
                                                                         "things two lessons join) to an existing cast.json")
    a = p.parse_args()
    if a.workspace:
        os.chdir(a.workspace)
    if a.cmd == "register":
        cmd_register(a.topic, a.version, a.src, a.sensitivity)
    elif a.cmd == "bundle":
        cmd_bundle(a.topic, a.version)
    elif a.cmd == "verify-apply":
        cmd_verify_apply(a.topic, a.file, a.who)
    elif a.cmd == "freshness":
        cmd_freshness(a.topic, a.version)
    elif a.cmd == "eval-prepare":
        cmd_eval_prepare(a.topic)
    elif a.cmd == "eval-score":
        cmd_eval_score(a.topic, a.who)
    elif a.cmd == "check-storyboard":
        cmd_check_storyboard(a.topic, a.lesson, a.styles)
    elif a.cmd == "check-script":
        cmd_check_script(a.topic, a.lesson, a.styles)
    elif a.cmd == "check-scene":
        cmd_check_scene(a.topic, a.lesson)
    elif a.cmd == "check-scene-plan":
        cmd_check_scene_plan(a.lesson, a.kit)
    elif a.cmd == "order":
        cmd_order(a.topic)
    elif a.cmd == "log":
        cmd_log(a.folder or a.topic, a.title, a.line, a.who)
    elif a.cmd == "cast":
        cmd_cast(a.topic, a.from_lessons, a.kit, a.lines_from_lessons)


if __name__ == "__main__":
    main()
