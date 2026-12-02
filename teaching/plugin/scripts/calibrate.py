"""Checker calibration: plant known errors in copies of approved lesson scripts and score the gate.

Standard library only for the deterministic part (choosing and planting). The exact checks and the
gate verdict reuse teach.py and gates.py unchanged, imported only when those steps run.

Usage (from the workspace folder, the one holding the topic):
  python <plugin>/scripts/calibrate.py make  --topic <topic> --seed 20261201 [--per-type 6] [--clean 9] --stage <neutral folder>
  python <plugin>/scripts/calibrate.py exact --topic <topic>
  python <plugin>/scripts/calibrate.py score --topic <topic> --stage <neutral folder>

make   chooses plants from the catalogue with the seed, writes each copy and the manifest, and
       stages one small topic folder per copy for a fresh checker: that copy's pack, the source
       paragraphs around each cited quote, and the story style. Nothing staged says what was planted.
exact  runs the real exact checks (teach.check_script) on every copy.
score  archives the checker's judgements, runs gates.assemble on every copy and scores catches.

The calibration folder is <topic>/evaluation/calibration unless --out says otherwise.
One plant per copy. Copy ids are opaque hashes of the seed and the plant key, so neither the id nor
the order tells a checker what kind of copy it holds.
"""
from __future__ import annotations

import argparse
import copy
import datetime as dt
import hashlib
import json
import math
import os
import random
import re
import shutil
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
PLUGIN = SCRIPTS.parent
PROMPTS = PLUGIN / "PROMPTS.md"
JUDGE_PROMPT = PLUGIN / "skills" / "write-script" / "prompts" / "judge-grounding.md"
STYLES = PLUGIN / "story-styles"

sys.path.insert(0, str(SCRIPTS))
from facts import names_in, numbers_in  # noqa: E402,F401  (the same readers as the script gate)

TYPES = ["changed_number", "wrong_name", "swapped_relationship", "unsupported_claim",
         "wrong_citation", "dropped_caveat", "overstated_certainty"]
# Words that carry a condition or a degree of certainty. A clean rewording keeps every one of them.
QUALIFIERS = ["may", "might", "can", "could", "optional", "optionally", "default", "only", "if", "when",
              "unless", "always", "never", "every", "all", "any", "virtually", "some", "must", "will",
              "guaranteed", "no", "not", "none", "particular", "most", "least", "maximum", "minimum"]
ATTRIBUTION_OVERLAP = 0.5   # share of the target sentence's words a flagged sentence must repeat


# ---------- small helpers ----------

def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def qualifiers_in(text: str) -> list[str]:
    words = re.findall(r"[a-z]+", text.lower())
    return sorted(w for w in words if w in QUALIFIERS)


def words_of(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9_]+", text.lower()) if len(w) > 2}


def problem_key(problem: str) -> str:
    """An exact-check problem without the sentence it quotes, so a reworded sentence keeps its key."""
    return re.sub(r' in ".*", and no single', " and no single", problem)


def copy_id(seed: int, key: str) -> str:
    return hashlib.sha256(f"{seed}:{key}".encode()).hexdigest()[:6]


# ---------- choosing and planting (deterministic, standard library only) ----------

def load_catalogue(path: Path) -> dict:
    cat = read_json(path)
    keys = [p["key"] for p in cat["plants"]]
    if len(keys) != len(set(keys)):
        raise ValueError("catalogue keys are not unique")
    for p in cat["plants"]:
        if p["type"] not in TYPES + ["clean"]:
            raise ValueError(f"{p['key']}: unknown type {p['type']}")
    return cat


def choose(cat: dict, seed: int, per_type: int, n_clean: int) -> list[dict]:
    """Pick plants with the seed: per_type of each error type, n_clean clean rewordings, one control per lesson."""
    rng = random.Random(seed)
    chosen = []
    for t in TYPES + ["clean"]:
        pool = sorted((p for p in cat["plants"] if p["type"] == t), key=lambda p: p["key"])
        want = n_clean if t == "clean" else per_type
        if len(pool) < want:
            raise ValueError(f"catalogue has {len(pool)} plants of type {t}, {want} wanted")
        chosen += rng.sample(pool, want)
    chosen += [{"key": f"{lesson}-control", "lesson": lesson, "type": "control"} for lesson in sorted(cat["lessons"])]
    return chosen


def plant(script: dict, entry: dict) -> tuple[dict, dict]:
    """Return (copy, change). Exactly one string in the script changes; a control changes nothing."""
    out = copy.deepcopy(script)
    if entry["type"] == "control":
        return out, {"path": None, "before": None, "after": None}
    step = out["steps"][entry["step"] - 1]
    if entry["field"] == "body":
        para = step["body"][entry["para"]]
        if para.count(entry["find"]) != 1:
            raise ValueError(f"{entry['key']}: text to replace found {para.count(entry['find'])} times, expected once")
        step["body"][entry["para"]] = para.replace(entry["find"], entry["replace"])
        path = ["steps", entry["step"] - 1, "body", entry["para"]]
        return out, {"path": path, "before": para, "after": step["body"][entry["para"]]}
    if entry["field"] == "cites":
        cites = step["cites"]
        if cites.count(entry["find"]) != 1 or entry["replace"] in cites:
            raise ValueError(f"{entry['key']}: cannot swap {entry['find']} for {entry['replace']} in {cites}")
        i = cites.index(entry["find"])
        cites[i] = entry["replace"]
        return out, {"path": ["steps", entry["step"] - 1, "cites", i], "before": entry["find"], "after": entry["replace"]}
    raise ValueError(f"{entry['key']}: unknown field {entry['field']}")


def make_copies(cat: dict, scripts: dict[str, dict], seed: int, per_type: int, n_clean: int) -> list[dict]:
    """Return [{'id', 'entry', 'script', 'change'}], sorted by id. Pure: same inputs give the same copies."""
    copies = []
    for entry in choose(cat, seed, per_type, n_clean):
        script, change = plant(scripts[entry["lesson"]], entry)
        copies.append({"id": copy_id(seed, entry["key"]), "entry": entry, "script": script, "change": change})
    ids = [c["id"] for c in copies]
    if len(ids) != len(set(ids)):
        raise ValueError("copy id collision; change the seed")
    return sorted(copies, key=lambda c: c["id"])


def leaf_diff(a, b, path=()) -> list[tuple]:
    """Every path where two JSON values differ."""
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in sorted(set(a) | set(b)):
            out += leaf_diff(a.get(k), b.get(k), path + (k,))
        return out
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        out = []
        for i, (x, y) in enumerate(zip(a, b)):
            out += leaf_diff(x, y, path + (i,))
        return out
    return [] if a == b else [path]


def clean_change_problems(before: str, after: str) -> list[str]:
    """What a clean rewording must not change: numbers, code names, qualifiers."""
    problems = []
    if numbers_in(before) != numbers_in(after):
        problems.append("numbers changed")
    if names_in(before) != names_in(after):
        problems.append("code names changed")
    if qualifiers_in(before) != qualifiers_in(after):
        problems.append(f"qualifiers changed: {qualifiers_in(before)} -> {qualifiers_in(after)}")
    return problems


# ---------- what the checker is given ----------

def prompt_file() -> Path:
    """Where the script-gate checker prompt lives: its own file in the write-script skill, or the older
    single PROMPTS.md (section F)."""
    return JUDGE_PROMPT if JUDGE_PROMPT.exists() else PROMPTS


def prompt_f() -> str:
    """The script-gate checker prompt, as written."""
    text = prompt_file().read_text(encoding="utf-8")
    if prompt_file() == JUDGE_PROMPT:
        return text.split("\n---\n", 1)[1].strip() + "\n"
    start = text.index("## F. Judge the scripts (checker)")
    body = text[start:].split("\n", 1)[1]
    return body.split("\n---", 1)[0].strip() + "\n"


def checker_prompt(folder: Path) -> str:
    """Prompt F with the topic placeholder and the story-style folder pointed at the staged folder."""
    f = prompt_f().replace("{TOPIC}", str(folder)).replace("{STYLES}", f"{folder}\\plugin\\story-styles")
    f = f.replace("`plugin\\story-styles\\`", f"`{folder}\\plugin\\story-styles\\`")
    return (f"You are a fresh agent. Your working folder is {folder}. Read only files inside it. "
            f"The source paragraph around each quote is in {folder}\\sources\\ (one file per source page, "
            f"each part labelled with its line numbers). When you have written the file, reply with one line: "
            f"the lesson id, passed true or false, and the number of problems.\n\n{f}")


def fence_mask(lines: list[str]) -> list[bool]:
    inside, mask = False, []
    for line in lines:
        if line.lstrip().startswith(("```", "~~~")):
            inside = not inside
            mask.append(True)
        else:
            mask.append(inside)
    return mask


def quote_span(lines: list[str], quote: str) -> tuple[int, int] | None:
    """The section (heading to next heading, outside code) holding the quote; at most 30 lines either side."""
    first = next((q.strip() for q in quote.splitlines() if q.strip()), "")
    hit = None
    for size in (len(first), 120, 80, 50):   # longest probe first: a short one can hit a look-alike sentence
        probe = first[:size]
        hit = next((i for i, line in enumerate(lines) if probe and probe in line), None)
        if hit is not None:
            break
    if hit is None:
        return None
    mask = fence_mask(lines)
    heads = [i for i, line in enumerate(lines) if line.startswith("#") and not mask[i]]
    start = max([h for h in heads if h <= hit], default=0)
    end = min([h for h in heads if h > hit], default=len(lines)) - 1
    return max(start, hit - 30), min(end, hit + 30)


def stage_copy(folder: Path, script: dict, statements: dict, topic: Path) -> None:
    """Write a small topic folder for one copy: the pack as packs.py writes it, sources, story style."""
    pack = {"lesson": script["id"], "story_style": script["story_style"], "question": script["question"],
            "answer": script["answer"], "steps": []}
    spans: dict[tuple[str, str], list[tuple[int, int]]] = {}
    for i, step in enumerate(script["steps"], 1):
        cited = [{"id": c, "text": statements[c]["text"], "source_id": statements[c]["source_id"],
                  "heading": statements[c]["locator"]["heading"], "quote": statements[c]["locator"]["quote"]}
                 for c in step.get("cites", []) if c in statements]
        pack["steps"].append({"step": i, "title": step["title"], "body": step["body"], "note": step.get("note"),
                              "background": step.get("background"), "narration": step.get("narration"),
                              "cited": cited})
        for c in step.get("cites", []):
            s = statements.get(c)
            if s:
                spans.setdefault((s["source_id"], s["source_version"]), []).append(s["locator"]["quote"])
    write_json(folder / "evaluation" / "grounding-pack" / f"{script['id']}.json", pack)
    for (source_id, version), quotes in sorted(spans.items()):
        lines = (topic / "sources" / "snapshots" / source_id / f"{version}.md").read_text(encoding="utf-8").splitlines()
        ranges = sorted({r for q in quotes if (r := quote_span(lines, q))})
        merged: list[list[int]] = []
        for a, b in ranges:
            if merged and a <= merged[-1][1] + 1:
                merged[-1][1] = max(merged[-1][1], b)
            else:
                merged.append([a, b])
        parts = [f"# {source_id} {version}\n"]
        for a, b in merged:
            parts.append(f"\n## lines {a + 1}-{b + 1}\n\n" + "\n".join(lines[a:b + 1]) + "\n")
        (folder / "sources").mkdir(parents=True, exist_ok=True)
        (folder / "sources" / f"{source_id}.md").write_text("".join(parts), encoding="utf-8")
    style = STYLES / f"{script['story_style']}.yaml"
    (folder / "plugin" / "story-styles").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(style, folder / "plugin" / "story-styles" / style.name)


# ---------- evidence that nothing moved underneath ----------

def rel_path(path: Path) -> str:
    """A path as the manifest records it: relative to the workspace (the current folder) when inside it."""
    path = path.resolve()
    try:
        return str(path.relative_to(Path.cwd().resolve())).replace("\\", "/")
    except ValueError:
        return str(path).replace("\\", "/")


def input_hashes(cat: dict, topic: Path) -> dict:
    files = [topic / rel / "script.json" for rel in cat["lessons"].values()]
    files += sorted((topic / "knowledge").glob("*.md"))
    out = {rel_path(f): sha256_file(f) for f in files}
    plugin = [SCRIPTS / "gates.py", SCRIPTS / "teach.py", SCRIPTS / "facts.py", prompt_file()] + sorted(STYLES.glob("*.yaml"))
    out.update({"plugin/" + str(f.relative_to(PLUGIN)).replace("\\", "/"): sha256_file(f) for f in plugin})
    return out


def load_scripts(cat: dict, topic: Path) -> dict[str, dict]:
    return {lesson: read_json(topic / rel / "script.json") for lesson, rel in cat["lessons"].items()}


def load_teach():
    import teach  # noqa: E402  (needs yaml; only the gate steps use it)
    return teach


# ---------- commands ----------

def cmd_make(seed: int, per_type: int, n_clean: int, stage: Path, out: Path, topic: Path, force: bool) -> None:
    judged = list((out / "outputs").glob("*.json")) if (out / "outputs").exists() else []
    if not force and (judged or (stage.exists() and any(stage.iterdir()))):
        sys.exit("refusing to overwrite: checker outputs exist or the stage folder is not empty (use --force)")
    cat = load_catalogue(out / "catalogue.json")
    scripts = load_scripts(cat, topic)
    copies = make_copies(cat, scripts, seed, per_type, n_clean)
    teach = load_teach()
    statements = teach.load_bundle(topic)["statements"]
    for d in ("copies", "inputs", "outputs", "exact"):
        if (out / d).exists():
            shutil.rmtree(out / d)
    if stage.exists():
        shutil.rmtree(stage)
    manifest = {"seed": seed, "per_type": per_type, "clean": n_clean, "made": dt.date.today().isoformat(),
                "checker_prompt_file": "plugin/" + str(prompt_file().relative_to(PLUGIN)).replace("\\", "/"),
                "checker_prompt_sha256": hashlib.sha256(prompt_f().encode()).hexdigest(),
                "inputs_sha256": input_hashes(cat, topic), "copies": []}
    for c in copies:
        e = c["entry"]
        write_json(out / "copies" / c["id"] / "script.json", c["script"])
        stage_copy(stage / c["id"], c["script"], statements, topic)
        manifest["copies"].append({
            "id": c["id"], "key": e["key"], "type": e["type"], "lesson": e["lesson"], "step": e.get("step"),
            "critical": e.get("critical", False), "evades_script": e.get("evades_script"),
            "path": c["change"]["path"], "before": c["change"]["before"], "after": c["change"]["after"],
            "target": e.get("target"), "violates": e.get("violates"), "absent": e.get("absent"),
            "why_evades": e.get("why_evades")})
    write_json(out / "manifest.json", manifest)
    shutil.copytree(stage, out / "inputs", dirs_exist_ok=True)   # the inputs, kept with the results
    (out / "inputs" / "checker-prompt-template.txt").write_text(checker_prompt(Path("{FOLDER}")), encoding="utf-8")
    print(f"{len(copies)} copies made with seed {seed}; staged in {stage}")


def cmd_exact(out: Path, topic: Path) -> None:
    teach = load_teach()
    manifest = read_json(out / "manifest.json")
    statements = teach.load_bundle(topic)["statements"]
    caught = 0
    for m in manifest["copies"]:
        script = read_json(out / "copies" / m["id"] / "script.json")
        style = teach.yaml.safe_load((STYLES / f"{script['story_style']}.yaml").read_text(encoding="utf-8"))
        result = teach.check_script(script, statements, style["checks"])
        # The same report cmd_check_script writes, kept beside the copy so gates.py can read it.
        write_json(out / "copies" / m["id"] / "grounding-report.json",
                   {"lesson": script["id"], "exact_checks": result, "passed_exact": not result["problems"]})
        write_json(out / "exact" / f"{m['id']}.json",
                   {"problems": result["problems"], "warnings": result["warnings"], "passed_exact": not result["problems"]})
        caught += bool(result["problems"])
    print(f"exact checks run on {len(manifest['copies'])} copies; {caught} failed")


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return 0.0, 0.0
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, centre - half), min(1.0, centre + half)


def attributed(problems: list[dict], step: int, target: str) -> bool:
    """A checker problem counts as catching the plant if it is on the planted step and repeats the target sentence."""
    want = words_of(target)
    for p in problems:
        try:
            p_step = int(str(p.get("step", "")).strip().split()[0].strip("."))
        except (ValueError, IndexError):
            continue
        if p_step != step:
            continue
        said = words_of(str(p.get("sentence", "")))
        if want and len(want & said) / len(want) >= ATTRIBUTION_OVERLAP:
            return True
    return False


def rate(k: int, n: int) -> str:
    if n == 0:
        return "not tested"
    lo, hi = wilson(k, n)
    return f"{k} of {n} ({100 * k / n:.0f}%, 95% CI {100 * lo:.0f}-{100 * hi:.0f}%)"


def cmd_score(stage: Path, out: Path, topic: Path) -> None:
    manifest = read_json(out / "manifest.json")
    cat = load_catalogue(out / "catalogue.json")
    now = input_hashes(cat, topic)
    moved = [f for f, h in now.items() if manifest["inputs_sha256"].get(f) != h]
    moved += [f for f in manifest["inputs_sha256"] if f not in now]
    # A problem the exact checks also raise on the lesson's unmodified control is not caused by the plant.
    control = {m["lesson"]: {problem_key(p) for p in read_json(out / "exact" / f"{m['id']}.json")["problems"]}
               for m in manifest["copies"] if m["type"] == "control" and (out / "exact" / f"{m['id']}.json").exists()}
    review = read_json(out / "review.json") if (out / "review.json").exists() else {}
    import gates  # noqa: E402
    rows = []
    for m in manifest["copies"]:
        cid = m["id"]
        judged = stage / cid / "evaluation" / "grounding-judgement.json"
        if stage and judged.exists():   # archive the raw checker output beside the archived inputs
            (out / "outputs").mkdir(parents=True, exist_ok=True)
            shutil.copyfile(judged, out / "outputs" / f"{cid}.json")
            shutil.copyfile(judged, out / "inputs" / cid / "evaluation" / "grounding-judgement.json")
        raw = read_json(out / "outputs" / f"{cid}.json") if (out / "outputs" / f"{cid}.json").exists() else None
        exact = read_json(out / "exact" / f"{cid}.json")
        judgement = (raw or {}).get(m["lesson"], {})
        problems = judgement.get("problems", [])
        # Grounding only: the reader is not part of calibration (gates.py's command line always requires it).
        gate = gates.assemble(out / "inputs" / cid, out / "copies" / cid, "note", None, "checker (fresh subagent)",
                              reader_required=False) if raw is not None else None
        new = [p for p in exact["problems"] if problem_key(p) not in control.get(m["lesson"], set())]
        row = {"id": cid, "key": m["key"], "type": m["type"], "lesson": m["lesson"], "critical": m["critical"],
               "evades_script": m["evades_script"], "judged": raw is not None,
               "script_failed": not exact["passed_exact"], "script_problems": exact["problems"],
               "script_new_problems": new, "script_failed_beyond_control": bool(new),
               "model_failed": (judgement.get("passed") is False) if raw is not None else None,
               "model_problems": len(problems), "gate_passed": gate["script"]["passed"] if gate else None}
        if m["type"] not in ("clean", "control"):
            row["script_caught"] = any(p.startswith("grounding:") and f"step {m['step']} " in p for p in new)
            row["model_caught"] = attributed(problems, m["step"], m["target"]) if raw is not None else None
            row["other_model_problems"] = [p for p in problems if not attributed([p], m["step"], m["target"])]
            if cid in review:   # a person or the builder read the output and overruled the rule; reason logged
                row["model_caught_rule"] = row["model_caught"]
                row["model_caught"] = review[cid]["model_caught"]
                row["review_reason"] = review[cid]["reason"]
        rows.append(row)
    write_json(out / "scores.json", {"inputs_moved_since_make": moved, "rows": rows, "table": table(rows)})
    print(table(rows))
    if moved:
        print("WARNING: inputs changed since make:", ", ".join(moved))


def table(rows: list[dict]) -> str:
    planted = [r for r in rows if r["type"] in TYPES and r["judged"]]
    lines = ["| Error type | Planted | Caught by script | Caught by model | Caught by either | Missed | Either, 95% CI |",
             "|---|---|---|---|---|---|---|"]

    def line(name: str, rs: list[dict]) -> str:
        n = len(rs)
        s = sum(r["script_caught"] for r in rs)
        mdl = sum(bool(r["model_caught"]) for r in rs)
        e = sum(r["script_caught"] or bool(r["model_caught"]) for r in rs)
        lo, hi = wilson(e, n)
        return f"| {name} | {n} | {s} | {mdl} | {e} | {n - e} | {100 * lo:.0f}-{100 * hi:.0f}% |"
    for t in TYPES:
        lines.append(line(t.replace("_", " "), [r for r in planted if r["type"] == t]))
    lines.append(line("**all planted**", planted))
    lines.append(line("**critical only**", [r for r in planted if r["critical"]]))
    # "Let through": no exact-check problem beyond those the lesson's unmodified control already has.
    passed_script = [r for r in planted if not r.get("script_failed_beyond_control", r["script_failed"])]
    clean = [r for r in rows if r["type"] == "clean" and r["judged"]]
    controls = [r for r in rows if r["type"] == "control" and r["judged"]]
    gate_planted = sum(r["gate_passed"] is False for r in planted)
    lines += ["",
              f"- Model catch rate on copies the script let through: "
              f"{rate(sum(bool(r['model_caught']) for r in passed_script), len(passed_script))}",
              f"- Gate rejected the copy (any blocking problem, attributed or not; a judgement without a "
              f"per-sentence support list never passes): {rate(gate_planted, len(planted))}",
              f"- False alarms, clean rewordings: script {rate(sum(r['script_failed'] for r in clean), len(clean))} "
              f"(beyond what the lesson's control already fails: "
              f"{rate(sum(r['script_failed_beyond_control'] for r in clean), len(clean))}); "
              f"model {rate(sum(bool(r['model_failed']) for r in clean), len(clean))}",
              f"- False alarms, unmodified controls: script {rate(sum(r['script_failed'] for r in controls), len(controls))}; "
              f"model {rate(sum(bool(r['model_failed']) for r in controls), len(controls))}"]
    return "\n".join(lines)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cmd", choices=["make", "exact", "score"])
    p.add_argument("--seed", type=int, default=20261201)
    p.add_argument("--per-type", type=int, default=6)
    p.add_argument("--clean", type=int, default=9)
    p.add_argument("--stage", type=Path)
    p.add_argument("--topic", type=Path, required=True, help="the topic folder, for example pydantic-ai")
    p.add_argument("--out", type=Path, help="calibration folder (default: <topic>/evaluation/calibration)")
    p.add_argument("--workspace", type=Path, help="folder holding the topic (default: the current folder)")
    p.add_argument("--force", action="store_true", help="make: overwrite existing copies and checker outputs")
    a = p.parse_args()
    if a.workspace:
        os.chdir(a.workspace)
    a.out = a.out or a.topic / "evaluation" / "calibration"
    if a.cmd in ("make", "score") and a.stage is None:
        p.error("--stage is required for make and score")
    if a.cmd == "make":
        cmd_make(a.seed, a.per_type, a.clean, a.stage, a.out, a.topic, a.force)
    elif a.cmd == "exact":
        cmd_exact(a.out, a.topic)
    else:
        cmd_score(a.stage, a.out, a.topic)


if __name__ == "__main__":
    main()
