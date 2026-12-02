"""Pack this folder into ../knowledge-graph-handoff.zip for moving to another session. Standard library only."""
import os
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent / "knowledge-graph-handoff.zip"
SKIP_DIRS = {"node_modules", "__pycache__"}


def main() -> None:
    files = []
    for folder, dirs, names in os.walk(ROOT):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.startswith("."))
        for name in sorted(names):
            files.append(Path(folder) / name)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(f, (Path(ROOT.name) / f.relative_to(ROOT)).as_posix())
    print(f"wrote {OUT} ({OUT.stat().st_size // 1024} KB, {len(files)} files)")
    for f in files:
        print("  " + f.relative_to(ROOT).as_posix())


if __name__ == "__main__":
    main()
