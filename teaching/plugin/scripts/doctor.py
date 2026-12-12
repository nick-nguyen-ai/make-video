"""Setup check for the governed-teaching plugin and its page engine. Standard library only.

Usage:
  python <plugin>/scripts/doctor.py             check every requirement
  python <plugin>/scripts/doctor.py --offline   also build the walkthrough sample's page from its scene
                                                plan with no network, check the page for web addresses,
                                                take one picture of it, and scan the code for web
                                                addresses it would fetch at run time

Each item prints PASS or FAIL, and a FAIL says how to fix it. Items are CORE (needed for lesson pages)
or OPTIONAL (needed only for the narrated voice and the video). The exit code is 0 when every core item
passes (and, with --offline, every offline item); a failed optional item is reported but does not fail
the run, so a laptop without video still passes.

--offline runs its own steps with every web request sent to a refusing guard on 127.0.0.1 (HTTP_PROXY,
HTTPS_PROXY, and Node's NODE_USE_ENV_PROXY), and fails if anything tried to use it. That catches what
honours a proxy setting. It is a tripwire, not a firewall.
"""
from __future__ import annotations

import argparse
import http.server
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True          # never leave __pycache__ inside the installed plugin

SCRIPTS = Path(__file__).resolve().parent
PLUGIN = SCRIPTS.parent
sys.path.insert(0, str(SCRIPTS))

MIN_PYTHON = (3, 10)
MIN_NODE = 18
MIN_HF_CLI = (0, 9, 80)                 # the same floor as the video template's hf.mjs
VOICE = "am_puck"
HF_CACHE = Path.home() / ".cache" / "hyperframes"
SAMPLE = PLUGIN / "samples" / "walkthrough"


# ---------------------------------------------------------------- results

class Report:
    def __init__(self) -> None:
        self.items: list[dict] = []

    def add(self, group: str, ok: bool, what: str, fix: str = "", detail: str = "") -> bool:
        self.items.append({"group": group, "ok": bool(ok), "what": what, "fix": fix, "detail": detail})
        return bool(ok)

    def print(self) -> None:
        titles = {"core": "CORE (lesson pages)", "optional": "OPTIONAL (voice and video)",
                  "offline": "OFFLINE (end-to-end, no network)"}
        for group, title in titles.items():
            rows = [i for i in self.items if i["group"] == group]
            if not rows:
                continue
            print(f"\n{title}")
            for i in rows:
                print(f"  {'PASS' if i['ok'] else 'FAIL'}  {ascii_only(i['what'])}")
                if i["detail"]:
                    for line in i["detail"].splitlines():
                        print(f"        {ascii_only(line)}")
                if not i["ok"] and i["fix"]:
                    print(f"        fix: {ascii_only(i['fix'])}")

    def summary(self, group: str) -> tuple[int, int]:
        rows = [i for i in self.items if i["group"] == group]
        return sum(i["ok"] for i in rows), len(rows)


def ascii_only(text: str) -> str:
    return text.encode("ascii", "replace").decode("ascii")


def run(cmd: list[str], timeout: int = 120, **kw) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                          timeout=timeout, **kw)


def last_line(text: str) -> str:
    lines = [l for l in (text or "").strip().splitlines() if l.strip()]
    return lines[-1].strip() if lines else ""


def load_file(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- where things are

def kit_folder() -> Path:
    import rank
    return rank.kit_dir()


def engine_folder() -> Path:
    import scene_to_lesson
    return scene_to_lesson.default_engine()


def engine_skill() -> Path:
    """skills/system-lessons of the page engine plugin (template/engine is two levels below it)."""
    return engine_folder().parent.parent


# ---------------------------------------------------------------- core

def check_python(r: Report) -> None:
    v = sys.version_info
    r.add("core", v >= MIN_PYTHON, f"Python {v.major}.{v.minor}.{v.micro} ({MIN_PYTHON[0]}.{MIN_PYTHON[1]} or newer)",
          "install Python 3.10 or newer from the internal package mirror and run this script with it")
    try:
        import yaml
        r.add("core", True, f"PyYAML {getattr(yaml, '__version__', '?')}")
    except ImportError:
        r.add("core", False, "PyYAML", f"{sys.executable} -m pip install PyYAML  (from the internal PyPI mirror)")


def check_node(r: Report) -> None:
    node = shutil.which("node")
    if not node:
        r.add("core", False, "Node.js", f"install Node.js {MIN_NODE} or newer (LTS) from the internal package mirror "
              "and put node on PATH")
        return
    out = run([node, "--version"], timeout=30).stdout.strip()
    m = re.match(r"v?(\d+)", out)
    ok = bool(m) and int(m.group(1)) >= MIN_NODE
    r.add("core", ok, f"Node.js {out or '?'} ({MIN_NODE} or newer)", f"install Node.js {MIN_NODE} or newer (LTS)",
          detail=node)


def check_browser(r: Report) -> str | None:
    snap = engine_skill() / "scripts" / "snapshot.py"
    if not snap.exists():
        r.add("core", False, "Chrome or Edge", "the engine is missing, see the engine item")
        return None
    browser = load_file("engine_snapshot", snap).find_browser()
    r.add("core", browser is not None, "Chrome or Edge (pictures and page checks)",
          "install Google Chrome or Microsoft Edge from the internal software catalogue, or set LESSON_CHROME "
          "to the browser's executable", detail=browser or "")
    return browser


def check_kit(r: Report) -> None:
    import rank
    kit = kit_folder()
    try:
        entries = rank.load_kit(kit, additions=None)
    except rank.KitError as e:
        r.add("core", False, "component kit", "set LESSON_KIT_DIR to a folder that holds components.json, or "
              "restore the kit/ folder of the governed-teaching plugin", detail=str(e))
        return
    via = "LESSON_KIT_DIR" if os.environ.get("LESSON_KIT_DIR") else "default"
    r.add("core", True, f"component kit: {len(entries)} entries ({via})", detail=str(kit))


def check_engine(r: Report) -> None:
    eng = engine_folder()
    skill = eng.parent.parent
    need = [eng / "shapes.js", eng / "kit.js", skill / "template" / "index.html"] + \
           [skill / "scripts" / n for n in ("new_lesson.py", "build.py", "snapshot.py")]
    missing = [str(p) for p in need if not p.exists()]
    via = "LESSON_ENGINE_DIR" if os.environ.get("LESSON_ENGINE_DIR") else "default"
    r.add("core", not missing, f"page engine (system-lessons, {via})",
          "install the system-lessons plugin from the same bundle (it must sit next to governed-teaching), or set "
          "LESSON_ENGINE_DIR to its skills/system-lessons/template/engine folder",
          detail=f"<engine> = {skill}   (the page engine itself: {eng})" + "".join(f"\nmissing: {m}" for m in missing))


def check_mcp(r: Report) -> None:
    server = PLUGIN / "mcp" / "rank_server.py"
    msgs = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize",
         "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "doctor", "version": "1"}}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
         "params": {"name": "rank_components", "arguments": {"need": "a queue where jobs wait for a worker", "k": 3}}},
    ]
    fix = f"run {sys.executable} {server} by hand and read what it prints on stderr; the kit item must pass first"
    with tempfile.TemporaryDirectory(prefix="doctor-mcp-") as work:
        try:
            p = run([sys.executable, str(server)], timeout=60, cwd=work, env=child_env(),
                    input="".join(json.dumps(m) + "\n" for m in msgs))
        except (OSError, subprocess.TimeoutExpired) as e:
            r.add("core", False, "MCP server lesson-components", fix, detail=str(e))
            return
    replies = {}
    for line in p.stdout.splitlines():
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        replies[msg.get("id")] = msg
    init = replies.get(1, {}).get("result", {})
    tools = [t["name"] for t in replies.get(2, {}).get("result", {}).get("tools", [])]
    call = replies.get(3, {}).get("result", {})
    hits = []
    if call and not call.get("isError"):
        hits = [h["id"] for h in json.loads(call["content"][0]["text"]).get("hits", [])]
    loaded = next((l for l in p.stderr.splitlines() if "loaded" in l), "")
    ok = (init.get("serverInfo", {}).get("name") == "lesson-components" and "rank_components" in tools and bool(hits))
    r.add("core", ok, f"MCP server lesson-components: initialize, tools/list ({len(tools)} tools), rank_components",
          fix, detail=(f"top hits: {', '.join(hits)}\n" if hits else "") + (loaded.strip() or last_line(p.stderr)))


# ---------------------------------------------------------------- optional: voice and video

def check_ffmpeg(r: Report) -> None:
    found = {n: shutil.which(n) for n in ("ffmpeg", "ffprobe")}
    missing = [n for n, p in found.items() if not p]
    r.add("optional", not missing, "ffmpeg and ffprobe", "install ffmpeg (it includes ffprobe) from the internal "
          "package mirror and put its bin folder on PATH", detail="\n".join(p for p in found.values() if p))


def _version(text: str) -> tuple:
    return tuple(int(n) for n in re.findall(r"\d+", str(text).split("-")[0].split("+")[0])[:3])


def _cli_at(folder: Path) -> tuple[Path, str] | None:
    bin_ = folder / "bin" / "hyperframes.mjs"
    try:
        version = json.loads((folder / "package.json").read_text(encoding="utf-8"))["version"]
    except (OSError, ValueError, KeyError):
        return None
    return (bin_, version) if bin_.exists() else None


def global_npm_folder() -> Path | None:
    if os.name == "nt":
        return Path(os.environ.get("APPDATA") or Path.home() / "AppData" / "Roaming") / "npm" / "node_modules"
    node = shutil.which("node")
    return Path(node).resolve().parent.parent / "lib" / "node_modules" if node else None


def npx_cache_copies() -> list[tuple[Path, str]]:
    cache = os.environ.get("npm_config_cache") or (
        Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local") / "npm-cache" if os.name == "nt"
        else Path.home() / ".npm")
    found = []
    for d in sorted((Path(cache) / "_npx").glob("*")):
        hit = _cli_at(d / "node_modules" / "hyperframes")
        if hit:
            found.append(hit)
    return found


def pin_file() -> Path:
    """The machine's pinned HyperFrames CLI, as the video's scripts/hf.mjs reads it (hf.mjs pin writes it):
    one copy per user, outside every video folder."""
    if os.name == "nt":
        home = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local")
    else:
        home = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share")
    return home / "system-lessons" / "hf-cli.txt"


def check_hyperframes_cli(r: Report) -> None:
    places = []
    if os.environ.get("HYPERFRAMES_CLI"):
        p = Path(os.environ["HYPERFRAMES_CLI"]).resolve()
        places.append(p.parent.parent if p.suffix == ".mjs" else p)
    try:
        pin = pin_file().read_text(encoding="utf-8-sig").strip()
    except OSError:
        pin = ""
    if pin:
        p = Path(pin).resolve()
        places.append(p.parent.parent if p.suffix == ".mjs" else p)
    g = global_npm_folder()
    if g:
        places.append(g / "hyperframes")
    for folder in places:
        hit = _cli_at(folder)
        if hit and _version(hit[1]) >= MIN_HF_CLI:
            r.add("optional", True, f"HyperFrames CLI {hit[1]} (pinned or installed copy)", detail=str(hit[0]))
            return
    floor = ".".join(map(str, MIN_HF_CLI))
    fix = (f"install it once from the internal npm mirror: npm install -g hyperframes@<version> ({floor} or newer), "
           f"or write a kept copy's bin/hyperframes.mjs into {pin_file()}")
    npx = npx_cache_copies()
    detail = ""
    if npx and _version(max(npx, key=lambda h: _version(h[1]))[1]) >= MIN_HF_CLI:
        newest = max(npx, key=lambda h: _version(h[1]))
        detail = (f"found only in the npx cache ({newest[1]}): {newest[0]}\n"
                  "an npx copy is a temporary download that npm may clean at any time, so it does not count")
        # the copy is already on disk: pin it, once per machine, no install (scripts/hf.mjs pin does it)
        try:
            hf = engine_skill() / "video" / "template" / "scripts" / "hf.mjs"
        except Exception:
            hf = Path("<engine>", "video", "template", "scripts", "hf.mjs")
        fix = (f"keep the copy already on disk, once per machine, no download: node \"{hf}\" pin  (copies it to "
               f"{pin_file().parent / ('hyperframes-' + newest[1])} and names it in {pin_file()})")
    r.add("optional", False, "HyperFrames CLI (pinned or installed copy, not npx)", fix,
          detail=detail or f"looked at HYPERFRAMES_CLI, {pin_file()} and {g / 'hyperframes' if g else 'the global npm folder'}")


def check_headless_browser(r: Report) -> None:
    for key in ("HYPERFRAMES_BROWSER_PATH", "PRODUCER_HEADLESS_SHELL_PATH", "PUPPETEER_EXECUTABLE_PATH"):
        if os.environ.get(key):
            ok = Path(os.environ[key]).exists()
            r.add("optional", ok, f"headless browser for video ({key})", f"{key} points at nothing: fix the path",
                  detail=os.environ[key])
            return
    exe = "chrome-headless-shell.exe" if os.name == "nt" else "chrome-headless-shell"
    found = sorted(HF_CACHE.glob(f"chrome/chrome-headless-shell/*/*/{exe}"),
                   key=lambda p: _version(re.sub(r"^[a-z0-9]+-", "", p.parent.parent.name)))
    r.add("optional", bool(found), "headless browser for video (chrome-headless-shell in the HyperFrames cache)",
          "copy a chrome-headless-shell build from the internal mirror (the Chrome for Testing archive for this "
          f"platform) into {HF_CACHE / 'chrome' / 'chrome-headless-shell'}/<platform>-<version>/, or set "
          "HYPERFRAMES_BROWSER_PATH to an installed Chrome", detail=str(found[-1]) if found else "")


def check_kokoro(r: Report) -> None:
    models = sorted((HF_CACHE / "tts" / "models").glob("*.onnx"))
    voices = HF_CACHE / "tts" / "voices" / "voices-v1.0.bin"
    has_voice, why = False, f"no voices file at {voices}"
    if voices.exists():
        try:
            with zipfile.ZipFile(voices) as z:
                has_voice = f"{VOICE}.npy" in z.namelist()
                why = "" if has_voice else f"voice {VOICE} is not in {voices}"
        except zipfile.BadZipFile:
            why = f"{voices} is not a readable voices file"
    if not models:
        why = f"no model (*.onnx) in {HF_CACHE / 'tts' / 'models'}"
    r.add("optional", bool(models) and has_voice, f"Kokoro model and voice {VOICE}",
          "copy kokoro-v1.0.onnx and voices-v1.0.bin from the internal artifact store into "
          f"{HF_CACHE / 'tts' / 'models'} and {HF_CACHE / 'tts' / 'voices'}",
          detail=(f"{models[-1]}\n{voices}" if models and has_voice else why))
    missing = [m for m in ("kokoro_onnx", "soundfile", "onnxruntime") if importlib.util.find_spec(m) is None]
    r.add("optional", not missing, "Kokoro Python packages (kokoro-onnx, soundfile, onnxruntime)",
          f"{sys.executable} -m pip install kokoro-onnx soundfile  (from the internal PyPI mirror; it brings onnxruntime)",
          detail=("missing: " + ", ".join(missing)) if missing else "")


# ---------------------------------------------------------------- offline

class _Guard(http.server.BaseHTTPRequestHandler):
    """A proxy that refuses everything and remembers what was asked."""
    seen: list[str] = []

    def _refuse(self) -> None:
        _Guard.seen.append(f"{self.command} {self.path}")
        self.send_response(403)
        self.end_headers()

    do_GET = do_POST = do_PUT = do_HEAD = do_CONNECT = _refuse

    def log_message(self, *args) -> None:
        pass


_GUARD_URL = ""


def start_guard() -> http.server.HTTPServer:
    global _GUARD_URL
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Guard)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    _GUARD_URL = f"http://127.0.0.1:{srv.server_address[1]}"
    return srv


def child_env() -> dict:
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8")
    if _GUARD_URL:
        for k in ("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy", "ALL_PROXY", "all_proxy"):
            env[k] = _GUARD_URL
        env.update(NO_PROXY="", no_proxy="", NODE_USE_ENV_PROXY="1")
    return env


def offline_build(r: Report, browser: str | None) -> None:
    skill = engine_skill()
    work = Path(tempfile.mkdtemp(prefix="doctor-offline-"))
    try:
        lesson = work / "01-running-an-agent"
        lesson.mkdir()
        for name in ("script.json", "scene-plan.json"):
            shutil.copy2(SAMPLE / name, lesson / name)
        page = lesson / "page"
        steps = [
            ("scaffold", [sys.executable, str(skill / "scripts" / "new_lesson.py"), str(page)]),
            ("page data", [sys.executable, str(SCRIPTS / "scene_to_lesson.py"), str(lesson), "-o",
                           str(page / "lesson.js"), "--replace-page"]),
            ("audit and build", [sys.executable, str(skill / "scripts" / "build.py"), str(page)]),
        ]
        log = []
        for name, cmd in steps:
            p = run(cmd, timeout=300, cwd=work, env=child_env())
            out = [l.strip() for l in (p.stdout or p.stderr).splitlines() if l.strip() and not l.startswith("Edit:")]
            log.append(f"{name}: " + " | ".join(out[-2:]))
            if p.returncode != 0:
                r.add("offline", False, "build the walkthrough sample's page from its scene plan",
                      "read the step's output above; the engine and kit items must pass first",
                      detail="\n".join(log) + "\n" + (p.stderr or p.stdout).strip()[-800:])
                return
        built = page / "dist" / "page.html"
        r.add("offline", built.exists(), "build the walkthrough sample's page from its scene plan (engine audit, "
              "no overlaps)", "see the detail", detail="\n".join(log))

        # the offline-URL check: the engine's own address scan of the built page, and the video template's
        # check_offline.mjs over the same folder
        found = load_file("engine_build", skill / "scripts" / "build.py").addresses(built.read_text(encoding="utf-8"))
        node = shutil.which("node")
        p = run([node, str(skill / "video" / "template" / "scripts" / "check_offline.mjs"), str(built.parent)],
                timeout=60, env=child_env()) if node else None
        ok = not found and p is not None and p.returncode == 0
        r.add("offline", ok, "offline-URL check of the built page (build.py address scan and check_offline.mjs)",
              "the page names a web address; it must ship every file it loads",
              detail="\n".join(found) or (last_line(p.stdout) if p else "node missing"))

        if browser:
            shots = work / "shots"
            p = run([sys.executable, str(skill / "scripts" / "snapshot.py"), str(page), "--steps", "1",
                     "--width", "1280", "--height", "720", "--out", str(shots)], timeout=120, env=child_env())
            shot = shots / "step-01.png"
            ok = shot.exists() and shot.stat().st_size > 10_000
            r.add("offline", ok, "picture of step 1 in headless Chrome or Edge, opened from disk",
                  "the browser could not draw the page: run snapshot.py by hand and read its output",
                  detail=f"{shot.stat().st_size // 1024} KB" if shot.exists() else last_line(p.stderr or p.stdout))
        else:
            r.add("offline", False, "picture of step 1 in headless Chrome or Edge", "install Chrome or Edge")
    finally:
        shutil.rmtree(work, ignore_errors=True)


# The static scan. An address is allowed only for a reason that means it is never fetched.
URL_RE = re.compile(r"\bhttps?://[^\s\"'`)<>\\]+", re.I)
CODE = {".py", ".mjs", ".js", ".cjs", ".html", ".htm", ".css", ".json", ".svg", ".xml", ".webmanifest"}
NAMESPACES = {"http://www.w3.org/2000/svg", "http://www.w3.org/1999/xhtml", "http://www.w3.org/1999/xlink",
              "http://www.w3.org/2000/xmlns/", "http://www.w3.org/XML/1998/namespace",
              "http://www.w3.org/1998/Math/MathML"}
W3C = "http://www.w3.org/"              # W3C namespace names (rules.py matches on this prefix)
LOOPBACK = re.compile(r"^https?://(localhost|127\.0\.0\.1|\[::1\])([:/]|$)", re.I)
SCHEMA = re.compile(r'"\$schema"\s*:\s*"https?://json-schema\.org/')
TEXT_ONLY = {("gsap.min.js", "https://gsap.com"): "a link in the text of a GSAP console warning"}
# Calls that reach a network, in code. Allowed only where the target is this machine. A socket counts
# when it is called (`socket.create_connection(...)`): code_runs.py assigns a refusing function to that
# name to block the network inside a run, which reaches nothing.
CLIENT_RE = re.compile(r"\bfetch\(|\bnew WebSocket\(|XMLHttpRequest|\burlopen\(|\burllib\.request\b|"
                       r"\bhttp\.client\b|\bimport requests\b|\bhttpx\b|\bsocket\.create_connection\s*\(")
CLIENT_OK = {"page_checks.mjs": "drives the browser over its DevTools port on 127.0.0.1",
             "beat_sync.mjs": "drives the browser over its DevTools port on 127.0.0.1"}
# These two files hold the allowances themselves, so they name the allowed addresses.
HOLDS_ALLOWANCES = {"doctor.py", "check_offline.mjs"}
SKIP_DIRS = {"tests", "__pycache__", ".pytest_cache", ".hyperframes", "node_modules", "renders"}


def leading_comment_end(text: str) -> int:
    t = text.lstrip("﻿")
    lead = len(t) - len(t.lstrip())
    if not t.startswith("/*", lead):
        return 0
    end = t.find("*/", lead + 2)
    return 0 if end < 0 else end + 2 + (len(text) - len(t))


def scan_code(roots: list[Path]) -> tuple[list[str], int]:
    bad, files = [], 0
    for root in roots:
        for path in sorted(root.rglob("*")):
            if (not path.is_file() or path.suffix.lower() not in CODE or path.name in HOLDS_ALLOWANCES
                    or SKIP_DIRS & set(path.relative_to(root).parts)):
                continue
            files += 1
            text = path.read_text(encoding="utf-8", errors="replace")
            head = leading_comment_end(text) if path.suffix.lower() in {".js", ".mjs", ".cjs", ".css"} else 0
            for m in URL_RE.finditer(text):
                url = m.group(0).rstrip(".,;")
                line_start = text.rfind("\n", 0, m.start()) + 1
                if (url in NAMESPACES or url.startswith(W3C) or LOOPBACK.match(url) or m.start() < head
                        or (path.name, url) in TEXT_ONLY
                        or (path.suffix.lower() == ".json" and SCHEMA.search(text[line_start:m.end() + 1]))):
                    continue
                bad.append(f"{path}:{text.count(chr(10), 0, m.start()) + 1}  {url}")
            if path.name not in CLIENT_OK:
                for start, end in runnable_parts(path, text):
                    for m in CLIENT_RE.finditer(text, start, end):
                        bad.append(f"{path}:{text.count(chr(10), 0, m.start()) + 1}  network call {m.group(0)}")
    return bad, files


SCRIPT_RE = re.compile(r"<script\b[^>]*>(.*?)</script\s*>", re.I | re.S)


def runnable_parts(path: Path, text: str) -> list[tuple[int, int]]:
    """Where code runs: a whole .py or .js file, and only the <script> blocks of a page (the rest of a page
    is text, such as a code sample shown to the reader)."""
    suffix = path.suffix.lower()
    if suffix in {".py", ".js", ".mjs", ".cjs"}:
        return [(0, len(text))]
    if suffix in {".html", ".htm", ".svg"}:
        return [m.span(1) for m in SCRIPT_RE.finditer(text)]
    return []


def offline_scan(r: Report) -> None:
    roots = [PLUGIN, engine_skill()]
    bad, files = scan_code(roots)
    r.add("offline", not bad, f"no web addresses the code would fetch at run time ({files} code files in both plugins)",
          "remove the address, or ship the file and point at it with a relative path",
          detail="\n".join(bad[:20]) + (f"\n... and {len(bad) - 20} more" if len(bad) > 20 else ""))


# ---------------------------------------------------------------- main

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--offline", action="store_true", help="also run the end-to-end check with no network")
    a = ap.parse_args(argv)

    try:
        version = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]
    except (OSError, ValueError, KeyError):
        version = "?"
    print(f"governed-teaching doctor (plugin {version})")
    print(ascii_only(f"  <engine> = {engine_skill()}"))
    print(ascii_only(f"  plugin  {PLUGIN}"))
    print(ascii_only(f"  kit     {kit_folder()}"))

    guard = start_guard() if a.offline else None
    r = Report()
    check_python(r)
    check_node(r)
    browser = check_browser(r)
    check_kit(r)
    check_engine(r)
    check_mcp(r)
    check_ffmpeg(r)
    check_hyperframes_cli(r)
    check_headless_browser(r)
    check_kokoro(r)
    if a.offline:
        offline_build(r, browser)
        offline_scan(r)
        guard.shutdown()
        r.add("offline", not _Guard.seen, "nothing tried the network during the checks (proxy tripwire on 127.0.0.1)",
              "something sent a web request; see the detail",
              detail="\n".join(_Guard.seen[:10]) or f"guard {_GUARD_URL}: 0 requests")
    r.print()

    core_ok, core_n = r.summary("core")
    opt_ok, opt_n = r.summary("optional")
    off_ok, off_n = r.summary("offline")
    passed = core_ok == core_n and off_ok == off_n
    print(f"\nResult: core {'PASS' if core_ok == core_n else 'FAIL'} ({core_ok}/{core_n})"
          + (f", offline {'PASS' if off_ok == off_n else 'FAIL'} ({off_ok}/{off_n})" if a.offline else "")
          + f", optional {opt_ok}/{opt_n} ({'voice and video ready' if opt_ok == opt_n else 'voice and video not ready'})")
    print("Pages can be built on this machine." if passed else
          "Fix the FAIL items under CORE" + (" and OFFLINE" if a.offline else "") + " before the first run.")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
