"""Write plan/15-reference-sheet.html: the flat 2D kit drawn from the lesson kit's own glyphs and
player tokens. Usage: python make_sheet.py <repo-root>"""
import glob, json, re, sys
from pathlib import Path
from html import escape

ROOT = Path(sys.argv[1])
KIT = ROOT / "lesson-kit"

# ---- kit glyphs (all 156), from the kit pages ----
glyphs = {}
for f in sorted(glob.glob(str(KIT / "canvas/project/*.dc.html"))):
    s = Path(f).read_text(encoding="utf-8")
    for m in re.finditer(r'<(g|symbol)[^>]*id="g-([a-z0-9-]+)"[^>]*>(.*?)</\1>', s, re.S):
        glyphs.setdefault(m.group(2), m.group(3))
comps = {c["id"]: c for c in json.loads((KIT / "components.json").read_text(encoding="utf-8"))}

# ---- tokens: player look, light ----
T = dict(yellow="#ffcc00", ytint="#fff7cf", yedge="#d6a800", ink="#111111", body="#333333",
         muted="#6d6d6d", quiet="#8b8b88", page="#efefec", canvas="#f7f7f4", panel="#ffffff",
         line="#e1e1df", line2="#c9c9c6", ok="#0b7a3b", fail="#d92d20",
         code_bg="#111111", code_ink="#f1f1f1", code_dim="#8c8c8c", code_kw="#ffcc00",
         code_on="rgba(255,204,0,.2)", code_str="#9fd38a", code_name="#ffffff",
         ghost_top="#ededea", ghost_side="#d2d2cd", ghost_line="#a9a9a4", ghost_ink="#8f8f8a",
         err_top="#ededea", side_white="#cfcfca", light_top="#ededea", light_side="#bdbdb7",
         pale_top="#f4f4f1", pale_side="#cfcfca", bar2="#1f1f1e")
FILL = {"white": (T["panel"], T["side_white"]), "light": (T["light_top"], T["light_side"]),
        "pale": (T["pale_top"], T["pale_side"]), "yellow": (T["yellow"], T["yedge"])}
SANS = "Instrument Sans, sans-serif"
MONO = "JetBrains Mono, monospace"
DEPTH = 8          # the flat view's one hint of depth: a side band under every solid part
OW = 3             # outline width at film size

out = []
ERR_MODE = [False]
def add(s): out.append(s)

def text(x, y, s, size=26, weight=400, fill=None, anchor="start", font=SANS, extra=""):
    fill = fill or T["ink"]
    add(f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
        f'fill="{fill}" text-anchor="{anchor}" {extra}>{escape(s)}</text>')

def glyph(name, cx, cy, size=44, color=None):
    if color is None and ERR_MODE[0]:   # error state: a red cross stands where the glyph was
        r = size * 0.5
        add(f'<circle cx="{cx}" cy="{cy}" r="{r:.1f}" fill="{T["fail"]}"/>'
            f'<path d="M{cx-r*.4:.1f},{cy-r*.4:.1f}L{cx+r*.4:.1f},{cy+r*.4:.1f}M{cx+r*.4:.1f},{cy-r*.4:.1f}L{cx-r*.4:.1f},{cy+r*.4:.1f}" stroke="#fff" stroke-width="3.6" stroke-linecap="round"/>')
        return
    color = color or T["ink"]
    assert name in glyphs, f"missing glyph {name}"
    k = size / 24
    add(f'<use href="#g-{name}" transform="translate({cx - size/2:.1f},{cy - size/2:.1f}) scale({k:.4f})" '
        f'style="color:{color}" stroke-width="{2.1:.2f}"/>')

def solid(path, face, side, stroke=None, sw=OW, dash=""):
    stroke = stroke or T["ink"]
    if side:
        add(f'<path d="{path}" transform="translate(0,{DEPTH})" fill="{side}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>')
    add(f'<path d="{path}" fill="{face}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" {dash}/>')

def rr(x, y, w, h, r):
    return (f"M{x+r},{y}H{x+w-r}A{r},{r} 0 0 1 {x+w},{y+r}V{y+h-r}A{r},{r} 0 0 1 {x+w-r},{y+h}"
            f"H{x+r}A{r},{r} 0 0 1 {x},{y+h-r}V{y+r}A{r},{r} 0 0 1 {x+r},{y}Z")

# ---------- the 14 base shapes, flat ----------
def part(cid, cx, cy, state="idle", label=None, show_label=True, fill=None, label_y=None):
    c = comps[cid]
    base = c["base"]; g = c["glyph"]
    face, side = FILL.get(fill or c["appearance"]["default_fill"], FILL["white"])
    stroke, gcol, lcol = T["ink"], None, T["ink"]
    HALF = {"block": (95, 52), "cube": (48, 48), "device": (66, 84), "tall-block": (58, 85), "cylinder": (66, 75),
            "person": (54, 66), "lane": (108, 34), "document": (60, 78)}
    if state == "active":   # player.css .is-active: a yellow pad under the part, the part itself unchanged
        hw, hh = HALF.get(base, (95, 60))
        add(f'<path d="{rr(cx-hw-16, cy-hh-12, 2*hw+32, 2*hh+24+DEPTH, 16)}" fill="rgba(255,204,0,.32)" stroke="{T["ink"]}" stroke-width="2.6"/>')
    elif state == "error":  # player.css .is-error: grey part, the glyph replaced by a red cross
        face, side, gcol = T["err_top"], T["light_side"], None
    elif state == "dim":
        face, side, stroke, gcol, lcol = T["ghost_top"], T["ghost_side"], T["ghost_line"], T["ghost_ink"], T["ghost_ink"]
    bottom = cy + 60
    ERR_MODE[0] = (state == "error")
    if base == "block":
        solid(rr(cx-95, cy-52, 190, 104, 14), face, side, stroke); glyph(g, cx, cy, 46, gcol); bottom = cy+52+DEPTH
    elif base == "tall-block":
        solid(rr(cx-58, cy-85, 116, 170, 12), face, side, stroke)
        for yy in (cy+12, cy+46):
            add(f'<path d="M{cx-58},{yy}H{cx+58}" stroke="{stroke}" stroke-width="2"/>')
        glyph(g, cx, cy-38, 44, gcol); bottom = cy+85+DEPTH
    elif base == "cylinder":
        w, h, e = 132, 150, 20; x0, y0 = cx-w/2, cy-h/2
        body = f"M{x0},{y0+e}V{y0+h-e}A{w/2},{e} 0 0 0 {x0+w},{y0+h-e}V{y0+e}A{w/2},{e} 0 0 0 {x0},{y0+e}Z"
        solid(body, face, side, stroke)
        add(f'<ellipse cx="{cx}" cy="{y0+e}" rx="{w/2}" ry="{e}" fill="{face}" stroke="{stroke}" stroke-width="{OW}"/>')
        glyph(g, cx, cy+14, 44, gcol); bottom = y0+h+DEPTH
    elif base == "lane":
        solid(rr(cx-108, cy-34, 216, 68, 12), face, side, stroke)
        add(f'<path d="M{cx-58},{cy-34}V{cy+34}" stroke="{stroke}" stroke-width="2.5"/>')
        for i in range(4):
            xx = cx - 42 + i*36
            add(f'<rect x="{xx}" y="{cy-14}" width="26" height="28" rx="5" fill="none" stroke="{stroke}" stroke-width="2"/>')
        glyph(g, cx-84, cy, 34, gcol); bottom = cy+34+DEPTH
    elif base == "gate":
        arch = (f"M{cx-66},{cy+34}V{cy-6}A66,66 0 0 1 {cx+66},{cy-6}V{cy+34}H{cx+42}V{cy-4}"
                f"A42,42 0 0 0 {cx-42},{cy-4}V{cy+34}Z")
        solid(rr(cx-92, cy+34, 184, 26, 8), face, side, stroke)
        solid(arch, face, None, stroke)
        glyph(g, cx, cy+10, 36, gcol); bottom = cy+60+DEPTH
    elif base == "device":
        solid(rr(cx-66, cy-84, 132, 168, 16), face, side, stroke)
        add(f'<rect x="{cx-52}" y="{cy-70}" width="104" height="122" rx="6" fill="{T["canvas"] if state!="active" else T["ytint"]}" stroke="{stroke}" stroke-width="2"/>')
        add(f'<circle cx="{cx}" cy="{cy+68}" r="5" fill="{stroke}"/>')
        glyph(g, cx, cy-10, 46, gcol); bottom = cy+84+DEPTH
    elif base == "person":
        bodyp = f"M{cx-54},{cy+66}V{cy+30}A54,46 0 0 1 {cx+54},{cy+30}V{cy+66}Z"
        solid(bodyp, face, side, stroke)
        add(f'<circle cx="{cx}" cy="{cy-36}" r="30" fill="{face}" stroke="{stroke}" stroke-width="{OW}"/>')
        # glyph rides in a small badge, as on the kit's person
        add(f'<circle cx="{cx+58}" cy="{cy-50}" r="26" fill="{T["panel"]}" stroke="{stroke}" stroke-width="2.5"/>')
        glyph(g, cx+58, cy-50, 30, gcol); bottom = cy+66+DEPTH
    elif base == "cloud-outline":
        p = (f"M{cx-70},{cy+40}A36,36 0 0 1 {cx-74},{cy-26}A46,46 0 0 1 {cx-6},{cy-58}"
             f"A42,42 0 0 1 {cx+66},{cy-30}A36,36 0 0 1 {cx+72},{cy+40}Z")
        add(f'<path d="{p}" fill="{T["canvas"]}" stroke="{stroke}" stroke-width="{OW}" stroke-dasharray="16 6 3 6" stroke-linejoin="round"/>')
        glyph(g, cx, cy+4, 46, gcol); bottom = cy+46
    elif base == "document":
        def page(dx, dy):
            x0, y0 = cx-60+dx, cy-78+dy
            return f"M{x0},{y0}H{x0+88}L{x0+120},{y0+32}V{y0+156}H{x0}Z"
        solid(page(10, -10), face, None, stroke)
        solid(page(0, 0), face, side, stroke)
        add(f'<path d="M{cx+28},{cy-78}V{cy-46}H{cx+60}" fill="none" stroke="{stroke}" stroke-width="2.5"/>')
        glyph(g, cx, cy+8, 44, gcol); bottom = cy+78+DEPTH
    elif base == "container-box":
        solid(rr(cx-80, cy-36, 160, 96, 8), face, side, stroke)
        for i in range(1, 5):
            xx = cx-80 + i*32
            add(f'<path d="M{xx},{cy-36}V{cy+60}" stroke="{stroke}" stroke-width="1.6" opacity=".45"/>')
        solid(rr(cx-92, cy-62, 184, 28, 6), face, side, stroke)
        glyph(g, cx, cy+12, 44, gcol); bottom = cy+60+DEPTH
    elif base == "boundary-area":
        add(f'<path d="{rr(cx-100, cy-56, 200, 128, 16)}" fill="rgba(0,0,0,.03)" stroke="{stroke}" stroke-width="2.5" stroke-dasharray="10 7"/>')
        add(f'<path d="{rr(cx-100, cy-92, 190, 40, 6)}" fill="{T["panel"]}" stroke="{stroke}" stroke-width="2"/>')
        glyph(g, cx-80, cy-72, 24, T["ink"])
        text(cx-60, cy-62, "our system", 28, 700)
        bottom = cy+72
    elif base == "pipeline-track":
        add(f'<path d="M{cx-104},{cy+16}H{cx+104}" stroke="{stroke}" stroke-width="6" stroke-linecap="round"/>')
        for i, xx in enumerate((cx-70, cx, cx+70)):
            solid(rr(xx-28, cy-20, 56, 34, 8), T["yellow"] if (state == "active" and i == 1) else face, side, stroke)
        glyph(g, cx-70, cy-3, 24, gcol); text(cx, cy+6, "2", 22, 700, anchor="middle"); text(cx+70, cy+6, "3", 22, 700, anchor="middle")
        bottom = cy+30
    elif base == "tray":
        p = f"M{cx-100},{cy-6}H{cx+100}L{cx+86},{cy+42}H{cx-86}Z"
        for i, xx in enumerate((cx-46, cx-10, cx+26)):
            solid(rr(xx, cy-40, 30, 30, 5), T["panel"] if i < 2 else T["ghost_top"], None, stroke if i < 2 else T["ghost_line"], 2.5)
        solid(p, face, side, stroke)
        glyph(g, cx+66, cy+18, 26, gcol); bottom = cy+42+DEPTH
    elif base == "cube":
        solid(rr(cx-48, cy-48, 96, 96, 10), face, side, stroke)
        glyph(g, cx, cy, 50, gcol); bottom = cy+48+DEPTH
    else:
        raise SystemExit(f"no flat drawing for base {base}")
    if show_label:
        text(cx, (label_y if label_y else bottom + 46), label or c["name"], 28, 700, lcol, "middle")
    if state == "ok":
        bx, by = cx + 86, cy - 58
        add(f'<circle cx="{bx}" cy="{by}" r="17" fill="{T["ok"]}"/>'
            f'<path d="M{bx-8},{by}l5,6l11,-12" fill="none" stroke="#fff" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>')
    ERR_MODE[0] = False
    return bottom

# ---------- lines and packets ----------
def arrowhead(x, y, ang, color, open_=False):
    import math
    a = math.radians(ang); L, W = 16, 9
    p1 = (x - L*math.cos(a) + W*math.sin(a), y - L*math.sin(a) - W*math.cos(a))
    p2 = (x - L*math.cos(a) - W*math.sin(a), y - L*math.sin(a) + W*math.cos(a))
    if open_:
        add(f'<path d="M{p1[0]:.1f},{p1[1]:.1f}L{x},{y}L{p2[0]:.1f},{p2[1]:.1f}" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
    else:
        add(f'<path d="M{p1[0]:.1f},{p1[1]:.1f}L{x},{y}L{p2[0]:.1f},{p2[1]:.1f}Z" fill="{color}"/>')

def line(kind, pts, color=None, active=False):
    """pts: list of (x,y) with right-angle bends."""
    import math
    color = color or (T["ink"] if active else T["ink"])
    d = "M" + "L".join(f"{x},{y}" for x, y in pts)
    sw = 3.5 if active else 3
    (x0, y0), (x1, y1) = pts[0], pts[1]
    (xa, ya), (xb, yb) = pts[-2], pts[-1]
    a_end = math.degrees(math.atan2(yb-ya, xb-xa)); a_start = math.degrees(math.atan2(y0-y1, x0-x1))
    if kind == "call-and-reply":
        add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}"/>'); arrowhead(xb, yb, a_end, color); arrowhead(x0, y0, a_start, color)
    elif kind == "one-way-message":
        add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-dasharray="11 8"/>'); arrowhead(xb, yb, a_end, color)
    elif kind == "stream-flow":
        add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="12"/><path d="{d}" fill="none" stroke="{T["canvas"]}" stroke-width="5"/>'); arrowhead(xb + 6*math.cos(math.radians(a_end)), yb, a_end, color)
    elif kind == "external-call":
        add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-dasharray="16 6 3 6"/>'); arrowhead(xb, yb, a_end, color); arrowhead(x0, y0, a_start, color)
    elif kind == "blocked-route":
        mx = (x0 + xb) / 2
        add(f'<path d="M{x0},{y0}H{mx}" stroke="{color}" stroke-width="{sw}"/><path d="M{mx},{y0}H{xb}" stroke="{T["ghost_line"]}" stroke-width="2" stroke-dasharray="6 6"/>')
        add(f'<path d="M{mx},{y0-16}V{y0+16}" stroke="{T["fail"]}" stroke-width="6" stroke-linecap="round"/>')
    elif kind == "conditional-route":
        add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="4.5" stroke-dasharray="0.1 10" stroke-linecap="round"/>'); arrowhead(xb, yb, a_end, color)
        mx = (x0 + xb) / 2
        add(f'<path d="M{mx},{y0-11}L{mx+11},{y0}L{mx},{y0+11}L{mx-11},{y0}Z" fill="{T["canvas"]}" stroke="{color}" stroke-width="2.5"/>')
    elif kind == "ghost-link":
        add(f'<path d="{d}" fill="none" stroke="{T["ghost_line"]}" stroke-width="2"/>')
    elif kind == "depends-on":
        add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}"/><path d="{d}" fill="none" stroke="{color}" stroke-width="13" stroke-dasharray="2.4 11"/>'); arrowhead(xb, yb, a_end, color, True)
    elif kind == "copy":
        add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}"/>')
        L = math.hypot(xb-x0, yb-y0); n = int(L // 42)
        for i in range(1, n):
            cx = x0 + (xb-x0)*i/n; cy = y0 + (yb-y0)*i/n
            add(f'<path d="M{cx-6},{cy-9}L{cx+3},{cy}L{cx-6},{cy+9}" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
        arrowhead(xb, yb, a_end, color)

def packet(kind, x, y, label=None):
    if kind == "request":
        add(f'<circle cx="{x}" cy="{y}" r="10" fill="{T["ink"]}" stroke="{T["canvas"]}" stroke-width="3"/>')
    elif kind == "response":
        add(f'<circle cx="{x}" cy="{y}" r="10" fill="{T["yellow"]}" stroke="{T["ink"]}" stroke-width="2.6"/>')
    elif kind == "event":
        add(f'<rect x="{x-9}" y="{y-9}" width="18" height="18" fill="{T["panel"]}" stroke="{T["ink"]}" stroke-width="2.6"/>')
    elif kind == "failure":
        add(f'<circle cx="{x}" cy="{y}" r="12" fill="{T["fail"]}"/><path d="M{x-5},{y-5}l10,10M{x+5},{y-5}l-10,10" stroke="#fff" stroke-width="3" stroke-linecap="round"/>')
    elif kind == "batch":
        add(f'<path d="M{x-16},{y}H{x+16}" stroke="{T["ink"]}" stroke-width="3"/>')
        for dx in (-16, 0, 16):
            add(f'<circle cx="{x+dx}" cy="{y}" r="7.5" fill="{T["ink"]}" stroke="{T["panel"]}" stroke-width="2.2"/>')
    if label:
        w = len(label) * 17 + 28
        add(f'<path d="{rr(x - w/2, y - 64, w, 44, 8)}" fill="{T["panel"]}" stroke="{T["ink"]}" stroke-width="2"/>')
        text(x, y - 32, label, 28, 700, anchor="middle", font=MONO)

# ---------- page chrome ----------
W = 1920
y = 0
def section(letter, title, note):
    global y
    add(f'<path d="M80,{y+20}H{W-80}" stroke="{T["ink"]}" stroke-width="2"/>')
    add(f'<rect x="80" y="{y+38}" width="44" height="44" rx="6" fill="{T["yellow"]}"/>')
    text(102, y+70, letter, 28, 700, anchor="middle")
    text(140, y+70, title, 34, 700)
    text(W-80, y+70, note, 22, 400, T["muted"], "end")
    y += 120

# header
add(f'<rect x="0" y="0" width="{W}" height="200" fill="{T["ink"]}"/>')
add(f'<rect x="80" y="62" width="14" height="76" fill="{T["yellow"]}"/>')
text(116, 112, "Flat 2D kit - reference sheet", 52, 700, "#ffffff")
text(116, 150, "plan/15, draft for the owner, 2026-12-12. Drawn from lesson-kit: its 156 glyphs, its component names and the player tokens.", 22, 400, "#bdbdb7")
text(W-80, 112, "film pixels at 1920 x 1080", 24, 400, "#bdbdb7", "end")
y = 240

# A tokens
section("A", "Tokens", "player look, light theme; yellow marks what is happening now")
sw = [("ink", T["ink"]), ("body", T["body"]), ("muted", T["muted"]), ("page", T["page"]), ("canvas", T["canvas"]),
      ("panel", T["panel"]), ("line", T["line2"]), ("yellow", T["yellow"]), ("yellow tint", T["ytint"]),
      ("ok", T["ok"]), ("fail", T["fail"]), ("code bg", T["code_bg"]), ("code ink", T["code_ink"]),
      ("code str *", T["code_str"]), ("ghost", T["ghost_top"])]
for i, (n, c) in enumerate(sw):
    x = 80 + i * 118
    add(f'<rect x="{x}" y="{y}" width="100" height="72" rx="8" fill="{c}" stroke="{T["line2"]}" stroke-width="1.5"/>')
    text(x, y + 102, n, 20, 700)
    text(x, y + 126, c, 18, 400, T["muted"], font=MONO)
y += 170
ty = y
scale = [("Title", 64, 700, SANS), ("Caption line", 40, 700, SANS), ("Part name", 28, 700, SANS),
         ("Note on a part", 28, 400, SANS), ("code = 34 px", 34, 400, MONO)]
x = 80
for n, s, wgt, f in scale:
    text(x, ty + 50, n, s, wgt, font=f)
    text(x, ty + 84, f"{s} px", 18, 400, T["muted"], font=MONO)
    x += len(n) * s * 0.56 + 70
text(80, ty + 130, "Instrument Sans and JetBrains Mono, both on disk (OFL). Smallest text in a film: 28 px, as for lesson videos. Grey notes on this sheet are not film text. * = new token proposed in the note.", 22, 400, T["muted"])
y = ty + 180

# B base shapes
section("B", "The 14 base shapes, flat", "every one of the 156 components is one of these plus its glyph")
row = [("user", "person"), ("mobile-app", "device"), ("agent", "block"), ("background-worker", "tall-block"),
       ("vector-store", "cylinder"), ("queue", "lane"), ("api-gateway", "gate")]
row2 = [("model-provider", "cloud-outline"), ("prompt", "document"), ("container", "container-box"),
        ("boundary-area", "boundary-area"), ("workflow", "pipeline-track"), ("token-budget", "tray"), ("timeout", "cube")]
# tall-block is used by background-worker? check and fall back
def basecheck(cid, base):
    return comps[cid]["base"] == base
for r_i, r in enumerate((row, row2)):
    cy = y + 110
    for i, (cid, base) in enumerate(r):
        if not basecheck(cid, base):
            cid = next(k for k, v in comps.items() if v.get("base") == base and v.get("type") == "component")
        cx = 80 + 120 + i * 253
        add(f'<path d="{rr(cx-120, y-10, 240, 320, 12)}" fill="{T["panel"]}" stroke="{T["line"]}" stroke-width="1.5"/>')
        part(cid, cx, cy, label_y=y + 248)
        text(cx, y + 286, base, 20, 400, T["muted"], "middle", MONO)
    y += 350

# C states + packets
section("C", "States and packets", "the same four states as lessons, plus idle; packets from components.json")
cy = y + 90
for i, st in enumerate(["idle", "active", "ok", "error", "dim"]):
    cx = 205 + i * 250
    part("agent", cx, cy, st, label=f"agent - {st}")
px = 1450
for i, k in enumerate(["request", "response", "event", "failure", "batch"]):
    yy = y + 20 + i * 48
    packet(k, px, yy)
    text(px + 40, yy + 8, k, 24, 700)
y += 260

# D lines
section("D", "Lines", "the 9 connection kinds; right-angle routing on a 2D grid")
kinds = ["call-and-reply", "one-way-message", "external-call", "stream-flow", "conditional-route",
         "blocked-route", "ghost-link", "depends-on", "copy"]
for i, k in enumerate(kinds):
    col, rw = i % 3, i // 3
    x0 = 80 + col * 600; yy = y + 30 + rw * 110
    text(x0, yy, k, 24, 700)
    line(k, [(x0 + 10, yy + 44), (x0 + 500, yy + 44)])
packet("request", 80 + 250, y + 74)
y += 370

# E code
section("E", "Code", "keywords bold, strings green; yellow only for the line we are on")
ex, ey, ew, eh = 80, y, 900, 420
add(f'<path d="{rr(ex, ey + DEPTH, ew, eh, 16)}" fill="{T["light_side"]}"/>')
add(f'<path d="{rr(ex, ey, ew, eh, 16)}" fill="{T["code_bg"]}"/>')
add(f'<path d="M{ex+16},{ey}H{ex+ew-16}A16,16 0 0 1 {ex+ew},{ey+16}V{ey+58}H{ex}V{ey+16}A16,16 0 0 1 {ex+16},{ey}Z" fill="{T["bar2"]}"/>')
for i, c in enumerate(("#4a4a47", "#4a4a47", "#4a4a47")):
    add(f'<circle cx="{ex+30+i*26}" cy="{ey+29}" r="8" fill="{c}"/>')
text(ex + ew/2, ey + 38, "greet.py", 24, 400, T["code_dim"], "middle", MONO)
code = [
    [("@log", "deco")],
    [("def ", "kw"), ("greet", "name"), ("(name):", "ink")],
    [("    return ", "kw"), ('f"Hello, {name}!"', "str")],
    [],
    [("greet", "name"), ("(", "ink"), ('"Ana"', "str"), (")", "ink")],
]
col = {"kw": T["code_ink"], "str": T["code_str"], "name": T["code_ink"], "ink": T["code_ink"], "deco": T["code_ink"]}
for i, toks in enumerate(code):
    ly = ey + 118 + i * 62
    if i == 0:  # a marked line: yellow tint band and a yellow bar
        add(f'<rect x="{ex}" y="{ly-44}" width="{ew}" height="62" fill="{T["code_on"]}"/><rect x="{ex}" y="{ly-44}" width="8" height="62" fill="{T["yellow"]}"/>')
    text(ex + 64, ly, str(i + 1), 34, 400, T["code_dim"], "end", MONO)
    xx = ex + 100
    for s, role in toks:
        text(xx, ly, s, 34, 700 if role in ("kw", "deco") else 400, col[role], font=MONO, extra='xml:space="preserve"')
        xx += len(s) * 20.4
# console
cx0, cy0 = 1020, y
add(f'<path d="{rr(cx0, cy0 + DEPTH, 820, 250, 16)}" fill="{T["light_side"]}"/><path d="{rr(cx0, cy0, 820, 250, 16)}" fill="{T["code_bg"]}"/>')
text(cx0 + 28, cy0 + 50, "console", 22, 400, T["code_dim"], font=MONO)
for i, (s, c, wgt) in enumerate([('>>> greet("Ana")', T["code_ink"], 700), ("calling greet", T["code_dim"], 400),
                                  ("took 0.002 ms", T["code_dim"], 400), ("Hello, Ana!", T["code_ink"], 400)]):
    text(cx0 + 28, cy0 + 104 + i * 42, s, 32 if i == 0 else 30, wgt, c, font=MONO, extra='xml:space="preserve"')
add(f'<rect x="{cx0+28+17*19}" y="{cy0+78}" width="16" height="34" fill="{T["code_ink"]}"/>')
# card + chip
kx, ky = 1020, y + 290
add(f'<path d="{rr(kx, ky + DEPTH, 470, 130, 12)}" fill="{T["side_white"]}" stroke="{T["ink"]}" stroke-width="{OW}"/>')
add(f'<path d="{rr(kx, ky, 470, 130, 12)}" fill="{T["panel"]}" stroke="{T["ink"]}" stroke-width="{OW}"/>')
text(kx + 24, ky + 54, "def add(a, b):", 30, 700, font=MONO, extra='xml:space="preserve"')
text(kx + 24, ky + 100, "    return a + b", 30, 400, T["body"], font=MONO, extra='xml:space="preserve"')
add(f'<path d="{rr(1530, ky + 34, 160, 60, 30)}" fill="{T["ink"]}"/>')
text(1610, ky + 75, "@log", 32, 700, "#ffffff", "middle", MONO)
text(1712, ky + 74, "chip", 22, 400, T["muted"])
y += 480

# F timeline
section("F", "Timeline", "one story per picture: a worker stops, a new worker replays the history and carries on")
lx, lw = 300, 860
t2x = lambda t: lx + t * (lw / 10)
add(f'<path d="M{lx},{y+16}H{lx+lw}" stroke="{T["ink"]}" stroke-width="2"/>')
for t in range(11):
    add(f'<path d="M{t2x(t)},{y+10}V{y+22}" stroke="{T["ink"]}" stroke-width="2"/>')
    text(t2x(t), y + 4, f"{t}s", 20, 400, T["muted"], "middle", MONO)
LH = 96
lanes = [("Workflow", y + 46), ("Worker A", y + 46 + LH + 16), ("Worker B", y + 46 + 2 * (LH + 16))]
for n, ly in lanes:
    add(f'<path d="{rr(80, ly, lx + lw + 20 - 80, LH, 10)}" fill="{T["panel"]}" stroke="{T["line2"]}" stroke-width="2"/>')
    text(100, ly + 58, n, 28, 700)
def bar(t0, t1, ly, label, kind):
    x0, x1 = t2x(t0), t2x(t1)
    if kind == "ghost":
        add(f'<path d="{rr(x0, ly + 20, x1 - x0, 56, 8)}" fill="{T["ghost_top"]}" stroke="{T["ghost_line"]}" stroke-width="2.5" stroke-dasharray="8 6"/>')
        text((x0 + x1) / 2, ly + 58, label, 28, 700, T["ghost_ink"], "middle")
        return
    solid(rr(x0, ly + 20, x1 - x0, 56, 8), T["panel"], T["side_white"], T["ink"], 2.5)
    text((x0 + x1) / 2, ly + 58, label, 28, 700, anchor="middle")
    if kind == "ok":
        bx, by = x1 - 4, ly + 20
        add(f'<circle cx="{bx}" cy="{by}" r="15" fill="{T["ok"]}"/><path d="M{bx-7},{by}l4.5,5.5l10,-11" fill="none" stroke="#fff" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>')
wf, wa, wb = lanes[0][1], lanes[1][1], lanes[2][1]
bar(0.6, 2.6, wa, "charge", "ok")
bar(2.9, 4.6, wa, "email", "cut")
# the stop: the email bar ends in a red cut, the lane goes grey after it
xs = t2x(4.6)
add(f'<rect x="{xs+6}" y="{wa+3}" width="{lx+lw+20-xs-9}" height="{LH-6}" fill="{T["ghost_top"]}" opacity=".7"/>')
add(f'<path d="M{xs},{wa+14}l-10,16l14,8l-12,18l12,8l-8,16" fill="none" stroke="{T["fail"]}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>')
text(xs + 26, wa + 58, "stops", 28, 700, T["fail"])
bar(6.4, 7.9, wb, "replay", "ghost")
bar(8.1, 9.9, wb, "email", "ok")
# the workflow lane: the history grows, a dot per event
add(f'<path d="M{t2x(0.1)},{wf+34}H{t2x(10)}" stroke="{T["ink"]}" stroke-width="3"/>')
for t in (0.1, 0.5, 2.6, 2.9, 9.9):
    add(f'<circle cx="{t2x(t)}" cy="{wf+34}" r="8" fill="{T["ink"]}"/>')
add(f'<path d="M{t2x(6.5)},{wf+42}V{wb+16}" fill="none" stroke="{T["ink"]}" stroke-width="3" stroke-dasharray="9 6"/>')
arrowhead(t2x(6.5), wb + 18, 90, T["ink"])
text(t2x(6.5) - 18, wf + 78, "Worker B reads the history", 28, 700, anchor="end")
# history log
hx, hy, hw = 1220, y + 46, 620
add(f'<path d="{rr(hx, hy + DEPTH, hw, 320, 12)}" fill="{T["side_white"]}" stroke="{T["ink"]}" stroke-width="{OW}"/>')
add(f'<path d="{rr(hx, hy, hw, 320, 12)}" fill="{T["panel"]}" stroke="{T["ink"]}" stroke-width="{OW}"/>')
text(hx + 24, hy + 44, "history", 28, 700)
glyph("message-list", hx + hw - 34, hy + 34, 30)
hist = ["WorkflowExecutionStarted", "ActivityTaskScheduled", "ActivityTaskCompleted", "ActivityTaskScheduled", "ActivityTaskCompleted"]
what = ["", "charge", "charge", "email", "email"]
for i, h in enumerate(hist):
    ry = hy + 66 + i * 48
    if i == len(hist) - 1:
        add(f'<rect x="{hx+3}" y="{ry}" width="{hw-6}" height="46" fill="{T["ytint"]}"/><rect x="{hx+3}" y="{ry}" width="6" height="46" fill="{T["yellow"]}"/>')
    text(hx + 46, ry + 33, str(i + 1), 28, 400, T["muted"], "end", MONO)
    text(hx + 62, ry + 33, h, 28, 700 if i == len(hist) - 1 else 400, font=MONO)
    if what[i]:
        text(hx + hw - 20, ry + 33, what[i], 28, 400, T["muted"], "end")
text(hx, hy + 360, "Event names as Temporal writes them; the list is shortened.", 20, 400, T["muted"])
# second row: parts for other pictures
ry0 = y + 46 + 3 * (LH + 16) + 70
tx, tyy = 160, ry0 + 50
add(f'<circle cx="{tx}" cy="{tyy}" r="46" fill="{T["panel"]}" stroke="{T["line2"]}" stroke-width="10"/>')
import math
ang = math.radians(-90 + 270)
add(f'<path d="M{tx},{tyy-46}A46,46 0 1 1 {tx+46*math.cos(ang):.1f},{tyy+46*math.sin(ang):.1f}" fill="none" stroke="{T["ink"]}" stroke-width="10" stroke-linecap="round"/>')
text(tx, tyy + 10, "2s", 28, 700, anchor="middle", font=MONO)
text(tx + 70, tyy + 10, "timer", 28, 700)
bx0 = 520
text(bx0, tyy - 30, "retry with backoff (its own picture)", 28, 700)
xs_ = [bx0, bx0 + 70, bx0 + 210, bx0 + 490]
for i, xx in enumerate(xs_):
    add(f'<circle cx="{xx+14}" cy="{tyy+20}" r="14" fill="{T["fail"] if i < 3 else T["ok"]}"/>')
for a_, b_, lab in [(xs_[0], xs_[1], "1s"), (xs_[1], xs_[2], "2s"), (xs_[2], xs_[3], "4s")]:
    add(f'<path d="M{a_+34},{tyy+20}H{b_-6}" stroke="{T["muted"]}" stroke-width="2.5" stroke-dasharray="2 7" stroke-linecap="round"/>')
    text((a_ + b_) / 2 + 14, tyy + 66, lab, 28, 700, T["muted"], "middle", MONO)
y = ry0 + 170

# G screens
section("G", "Screens", "plain phone and browser frames for user journeys; no real product drawn")
def phone(px, py, title, rows, btn, tap=False, state=None):
    solid(rr(px, py, 250, 470, 34), T["panel"], T["side_white"])
    add(f'<rect x="{px+95}" y="{py+16}" width="60" height="10" rx="5" fill="{T["ink"]}"/>')
    text(px + 26, py + 82, title, 28, 700)
    for i, wdt in enumerate(rows):
        add(f'<rect x="{px+26}" y="{py+110+i*44}" width="{wdt}" height="22" rx="6" fill="{T["line"]}"/>')
    if btn:
        add(f'<path d="{rr(px+26, py+380, 198, 56, 12)}" fill="{T["yellow"]}" stroke="{T["ink"]}" stroke-width="2.5"/>')
        text(px + 46, py + 416, btn, 22, 700)
    if tap:
        for r_, o in ((14, 1), (22, .45)):
            add(f'<circle cx="{px+200}" cy="{py+408}" r="{r_}" fill="none" stroke="{T["ink"]}" stroke-width="3" opacity="{o}"/>')
        add(f'<circle cx="{px+200}" cy="{py+408}" r="7" fill="{T["ink"]}"/>')
    if state == "loading":
        add(f'<path d="M{px+125},{py+250}m-30,0a30,30 0 1 1 30,30" fill="none" stroke="{T["ink"]}" stroke-width="6" stroke-linecap="round"/>')
    if state == "done":
        add(f'<circle cx="{px+125}" cy="{py+260}" r="34" fill="{T["ok"]}"/><path d="M{px+109},{py+260}l11,12l22,-24" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>')
phone(80, y, "Book a room", [198, 160, 180], "Ask", tap=True)
text(205, y + 512, "screen + tap", 22, 700, T["muted"], "middle")
text(80, y + 548, "A screen is a mobile-app or browser part seen up close: the camera zooms into the device, and the screen takes over the frame.", 20, 400, T["muted"])
phone(380, y, "Thinking", [], None, state="loading")
text(505, y + 512, "loading", 22, 700, T["muted"], "middle")
phone(680, y, "Booked", [150, 198], None, state="done")
text(805, y + 512, "done", 22, 700, T["muted"], "middle")
bx, by = 1000, y
solid(rr(bx, by, 840, 470, 14), T["panel"], T["side_white"])
add(f'<path d="M{bx+14},{by}H{bx+826}A14,14 0 0 1 {bx+840},{by+14}V{by+56}H{bx}V{by+14}A14,14 0 0 1 {bx+14},{by}Z" fill="{T["light_top"]}" stroke="{T["ink"]}" stroke-width="{OW}"/>')
for i in range(3):
    add(f'<circle cx="{bx+30+i*24}" cy="{by+28}" r="7" fill="{T["line2"]}"/>')
add(f'<path d="{rr(bx+120, by+12, 600, 32, 16)}" fill="{T["panel"]}" stroke="{T["line2"]}" stroke-width="2"/>')
text(bx + 140, by + 36, "rooms / booking", 20, 400, T["muted"], font=MONO)
text(bx + 40, by + 112, "Meeting rooms", 30, 700)
for i in range(3):
    ry = by + 140 + i * 90
    add(f'<path d="{rr(bx+40, ry, 760, 72, 10)}" fill="{T["canvas"] if i != 1 else T["ytint"]}" stroke="{T["line2"] if i != 1 else T["ink"]}" stroke-width="2"/>')
    add(f'<rect x="{bx+60}" y="{ry+24}" width="{[220, 260, 180][i]}" height="22" rx="6" fill="{T["line"] if i != 1 else T["yedge"]}"/>')
text(bx + 420, by + 512, "browser frame, one row active", 22, 700, T["muted"], "middle")
y += 600

# H a composed frame
section("H", "One frame, put together", "an agent flow at 1920 x 1080, shown at 80 per cent; caption band at the foot")
fx, fy, fs = 80 + (W - 160 - 1536) / 2, y, 0.8
add(f'<g transform="translate({fx},{fy}) scale({fs})">')
add(f'<rect x="0" y="0" width="1920" height="1080" fill="{T["canvas"]}" stroke="{T["line2"]}" stroke-width="2"/>')
# boundary
add(f'<path d="{rr(560, 120, 1300, 720, 22)}" fill="rgba(0,0,0,.025)" stroke="{T["ink"]}" stroke-width="2.5" stroke-dasharray="10 7"/>')
add(f'<path d="{rr(560, 86, 210, 44, 8)}" fill="{T["panel"]}" stroke="{T["ink"]}" stroke-width="2"/>')
text(584, 118, "our system", 28, 700)
# parts
part("mobile-app", 260, 440, "idle", "phone")
text(260, 618, "the user asks", 28, 400, T["muted"], "middle")
part("agent", 840, 440, "active", "agent")
part("language-model", 840, 196, "dim", "language model", fill="white")
part("tool", 1460, 290, "ok", "search rooms")
part("tool", 1460, 620, "error", "book room")
# lines
line("call-and-reply", [(336, 440), (735, 440)])
line("external-call", [(840, 380), (840, 308)], T["ghost_line"])
line("call-and-reply", [(945, 420), (1180, 420), (1180, 290), (1355, 290)])
line("call-and-reply", [(945, 470), (1180, 470), (1180, 620), (1355, 620)])
packet("request", 450, 440, "\"3 pm?\"")
packet("response", 1270, 290)
packet("failure", 1270, 620, "timeout")
# note on a part
add(f'<path d="{rr(1590, 566, 250, 104, 10)}" fill="{T["panel"]}" stroke="{T["ink"]}" stroke-width="2"/>')
text(1610, 606, "try 2 of 3", 28, 700)
text(1610, 646, "waits 1s first", 28, 400, T["body"])
add(f'<path d="M1590,622H1557" stroke="{T["ink"]}" stroke-width="2"/>')
# caption band
add(f'<rect x="0" y="900" width="1920" height="180" fill="{T["panel"]}"/><rect x="0" y="900" width="1920" height="3" fill="{T["ink"]}"/>')
text(120, 1004, "Booking the room times out, so the agent waits and tries again.", 40, 700)
add('</g>')
y += 1080 * fs + 60
add(f'<text x="80" y="{y}" font-family="{SANS}" font-size="20" fill="{T["muted"]}">Every part on this sheet comes from lesson-kit/components.json and its glyphs. Code, timeline and screen parts (E, F, G) are proposed additions to that file.</text>')
H = int(y + 60)

def glyph_body(v):
    v = re.sub(r'class="[a-z]+-gf"', 'fill="currentColor" stroke="none"', v)
    v = re.sub(r'class="[a-z]+-gd"', 'stroke-dasharray="2.5 2"', v)
    return v
defs = "".join(f'<g id="g-{k}" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round">{glyph_body(v)}</g>'
               for k, v in sorted(glyphs.items()))
css = """
@font-face{font-family:"Instrument Sans";src:url("../lesson-kit/fonts/InstrumentSans-Regular.ttf");font-weight:400}
@font-face{font-family:"Instrument Sans";src:url("../lesson-kit/fonts/InstrumentSans-Bold.ttf");font-weight:700}
@font-face{font-family:"JetBrains Mono";src:url("../lesson-kit/fonts/JetBrainsMono-Regular.ttf");font-weight:400}
@font-face{font-family:"JetBrains Mono";src:url("../lesson-kit/fonts/JetBrainsMono-Bold.ttf");font-weight:700}
html,body{margin:0;background:#efefec}
svg{display:block}
defs g *{fill:none;stroke:currentColor;stroke-linecap:round;stroke-linejoin:round;vector-effect:none}
defs g .lk-gf,defs g .pl-gf,defs g [class$="-gf"]{fill:currentColor;stroke:none}
defs g .lk-gd,defs g [class$="-gd"]{stroke-dasharray:2.5 2}
"""
html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Flat 2D kit - reference sheet</title>
<!-- Generated for plan/15. Draws lesson-kit parts in a flat view. Offline: fonts are local files. -->
<style>{css}</style></head><body>
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>{defs}</defs>
<rect width="{W}" height="{H}" fill="{T['page']}"/>
{''.join(out)}
</svg></body></html>"""
(ROOT / "plan/15-reference-sheet.html").write_text(html, encoding="utf-8")
print("height", H, "glyphs", len(glyphs))
