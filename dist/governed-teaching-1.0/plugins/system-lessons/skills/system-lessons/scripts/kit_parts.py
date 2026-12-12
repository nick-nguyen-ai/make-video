#!/usr/bin/env python3
"""List the kit's parts a kit lesson can name (a node's `kind`), with their one-line use.

    python kit_parts.py                  every part: id, name, base shape, what it is for
    python kit_parts.py retry queue      only parts whose id, name, base, use or other words
                                         hold every word given (case does not matter)
    python kit_parts.py --json [words]   the same, as JSON

The list is scripts/kit_parts.json, written by import_kit.py from the kit's components.json, so it
always matches the drawings in engine/kit.js. A part marked "outside" is drawn in the kit's yellow
fill: it means a system outside our control. A node's `label` is the name shown on the page; it may
differ from the part's name (kind 'tool', label 'search rooms').
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PARTS = Path(__file__).resolve().parent / "kit_parts.json"


def load() -> list[dict]:
    if not PARTS.exists():
        sys.exit(f"{PARTS} is missing: run import_kit.py <kit-dir> once (it writes the kit's drawings and this list)")
    return json.loads(PARTS.read_text(encoding="utf-8-sig"))["parts"]


def matches(part: dict, words: list[str]) -> bool:
    hay = " ".join([part["id"], part["name"], part["base"], part["use"], *part.get("words", [])]).lower()
    return all(w.lower() in hay for w in words)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("words", nargs="*", help="keep parts that hold every one of these words")
    ap.add_argument("--json", action="store_true", help="print JSON")
    args = ap.parse_args(argv)
    found = [p for p in load() if matches(p, args.words)]
    if args.json:
        print(json.dumps([{k: p[k] for k in ("id", "name", "base", "use", "outside")} for p in found], indent=1))
        return 0 if found else 1
    if not found:
        print(f"no kit part matches {' '.join(args.words)!r}; try fewer or other words")
        return 1
    w = max(len(p["id"]) for p in found)
    for p in found:
        print(f"{p['id']:<{w}}  {p['name']} ({p['base']}{', outside' if p['outside'] else ''}): {p['use']}")
    print(f"{len(found)} part(s). Use the id as the node's kind: {{ kind: '{found[0]['id']}', label: '...' }}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
