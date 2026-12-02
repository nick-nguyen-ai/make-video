"""Inline src/ into one self-contained page: dist/knowledge-graph.html. Standard library only."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
OUT = ROOT / "dist" / "knowledge-graph.html"
OUT_ARTIFACT = ROOT / "dist" / "knowledge-graph-artifact.html"

# Dependency order: every file comes after the files it imports.
SCRIPTS = ["prng.js", "layout.js", "mock.js", "timeline.js", "camera.js", "draw-graph.js", "draw-signals.js", "panels.js", "main.js"]
STYLES = ["tokens.css", "page.css"]

IMPORT = re.compile(r"^import\s[^;]*;[ \t]*\r?$", re.M)  # imports may span lines
EXPORT = re.compile(r"^export\s+(?=(const|let|function|class)\b)", re.M)


def script() -> str:
    parts = []
    names = {}
    for name in SCRIPTS:
        code = (SRC / name).read_text(encoding="utf-8")
        for imp in IMPORT.findall(code):
            # Inlining drops the import lines, so a renamed import ("x as y") would leave y undefined.
            if re.search(r"\bas\b", imp.split(" from ")[0]):
                raise SystemExit(f"{name}: renamed imports do not survive inlining: {imp.strip()}")
        code = IMPORT.sub("", code)
        code = EXPORT.sub("", code)
        # All files share one scope after inlining, so top-level names must not repeat.
        for m in re.finditer(r"^(?:const|let|function|class)\s+([A-Za-z_$][\w$]*)", code, re.M):
            if m.group(1) in names:
                raise SystemExit(f"duplicate top-level name {m.group(1)!r} in {name} and {names[m.group(1)]}")
            names[m.group(1)] = name
        parts.append(f"// ---- {name} ----\n{code.strip()}\n")
    return "(() => {\n'use strict';\n" + "\n".join(parts) + "})();"


def main() -> None:
    page = (SRC / "page.html").read_text(encoding="utf-8")
    css = "\n".join((SRC / n).read_text(encoding="utf-8") for n in STYLES)
    js = script()
    if "</script" in js:
        raise SystemExit("script contains '</script'")
    page = page.replace("/*STYLE*/", css).replace("/*SCRIPT*/", js)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(page, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} ({len(page) // 1024} KB)")

    # Same page for publishing as a claude.ai artifact: the host adds the document wrapper, so keep only
    # the title, the styles and the body content.
    title = re.search(r"<title>.*?</title>", page, re.S).group(0)
    style = re.search(r"<style>.*?</style>", page, re.S).group(0)
    body = re.search(r"<body>(.*)</body>", page, re.S).group(1)
    art = "\n".join([title, style, body.strip()]) + "\n"
    OUT_ARTIFACT.write_text(art, encoding="utf-8")
    print(f"wrote {OUT_ARTIFACT.relative_to(ROOT)} ({len(art) // 1024} KB)")


if __name__ == "__main__":
    main()
