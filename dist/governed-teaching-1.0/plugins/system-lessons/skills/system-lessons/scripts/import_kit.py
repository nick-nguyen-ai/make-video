"""Import a Lesson Kit (the design system) into the lesson engine.

Usage: python import_kit.py <kit-dir>          e.g. <governed-teaching plugin>/kit, or a lesson-kit folder

Writes two generated files into the template (never edit them by hand; run this again instead):
  template/engine/kit.js   which components exist, how each is drawn (base shape, glyph, fill, and
                           for lanes and trays what a count stands for), the kit's SVG drawings
                           (shapes, glyphs, count slots, arrow heads, chevrons, the failure cross),
                           connections (line pattern, arrows, what they carry) and packets
  template/kit.css         the kit's colour tokens (light and dark), drawing rules (count slots
                           included), line styles, its two font families embedded so a lesson works
                           offline, and the rules that dress the engine's own parts (names, notes,
                           lines, packets) in the kit's tokens (ENGINE_CSS), shared by the lesson
                           page and the narrated video. The kit draws still here: CSS transitions
                           are left out (a page adds its own in styles.css).
Then refresh a lesson's copy of the engine with:  python new_lesson.py <lesson-dir> --force

The kit is read, never changed. A lesson uses it with  theme: 'kit'  in lesson.js.
"""
from __future__ import annotations

import base64
import hashlib
import json
import re
import sys
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "template"

# base shape name in components.json -> id of its drawing in PlayerDefs and of its glyph slot class
SYMBOL = {
    "block": "block", "tall-block": "tall", "cube": "cube", "lane": "lane", "gate": "gate",
    "device": "device", "document": "doc", "container-box": "box", "person": "person",
    "cylinder": "cyl", "cloud-outline": "cloud", "pipeline-track": "pipe", "tray": "tray",
    "boundary-area": "area",
}

# What each drawing covers on screen, as one convex outline in the kit's 168 unit drawing.
# Read off the PlayerDefs paths; the overlap audit uses these. Ground centre is (64, 92).
SILHOUETTE = {
    "block": [[64, 20], [128, 52], [128, 92], [64, 124], [0, 92], [0, 52]],
    "tall": [[64, 4], [112, 28], [112, 92], [64, 116], [16, 92], [16, 28]],
    "cube": [[64, 39], [102, 58], [102, 96], [64, 115], [26, 96], [26, 58]],
    "lane": [[42, 47], [126, 89], [126, 101], [86, 121], [2, 79], [2, 67]],
    "gate": [[42, 11], [98, 39], [128, 82], [128, 92], [64, 124], [0, 92], [0, 82], [30, 17]],
    "device": [[57, 20.5], [116, 94], [116, 99], [68, 123], [16, 97], [9, 44.5]],
    "doc": [[62, 52], [105.2, 73.6], [126, 89], [126, 94], [66, 124], [6, 94], [2, 87], [2, 82]],
    "box": [[64, 27], [126, 58], [126, 66], [116, 96], [64, 122], [12, 96], [2, 66], [2, 58]],
    # the person and the cylinder follow their round outlines (head and body, top and bottom
    # ellipses), so the ok badge keeps the same distance from them as from a block
    "person": [[64, 7], [70.5, 8.3], [76, 12], [79.7, 17.5], [101, 63], [104, 76], [104, 104], [98.6, 114],
               [84, 121.3], [64, 124], [44, 121.3], [29.4, 114], [24, 104], [24, 76], [27, 63], [48.3, 17.5],
               [52, 12], [57.5, 8.3]],
    "cyl": [[64, 8], [83.9, 10], [100.8, 15.6], [112, 24.1], [116, 34], [116, 96], [112, 105.9], [100.8, 114.4],
            [83.9, 120], [64, 122], [44.1, 120], [27.2, 114.4], [16, 105.9], [12, 96], [12, 34], [16, 24.1],
            [27.2, 15.6], [44.1, 10]],
    "cloud": [[30, 22], [80, 22], [124, 52], [124, 106], [34, 106], [6, 90], [6, 60]],
    "pipe": [[32, 45], [51, 55], [104, 72], [122, 90], [122, 108], [96, 121], [10, 71], [6, 58]],
    "tray": [[64, 48], [100, 60], [128, 82], [128, 92], [64, 124], [0, 92], [0, 82]],
    "area": [[64, 54], [140, 92], [64, 130], [-12, 92]],
}

# kit connection pattern -> how the engine draws the line (dash pattern in px, width, and the marks
# drawn along it). Values follow player.css section 4 (.ln-*), where the kit draws its lines.
#   ticks: short strokes across the line (stroke width = their length, dash = "mark gap"), stopping
#          short of both ends: a dependency, nothing travels on it
#   chevrons: one chevron (#cp-ch in the kit's drawings) every that many px, pointing along the line
LINE = {
    "solid": {"dash": None, "width": 2},
    "dashed": {"dash": "7 5", "width": 2},
    "dash-dot": {"dash": "11 4 2 4", "width": 2},
    "dotted": {"dash": "0.1 6.5", "width": 3},
    "double": {"dash": None, "width": 6, "channel": True},
    "stop-bar": {"dash": None, "width": 2, "bar": True},
    "thin": {"dash": None, "width": 1.5, "ghost": True},
    "ticked": {"dash": None, "width": 2, "ticks": {"width": 9, "dash": "1.6 7.4"}},
    "chevron": {"dash": None, "width": 2, "chevrons": 28},
}
HOT_EXTRA = 0.5      # a line with traffic on it is this much wider (.ln.is-on in player.css)

# kit packet id -> the engine's packet kind
PACKET = {"request": "req", "response": "res", "event": "event", "failure": "error", "batch": "batch"}

# The base shapes that can show a count (player.css: "count variant, lane and tray only"), each with
# its slot drawing #pl-<base>-slots. Up to MAX_SLOTS things are drawn as slots; above that the
# number is a chip in the name tag.
COUNT_BASES = ("lane", "tray")
MAX_SLOTS = 8

# Where the glyph goes while a lane or tray counts. player.css moves it to the end the slots fill
# from, but at its full size it overhangs the part's back edge and touches the first slot. Here it
# is a little smaller and inside the top face, clear of every slot. Worked out from the drawings:
# lane top face (2,67) (42,47) (126,89) (86,109), first item from x 42; tray top face (0,82)
# (64,50) (128,82) (64,114), first item from x 41. Emitted after the kit's own rules, so it wins.
COUNT_GLYPH = {
    "lane": "translate(21px,60px) scale(.667)",
    "tray": "translate(16px,74px) scale(.667)",
}

# The ok badge: the drawings put it at one spot of the 168 unit box for every base. That suits a
# block, but it lands on a laptop's screen or a cylinder's rim and hangs high above a lane or a
# tray. The engine slides it, for every base, along the line through that spot square to the
# parts' upper right edges, until its circle is BADGE_GAP units from the outline (shapes.js
# kitBadgeShift): beside each part the same way, never on it.
BADGE_GAP = 6

# The engine's own parts in the kit look: names, notes, leaders, lines, packets and the borrowed
# classic tray, tied to the kit's tokens. The lesson page and the narrated video both link kit.css,
# so they share these rules. They set colours, line widths and weights only: each renderer keeps
# its own font sizes and families (the video lists only fonts it ships), and its own transitions.
# Every rule starts with html:root[data-art="kit"], so it outranks the classic looks' rules (also
# the video composition's, which the renderer scopes to the composition).
ENGINE_CSS = """
/* ---------- the engine's parts in the kit look (from import_kit.py ENGINE_CSS) ---------- */
K .kit-art { overflow: visible; }
K .kit-art use { transform-box: view-box; }
K .pad { stroke: var(--pad-line); }
/* names: a white tag with an ink line, no drop; yellow while the part is busy */
K .tag-shadow { display: none; }
K .tag-box { fill: var(--panel); stroke: var(--ink); stroke-width: 1.2; }
K .chip text { font-weight: 700; fill: var(--ink); }
K .is-active .label .tag-box { fill: var(--yellow); stroke: var(--on-yellow); }
K .is-active .label > text { fill: var(--on-yellow); }
K .is-error .label .tag-box { fill: var(--panel); }   /* the part shows its failure itself: the tag stays white */
/* a count above the slots a part can show: a black chip in the name tag (.tag-n in player.css) */
K .tag-n rect { fill: var(--ink); stroke: none; }
K .tag-n text { fill: var(--on-ink); font-family: "JetBrains Mono", monospace; font-weight: 700; }
K .is-dim .tag-n rect { fill: var(--ghost-line); }
K .is-dim .tag-n text { fill: var(--canvas); }
/* lines: grey until traffic runs on them, then ink; red when the part a dependency needs fails */
K .link { --lc: var(--link-idle); opacity: 1; }
K .link.hot { --lc: var(--link-on); }
K .link.fail { --lc: var(--fail); }
K .link .link-line { stroke: var(--lc); }
K .link .link-head { fill: var(--lc); stroke: var(--lc); }
K .link .link-channel { fill: none; stroke: var(--canvas); stroke-width: 2.6px; }
K .link .link-bar { fill: none; stroke: var(--lc); stroke-width: 3px; stroke-linecap: round; }
K .link .link-open { fill: none; stroke: var(--lc); stroke-width: 2.4px; stroke-linecap: round; stroke-linejoin: round; }
K .link .link-chev { fill: none; stroke: var(--lc); stroke-width: 2.2px; stroke-linecap: round; stroke-linejoin: round; }
K .link-ghost-link .link-head { display: none; }
/* packets: a black request, a yellow answer, a white event, a red failure with a cross, a batch of three */
K .packet.kind-req .dot, K .pill.kind-req .dot { fill: var(--ink); stroke: none; }
K .packet.kind-res .dot, K .pill.kind-res .dot { fill: var(--yellow); stroke: var(--ink); stroke-width: 1.6px; }
K .packet.kind-event .dot, K .pill.kind-event .dot { fill: var(--panel); stroke: var(--ink); stroke-width: 1.6px; }
K .packet.kind-error .dot, K .pill.kind-error .dot { fill: var(--fail); stroke: none; }
K .packet.kind-batch .dot, K .pill.kind-batch .dot { fill: var(--ink); stroke: var(--panel); stroke-width: 1.4px; }
K .dot-x { fill: none; stroke: var(--on-signal); stroke-width: 1.8px; stroke-linecap: round; }
/* notes: solid pills, ink by default, green or red for a tone (.note in player.css) */
K .note { --n: var(--ink); --nl: var(--ink); --lead: var(--ink); --nt: var(--on-ink); }
K .note.tone-ok { --n: var(--ok); --nl: var(--ok); --lead: var(--ok); --nt: var(--on-signal); }
K .note.tone-bad { --n: var(--fail); --nl: var(--fail); --lead: var(--fail); --nt: var(--on-signal); }
K .note.tone-quiet { --n: var(--ghost-top); --nl: var(--ghost-line); --lead: var(--ghost-line); --nt: var(--muted); }
K .note .tag-box { fill: var(--n); stroke: var(--nl); }
K .note text { font-weight: 700; fill: var(--nt); }
K .note .leader { stroke: var(--lead); stroke-opacity: 1; stroke-width: 1.4; stroke-dasharray: none; }
K .note .leader-dot { fill: var(--lead); }
K .pill .leader { stroke: var(--ink); stroke-opacity: 0.5; }
/* the classic tray a lesson written before the kit had counts may borrow, dressed like the kit's tray */
K .k-tray .hatch, K .cubes .hatch { display: none; }
K .tray-top { fill: var(--blk-pale-top); }
K .tray-left { fill: color-mix(in srgb, var(--blk-pale-top) 42%, var(--blk-pale-side)); }
K .tray-right { fill: var(--blk-pale-side); }
K .k-tray .blk-line { stroke: var(--blk-line); stroke-width: 2px; }
K .k-tray .name text { fill: var(--ink); }
K .tray-edge { stroke: var(--blk-line); }
K .cube-top { fill: var(--panel); }
K .cube-left { fill: color-mix(in srgb, var(--blk-white-top) 42%, var(--blk-white-side)); }
K .cube-right { fill: var(--blk-white-side); }
K .cube-line { stroke: var(--blk-line); stroke-width: 1.4px; }
K .is-active .cube-top { fill: var(--yellow); }
K .is-active .cube-left { fill: var(--yellow-edge); }
"""
ROOT = 'html[data-art="kit"]'
STRONG = 'html:root[data-art="kit"]'

FONTS = [
    ("Instrument Sans", 400, "InstrumentSans-Regular.ttf"),
    ("Instrument Sans", 700, "InstrumentSans-Bold.ttf"),
    ("JetBrains Mono", 400, "JetBrainsMono-Regular.ttf"),
    ("JetBrains Mono", 700, "JetBrainsMono-Bold.ttf"),
]


def fail(msg: str) -> None:
    print("import_kit: " + msg, file=sys.stderr)
    sys.exit(1)


def read_defs(kit: Path) -> str:
    page = (kit / "canvas" / "project" / "PlayerDefs.dc.html").read_text(encoding="utf-8")
    m = re.search(r"<defs>(.*?)</defs>", page, re.S)
    if not m:
        fail("PlayerDefs.dc.html has no <defs> block")
    defs = re.sub(r"\n\s*\n", "\n", m.group(1).strip())
    return defs


def rules_of(text: str) -> list[tuple[str, str]]:
    """(selector, body) of every plain rule in a stretch of css, comments dropped."""
    return [(s.strip(), b.strip()) for s, b in re.findall(r"([^{}]+)\{([^{}]*)\}", re.sub(r"/\*.*?\*/", "", text, flags=re.S))]


def drop_transition(body: str) -> str:
    # The kit's drawings are drawn still here: the video renderer must not run CSS transitions (its
    # lint warns), so they are left out. The page adds the ones it wants in its own styles.css.
    return ";".join(d for d in body.split(";") if d.strip() and not d.strip().startswith("transition"))


def read_css(kit: Path) -> str:
    css = (kit / "canvas" / "project" / "player.css").read_text(encoding="utf-8")
    light = re.search(r'\.pp-root,\.pp-root\[data-theme="light"\],\[data-theme="light"\]\{(.*?)\n\}', css, re.S)
    dark = re.search(r'\[data-theme="dark"\]\{(.*?)\n\}', css, re.S)
    fixed = re.search(r"\.pp-root\{(.*?)\n\}", css, re.S)
    draw = re.search(r"/\* ---------- 3\. Diagram components ---------- \*/(.*?)/\* node: the drawing", css, re.S)
    lines = re.search(r"/\* ---------- 4\. Connections ---------- \*/(.*?)/\* ---------- 5\.", css, re.S)
    if not (light and dark and fixed and draw and lines):
        fail("player.css does not have the expected token, drawing and connection sections")
    if ".pl-counting" not in draw.group(1) or ".pl-slot-e" not in draw.group(1):
        fail("player.css has no count variant (.pl-counting, .pl-slot-e) in its drawing section")
    keep = lambda body: "\n".join(l for l in body.splitlines() if l.strip().startswith("--"))
    tokens_fixed = keep(fixed.group(1)).replace("--font:", "--kit-font:").replace("--mono:", "--kit-mono:")
    rules = []
    for sel, body in rules_of(draw.group(1)):
        body = drop_transition(body)
        if not body:
            continue
        # Rules for the kit's own pl- classes stay unscoped: the faces live inside <use> copies of the
        # drawings, where a selector cannot see the page root. Only the shared state names get the root.
        sels = ", ".join(f"{ROOT} {s.strip()}" if s.strip().startswith(".is-") else s.strip() for s in sel.split(","))
        rules.append(f"{sels} {{ {body} }}")
    # the line marks drawn from the kit's own drawings (#ln-xb: the cross on a failed dependency)
    # also live inside <use> copies, so their rules stay unscoped too
    marks = [(s, b) for s, b in rules_of(lines.group(1)) if s.startswith(".ln-x")]
    if not marks:
        fail("player.css has no .ln-x rules for the cross on a failed line")
    rules += [f"{s} {{ {b} }}" for s, b in marks]
    # the glyph of a counting lane or tray, clear of its slots (COUNT_GLYPH); same selector as the
    # kit's rule, later, so it wins
    for base, t in COUNT_GLYPH.items():
        if f".pl-counting .pl-s-{base}" not in draw.group(1):
            fail(f"player.css has no .pl-counting .pl-s-{base} rule to adjust")
        rules.append(f".pl-counting .pl-s-{base} {{ transform:{t} }}   /* engine: clear of the slots (import_kit.py COUNT_GLYPH) */")
    # a count past the slots is a number in the name tag: the part shows no slots and none of the
    # things its drawing holds by default (the cubes on a tray, the lines on a lane), which would
    # read as a count of their own; the glyph stays where it is (shapes.js kitArtClass)
    rules.append(".pl-number { --pl-deco-on:0 }   /* engine: the count is the number in the tag */")
    # The tokens go under STRONG, so they outrank every token block of the page's other looks
    # (styles.css sets the same names, up to :root[data-look][data-theme]): a kit page in either
    # theme is all kit colours, never a mix. Dark applies when the page sets data-theme="dark".
    return (
        f"{STRONG} {{\n{tokens_fixed}\n{keep(light.group(1))}\n  color-scheme: light;\n}}\n"
        f'{STRONG}[data-theme="dark"] {{\n{keep(dark.group(1))}\n  color-scheme: dark;\n}}\n'
        + "\n".join(rules) + "\n"
    )


def font_faces(kit: Path) -> str:
    out = []
    for family, weight, name in FONTS:
        p = kit / "fonts" / name
        if not p.exists():
            fail(f"font file missing: {p}")
        data = base64.b64encode(p.read_bytes()).decode("ascii")
        out.append(f'@font-face {{ font-family: "{family}"; font-weight: {weight}; font-style: normal; font-display: block; '
                   f'src: url(data:font/ttf;base64,{data}) format("truetype"); }}')
    return "\n".join(out) + "\n"


def line_css() -> str:
    out = ["/* each kit connection: its line pattern and width, a little wider while traffic runs on it */"]
    for cid, spec in LINES.items():
        rule = [f"stroke-width: {spec['width']}px"]
        if spec["dash"]:
            rule.append(f"stroke-dasharray: {spec['dash']}")
        if spec.get("ghost"):
            rule.append("stroke: var(--ghost-line)")
        out.append(f"{STRONG} .link-{cid} .link-line {{ {'; '.join(rule)}; }}")
        out.append(f"{STRONG} .link-{cid}.hot .link-line, {STRONG} .link-{cid}.fail .link-line {{ stroke-width: {spec['width'] + HOT_EXTRA:g}px; }}")
        if spec.get("ticks"):
            t = spec["ticks"]
            out.append(f"{STRONG} .link-{cid} .link-tick {{ fill: none; stroke: var(--lc); stroke-width: {t['width']}px; "
                       f"stroke-dasharray: {t['dash']}; stroke-linecap: butt; }}")
    return "\n".join(out) + "\n"


def engine_css() -> str:
    return ENGINE_CSS.replace("K .", STRONG + " .")


LINES: dict = {}


def main() -> None:
    if len(sys.argv) != 2:
        fail("usage: python import_kit.py <kit-dir>")
    kit = Path(sys.argv[1]).resolve()
    entries = json.loads((kit / "components.json").read_text(encoding="utf-8"))
    defs = read_defs(kit)
    glyph_ids = set(re.findall(r'id="g-([a-z0-9-]+)"', defs))
    symbol_ids = set(re.findall(r'id="pl-([a-z0-9-]+)"', defs))

    components, problems = {}, []
    for e in entries:
        if e["type"] != "component":
            continue
        sym = SYMBOL.get(e["base"])
        if not sym or sym not in symbol_ids:
            problems.append(f"{e['id']}: base {e['base']} has no drawing")
            continue
        if e["glyph"] not in glyph_ids:
            problems.append(f"{e['id']}: glyph {e['glyph']} has no drawing")
        c = {
            "name": e["name"], "base": sym, "glyph": e["glyph"],
            "fill": e["appearance"]["default_fill"], "outside": e["appearance"].get("variant") == "outside",
            "label": e["layout"].get("label_position", "below"),
        }
        # a lane or a tray can show a count: what one slot stands for, and what the total means
        if e.get("count"):
            if e["base"] not in COUNT_BASES:
                problems.append(f"{e['id']}: a count on base {e['base']} (only {', '.join(COUNT_BASES)} can count)")
            elif f"{sym}-slots" not in symbol_ids:
                problems.append(f"{e['id']}: base {e['base']} counts, but the drawings have no #pl-{sym}-slots")
            else:
                c["count"] = {"unit": e["count"]["unit"], "of": e["count"].get("of")}
        components[e["id"]] = c
    connections = {}
    for e in entries:
        if e["type"] == "connection":
            spec = LINE.get(e["line"]["pattern"])
            if not spec:
                problems.append(f"{e['id']}: line pattern {e['line']['pattern']} is unknown")
                continue
            if e["line"]["arrows"] not in ("none", "end", "both", "open-end"):
                problems.append(f"{e['id']}: arrows {e['line']['arrows']} is unknown")
            carries = [PACKET[p] for p in e.get("carries", []) if p in PACKET]
            LINES[e["id"]] = spec
            connections[e["id"]] = {"name": e["name"], "arrows": e["line"]["arrows"], "carries": carries, **spec}
    packets = {e["id"]: PACKET[e["id"]] for e in entries if e["type"] == "packet" and e["id"] in PACKET}
    # the drawings the engine uses by id, besides each component's base and glyph
    for need in ("pl-shadow", "pl-padd", "pl-xmark", "pl-badge", "ah-open", "cp-ch", "ln-xb"):
        if f'id="{need}"' not in defs:
            problems.append(f"the drawings have no #{need}")
    if problems:
        fail("the kit has parts the engine cannot draw:\n  " + "\n  ".join(problems))

    # the floor pad an active part stands on (#pl-padd), as a polygon: the overlap audit keeps notes
    # and labels off it while the part is active
    badge = re.search(r'id="pl-badge"[^>]*><circle cx="([\d.]+)" cy="([\d.]+)" r="([\d.]+)"', defs)
    if not badge:
        fail("the drawings have no #pl-badge circle")
    BADGE = {"at": [float(badge.group(1)), float(badge.group(2))], "r": float(badge.group(3)), "gap": BADGE_GAP}
    pad = re.search(r'id="pl-padd"><path[^>]*\bd="([^"]+)"', defs)
    pad_pts = [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?", pad.group(1))] if pad else []
    if len(pad_pts) < 6 or len(pad_pts) % 2:
        fail("the drawings have no #pl-padd polygon")
    digest = hashlib.sha256((kit / "components.json").read_bytes() + defs.encode()).hexdigest()[:12]
    data = {
        "source": kit.name, "digest": digest,
        "unit": 32,                     # one grid cell in the kit drawing is (32, 16) units
        "ground": [64, 92],             # where every drawing stands on the floor
        "maxSlots": MAX_SLOTS,          # a count up to this is drawn as slots, above it as a chip in the name tag
        "pad": [pad_pts[i:i + 2] for i in range(0, len(pad_pts), 2)],
        "badge": BADGE,                 # the ok badge: where the drawings put it, and how close it keeps to a part
        "bases": {s: {"sil": SILHOUETTE[s], "top": 92 - min(y for _, y in SILHOUETTE[s]),
                      **({"slots": f"pl-{s}-slots"} if f"{s}-slots" in symbol_ids else {})} for s in SYMBOL.values()},
        "components": components, "connections": connections, "packets": packets, "defs": defs,
    }
    banner = f"GENERATED by scripts/import_kit.py from {kit.name} (digest {digest}). Do not edit; run the script again."
    (TEMPLATE / "engine" / "kit.js").write_text(
        f"/* {banner} */\n(function () {{\n  'use strict';\n  const NS = (window.Lessons = window.Lessons || {{}});\n"
        f"  NS.KIT = {json.dumps(data, separators=(',', ':'))};\n  if (NS.registerKit) NS.registerKit();\n}})();\n",
        encoding="utf-8", newline="\n")
    # the font credit, without the web address it names: a built lesson holds no http(s) address
    licence = re.sub(r"\s*\(?https?://\S+\)?", "", (kit / "fonts" / "InstrumentSans-OFL.txt").read_text(encoding="utf-8").splitlines()[0]).strip()
    (TEMPLATE / "kit.css").write_text(
        f"/* {banner}\n   Fonts: Instrument Sans and JetBrains Mono, SIL Open Font License 1.1. {licence} */\n"
        + font_faces(kit) + read_css(kit) + engine_css() + line_css(),   # line styles last: a ghost line keeps its own colour
        encoding="utf-8", newline="\n")
    counting = sorted(i for i, c in components.items() if "count" in c)
    print(f"kit {kit.name} ({digest}): {len(components)} components ({len(counting)} can count), {len(connections)} connections, "
          f"{len(packets)} packets, {len(glyph_ids)} glyphs -> engine/kit.js, kit.css")


if __name__ == "__main__":
    main()
