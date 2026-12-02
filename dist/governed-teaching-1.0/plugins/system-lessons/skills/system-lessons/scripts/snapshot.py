#!/usr/bin/env python3
"""Screenshot every step of a lesson with headless Chrome or Edge, for review.

    python snapshot.py <lesson-dir> [--steps 1,4,7] [--width 1440 --height 900] [--dark] [--out DIR]
    python snapshot.py <lesson-dir> --beats 5-0,5-1 [...]    a step after K of its beats: step-05-beat-1.png

Writes <lesson-dir>/snapshots/step-01.png ... (or --out). Pages render in reduced-motion mode,
so every packet of a step is drawn at once, spread along its path, with its label: one still
frame that shows everything the step can put on screen. Overlaps you see there are real.
No server needed: the lesson is opened from disk.
--beats takes pictures of steps with beats part-way: N-K opens #step-N-beat-K, the step's picture once
its first K beats have landed (K = 0 is its opening picture), held there.
"""
import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

CANDIDATES = [
    os.environ.get("LESSON_CHROME", ""),
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
]


def find_browser() -> str | None:
    for c in CANDIDATES:
        if c and Path(c).exists():
            return c
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge"):
        p = shutil.which(name)
        if p:
            return p
    return None


def count_steps(lesson_dir: Path) -> int:
    node = shutil.which("node")
    if not node:
        sys.exit("node is required to read the lesson (install Node.js), or pass --steps")
    js = (
        "global.window={matchMedia:()=>({matches:false})};const fs=require('fs');"
        "new Function('window','document',fs.readFileSync(process.argv[2],'utf8'))(window,{});"
        "new Function('window',fs.readFileSync(process.argv[1],'utf8'))(window);"
        "console.log(window.LESSON.steps.length)"
    )
    out = subprocess.run([node, "-e", js, str(lesson_dir / "lesson.js"), str(lesson_dir / "engine" / "shapes.js")],
                         capture_output=True, text=True)
    if out.returncode != 0:
        sys.exit(out.stderr.strip() or "could not read lesson.js")
    return int(out.stdout.strip())


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("lesson_dir", type=Path)
    ap.add_argument("--steps", help="comma-separated step numbers (default: all)")
    ap.add_argument("--width", type=int, default=1440)
    ap.add_argument("--height", type=int, default=900)
    ap.add_argument("--dark", action="store_true", help="dark theme")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--beats", help="comma-separated N-K: step N after K of its beats (instead of --steps)")
    args = ap.parse_args()

    d = args.lesson_dir.resolve()
    if args.width < 500:
        print("Desktop Chrome keeps windows at least ~500 px wide, so this would show a cropped desktop "
              "layout. Check phone width in a real mobile viewport instead.", file=sys.stderr)
        return 1
    browser = find_browser()
    if not browser:
        print("No Chrome or Edge found. Set LESSON_CHROME to the browser's executable.", file=sys.stderr)
        return 1
    if args.beats:
        frames = [(int(n), int(k)) for n, k in (x.split("-") for x in args.beats.split(","))]
    else:
        frames = [(int(s), None) for s in args.steps.split(",")] if args.steps else [(n, None) for n in range(1, count_steps(d) + 1)]
    out = (args.out or d / "snapshots").resolve()
    out.mkdir(parents=True, exist_ok=True)
    url_base = (d / "index.html").as_uri()

    for n, k in frames:
        beat = "" if k is None else f"-beat-{k}"
        target = out / f"step-{n:02d}{beat}{'-dark' if args.dark else ''}.png"
        cmd = [
            browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
            "--force-prefers-reduced-motion", f"--window-size={args.width},{args.height}",
            "--virtual-time-budget=2500", f"--screenshot={target}",
        ]
        if args.dark:
            cmd.append("--force-dark-mode")
        cmd.append(f"{url_base}#step-{n}{beat}")
        subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        print(target if target.exists() else f"step {n}: screenshot failed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
