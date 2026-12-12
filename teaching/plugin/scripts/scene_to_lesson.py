"""Turn a lesson's scene plan and approved script into the page engine's lesson.js. Deterministic.

Usage:
  python <plugin>/scripts/scene_to_lesson.py <lesson-dir> -o <out/lesson.js> [--plan <scene-plan.json>] [--look player|kit|...]
                                  [--engine <engine-dir>] [--compare <other/lesson.js>]

Words: title, summary, level, step titles, bodies, background lines and the key idea come from
<lesson-dir>/script.json only. Every other word on screen (names, notes, packet labels, table rows,
code lines, rail labels) comes from the scene plan. Nothing is made up here: before writing, every
on-screen string is checked to be a verbatim piece of one of the two files.
Pictures: positions, sizes, links, packets and states come from the scene plan's build fields,
described in scene_to_lesson.md next to this file. Nothing is laid out automatically.
The page's own lesson.js (<lesson-dir>/page/lesson.js) is never written unless --replace-page is given.
--compare loads both files in Node.js the way the engine's check does and lists every difference.
Standard library only.
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ENGINE_IN_SKILL = Path("system-lessons") / "skills" / "system-lessons" / "template" / "engine"


PLUGIN = Path(__file__).resolve().parent.parent


def _version_key(folder: Path) -> tuple:
    """1.10.0 after 1.9.0, and a release after its own pre-release (1.0.0 after 1.0.0-rc1)."""
    m = re.match(r"(\d+(?:\.\d+)*)(.*)", folder.name)
    if not m:
        return ((), False)
    nums = tuple(int(n) for n in m.group(1).split("."))
    return (nums + (0,) * (4 - len(nums)), not m.group(2))


def engine_places() -> list[Path]:
    """Where the engine may sit, in order, when LESSON_ENGINE_DIR is unset:
    1. the release bundle: plugins/governed-teaching next to plugins/system-lessons;
    2. the development layout: teaching/plugin, with system-lessons/ next to teaching/;
    3. an installed copy: the plugin cache keeps <marketplace>/<plugin>/<version>/, so the engine is
       <marketplace>/system-lessons/<version>/, newest version first;
    4. system-lessons/ next to the workspace (the current folder) or inside it."""
    places = [PLUGIN.parent / ENGINE_IN_SKILL, PLUGIN.parent.parent / ENGINE_IN_SKILL]
    cached = PLUGIN.parent.parent / ENGINE_IN_SKILL.parts[0]
    if cached.is_dir():
        versions = sorted((v for v in cached.iterdir() if v.is_dir()), key=_version_key, reverse=True)
        places += [v / Path(*ENGINE_IN_SKILL.parts[1:]) for v in versions]
    here = Path.cwd()
    places += [here.parent / ENGINE_IN_SKILL, here / ENGINE_IN_SKILL]
    return places


def default_engine() -> Path:
    """The page engine of the system-lessons skill: LESSON_ENGINE_DIR, else the first of engine_places()
    that holds shapes.js."""
    if os.environ.get("LESSON_ENGINE_DIR"):
        return Path(os.environ["LESSON_ENGINE_DIR"])
    places = engine_places()
    return next((p for p in places if (p / "shapes.js").exists()), places[0])


LOOKS = ("paper", "coral", "player", "kit")
BACKGROUND = "General background, not from the documentation:"   # the course's fixed marker for background lines

# The fields a scene plan may carry. Anything else is an error, so no text can slip in unseen.
PLAN_KEYS = {"lesson", "look", "things", "layout", "code_panel", "steps", "metrics", "page", "unlinked"}
PAGE_KEYS = {"eyebrow", "code_title", "code_keywords", "table", "learn"}
THING_KEYS = {"what", "component", "label", "reason", "at", "shape"}
SHAPE_KEYS = {"hx", "hy", "h", "cols", "rows", "count", "labelAt"}
# unlinked (plan or step): why no line joins the parts on screen (rules.py plan-scenes); never shown
STEP_KEYS = {"point", "on_screen", "connections", "change", "focus", "notes", "code_lines", "pictured_facts",
             "short", "tag", "tone", "status", "packets", "row", "values", "table_note", "queues", "counts", "of",
             "beats", "still", "unlinked", "code_scene", "timeline_scene", "screen_scene", "transition"}
# a code step (code_scene): an editor, and a console whose output scripts/code_runs.py captures
CODE_SCENE_KEYS = {"file", "lines", "mark", "console"}
# a timeline step (timeline_scene) and a screen step (screen_scene): the engine's scene parts
# (lesson-format.md, "Timeline steps", "Screen steps"); the engine's build check checks their insides
SCENE_KEYS = {"code_scene": ("code", CODE_SCENE_KEYS),
              "timeline_scene": ("timeline", {"lanes", "until", "unit", "bars", "dots", "stop", "history"}),
              "screen_scene": ("screen", {"device", "title", "rows", "active", "button", "tap", "state", "address"})}
# what a scene step cannot have: it shows its scene in place of the diagram, which it leaves as it was
CODE_STEP_DIAGRAM = ("connections", "focus", "notes", "status", "packets", "queues", "counts", "of", "beats")
TRANSITIONS = ("fade", "cut")
# a zoom ({"zoom": thing}) goes into the screen of one of these, a screen step of its device
ZOOM_PARTS = {"mobile-app": "phone", "browser": "browser"}
BEAT_KEYS = {"sentence", "action", "target", "label"}
BEAT_ACTIONS = ("focus", "reveal", "send", "note", "state")
NOTE_KEYS = {"on", "text", "tone", "side"}
LINK_KEYS = {"from", "to", "style", "bend", "arrows"}
PACKET_KEYS = {"from", "to", "burst", "kind", "label", "dur", "wait", "with"}
STATUSES = ("active", "ok", "error", "dim")
TONES = ("plain", "accent", "bad", "ok", "event", "quiet")
SIDES = ("right", "left", "above", "below")
CLASSIC_PACKETS = ("req", "res", "event", "error", "dead")
CLASSIC_STYLES = ("sync", "async", "external", "dead")
KIT_ALIAS = {"request": "req", "response": "res", "failure": "error"}      # the engine's own aliases (seq)
LEGEND_LABEL = {"req": "request", "res": "response", "event": "event", "error": "failure", "dead": "dead", "batch": "batch"}
KIT_BORROWS = ("tray",)   # the classic kinds a kit lesson may still use (engine: shapes.js KIT_BORROWS)


class PlanError(Exception):
    """The scene plan or script cannot be turned into a page. The message says what to fix."""


# ---------- what the engine accepts ----------

def classic_kinds(engine: Path) -> list[str]:
    src = (engine / "shapes.js").read_text(encoding="utf-8")
    m = re.search(r"\n  const KINDS = \{\n(.*?)\n  \};", src, re.S)
    if not m:
        raise PlanError(f"cannot find the node kinds in {engine / 'shapes.js'}")
    return re.findall(r"^    (\w+): \{", m.group(1), re.M)


def kit_vocabulary(engine: Path) -> dict:
    path = engine / "kit.js"
    if not path.exists():
        raise PlanError(f"look kit needs {path} (run the engine's import_kit.py)")
    m = re.search(r"NS\.KIT = (\{.*?\});\n", path.read_text(encoding="utf-8"), re.S)
    if not m:
        raise PlanError(f"cannot read the kit from {path}")
    kit = json.loads(m.group(1))
    return {"components": sorted(kit["components"]), "connections": sorted(kit["connections"]),
            "packets": sorted(kit["packets"]),
            # the kit's lanes and trays that show a count: a count in components.json (engine: build.py counts())
            "counting": sorted(k for k, v in kit["components"].items() if isinstance(v, dict) and v.get("count"))}


def vocabulary(look: str, engine: Path) -> dict:
    """What the engine accepts for a look. `counting` are the kinds a step may give counts (and, in the
    kit look, a total with `of`); `queues` the kinds that draw waiting messages."""
    if look == "kit":
        kit = kit_vocabulary(engine)
        return {"kinds": kit["components"] + [k for k in KIT_BORROWS if k not in kit["components"]],
                "styles": kit["connections"], "packets": kit["packets"] + ["req", "res", "error"],
                "counting": kit["counting"] + list(KIT_BORROWS), "totals": kit["counting"], "queues": ()}
    return {"kinds": classic_kinds(engine), "styles": list(CLASSIC_STYLES), "packets": list(CLASSIC_PACKETS),
            "counting": ["tray"], "totals": [], "queues": ("queue", "dlq")}


# ---------- text ----------

def paragraph(text: str) -> str:
    """Script text as page HTML: escaped, `name` as <code>name</code>."""
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(text, quote=False))


def body_html(step: dict) -> str:
    parts = ["<p>" + paragraph(p) + "</p>" for p in step["body"]]
    if step.get("background"):
        # class background: the engine audit counts body words without it, as the script rule does
        parts.append(f"<p class=\"background\"><em>{BACKGROUND}</em> " + paragraph(step["background"]) + "</p>")
    return "".join(parts)


def flat(text: str) -> str:
    text = re.sub(r"</?[a-zA-Z][^<>\n]*>", "", str(text)).replace("`", "")
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def strings_in(value) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        return [s for v in value.values() for s in strings_in(v)]
    if isinstance(value, list):
        return [s for v in value for s in strings_in(v)]
    return []


def on_screen_text(lesson: dict) -> list[tuple[str, str]]:
    """(where, text) for every word the page shows."""
    out = [("title", lesson["title"]), ("summary", lesson["summary"]), ("level", lesson.get("level", "")),
           ("eyebrow", lesson.get("eyebrow", ""))]
    out += [(f"node {i}", n["label"]) for i, n in lesson["nodes"].items()]
    if lesson.get("code"):
        out += [("code title", lesson["code"].get("title", ""))] + [("code", ln) for ln in lesson["code"]["lines"]]
    if lesson.get("table"):
        out.append(("table title", lesson["table"].get("title", "")))
    out += [(f"metric {m['id']}", m["label"]) for m in lesson.get("metrics", [])]
    out += [("learn", item["text"]) for item in lesson.get("learn", [])]
    for i, s in enumerate(lesson["steps"], 1):
        at = f"step {i}"
        out += [(f"{at} title", s["title"]), (f"{at} short", s.get("short", "")), (f"{at} tag", s.get("tag", ""))]
        sc = s.get("scene") or {}
        if sc.get("kind") == "code":
            out += [(f"{at} code file", sc.get("file", ""))] + [(f"{at} code", ln) for ln in sc.get("lines", [])]
            out += [(f"{at} console", ln) for ln in (sc.get("console") or {}).get("run", [])]
        elif sc.get("kind") == "timeline":
            out += [(f"{at} lane", ln.get("label", "")) for ln in sc.get("lanes", [])]
            out += [(f"{at} bar", b.get("label", "")) for b in sc.get("bars", [])] + [(f"{at} bar note", b["note"]) for b in sc.get("bars", []) if b.get("note")]
            if (sc.get("stop") or {}).get("label"):
                out.append((f"{at} stop", sc["stop"]["label"]))
            hist = sc.get("history") or {}
            out += [(f"{at} history", hist["title"])] if hist.get("title") else []
            out += [(f"{at} history row", r.get(k, "")) for r in hist.get("rows", []) for k in ("text", "of") if r.get(k)]
        elif sc.get("kind") == "screen":
            out += [(f"{at} screen {k}", sc[k]) for k in ("title", "button", "address") if sc.get(k)]
        out += [(f"{at} body", p) for p in re.findall(r"<p(?:\s[^>]*)?>(.*?)</p>", s["body"])]
        if s.get("key"):
            out += [(f"{at} key", s["key"]["label"]), (f"{at} key", s["key"]["text"])]
        out += [(f"{at} value {k}", str(v)) for k, v in s.get("metrics", {}).items() if isinstance(v, str)]
        out += [(f"{at} note", n["text"]) for n in s.get("notes", [])]
        out += [(f"{at} packet", f["label"]) for f in s.get("flows", Seq([])).items if f.get("label")]
        if s.get("tableNote"):
            out.append((f"{at} table note", s["tableNote"]))
    return [(w, t) for w, t in out if t]


def without_beat_labels(plan: dict) -> dict:
    """The plan with every beat's own label taken out, so a label is never its own source."""
    out = dict(plan)
    out["steps"] = [dict(sp, beats=[{k: v for k, v in b.items() if k != "label"} for b in sp.get("beats") or []
                                    if isinstance(b, dict)])
                    if isinstance(sp, dict) and sp.get("beats") else sp for sp in plan.get("steps", [])]
    return out


def beat_label_problems(script: dict, plan: dict) -> list[str]:
    """A beat's label must be words of the script or of the rest of the scene plan (never new words)."""
    sources = [flat(x) for x in strings_in(script) + strings_in(without_beat_labels(plan))]
    found = []
    for i, sp in enumerate(plan.get("steps", []), 1):
        for k, b in enumerate((sp.get("beats") or []) if isinstance(sp, dict) else [], 1):
            label = flat(b.get("label", "")) if isinstance(b, dict) else ""
            if label and not any(label in x for x in sources):
                found.append(f"step {i} beat {k}: the label \"{b['label'][:50]}\" is not words of the script or the scene plan")
    return found


def build_beats(sp: dict, ss: dict, step: dict, flows: list[dict], at: str) -> list[dict]:
    """The engine's beats for one step (see "Beats" in scene_to_lesson.md). Each beat holds back one
    thing the step already shows; a beat that points at a missing sentence or at something the step
    does not show is refused."""
    import page_voice
    said = len(page_voice.body_sentences(ss))
    out, last, seen = [], 0, set()
    for k, b in enumerate(sp.get("beats") or [], 1):
        where = f"{at} beat {k}"
        if not isinstance(b, dict):
            raise PlanError(f"{where}: a beat is {{sentence, action, target, label}}")
        check_keys(b, BEAT_KEYS, where)
        n, action, target, label = b.get("sentence"), b.get("action"), b.get("target"), b.get("label")
        if not (isinstance(n, int) and not isinstance(n, bool) and 1 <= n <= said):
            raise PlanError(f"{where}: sentence {n} does not exist; the step card's body has {said} sentence(s), "
                            "counted from 1 (the title is not counted)")
        if n < last:
            raise PlanError(f"{where}: beats go in the order of their sentences (sentence {n} after {last})")
        last = n
        if action not in BEAT_ACTIONS:
            raise PlanError(f"{where}: action \"{action}\" is not one of {', '.join(BEAT_ACTIONS)}")
        if not isinstance(target, str) or not target:
            raise PlanError(f"{where}: no target")
        status = step.get("status", {})
        if action == "send":
            ends = [t.strip() for t in re.split(r">|->| - ", target)]
            if len(ends) != 2:
                raise PlanError(f"{where}: a send target reads \"from>to\" (\"{target}\")")
            hits = [j for j, f in enumerate(flows) if f.get("from") == ends[0] and f.get("to") == ends[1]
                    and (label is None or flat(f.get("label", "")) == flat(label))]
            if not hits:
                raise PlanError(f"{where}: no packet {ends[0]} -> {ends[1]}" + (f" labelled \"{label}\"" if label else "")
                                + " in this step's packets: a beat sends one of the step's own packets")
            if len(hits) > 1 and label is None:
                raise PlanError(f"{where}: {len(hits)} packets {ends[0]} -> {ends[1]}: give the packet's label to say which")
            beat = {"sentence": n, "action": "send", "flow": next(j for j in hits if ("send", j) not in seen)
                    if any(("send", j) not in seen for j in hits) else hits[0]}
            key = ("send", beat["flow"])
        else:
            if target not in step.get("_things", ()):
                raise PlanError(f"{where}: target \"{target}\" is not a thing of the scene plan")
            if target not in step.get("_visible", ()):
                raise PlanError(f"{where}: target \"{target}\" is not on screen in this step")
            if action == "reveal":
                if target not in step.get("add", []):
                    raise PlanError(f"{where}: reveal \"{target}\", which this step does not add (it is already on "
                                    f"screen from an earlier step; reveal only a part new in this step, or use focus)")
                beat, key = {"sentence": n, "action": "reveal", "node": target}, ("node", target)
            elif action == "focus":
                if status.get(target) != "active":
                    raise PlanError(f"{where}: focus \"{target}\", which the step does not light (status active, or focus)")
                beat, key = {"sentence": n, "action": "focus", "node": target}, ("status", target)
            elif action == "state":
                if target not in status and target not in step.get("counts", {}) and target not in step.get("of", {}):
                    raise PlanError(f"{where}: state \"{target}\", which the step gives no status, count or total")
                if label in STATUSES and status.get(target) != label:
                    raise PlanError(f"{where}: state \"{label}\", but the step gives \"{target}\" {status.get(target, 'no status')}")
                beat, key = {"sentence": n, "action": "state", "node": target}, ("status", target)
            else:   # note
                notes = step.get("notes", [])
                hits = [j for j, x in enumerate(notes) if x["node"] == target and (label is None or flat(x["text"]) == flat(label))]
                if not hits:
                    raise PlanError(f"{where}: no note on \"{target}\"" + (f" reading \"{label}\"" if label else "")
                                    + " in this step's notes: a beat shows one of the step's own notes")
                if len(hits) > 1 and label is None:
                    raise PlanError(f"{where}: {len(hits)} notes on \"{target}\": give the note's text to say which")
                beat, key = {"sentence": n, "action": "note", "note": hits[0]}, ("note", hits[0])
        if key in seen or (key[0] == "status" and ("status", target) in seen):
            raise PlanError(f"{where}: an earlier beat of this step already holds back the same thing")
        seen.add(key)
        out.append(beat)
    return out


def foreign_text(lesson: dict, script: dict, plan: dict) -> list[str]:
    """Every on-screen string must be a verbatim piece of the script or the scene plan."""
    sources = [flat(s) for s in strings_in(script) + strings_in(plan)]
    problems = []
    for where, text in on_screen_text(lesson):
        piece = flat(text.replace(f"<em>{BACKGROUND}</em>", ""))
        if piece and piece.lower() != flat(script.get("level", "")).lower() and not any(piece in s for s in sources):
            problems.append(f"{where}: \"{text[:50]}\" is not in the script or the scene plan")
    return problems


# ---------- JavaScript out ----------

class Seq:
    """Packets of one step: written as seq(...) so the engine times them."""
    def __init__(self, items: list[dict]):
        self.items = items


class Raw(str):
    """Already JavaScript."""


IDENT = re.compile(r"[A-Za-z_$][\w$]*")


def js(value, indent: int = 0) -> str:
    pad, inner = "  " * indent, "  " * (indent + 1)
    if isinstance(value, Raw):
        return str(value)
    if isinstance(value, Seq):
        parts = [js(v, indent + 1) for v in value.items]
        return "seq(\n" + "".join(f"{inner}{p},\n" for p in parts) + pad + ")"
    if isinstance(value, dict):
        items = [f"{k if IDENT.fullmatch(k) else json.dumps(k)}: {js(v, indent + 1)}" for k, v in value.items()]
        one = "{ " + ", ".join(items) + " }" if items else "{}"
        if len(one) + len(pad) <= 110 and "\n" not in one:
            return one
        return "{\n" + "".join(f"{inner}{i},\n" for i in items) + pad + "}"
    if isinstance(value, list):
        items = [js(v, indent + 1) for v in value]
        one = "[" + ", ".join(items) + "]"
        if len(one) + len(pad) <= 110 and "\n" not in one:
            return one
        return "[\n" + "".join(f"{inner}{i},\n" for i in items) + pad + "]"
    return json.dumps(value, ensure_ascii=False)


def body_js(body: str) -> Raw:
    paras = re.findall(r"<p(?:\s[^>]*)?>.*?</p>", body)
    if "".join(paras) != body:   # never drop words silently
        raise PlanError(f"body is not a run of <p> paragraphs: {body[:60]}")
    return Raw("\n          + ".join(json.dumps(p, ensure_ascii=False) for p in paras))


def render(lesson: dict, source: str) -> str:
    head = ("/*\n * " + lesson["title"] + "\n"
            " * GENERATED by scene_to_lesson.py (governed-teaching plugin) from " + source + ".\n"
            " * Words from script.json, pictures from scene-plan.json. Do not edit; change those and run it again.\n"
            " * Lesson format: see references/lesson-format.md in the system-lessons skill.\n */\n")
    steps = []
    for s in lesson["steps"]:
        s = dict(s)
        s["body"] = body_js(s["body"])
        steps.append(s)
    data = dict(lesson, steps=steps)
    return (head + "(function () {\n  'use strict';\n  const seq = window.Lessons.seq;\n\n"
            "  window.LESSON = " + js(data, 1) + ";\n})();\n")


# ---------- the build ----------

def check_keys(obj: dict, allowed: set, where: str) -> None:
    extra = sorted(set(obj) - allowed)
    if extra:
        raise PlanError(f"{where}: unknown field(s) {', '.join(extra)} (allowed: {', '.join(sorted(allowed))})")


def parse_link(item, where: str) -> dict:
    if isinstance(item, str):
        parts = [p.strip() for p in item.split(" - ")]
        if len(parts) != 2 or not all(parts):
            raise PlanError(f"{where}: connection \"{item}\" must read \"a - b\"")
        return {"from": parts[0], "to": parts[1]}
    if isinstance(item, dict):
        check_keys(item, LINK_KEYS, where)
        if not item.get("from") or not item.get("to"):
            raise PlanError(f"{where}: a connection needs from and to")
        return dict(item)
    raise PlanError(f"{where}: a connection is \"a - b\" or {{from, to, style, bend}}")


def build(script: dict, plan: dict, look: str | None = None, engine: Path | None = None) -> dict:
    """The lesson data (window.LESSON) as a dict; flows are Seq objects."""
    engine = engine or default_engine()
    check_keys(plan, PLAN_KEYS, "scene plan")
    look = look or plan.get("look")
    if look not in LOOKS:
        raise PlanError(f"look \"{look}\" is not one of {', '.join(LOOKS)}")
    vocab = vocabulary(look, engine)
    if plan.get("lesson") != script.get("id"):
        raise PlanError(f"scene plan is for \"{plan.get('lesson')}\", script is \"{script.get('id')}\"")
    if len(plan["steps"]) != len(script["steps"]):
        raise PlanError(f"scene plan has {len(plan['steps'])} steps, script has {len(script['steps'])}")
    page = plan.get("page", {})
    check_keys(page, PAGE_KEYS, "page")

    things = plan["things"]
    nodes = {}
    for tid, t in things.items():
        where = f"thing {tid}"
        check_keys(t, THING_KEYS, where)
        if t.get("component") not in vocab["kinds"]:
            raise PlanError(f"{where}: unknown component \"{t.get('component')}\" for look {look}")
        if not t.get("label"):
            raise PlanError(f"{where}: no label")
        at = t.get("at")
        if not (isinstance(at, list) and len(at) == 2 and all(isinstance(v, (int, float)) for v in at)):
            raise PlanError(f"{where}: needs a position, at: [x, y] in grid units")
        shape = t.get("shape", {})
        check_keys(shape, SHAPE_KEYS, f"{where} shape")
        if look == "kit" and shape and t["component"] not in KIT_BORROWS:
            raise PlanError(f"{where}: a kit component has a fixed size; shape applies only to {', '.join(KIT_BORROWS)}")
        nodes[tid] = {"kind": t["component"], "x": at[0], "y": at[1], **shape, "label": t["label"]}

    code = None
    if plan.get("code_panel"):
        code = {"title": page.get("code_title", "")}
        if not code["title"]:
            raise PlanError("page: the code panel needs code_title")
        if page.get("code_keywords"):
            code["keywords"] = page["code_keywords"]
        code["lines"] = list(plan["code_panel"])

    table = page.get("table")
    metrics, metric_ids = [], set()
    if table:
        check_keys(table, {"title", "rows"}, "page table")
        for r in table.get("rows", []):
            check_keys(r, {"id", "label"}, "page table row")
            metrics.append({"id": r["id"], "label": r["label"]})
            metric_ids.add(r["id"])

    shown: list[str] = []
    links, seen_links = [], set()
    steps, kinds_used = [], []
    counted: dict[str, int] = {}
    totals: dict[str, int | None] = {}
    for i, (sp, ss) in enumerate(zip(plan["steps"], script["steps"]), 1):
        at = f"step {i}"
        check_keys(sp, STEP_KEYS, at)
        scene_fields = [k for k in SCENE_KEYS if sp.get(k) is not None]
        if len(scene_fields) > 1:
            raise PlanError(f"{at}: a step shows one scene; it has {' and '.join(scene_fields)}")
        scene_field = scene_fields[0] if scene_fields else None
        scene_plan = sp.get(scene_field) if scene_field else None
        if scene_plan is not None:
            kind, keys = SCENE_KEYS[scene_field]
            if not isinstance(scene_plan, dict):
                raise PlanError(f"{at}: {scene_field} is {{{', '.join(sorted(keys))}}}")
            check_keys(scene_plan, keys, f"{at} {scene_field}")
            for k in CODE_STEP_DIAGRAM:
                if sp.get(k):
                    raise PlanError(f"{at}: a {kind} step shows its {kind} in place of the diagram; it has no {k}")
            if "on_screen" in sp and sorted(sp["on_screen"]) != sorted(shown):
                raise PlanError(f"{at}: a {kind} step leaves the diagram as it was; drop on_screen (or repeat the step before's)")
        zoom = sp.get("transition") if isinstance(sp.get("transition"), dict) else None
        if zoom is not None:
            if set(zoom) != {"zoom"} or not isinstance(zoom["zoom"], str):
                raise PlanError(f"{at}: transition is \"fade\", \"cut\" or {{\"zoom\": \"<thing>\"}}")
            before = plan["steps"][i - 2] if i > 1 else None
            mine, theirs = scene_field == "screen_scene", bool(before) and before.get("screen_scene") is not None
            plain = lambda x: not any(x.get(k) is not None for k in SCENE_KEYS)
            if not before or mine == theirs or not plain(sp if theirs else before):
                raise PlanError(f"{at}: a zoom joins a diagram step and a screen step, one after the other (this step and the one before)")
            if zoom["zoom"] not in things:
                raise PlanError(f"{at}: zoom names \"{zoom['zoom']}\", which is not a thing")
            device = ZOOM_PARTS.get(things[zoom["zoom"]]["component"])
            screen = sp.get("screen_scene") or before.get("screen_scene")
            if device is None or device != screen.get("device"):
                raise PlanError(f"{at}: a zoom goes into a device's screen: the thing is a {things[zoom['zoom']]['component']}, "
                                f"the screen a {screen.get('device')} ({', '.join(f'{c}: {d}' for c, d in ZOOM_PARTS.items())})")
            if zoom["zoom"] not in (shown if mine else sp.get("on_screen", [])):
                raise PlanError(f"{at}: zoom names \"{zoom['zoom']}\", which is not on screen in the diagram step")
        elif sp.get("transition") is not None and sp["transition"] not in TRANSITIONS:
            raise PlanError(f"{at}: transition \"{sp['transition']}\" is not one of {', '.join(TRANSITIONS)}, or {{\"zoom\": \"<thing>\"}}")
        on = sp.get("on_screen", list(shown) if scene_plan is not None else [])
        for tid in on:
            if tid not in things:
                raise PlanError(f"{at}: on_screen names \"{tid}\", which is not a thing")
        add = [t for t in on if t not in shown]
        remove = [t for t in shown if t not in on]
        shown = [t for t in shown if t in on] + add
        visible = set(shown)

        def need(tid: str, what: str) -> None:
            if tid not in things:
                raise PlanError(f"{at}: {what} names \"{tid}\", which is not a thing")
            if tid not in visible:
                raise PlanError(f"{at}: {what} names \"{tid}\", which is not on screen in this step")

        for c in sp.get("connections", []):
            link = parse_link(c, at)
            need(link["from"], "a connection")
            need(link["to"], "a connection")
            if link.get("style") is None and look == "kit":
                raise PlanError(f"{at}: kit look: connection {link['from']} - {link['to']} needs a style ({', '.join(vocab['styles'])})")
            if link.get("style") is not None and link["style"] not in vocab["styles"]:
                raise PlanError(f"{at}: connection style \"{link['style']}\" is not one of {', '.join(vocab['styles'])}")
            key = (link["from"], link["to"])
            if key not in seen_links:
                seen_links.add(key)
                links.append(link)

        step = {"title": ss["title"]}
        step["short"] = sp.get("short", ss["title"])
        if sp.get("tag"):
            step["tag"] = sp["tag"]
        if sp.get("tone"):
            if sp["tone"] not in TONES:
                raise PlanError(f"{at}: tone \"{sp['tone']}\" is not one of {', '.join(TONES)}")
            step["tone"] = sp["tone"]
        if sp.get("transition"):
            step["transition"] = json.loads(json.dumps(sp["transition"]))
        if scene_plan is not None:
            kind, keys = SCENE_KEYS[scene_field]
            step["scene"] = {"kind": kind, **{k: json.loads(json.dumps(v)) for k, v in scene_plan.items() if k in keys}}
        if add:
            step["add"] = add
        if remove:
            step["remove"] = remove
        step["body"] = body_html(ss)
        if ss.get("note"):
            step["key"] = {"label": ss["note"]["title"], "text": paragraph(ss["note"]["text"])}
        if sp.get("code_lines"):
            if not code:
                raise PlanError(f"{at}: code_lines, but the plan has no code_panel")
            bad = [n for n in sp["code_lines"] if not (isinstance(n, int) and 1 <= n <= len(code["lines"]))]
            if bad:
                raise PlanError(f"{at}: code_lines {bad} are not lines of the code panel")
            step["code"] = list(sp["code_lines"])
        if sp.get("row") is not None:
            for r in [sp["row"]] if isinstance(sp["row"], str) else sp["row"]:
                if r not in metric_ids:
                    raise PlanError(f"{at}: row \"{r}\" is not a row of page.table")
            step["row"] = sp["row"]
        if sp.get("values"):
            for k in sp["values"]:
                if k not in metric_ids:
                    raise PlanError(f"{at}: value for \"{k}\", which is not a row of page.table")
            step["metrics"] = dict(sp["values"])
        if sp.get("table_note"):
            step["tableNote"] = sp["table_note"]
        for field, kinds in (("queues", vocab["queues"]), ("counts", vocab["counting"]), ("of", vocab["totals"])):
            for tid, n in sp.get(field, {}).items():
                need(tid, field)
                if not kinds:
                    raise PlanError(f"{at}: {field} do not apply in look {look}; a kit lane or tray shows its number with counts")
                if things[tid]["component"] not in kinds:
                    raise PlanError(f"{at}: {field} for \"{tid}\", which is a {things[tid]['component']}, not a {' or '.join(kinds)}")
                if not (isinstance(n, int) and not isinstance(n, bool) and n >= 0) and not (field == "of" and n is None):
                    raise PlanError(f"{at}: {field} for \"{tid}\" must be a whole number")
            if sp.get(field):
                step[field] = dict(sp[field])
        # counts and totals carry forward, as in the engine; a count cannot pass its total
        counted.update(sp.get("counts", {}))
        totals.update(sp.get("of", {}))
        for tid, n in counted.items():
            if totals.get(tid) is not None and n > totals[tid]:
                raise PlanError(f"{at}: \"{tid}\" counts {n} of {totals[tid]}; a count cannot go past its total")
        focus = sp.get("focus")
        if focus:
            need(focus, "focus")
        status = sp.get("status", {focus: "active"} if focus else {})
        for tid, v in status.items():
            need(tid, "status")
            if v not in STATUSES:
                raise PlanError(f"{at}: status \"{v}\" of {tid} is not one of {', '.join(STATUSES)}")
        if status:
            step["status"] = dict(status)
        notes = []
        for n in sp.get("notes", []):
            check_keys(n, NOTE_KEYS, f"{at} note")
            need(n.get("on"), "a note")
            note = {"node": n["on"], "text": n["text"]}
            for k, allowed in (("tone", TONES), ("side", SIDES)):
                if n.get(k) is not None:
                    if n[k] not in allowed:
                        raise PlanError(f"{at}: note {k} \"{n[k]}\" is not one of {', '.join(allowed)}")
                    note[k] = n[k]
            notes.append(note)
        if notes:
            step["notes"] = notes
        flows = []
        for p in sp.get("packets", []):
            check_keys(p, PACKET_KEYS, f"{at} packet")
            if p.get("burst"):
                need(p["burst"], "a burst")
            else:
                need(p.get("from"), "a packet")
                need(p.get("to"), "a packet")
            kind = p.get("kind", "req")
            if kind not in vocab["packets"]:
                raise PlanError(f"{at}: packet kind \"{kind}\" is not one of {', '.join(vocab['packets'])}")
            if not p.get("burst"):
                kinds_used.append(kind)
            flows.append({k: p[k] for k in ("from", "to", "burst", "kind", "label", "dur", "wait", "with") if k in p})
        if flows:
            step["flows"] = Seq(flows)
        if sp.get("still") not in (None, True, False):
            raise PlanError(f"{at}: still is true or false")
        if sp.get("beats"):
            if sp.get("still"):
                raise PlanError(f"{at}: a still step has no beats")
            step["_things"], step["_visible"] = things, visible
            beats = build_beats(sp, ss, step, flows, at)
            del step["_things"], step["_visible"]
            step["beats"] = beats
        steps.append(step)

    lesson = {"title": script["title"]}
    if page.get("eyebrow"):
        lesson["eyebrow"] = page["eyebrow"]
    lesson["summary"] = script["question"]
    if script.get("level"):
        lesson["level"] = script["level"][:1].upper() + script["level"][1:]
    lesson["theme"] = look
    lesson["changes"] = False     # the course writes no automatic "What changed" list
    legend = legend_for(kinds_used, look)
    if legend:
        lesson["legend"] = legend
    lesson["nodes"] = nodes
    lesson["links"] = links
    if code:
        lesson["code"] = code
    if table:
        if table.get("title"):
            lesson["table"] = {"title": table["title"]}
        lesson["metrics"] = metrics
    learn = []
    questions = script.get("check_questions", [])
    for item in page.get("learn", []):
        check_keys(item, {"question", "step"}, "page learn")
        q = item.get("question")
        if not (isinstance(q, int) and 1 <= q <= len(questions)):
            raise PlanError(f"page learn: question {q} is not one of the script's {len(questions)} check questions")
        if not (isinstance(item.get("step"), int) and 1 <= item["step"] <= len(steps)):
            raise PlanError(f"page learn: step {item.get('step')} does not exist")
        learn.append({"text": paragraph(questions[q - 1]["q"]), "step": item["step"]})
    if learn:
        lesson["learn"] = learn
    lesson["steps"] = steps

    problems = foreign_text(lesson, script, plan) + beat_label_problems(script, plan)
    if problems:
        raise PlanError("text not from the script or the scene plan:\n  " + "\n  ".join(problems))
    return lesson


def legend_for(kinds_used: list[str], look: str) -> list[dict]:
    """Name only the packet kinds the lesson uses; none when it uses the engine's default four.
    The labels are the engine's own legend words; a kit lesson names the kinds by their kit ids."""
    order = ["req", "res", "event", "error", "dead", "batch"]
    used = {KIT_ALIAS.get(k, k) for k in kinds_used}
    if not used or used == {"req", "res", "event", "error"}:
        return []
    kit_name = {v: k for k, v in KIT_ALIAS.items()}
    return [{"kind": kit_name.get(k, k) if look == "kit" else k, "label": LEGEND_LABEL[k]} for k in order if k in used]


# ---------- compare with another lesson.js ----------

EVAL_JS = r"""
const fs = require('fs');
global.window = { matchMedia: () => ({ matches: false }) };
for (const f of ['shapes.js', 'kit.js', 'layout.js']) if (fs.existsSync(process.argv[2] + '/' + f)) new Function('window', 'document', fs.readFileSync(process.argv[2] + '/' + f, 'utf8'))(window, {});
new Function('window', fs.readFileSync(process.argv[1], 'utf8'))(window);
process.stdout.write(JSON.stringify(window.LESSON));
"""


def evaluate(lesson_js: Path, engine: Path | None = None) -> dict:
    """window.LESSON of a lesson.js, as the engine sees it (seq() timings filled in)."""
    engine = engine or default_engine()
    node = shutil.which("node")
    if not node:
        raise PlanError("Node.js not found; it is needed to load a lesson.js for comparison")
    r = subprocess.run([node, "-e", EVAL_JS, str(lesson_js), str(engine)], capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        raise PlanError(f"cannot load {lesson_js}: {r.stderr.strip()}")
    return json.loads(r.stdout)


def differences(a, b, path: str = "") -> list[str]:
    """Every place where two lesson data trees differ (numbers within 1e-6)."""
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in list(a) + [k for k in b if k not in a]:
            if k not in b:
                out.append(f"{path}.{k}: only in generated: {json.dumps(a[k], ensure_ascii=False)[:120]}")
            elif k not in a:
                out.append(f"{path}.{k}: only in other: {json.dumps(b[k], ensure_ascii=False)[:120]}")
            else:
                out += differences(a[k], b[k], f"{path}.{k}")
        return out
    if isinstance(a, list) and isinstance(b, list):
        out = [f"{path}: {len(a)} items here, {len(b)} in other"] if len(a) != len(b) else []
        for i, (x, y) in enumerate(zip(a, b)):
            out += differences(x, y, f"{path}[{i}]")
        return out
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool) and not isinstance(b, bool):
        return [] if abs(a - b) < 1e-6 else [f"{path}: {a} here, {b} in other"]
    return [] if a == b else [f"{path}: {json.dumps(a, ensure_ascii=False)[:100]} here, {json.dumps(b, ensure_ascii=False)[:100]} in other"]


def scene_check(lesson_js: str, script: dict, topic: Path) -> list[str]:
    """teach.py's scene check, run on the text before it is written. teach.py reads the bundle."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import teach   # imported here: it needs PyYAML, and only this option uses it
    return teach.check_scene(lesson_js, teach.scene_support(script, teach.load_bundle(topic)["statements"]))


# ---------- command line ----------

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("lesson", type=Path, help="lesson folder holding script.json and scene-plan.json")
    ap.add_argument("-o", "--out", type=Path, required=True, help="where to write lesson.js")
    ap.add_argument("--plan", type=Path, help="scene plan to use instead of <lesson>/scene-plan.json")
    ap.add_argument("--look", choices=LOOKS, help="override the scene plan's look")
    ap.add_argument("--engine", type=Path, help="engine folder with shapes.js and kit.js (default: LESSON_ENGINE_DIR, "
                                                "then the bundled system-lessons plugin, then system-lessons next to the workspace)")
    ap.add_argument("--workspace", type=Path, help="workspace folder (default: the current folder)")
    ap.add_argument("--replace-page", action="store_true", help="allow writing <lesson>/page/lesson.js")
    ap.add_argument("--compare", type=Path, help="another lesson.js to compare the result with")
    ap.add_argument("--topic", type=Path, help="topic folder: also run the scene check (every number and API name "
                                               "on screen must be in the lesson's cited statements); nothing is written on failure")
    a = ap.parse_args(argv)
    if a.workspace:
        os.chdir(a.workspace)
    lesson_dir = a.lesson.resolve()
    out = a.out.resolve()
    if out == (lesson_dir / "page" / "lesson.js").resolve() and not a.replace_page:
        print(f"refusing to overwrite {out}; pass --replace-page to do that on purpose", file=sys.stderr)
        return 2
    plan_path = a.plan or lesson_dir / "scene-plan.json"
    try:
        script = json.loads((lesson_dir / "script.json").read_text(encoding="utf-8"))
        plan = json.loads(plan_path.read_text(encoding="utf-8"))
        lesson = build(script, plan, a.look, a.engine)
        text = render(lesson, f"{lesson_dir.name}/script.json and {plan_path.name}")
        if a.topic:
            problems = scene_check(text, script, a.topic)
            if problems:
                raise PlanError("scene check failed:\n  " + "\n  ".join(problems))
            print("scene check passed: every number and API name on screen is supported")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8", newline="\n")
        print(f"wrote {out}: {len(lesson['nodes'])} nodes, {len(lesson['steps'])} steps, look {lesson['theme']}")
        if a.compare:
            diffs = differences(evaluate(out, a.engine), evaluate(a.compare.resolve(), a.engine))
            print(f"{len(diffs)} difference(s) from {a.compare}")
            for d in diffs:
                print("  " + d)
    except PlanError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
