"""The retrieval test's view of the one ranking function in plugin/scripts/rank.py.

evaluate.py, make_cards.py and rebuild_l02.py measure the production ranker through these names.
The same need, kind, level and weights always return the same list.
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("lesson_rank", HERE.parent / "plugin" / "scripts" / "rank.py")
_rank = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_rank)

KIT = _rank.kit_dir() / "components.json"
OVERLAY = HERE / "metadata-additions.json"
WEIGHTS = _rank.WEIGHTS
Ranker = _rank.Ranker
stem, words, field_text = _rank.stem, _rank.words, _rank.field_text


def load(path: Path = KIT, overlay: bool = True) -> list[dict]:
    """The kit as delivered, plus the proposed additions in this folder (kept here, not written into the kit)."""
    return _rank.load_kit(path, OVERLAY if overlay and OVERLAY.exists() else None)


if __name__ == "__main__":
    import sys
    r = Ranker(load())
    kind = sys.argv[2] if len(sys.argv) > 2 else "component"
    print(json.dumps([{"id": h["id"], "score": h["score"]} for h in r.rank(sys.argv[1], kind)], indent=1))
