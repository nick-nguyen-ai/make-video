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

SKILL = Path(__file__).resolve().parent.parent
TEMPLATE = SKILL / "template"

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

"""
The flat view (a lesson with view: 'flat'): every base shape drawn front-on, its only depth an
8 px side band under each solid part (plan/15, reference sheet section B). The drawings are made
here, beside the isometric outlines above, in film pixels at the size where a part's name is 28 px,
with the part's centre at (0, 0). They use the kit's own classes (pl-t face, pl-r side band, pl-s
and pl-e outlines, pl-p screen), so fills, the outside variant and the states (ghost greys, the
grey failed part) come from player.css unchanged. Each base: its drawing, its glyph (centre x, y
and size; the glyph is the kit's own 24 unit glyph) and its box (x0, y0, x1, y1, side band
included, read off the drawing). The engine scales a drawing by FLAT_SCALE (its 13 unit film font
over 28 px), and the audit, pads, badges and name tags all come from the box.
"""
FLAT_DEPTH = 8
FLAT_SCALE = 13 / 28
FLAT_LINE = 0.7      # flat lines are this much of the isometric width: as thick as a part's outline


def _rr(x: float, y: float, w: float, h: float, r: float) -> str:
    return (f"M{x + r:g},{y:g}H{x + w - r:g}A{r:g},{r:g} 0 0 1 {x + w:g},{y + r:g}V{y + h - r:g}"
            f"A{r:g},{r:g} 0 0 1 {x + w - r:g},{y + h:g}H{x + r:g}A{r:g},{r:g} 0 0 1 {x:g},{y + h - r:g}"
            f"V{y + r:g}A{r:g},{r:g} 0 0 1 {x + r:g},{y:g}Z")


def _solid(d: str, band: bool = True) -> str:
    """A face with an ink outline, and under it the side band: the same outline FLAT_DEPTH lower."""
    side = f'<path class="pl-r pl-s" transform="translate(0 {FLAT_DEPTH})" d="{d}"></path>' if band else ""
    return side + f'<path class="pl-t pl-s" d="{d}"></path>'


def _line(d: str, extra: str = "") -> str:
    return f'<path class="pl-e{extra}" d="{d}"></path>'


_CYL = "M-66,-55V55A66,20 0 0 0 66,55V-55A66,20 0 0 0 -66,-55Z"
_PAGE = lambda dx, dy: f"M{-60 + dx},{-78 + dy}H{28 + dx}L{60 + dx},{-46 + dy}V{78 + dy}H{-60 + dx}Z"
_NUM = 'style="font:700 22px \'Instrument Sans\',sans-serif;fill:var(--pl-ol);stroke:none" text-anchor="middle"'
FLAT = {
    "block": (_solid(_rr(-95, -52, 190, 104, 14)), (0, 0, 46), (-95, -52, 95, 60)),
    "tall": (_solid(_rr(-58, -85, 116, 170, 12)) + _line("M-58,12H58M-58,46H58"), (0, -38, 44), (-58, -85, 58, 93)),
    "cyl": (_solid(_CYL) + '<ellipse class="pl-t pl-s" cx="0" cy="-55" rx="66" ry="20"></ellipse>', (0, 14, 44), (-66, -75, 66, 83)),
    "lane": (_solid(_rr(-108, -34, 216, 68, 12)) + _line("M-58,-34V34")
             + "".join(f'<path class="pl-e pl-deco" d="{_rr(-42 + i * 36, -14, 26, 28, 5)}"></path>' for i in range(4)),
             (-84, 0, 34), (-108, -34, 108, 42)),
    "gate": (_solid(_rr(-92, 34, 184, 26, 8)) + _solid("M-66,34V-6A66,66 0 0 1 66,-6V34H42V-4A42,42 0 0 0 -42,-4V34Z", False),
             (0, 10, 36), (-92, -72, 92, 68)),
    "device": (_solid(_rr(-66, -84, 132, 168, 16)) + f'<path class="pl-p pl-e" d="{_rr(-52, -70, 104, 122, 6)}"></path>'
               + '<circle cx="0" cy="68" r="5" style="fill:var(--pl-ol)"></circle>', (0, -10, 46), (-66, -84, 66, 92)),
    # the person carries its glyph in a small round badge, as the kit's person does
    "person": (_solid("M-54,66V30A54,46 0 0 1 54,30V66Z") + '<circle class="pl-t pl-s" cx="0" cy="-36" r="30"></circle>'
               + '<circle class="pl-t pl-e" cx="58" cy="-50" r="26"></circle>', (58, -50, 30), (-54, -76, 84, 74)),
    "cloud": ('<path class="pl-t pl-s" style="stroke-dasharray:16 6 3 6" d="M-70,40A36,36 0 0 1 -74,-26A46,46 0 0 1 -6,-58'
              'A42,42 0 0 1 66,-30A36,36 0 0 1 72,40Z"></path>', (0, 4, 46), (-94, -71, 97, 40)),
    "doc": (_solid(_PAGE(10, -10), False) + _solid(_PAGE(0, 0)) + _line("M28,-78V-46H60", " pl-fold"),
            (0, 8, 44), (-60, -88, 70, 86)),
    "box": (_solid(_rr(-80, -36, 160, 96, 8)) + "".join(_line(f"M{-80 + i * 32},-36V60", " pl-rib") for i in range(1, 5))
            + _solid(_rr(-92, -62, 184, 28, 6)), (0, 12, 44), (-92, -62, 92, 68)),
    "pipe": ('<path class="pl-e" style="stroke-width:6" d="M-104,16H104"></path>'
             + "".join(_solid(_rr(x - 28, -20, 56, 34, 8)) for x in (-70, 0, 70))
             + f'<text x="0" y="6" {_NUM}>2</text><text x="70" y="6" {_NUM}>3</text>', (-70, -3, 24), (-107, -20, 107, 22)),
    "tray": ('<g class="pl-deco">' + "".join(_solid(_rr(x, -40, 30, 30, 5), False) for x in (-46, -10, 26)) + "</g>"
             + _solid("M-100,-6H100L86,42H-86Z"), (66, 18, 26), (-100, -54, 100, 50)),
    "cube": (_solid(_rr(-48, -48, 96, 96, 10)), (0, 0, 50), (-48, -48, 48, 56)),
    # a region: in the flat view it is sized round the parts it holds (layout.js); this is its key drawing
    "area": (f'<path class="pf-region" d="{_rr(-100, -56, 200, 128, 16)}"></path>', (-80, -72, 24), (-100, -56, 100, 72)),
}
# where the ok badge sits: off the upper right corner of the box, as on the sheet; the person's
# upper right holds its glyph badge, so its tick goes to the upper left of the head
FLAT_BADGE_R = 17
FLAT_BADGE = {"person": (-48, -62)}
# count slots in the flat view: up to 8, a row of four, then a second row (lane: inside the lane,
# right of its glyph; tray: standing on the tray). Each: slot box (w, h) and the slot centres.
FLAT_SLOTS = {
    "lane": ((26, 13), [(-29 + 36 * c, y) for y in (-8.5, 8.5) for c in range(4)]),
    "tray": ((20, 20), [(-39 + 24 * c, y) for y in (-20, -44) for c in range(4)]),
}


def flat_kit() -> tuple[str, dict, str]:
    """The flat drawings (svg for the defs), their data for kit.js and their css (glyph places)."""
    defs, bases, css = [], {}, []
    for sym, (art, (gx, gy, gs), (x0, y0, x1, y1)) in FLAT.items():
        defs.append(f'<g id="pf-{sym}">{art}</g>')
        pad = (x0 - 16, y0 - 12, x1 - x0 + 32, y1 - y0 + 24)
        defs.append(f'<g id="pf-pad-{sym}"><path class="pl-pad" d="{_rr(*pad, 16)}"></path></g>')
        base = {
            "sil": [[x0, y0], [x1, y0], [x1, y1], [x0, y1]], "top": -y0, "half": [max(-x0, x1), max(-y0, y1)],
            "pad": [[pad[0], pad[1]], [pad[0] + pad[2], pad[1]], [pad[0] + pad[2], pad[1] + pad[3]], [pad[0], pad[1] + pad[3]]],
            "badge": list(FLAT_BADGE.get(sym, (x1 - 9, y0 - 6))),
        }
        if sym in FLAT_SLOTS:
            (w, h), at = FLAT_SLOTS[sym]
            defs.append(f'<g id="pf-{sym}-item" class="pl-item"><path class="pl-t pl-s" d="{_rr(-w / 2, -h / 2, w, h, 4)}"></path></g>')
            defs.append(f'<g id="pf-{sym}-slots">' + "".join(
                f'<g class="pl-sl" style="--i: {i + 1}" transform="translate({x:g} {y:g})"><path class="pl-slot-e" d="{_rr(-w / 2, -h / 2, w, h, 4)}"></path>'
                f'<use class="pl-it" href="#pf-{sym}-item"></use></g>' for i, (x, y) in enumerate(at)) + "</g>")
            base["slots"] = f"pf-{sym}-slots"
        bases[sym] = base
        css.append(f".pf-s-{sym}{{transform:translate({gx - gs / 2:g}px,{gy - gs / 2:g}px) scale({gs / 24:.4f})}}")
    # the failure: a red disc with a white cross where the glyph was (same slot as the glyph)
    defs.append('<g id="pf-xmark" class="pf-x"><circle cx="12" cy="12" r="12"></circle><path d="M7.2 7.2L16.8 16.8M16.8 7.2L7.2 16.8"></path></g>')
    defs.append(f'<g id="pf-badge" class="pl-ok-badge"><circle cx="0" cy="0" r="{FLAT_BADGE_R}"></circle><path d="M-8 0l5 6l11 -12"></path></g>')
    css += [
        "/* the flat view (import_kit.py FLAT): outlines 3 px at film size; the cross where the glyph was */",
        ".pf{--ow:3}",
        ".pl-e.pl-rib{opacity:.45}",
        ".pf-x{opacity:var(--pl-x-on,0)}",
        ".pf-x circle{fill:var(--fail)}",
        ".pf-x path{fill:none;stroke:var(--on-signal);stroke-width:1.9;stroke-linecap:round}",
        ".pf-region{fill:var(--pl-ol);fill-opacity:.03;stroke:var(--pl-ol);stroke-width:2.5;stroke-dasharray:10 7;stroke-linejoin:round}",
    ]
    data = {"scale": FLAT_SCALE, "depth": FLAT_DEPTH, "ground": [0, 0], "badge": {"r": FLAT_BADGE_R}, "bases": bases}
    return "\n".join(defs), data, "\n".join(css) + "\n"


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
# The engine's parts in the flat view, as the reference sheet draws them (plan/15, section H): a
# part's name is plain bold text under it, with no tag; a plain note is a white box with an ink
# line, its first line bold; a region's name sits in a white tab on its corner.
FLAT_ENGINE_CSS = """
/* ---------- the engine's parts in the flat view (from import_kit.py FLAT_ENGINE_CSS) ---------- */
F .label:not(.tab) .tag-box { fill: none; stroke: none; }
F .is-active .label:not(.tab) > text { fill: var(--ink); }
F .node.is-dim { opacity: 1; }   /* a dim part is its ghost greys, not faded on top (sheet section C) */
F .is-dim .label > text { fill: var(--ghost-ink); }
F .tab .tag-box { fill: var(--panel); stroke: var(--ink); stroke-width: 1; }
F .note.tone-plain { --n: var(--panel); --nl: var(--ink); --lead: var(--ink); --nt: var(--ink); }
F .note.tone-plain .tag-box { stroke-width: 1; }
F .note.tone-plain text ~ text { font-weight: 400; fill: var(--body); }
F .note text { word-spacing: 0.12em; }   /* layout.js NOTE_SPACE: "0 1 2" and "x % 2" keep their spaces */
"""
# A code scene (shapes.js drawCode; plan/15 reference sheet section E): the editor and console on the
# kit's code tokens. Keywords and decorators bold in the code ink, never the kit's yellow --code-kw,
# so yellow keeps one meaning: the marked line. Strings green, the one token films add
# (--code-str). The title bar and its dots are the code ink mixed into the code ground. Sizes are
# the drawing's own (frame px), so the film and the page show the same picture.
CODE_CSS = """
/* ---------- a code scene (from import_kit.py CODE_CSS) ---------- */
html:root[data-art="kit"] { --code-str:#9fd38a; }
C .code-scene text { font-family: "JetBrains Mono", monospace; font-weight: 400; white-space: pre; font-variant-ligatures: none; font-feature-settings: "liga" 0, "calt" 0; }
C .cs-side { fill: var(--blk-light-side); }
C .cs-box { fill: var(--code-bg); }
C .cs-bar { fill: color-mix(in srgb, var(--code-ink) 6%, var(--code-bg)); }
C .cs-dot { fill: color-mix(in srgb, var(--code-ink) 24%, var(--code-bg)); }
C .cs-file, C .cs-num, C .cs-label, C .cs-out, C .cs-com { fill: var(--code-dim); }
C .cs-code, C .cs-in, C .cs-val { fill: var(--code-ink); }
C .cs-kw, C .cs-deco, C .code-scene .cs-in { font-weight: 700; }
C .cs-str { fill: var(--code-str); }
C .cs-band { fill: var(--code-on); }
C .cs-markbar { fill: var(--yellow); }
"""
# A timeline or screen scene (shapes.js drawTimeline, drawScreen; reference sheet sections F and G),
# on the kit's tokens only: ink, greys, the ghost greys for a replay, green for done, red for a stop
# or a failure, and yellow only for "now" (a running bar's pad, the newest history row, the button
# and the active row). Sizes are the drawing's own (frame px), as for code.
SCENE_CSS = """
/* ---------- timeline and screen scenes (from import_kit.py SCENE_CSS) ---------- */
C .timeline-scene text, C .screen-scene text { font-family: "Instrument Sans", sans-serif; font-weight: 700; fill: var(--ink); }
C .tl-time, C .tl-row-num, C .tl-row-text, C .sc-address-text { font-family: "JetBrains Mono", monospace !important; font-weight: 400 !important; white-space: pre; font-variant-ligatures: none; font-feature-settings: "liga" 0, "calt" 0; }
C .tl-time, C .tl-row-num, C .tl-row-of, C .sc-address-text { fill: var(--muted) !important; }
C .tl-row-of { font-weight: 400 !important; }
C .tl-row.is-new .tl-row-text { font-weight: 700 !important; }
C .tl-axis-line { stroke: var(--ink); stroke-width: 2; fill: none; }
C .tl-lane-box { fill: var(--panel); stroke: var(--line-2); stroke-width: 2; }
C .sc-side, C .tl-log-side { fill: var(--blk-white-side); stroke: var(--ink); stroke-width: 2.5; stroke-linejoin: round; }
C .tl-bar-face { fill: var(--panel); stroke: var(--ink); stroke-width: 2.5; stroke-linejoin: round; }
C .tl-pad { fill: var(--pad); stroke: var(--pad-line); stroke-width: 2; }
C .tl-ghost { fill: var(--ghost-top); stroke: var(--ghost-line); stroke-width: 2.5; stroke-dasharray: 8 6; }
C .timeline-scene .tl-ghost-label { fill: var(--muted); }   /* the ghost ink is too faint to read at 28 px (3:1); a replay is still read */
C .sc-ok circle { fill: var(--ok); }
C .sc-ok path, C .sc-fail path { fill: none; stroke: var(--on-signal); stroke-width: 3.2; stroke-linecap: round; stroke-linejoin: round; }
C .sc-fail circle { fill: var(--fail); }
C .screen-scene .sc-ok path, C .screen-scene .sc-fail path { stroke-width: 6; }
C .tl-stopped { fill: var(--ghost-top); opacity: .7; }
C .tl-cut { fill: none; stroke: var(--fail); stroke-width: 5; stroke-linecap: round; stroke-linejoin: round; }
C .timeline-scene .tl-stop-label { fill: var(--fail); }
C .tl-history-line { stroke: var(--ink); stroke-width: 3; fill: none; }
C .tl-dot, C .tl-note-head { fill: var(--ink); }
C .tl-note-line { stroke: var(--ink); stroke-width: 3; stroke-dasharray: 9 6; fill: none; }
C .tl-log-box { fill: var(--panel); stroke: var(--ink); stroke-width: 3; }
C .tl-log-glyph { --pl-glyph: var(--ink); --gw: 2.1; --pl-gl-on: 1; }
C .tl-mark-band { fill: var(--yellow-tint); }
C .tl-mark-bar { fill: var(--yellow); }
C .sc-frame { fill: var(--panel); stroke: var(--ink); stroke-width: 3; stroke-linejoin: round; }
C .screen-scene .sc-side { stroke-width: 3; }
C .sc-notch { fill: var(--ink); }
C .sc-bar { fill: var(--blk-light-top); stroke: var(--ink); stroke-width: 3; }
C .sc-dot { fill: var(--line-2); }
C .sc-address { fill: var(--panel); stroke: var(--line-2); stroke-width: 2; }
C .sc-row { fill: var(--line); }
C .sc-row.is-active { fill: var(--yellow-edge); }
C .sc-row-box { fill: var(--canvas); stroke: var(--line-2); stroke-width: 2; }
C .sc-row-box.is-active { fill: var(--yellow-tint); stroke: var(--ink); }
C .sc-button { fill: var(--yellow); stroke: var(--ink); stroke-width: 2.5; }
C .sc-tap-ring { fill: none; stroke: var(--ink); stroke-width: 3; }
C .sc-tap-outer { opacity: .45; }
C .sc-tap-dot { fill: var(--ink); }
C .sc-spinner { fill: none; stroke: var(--ink); stroke-width: 9; stroke-linecap: round; }
"""
ROOT ='html[data-art="kit"]'
STRONG = 'html:root[data-art="kit"]'
FLAT_ROOT = 'html:root[data-art="kit"][data-view="flat"]'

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
    # the flat view: lines as thick as a part's outline (FLAT_LINE of the isometric width)
    for cid, spec in LINES.items():
        w = round(spec["width"] * FLAT_LINE, 2)
        out.append(f"{FLAT_ROOT} .link-{cid} .link-line {{ stroke-width: {w:g}px; }}")
        out.append(f"{FLAT_ROOT} .link-{cid}.hot .link-line, {FLAT_ROOT} .link-{cid}.fail .link-line {{ stroke-width: {round(w + HOT_EXTRA * FLAT_LINE, 2):g}px; }}")
    out.append(f"{FLAT_ROOT} .link .link-channel {{ stroke-width: {round(2.6 * FLAT_LINE, 2):g}px; }}")
    return "\n".join(out) + "\n"


def engine_css() -> str:
    return (ENGINE_CSS.replace("K .", STRONG + " .") + FLAT_ENGINE_CSS.replace("F .", FLAT_ROOT + " .")
            + CODE_CSS.replace("C .", STRONG + " .") + SCENE_CSS.replace("C .", STRONG + " ."))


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
    flat_defs, flat_data, flat_css = flat_kit()
    data = {
        "source": kit.name, "digest": digest,
        "unit": 32,                     # one grid cell in the kit drawing is (32, 16) units
        "ground": [64, 92],             # where every drawing stands on the floor
        "maxSlots": MAX_SLOTS,          # a count up to this is drawn as slots, above it as a chip in the name tag
        "pad": [pad_pts[i:i + 2] for i in range(0, len(pad_pts), 2)],
        "badge": BADGE,                 # the ok badge: where the drawings put it, and how close it keeps to a part
        "bases": {s: {"sil": SILHOUETTE[s], "top": 92 - min(y for _, y in SILHOUETTE[s]),
                      **({"slots": f"pl-{s}-slots"} if f"{s}-slots" in symbol_ids else {})} for s in SYMBOL.values()},
        "components": components, "connections": connections, "packets": packets,
        "flat": flat_data,              # the flat view's drawings: box, pad, badge and slots of each base (FLAT)
        "defs": defs + "\n" + flat_defs,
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
        + font_faces(kit) + read_css(kit) + flat_css + engine_css() + line_css(),   # line styles last: a ghost line keeps its own colour
        encoding="utf-8", newline="\n")
    # the parts a lesson can name, with the kit's one-line use, for scripts/kit_parts.py: a skill user may
    # not have the kit itself, and the drawings in kit.js carry no words
    parts = [{"id": e["id"], "name": e["name"], "base": e["base"], "use": e.get("summary", ""),
              "outside": components[e["id"]]["outside"],
              "words": sorted(set(e.get("represents", []) + e.get("aliases", []) + e.get("suits", [])))}
             for e in entries if e["type"] == "component" and e["id"] in components]
    (SKILL / "scripts" / "kit_parts.json").write_text(
        json.dumps({"generated": banner, "parts": parts}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    counting = sorted(i for i, c in components.items() if "count" in c)
    print(f"kit {kit.name} ({digest}): {len(components)} components ({len(counting)} can count), {len(connections)} connections, "
          f"{len(packets)} packets, {len(glyph_ids)} glyphs -> engine/kit.js, kit.css, scripts/kit_parts.json")


if __name__ == "__main__":
    main()
