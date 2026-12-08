"""Build the hand-over bundle and its zip from the source folders. Standard library only. Re-runnable:
the output folder is deleted and built again, so never edit it by hand.

    python teaching/release/build_bundle.py [--out <folder>]

Reads (never changes):
  teaching/plugin    -> plugins/governed-teaching
  system-lessons     -> plugins/system-lessons
  lesson-kit         -> plugins/governed-teaching/kit   (a copy; the kit itself is read only)
  teaching/release   -> marketplace.json, INSTALL.md, INSTRUCTION.md, LICENSES.md, MAINTAINING.md at the bundle root
Writes:
  <out>/governed-teaching-<version>/  and  <out>/governed-teaching-<version>.zip
  (default <out>: the dist folder next to teaching/)
Left out: test caches, __pycache__, .hyperframes work folders, scratch files, backups, and each
plugin's own marketplace.json (the bundle has one marketplace for both).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import zipfile
from pathlib import Path

RELEASE = Path(__file__).resolve().parent
ROOT = RELEASE.parent.parent                     # the folder holding teaching/, system-lessons/, lesson-kit/
TEACHING = ROOT / "teaching" / "plugin"
ENGINE = ROOT / "system-lessons"
KIT = ROOT / "lesson-kit"
VERSION = "1.0.6"
NAME = "governed-teaching-1.0"

SKIP_DIRS = {"__pycache__", ".pytest_cache", ".hyperframes", "node_modules", "renders", ".git", "backups",
             "before-additions"}
SKIP_FILES = {"offline.log", ".DS_Store", "Thumbs.db", "desktop.ini"}
SKIP_SUFFIXES = {".pyc", ".pyo", ".bak", ".orig", ".tmp", ".swp", ".log"}
# file names that are backup copies, by their own name
SKIP_NAMES_CONTAINING = (".before-", ".backup", "-backup", "~")
# per source: paths (relative, forward slashes) that are not shipped
SKIP_PATHS = {
    TEACHING: {".claude-plugin/marketplace.json"},
    ENGINE: {".claude-plugin/marketplace.json"},
    KIT: set(),
}


def skipped(src_root: Path, path: Path) -> bool:
    rel = path.relative_to(src_root)
    if SKIP_DIRS & set(rel.parts[:-1] if path.is_file() else rel.parts):
        return True
    if path.is_file():
        name = path.name
        if (name in SKIP_FILES or path.suffix.lower() in SKIP_SUFFIXES
                or any(s in name for s in SKIP_NAMES_CONTAINING)):
            return True
    return rel.as_posix() in SKIP_PATHS[src_root]


def copy_tree(src: Path, dst: Path) -> list[str]:
    left_out = set()
    for path in sorted(src.rglob("*")):
        if skipped(src, path):
            parts = path.relative_to(src).parts
            cut = next((i for i, part in enumerate(parts) if part in SKIP_DIRS), len(parts) - 1)
            left_out.add("/".join(parts[:cut + 1]) + ("/" if cut < len(parts) - 1 or path.is_dir() else ""))
            continue
        if path.is_file():
            target = dst / path.relative_to(src)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)
    return sorted(left_out)


def check_versions(bundle: Path) -> None:
    market = json.loads((bundle / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    for entry in market["plugins"]:
        manifest = bundle / entry["source"] / ".claude-plugin" / "plugin.json"
        got = json.loads(manifest.read_text(encoding="utf-8"))
        if got["name"] != entry["name"] or got["version"] != VERSION or entry.get("version") != VERSION:
            sys.exit(f"version or name mismatch: {manifest} says {got['name']} {got['version']}, "
                     f"marketplace says {entry['name']} {entry.get('version')}, release is {VERSION}")
    if market.get("metadata", {}).get("version") != VERSION:
        sys.exit(f"marketplace metadata.version must be {VERSION}")


def check_clean(bundle: Path) -> None:
    bad = [p for p in bundle.rglob("*") if p.name in SKIP_DIRS | SKIP_FILES or p.suffix.lower() in SKIP_SUFFIXES]
    nested = [p for p in (bundle / "plugins").rglob("marketplace.json")]
    if bad or nested:
        sys.exit("left-out files reached the bundle:\n" + "\n".join(map(str, bad + nested)))


def remove_empty_dirs(bundle: Path) -> None:
    for d in sorted((p for p in bundle.rglob("*") if p.is_dir()), key=lambda p: len(p.parts), reverse=True):
        if not any(d.iterdir()):
            d.rmdir()


def write_sums(bundle: Path) -> None:
    lines = []
    for p in sorted(bundle.rglob("*")):
        if p.is_file() and p.name != "SHA256SUMS.txt":
            lines.append(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(bundle).as_posix()}")
    (bundle / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def make_zip(bundle: Path, zip_path: Path) -> None:
    zip_path.unlink(missing_ok=True)
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for p in sorted(bundle.rglob("*")):
            if p.is_file():
                z.write(p, f"{bundle.name}/{p.relative_to(bundle).as_posix()}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, default=ROOT / "dist")
    a = ap.parse_args()
    bundle = a.out.resolve() / NAME
    if bundle.exists():
        shutil.rmtree(bundle)
    plugins = bundle / "plugins"
    left_out = []
    left_out += [f"teaching/plugin/{p}" for p in copy_tree(TEACHING, plugins / "governed-teaching")]
    left_out += [f"system-lessons/{p}" for p in copy_tree(ENGINE, plugins / "system-lessons")]
    left_out += [f"lesson-kit/{p}" for p in copy_tree(KIT, plugins / "governed-teaching" / "kit")]
    (bundle / ".claude-plugin").mkdir(parents=True)
    shutil.copy2(RELEASE / "marketplace.json", bundle / ".claude-plugin" / "marketplace.json")
    for name in ("INSTALL.md", "INSTRUCTION.md", "LICENSES.md", "MAINTAINING.md"):
        shutil.copy2(RELEASE / name, bundle / name)
    remove_empty_dirs(bundle)
    check_versions(bundle)
    check_clean(bundle)
    write_sums(bundle)
    zip_path = bundle.parent / f"{NAME}.zip"
    make_zip(bundle, zip_path)
    files = sum(1 for p in bundle.rglob("*") if p.is_file())
    size = sum(p.stat().st_size for p in bundle.rglob("*") if p.is_file())
    print(f"bundle {bundle}: {files} files, {size / 1e6:.1f} MB")
    print(f"zip    {zip_path}: {zip_path.stat().st_size / 1e6:.1f} MB")
    print("left out:\n  " + "\n  ".join(left_out))

    return 0


if __name__ == "__main__":
    sys.exit(main())
