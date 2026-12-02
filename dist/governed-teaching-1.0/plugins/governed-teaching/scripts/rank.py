"""Rank lesson-kit components for one thing a scene needs. Deterministic.

This is the one ranking function. The command line below, the retrieval test
(retrieval-test/rank_kit.py), the scene plan check (teach.py check-scene-plan) and the MCP server
(<plugin>/mcp/rank_server.py) all use it.

Usage:
  python <plugin>/scripts/rank.py "<what it is and what it does>" [--level beginner] [--look player] [--state error] [--top 3]
  python <plugin>/scripts/rank.py --kind connection     every connection, not ranked
  python <plugin>/scripts/rank.py --kind packet         every packet, not ranked

How it ranks (settled by retrieval-test/RESULTS.md):
- Components are scored on id, name, represents, aliases, known_as, suits and summary: IDF-weighted
  word overlap per field, plus a bonus when a whole naming phrase appears in the need.
  not_for is not a ranking signal; it is returned with each hit for the final pick.
- Connections and packets are too few to rank. They are listed whole.
- The agent picks from the top three by reading confused_with and not_for, so every hit carries them.

The same need, kind, level, look and states always return the same list.

Kit folder (the folder holding components.json): LESSON_KIT_DIR; unset means the kit inside the plugin
(`<plugin>/kit`, as the release bundle ships it), else the nearest `lesson-kit` folder at or above the
workspace folder (the current folder), else at or above the plugin folder.
Metadata additions (proposed fields kept outside the kit, such as known_as): LESSON_KIT_ADDITIONS.
Unset means <workspace>/retrieval-test/metadata-additions.json when that file exists; an empty value
means none.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
from pathlib import Path

KINDS = ("component", "connection", "packet")

STOP = set("""a an the that which of to and or it is in on for with what this its by from as at be are
was were has have one two each any some our your their we you they them who when where how into out
than then so not no but can may only just also more most very about over under there here does do""".split())

# Field weights. Only these seven fields rank (RESULTS.md, "Which fields matter").
WEIGHTS = {"id": 4.0, "name": 4.0, "represents": 3.0, "aliases": 2.0, "known_as": 3.0, "suits": 1.0,
           "summary": 1.0}
# A whole naming phrase found in the need ("dead letter queue", "agent loop") is strong evidence.
PHRASE = 6.0
PHRASE_FIELDS = ("represents", "aliases", "known_as")
# What every hit carries, so the agent can choose among the top three.
CARD_FIELDS = ("id", "name", "represents", "summary", "aliases", "not_for", "confused_with")


class KitError(Exception):
    """The kit or the additions file cannot be found or read. The message says what to fix."""


# ---------------------------------------------------------------- loading

PLUGIN = Path(__file__).resolve().parent.parent
BUNDLED_KIT = PLUGIN / "kit"     # the release bundle ships the kit inside the plugin


def kit_dir() -> Path:
    """LESSON_KIT_DIR; else the kit inside the plugin (the release bundle); else the nearest `lesson-kit`
    at or above the workspace (the current folder), then at or above the plugin (the development layout)."""
    if os.environ.get("LESSON_KIT_DIR"):
        return Path(os.environ["LESSON_KIT_DIR"])
    if (BUNDLED_KIT / "components.json").exists():
        return BUNDLED_KIT
    here = Path.cwd().resolve()
    places = [folder / "lesson-kit" for folder in (here, *here.parents)]
    places += [folder / "lesson-kit" for folder in PLUGIN.parents if folder / "lesson-kit" not in places]
    return next((p for p in places if (p / "components.json").exists()), places[0])


def additions_path() -> Path | None:
    v = os.environ.get("LESSON_KIT_ADDITIONS")
    if v is None:
        default = Path.cwd() / "retrieval-test" / "metadata-additions.json"
        return default if default.exists() else None
    return Path(v) if v.strip() else None


def _read_json(path: Path, what: str):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except OSError as e:
        raise KitError(f"cannot read {what} {path}: {e.strerror or e}") from e
    except json.JSONDecodeError as e:
        raise KitError(f"{what} {path} is not valid JSON: {e}") from e


def merge_additions(entries: list[dict], additions: dict) -> list[dict]:
    """Extend list fields with the additions. A value already present (ignoring case) is not added twice,
    since a repeated phrase would count its bonus twice."""
    by_id = {e["id"]: e for e in entries}
    for cid, fields in additions.items():
        if cid.startswith("_") or cid not in by_id:
            continue
        e = by_id[cid]
        for f, vals in fields.items():
            merged, seen = [], set()
            for v in list(e.get(f) or []) + list(vals):
                k = v.lower() if isinstance(v, str) else json.dumps(v, sort_keys=True)
                if k not in seen:
                    seen.add(k)
                    merged.append(v)
            e[f] = merged
    return entries


_DEFAULT = object()


def load_kit(kit: Path | str | None = None, additions: Path | str | None | object = _DEFAULT) -> list[dict]:
    """The kit entries, plus the metadata additions. `kit` is the kit folder or its components.json."""
    kit = Path(kit) if kit is not None else kit_dir()
    path = kit if kit.suffix.lower() == ".json" else kit / "components.json"
    if not path.exists():
        where = "LESSON_KIT_DIR" if os.environ.get("LESSON_KIT_DIR") else "the default kit folder"
        raise KitError(f"lesson kit not found: {path} does not exist. Set LESSON_KIT_DIR to the folder "
                       f"that holds components.json (now using {where}: {kit}).")
    entries = _read_json(path, "lesson kit")
    if not isinstance(entries, list) or not all(isinstance(e, dict) and "id" in e for e in entries):
        raise KitError(f"lesson kit {path} must be a JSON list of entries, each with an id")
    add = additions_path() if additions is _DEFAULT else (Path(additions) if additions else None)
    if add is not None:
        if not add.exists():
            raise KitError(f"metadata additions file not found: {add}. Fix LESSON_KIT_ADDITIONS, "
                           "or set it to an empty value to rank the kit as delivered.")
        merge_additions(entries, _read_json(add, "metadata additions"))
    return entries


# ---------------------------------------------------------------- scoring

def stem(w: str) -> str:
    for suf in ("ies", "ing", "ed", "es", "s"):
        if len(w) > 4 and w.endswith(suf):
            return w[: -len(suf)] + ("y" if suf == "ies" else "")
    return w


def words(text: str) -> list[str]:
    return [stem(w) for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]


def field_text(e: dict, f: str) -> list[str]:
    v = e.get(f)
    if v is None:
        return []
    if f == "id":
        return [v.replace("-", " ")]
    if f == "not_for":
        # only the described thing, not the "(use x)" pointer
        return [re.sub(r"\(use [^)]*\)", "", n) for n in v]
    if f == "confused_with":
        return [d["choose_this_when"] for d in v]
    return v if isinstance(v, list) else [v]


def card(e: dict, fields: tuple[str, ...] = CARD_FIELDS) -> dict:
    return {f: e.get(f) for f in fields if f in e}


# The page engine and topic profiles name the kit's look "kit"; the kit itself calls it "player".
LOOK_ALIASES = {"kit": "player"}


def _passes(e: dict, kind: str, level: str | None, look: str | None, states: list[str] | None) -> bool:
    if e.get("type") != kind or e.get("status") == "deprecated":
        return False
    if level and level not in e.get("level", [level]):
        return False
    look = LOOK_ALIASES.get(look, look)
    if look and look not in e.get("appearance", {}).get("looks", [look]):
        return False
    return all(s in (e.get("states") or {}) for s in (states or []))


class Ranker:
    """Scores entries against a need. Build once per kit; rank() is cheap."""

    def __init__(self, entries: list[dict], weights: dict | None = None, phrase: float = PHRASE):
        self.entries = entries
        self.w = dict(WEIGHTS if weights is None else weights)
        self.phrase = phrase
        self.bags = []
        df: dict[str, int] = {}
        for e in entries:
            bag = {f: {w for t in field_text(e, f) for w in words(t)} for f in self.w}
            self.bags.append(bag)
            for t in set().union(*bag.values()):
                df[t] = df.get(t, 0) + 1
        n = len(entries)
        self.idf = {t: math.log(1 + n / c) for t, c in df.items()}

    def score(self, need: str, e: dict, bag: dict) -> float:
        need_words = words(need)
        q = set(need_words)
        score = 0.0
        for f, wt in self.w.items():
            if wt:
                score += wt * sum(self.idf.get(t, 0) for t in q & bag[f])
        if self.phrase:
            qs = " " + " ".join(need_words) + " "
            for f in PHRASE_FIELDS:
                if not self.w.get(f):
                    continue
                for p in field_text(e, f):
                    pw = words(p)
                    if len(pw) > 1 and " " + " ".join(pw) + " " in qs:
                        score += self.phrase * sum(self.idf.get(t, 0) for t in pw)
                    elif len(pw) == 1 and f == "known_as" and pw[0] in q:
                        score += self.phrase * self.idf.get(pw[0], 0)
        return score

    def rank(self, need: str, kind: str = "component", level: str | None = None, top: int = 3,
             look: str | None = "player", states: list[str] | None = None, outside: bool = False) -> list[dict]:
        """The best `top` entries of one kind for the need, best first. Each hit is a card with its score.
        Ranks connections and packets too when asked (the retrieval test measures that), but the command
        line and the server list those whole instead. With `outside` (the command line and the server),
        components the level left out that a choice still needs follow the hits (outside_level)."""
        out = []
        for e, bag in zip(self.entries, self.bags):
            if not _passes(e, kind, level, look, states):
                continue
            s = self.score(need, e, bag)
            if s > 0:
                out.append((round(s, 4), e["id"], e))
        out.sort(key=lambda r: (-r[0], r[1]))
        hits = [{**card(e), "score": s} for s, _, e in out[:top]]
        if level and outside:
            hits += self.outside_level(need, kind, level, look, states, hits)
        return hits

    def outside_level(self, need: str, kind: str, level: str, look: str | None, states: list[str] | None,
                      hits: list[dict]) -> list[dict]:
        """Components the level filter left out that a choice still needs: one that matches the need better
        than the last hit shown, or one a shown hit's not_for line points to ("(use x)") that matches the
        need at all. Listed after the hits, each with a note saying why it is there, so a level never
        silently hides the right component (a beginner lesson may still need an intermediate one)."""
        shown = {h["id"] for h in hits}
        floor = min((h["score"] for h in hits), default=0.0)
        pointed = {m for h in hits for n in h.get("not_for") or [] for m in re.findall(r"\(use ([a-z0-9-]+)\)", n)}
        extra = []
        for e, bag in zip(self.entries, self.bags):
            if e["id"] in shown or _passes(e, kind, level, look, states) or not _passes(e, kind, None, look, states):
                continue
            s = round(self.score(need, e, bag), 4)
            if s <= 0 or (s <= floor and e["id"] not in pointed):
                continue
            by = sorted(h["id"] for h in hits if any(f"(use {e['id']})" in n for n in h.get("not_for") or []))
            why = f"the not_for line of {' and '.join(by)} points to it" if by else "it matches the need better than the last hit"
            extra.append((-s, e["id"], {**card(e), "score": s, "outside_level": (
                f"its level is {', '.join(e.get('level', []))}, not {level}; listed because {why}")}))
        return [c for *_, c in sorted(extra)]


def list_kind(entries: list[dict], kind: str, level: str | None = None) -> list[dict]:
    """Every entry of one kind, in kit order, not ranked. Cards carry what is needed to choose."""
    extra = {"connection": ("suits", "carries", "allowed_between"), "packet": ("suits", "carried_by")}.get(kind, ())
    return [card(e, CARD_FIELDS + extra) for e in entries if _passes(e, kind, level, None, None)]


def get(entries: list[dict], cid: str) -> dict | None:
    return next((e for e in entries if e.get("id") == cid), None)


def rank(need: str, level: str | None = None, look: str | None = "player", states: list[str] | None = None,
         top: int = 3, entries: list[dict] | None = None) -> list[dict]:
    """Top components for one need. Loads the kit (and additions) when `entries` is not given."""
    return Ranker(entries if entries is not None else load_kit()).rank(need, "component", level, top, look, states)


# ---------------------------------------------------------------- command line

def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Rank lesson-kit components for one need.")
    p.add_argument("need", nargs="?", help="what the thing is and what it does")
    p.add_argument("--kind", choices=KINDS, default="component",
                   help="component is ranked; connection and packet are listed whole")
    p.add_argument("--level", choices=("beginner", "intermediate", "advanced"),
                   help="rank only components of this level; one outside it that a hit's not_for line points to, "
                        "or that matches better than the last hit, is listed after the hits with outside_level")
    p.add_argument("--look", default="player", help="drawing look: kit (the scene plans' name) or player (the kit's own "
                                                    "name for the same look); both give the same components")
    p.add_argument("--state", action="append", default=[], help="a state the drawing must have, repeatable")
    p.add_argument("--top", type=int, default=3)
    p.add_argument("--brief", action="store_true", help="one block per hit: id, summary, not_for and confused_with "
                                                        "(what you choose by), not JSON")
    p.add_argument("--kit", help="kit folder or components.json (default: LESSON_KIT_DIR, then the nearest "
                                 "lesson-kit at or above the workspace)")
    p.add_argument("--workspace", help="workspace folder (default: the current folder)")
    a = p.parse_args(argv)
    if a.workspace:
        os.chdir(a.workspace)
    try:
        entries = load_kit(a.kit) if a.kit else load_kit()
    except KitError as e:
        print(f"rank.py: {e}", file=sys.stderr)
        return 2
    if a.kind != "component":
        listed = list_kind(entries, a.kind, a.level)
        print(brief(listed) if a.brief else json.dumps(listed, indent=2))
        return 0
    if not a.need:
        p.error("a need is required to rank components")
    hits = Ranker(entries).rank(a.need, "component", a.level, max(1, a.top), a.look, a.state, outside=True)
    if not hits:
        looks = sorted({lk for e in entries for lk in e.get("appearance", {}).get("looks", [])})
        if LOOK_ALIASES.get(a.look, a.look) not in looks:
            print(f"rank.py: no component has look '{a.look}'. Looks in the kit: {', '.join(looks)}", file=sys.stderr)
    print(brief(hits) if a.brief else json.dumps(hits, indent=2))
    return 0


def brief(cards: list[dict]) -> str:
    """Cards as short text: the id and summary; what it is not for; and, against each other card listed,
    when to choose this one (its confused_with entry for that id): what a choice among them needs."""
    out = []
    ids = {c.get("id") for c in cards}
    for n, c in enumerate(cards, 1):
        if c.get("outside_level"):    # one line: what it is and why the level filter did not hide it
            out.append(f"{n}. {c.get('id')} (outside the level: {c['outside_level']}): {c.get('summary', '')}")
            continue
        out.append(f"{n}. {c.get('id')}: {c.get('summary', '')}")
        for field in ("carries", "carried_by"):
            if c.get(field):
                out.append(f"   {field.replace('_', ' ')}: {', '.join(map(str, c[field]))}")
        if c.get("not_for"):
            out.append("   not for: " + "; ".join(str(x) for x in c["not_for"]))
        for x in c.get("confused_with") or []:
            if isinstance(x, dict) and x.get("id") in ids:
                out.append(f"   rather than {x['id']}: choose this when {x.get('choose_this_when', '')}")
    return "\n".join(out) if out else "(no hit)"


if __name__ == "__main__":
    sys.exit(main())
