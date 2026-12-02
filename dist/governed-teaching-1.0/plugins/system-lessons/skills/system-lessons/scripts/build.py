#!/usr/bin/env python3
"""Bundle a lesson folder into one self-contained HTML file.

    python build.py <lesson-dir> [-o out.html] [--fragment]

Inlines styles.css and every local <script src>, and the optional voice (voice/voice.json and its
sound files, as data: URIs; without it the voice tag is dropped). The result opens from disk,
can be attached to a chat message or wiki page, and can be published as an
artifact. --fragment drops the <!doctype>/<html>/<head>/<body> wrapper, which
is what the claude.ai Artifact publisher expects.
It also checks lesson.js for the mistakes that most often break a lesson, audits
every step for overlapping text (names, notes, leaders and packet labels against nodes and each
other), and fails when the page would reach the network: a built lesson names no http(s) address
but the XML namespaces.
"""
import argparse
import base64
import json
import re
import subprocess
import shutil
import sys
from pathlib import Path


def inline(lesson_dir: Path, fragment: bool) -> str:
    html = (lesson_dir / "index.html").read_text(encoding="utf-8")

    def css(m: re.Match) -> str:
        return "<style>\n" + (lesson_dir / m.group(1)).read_text(encoding="utf-8") + "\n</style>"

    def js(m: re.Match) -> str:
        code = (lesson_dir / m.group(1)).read_text(encoding="utf-8")
        return "<script>\n" + code.replace("</script", "<\\/script") + "\n</script>"

    theme = lesson_theme(lesson_dir)
    # the kit's stylesheet carries its fonts (about half a megabyte): only a kit lesson takes it
    if theme != "kit":
        html = re.sub(r'\s*<link rel="stylesheet" href="kit\.css">', "", html)
        html = re.sub(r'\s*<script src="engine/kit\.js"></script>', "", html)
    elif not (lesson_dir / "kit.css").exists():
        raise SystemExit("this kit lesson has no kit.css: run scripts/import_kit.py, then new_lesson.py <lesson> --force")

    # the voice (optional): voice/voice.json and its sound files, inlined as data: URIs; without it
    # the page has no voice and no Voice button, as before
    voice = voice_script(lesson_dir)
    html = re.sub(r'\s*<script src="voice/voice\.js"></script>', lambda m: "\n" + voice if voice else "", html)

    html = re.sub(r'<link rel="stylesheet" href="(?!https?:)([^"]+)">', css, html)
    html = re.sub(r'<script src="(?!https?:)([^"]+)"></script>', js, html)

    title = lesson_title(lesson_dir)
    if title:
        html = re.sub(r"<title>.*?</title>", f"<title>{title}</title>", html, count=1)

    if fragment:
        html = re.sub(r"<!doctype html>\s*", "", html, flags=re.I)
        html = re.sub(r"</?(html|head|body)\b[^>]*>\s*", "", html)
        html = re.sub(r'<meta (charset|name="viewport")[^>]*>\s*', "", html)
    return html


AUDIO_TYPES = {".mp3": "audio/mpeg", ".m4a": "audio/mp4", ".ogg": "audio/ogg", ".wav": "audio/wav"}


def voice_script(lesson_dir: Path) -> str:
    """The lesson's voice as one inline script: voice/voice.json with every step's sound file as a
    data: URI, so the built page (and a --fragment) plays it offline. "" when the lesson has no voice.
    voice/voice.json: {"steps": [{"step": 1, "file": "voice/step-01.mp3", "text": ..., "duration": ...}]};
    file is relative to the lesson folder. voice/voice.js holds the same for the page opened from disk."""
    path = lesson_dir / "voice" / "voice.json"
    if not path.exists():
        return ""
    data = json.loads(path.read_text(encoding="utf-8"))
    steps = []
    for s in data.get("steps", []):
        f = (lesson_dir / s["file"]).resolve()
        kind = AUDIO_TYPES.get(f.suffix.lower())
        if not f.is_file() or not kind:
            raise SystemExit(f"voice: step {s.get('step')}: {s['file']} is missing or not a sound file ({', '.join(AUDIO_TYPES)})")
        uri = f"data:{kind};base64," + base64.b64encode(f.read_bytes()).decode("ascii")
        entry = {"step": s["step"], "duration": s.get("duration"), "src": uri}
        if s.get("sentences"):   # when each sentence starts and ends: the step's beats follow them
            entry["sentences"] = [{k: x[k] for k in ("part", "n", "start", "end") if k in x} for x in s["sentences"]]
        steps.append(entry)
    return "<script>\nwindow.LESSON_VOICE = " + json.dumps({"steps": steps}) + ";\n</script>"


def lesson_theme(lesson_dir: Path) -> str | None:
    m = re.search(r"\btheme:\s*['\"](\w+)['\"]", (lesson_dir / "lesson.js").read_text(encoding="utf-8"))
    return m.group(1) if m else None


def lesson_title(lesson_dir: Path) -> str | None:
    src = (lesson_dir / "lesson.js").read_text(encoding="utf-8")
    m = re.search(r"\btitle:\s*(['\"`])(.*?)\1", src)
    return m.group(2) if m else None


CHECK_JS = r"""
const fs = require('fs');
global.window = { matchMedia: () => ({ matches: false }) };
const src = fs.readFileSync(process.argv[1], 'utf8');
// Load the engine's pure parts (shapes and layout) without a DOM.
for (const f of ['shapes.js', 'kit.js', 'layout.js']) if (f !== 'kit.js' || fs.existsSync(process.argv[2] + '/' + f)) new Function('window', 'document', fs.readFileSync(process.argv[2] + '/' + f, 'utf8'))(window, {});
new Function('window', src)(window);
const L = window.LESSON, errs = [];
if (!L) { console.log('lesson.js did not set window.LESSON'); process.exit(1); }
const ids = new Set(Object.keys(L.nodes || {}));
const KIT = L.theme === 'kit' ? window.Lessons.KIT : null;
// the kit parts that can show a count: a lane or tray base with a count in components.json
const counts = (n) => !!(KIT && n && KIT.components[n.kind] && KIT.components[n.kind].count);
const countable = () => Object.keys(KIT.components).filter((k) => KIT.components[k].count).join(', ');
const whole = (v, min) => Number.isInteger(v) && v >= min;
if (L.theme === 'kit' && !KIT) { console.log('theme kit, but the lesson has no engine/kit.js: run scripts/import_kit.py, then new_lesson.py <lesson> --force'); process.exit(1); }
// a kit lesson uses kit component ids only; the classic looks use the classic kinds only
window.Lessons.useLook(L);
const kinds = new Set(Object.keys(window.Lessons.KINDS));
for (const [id, n] of Object.entries(L.nodes || {})) {
  if (!kinds.has(n.kind)) errs.push(`node ${id}: unknown kind "${n.kind}" (use ${[...kinds].join(', ')})`);
  if (!n.label) errs.push(`node ${id}: missing label`);
  if (typeof n.x !== 'number' || typeof n.y !== 'number') errs.push(`node ${id}: x and y must be numbers`);
  if (n.labelAt != null && !['face', 'above', 'below', 'left', 'right'].includes(n.labelAt)) errs.push(`node ${id}: labelAt "${n.labelAt}" is not one of face, above, below, left, right`);
  const icons = Object.keys(window.Lessons.ICONS).concat('none');
  if (n.icon != null && !icons.includes(n.icon)) errs.push(`node ${id}: icon "${n.icon}" is not one of ${icons.join(', ')}`);
  if (n.color != null && !window.Lessons.COLORS.includes(n.color)) errs.push(`node ${id}: color "${n.color}" is not one of ${window.Lessons.COLORS.join(', ')}`);
  if (n.kind === 'tray' && !counts(n)) {
    for (const k of ['cols', 'rows']) if (n[k] != null && !(Number.isInteger(n[k]) && n[k] >= 1 && n[k] <= 12)) errs.push(`node ${id}: ${k} must be a whole number from 1 to 12`);
    const room = (n.cols || 1) * (n.rows || 1);
    if (n.count != null && !(Number.isInteger(n.count) && n.count >= 0 && n.count <= room)) errs.push(`node ${id}: count must be a whole number from 0 to ${room} (cols x rows)`);
  } else if (KIT && (n.count != null || n.of != null)) {
    // a kit part counts only on a lane or a tray base (the kit's count variant)
    if (!counts(n)) errs.push(`node ${id}: a part of kind ${n.kind} cannot show a count; only kit lanes and trays count (${countable()})`);
    if (n.count != null && !whole(n.count, 0)) errs.push(`node ${id}: count must be a whole number, 0 or more`);
    if (n.of != null && !whole(n.of, 1)) errs.push(`node ${id}: of must be a whole number, 1 or more`);
  }
}
if (L.theme != null && !['paper', 'coral', 'player', 'kit'].includes(L.theme)) errs.push(`theme "${L.theme}" is not one of paper, coral, player, kit`);
if (L.changes != null && typeof L.changes !== 'boolean') errs.push('changes must be true or false');
const codeLines = L.code ? (L.code.lines || []).length : 0;
if (L.code && !(Array.isArray(L.code.lines) && codeLines && L.code.lines.every((x) => typeof x === 'string'))) errs.push('code needs lines: a list of strings, one per line');
if (L.table && !(L.metrics || []).length) errs.push('table shows the metrics as rows, but the lesson declares no metrics');
for (const l of L.links || []) for (const k of ['from', 'to']) if (!ids.has(l[k])) errs.push(`link ${l.from}->${l.to}: unknown node "${l[k]}"`);
if (L.routing != null && !['grid', 'straight'].includes(L.routing)) errs.push(`routing "${L.routing}" is not one of grid, straight`);
const warns = [];
const oneOf = (v, list, what) => { if (v != null && !list.includes(v)) errs.push(`${what}: "${v}" is not one of ${list.join(', ')}`); };
const STEP_KEYS = ['title', 'short', 'tag', 'tone', 'add', 'remove', 'body', 'key', 'changed', 'status', 'metrics', 'queues', 'counts', 'of', 'notes', 'flows', 'code', 'row', 'tableNote', 'beats'];
const TONES = ['plain', 'accent', 'bad', 'ok', 'event', 'quiet'];
const words = (html) => String(html || '').replace(/<[^>]+>/g, ' ').split(/\s+/).filter(Boolean).length;
const metricIds = new Set((L.metrics || []).map((m) => m.id));
for (const l of (L.code && L.code.lines) || []) if (typeof l === 'string' && l.length > 38) warns.push(`code: the line "${l.trim().slice(0, 24)}..." is over 38 characters and will need sideways scrolling`);
for (const m of L.metrics || []) if (!L.table && (m.label || '').length > 17) warns.push(`metric "${m.id}": label "${m.label}" is over 17 characters and gets cut off on phones`);
for (const l of L.links || []) {
  oneOf(l.style, KIT ? Object.keys(KIT.connections) : ['sync', 'async', 'external', 'dead'], `link ${l.from}->${l.to} style`);
  if (KIT && l.style == null) errs.push(`link ${l.from}->${l.to}: a kit lesson names its connection (style: ${Object.keys(KIT.connections).join(', ')})`);
  oneOf(l.bend, ['x', 'y', 'none'], `link ${l.from}->${l.to} bend`);
  oneOf(l.arrows, ['both', 'end', 'none', 'open-end'], `link ${l.from}->${l.to} arrows`);
}
// the kit connection a packet between two nodes rides (either direction)
const connectionOf = (a, b) => {
  const l = (L.links || []).find((x) => (x.from === a && x.to === b) || (x.from === b && x.to === a));
  return KIT && l && KIT.connections[l.style] ? Object.assign({ id: l.style }, KIT.connections[l.style]) : null;
};
const shown = new Set();
let total = {}, used = {};
(L.steps || []).forEach((s, i) => {
  const at = `step ${i + 1}`;
  if (!s.title) errs.push(`${at}: missing title`);
  for (const k of Object.keys(s)) if (!STEP_KEYS.includes(k)) errs.push(`${at}: unknown field "${k}" (fields: ${STEP_KEYS.join(', ')})`);
  oneOf(s.tone, TONES, `${at} tone`);
  for (const id of s.add || []) { if (!ids.has(id)) errs.push(`${at}: add "${id}" is not a node`); shown.add(id); }
  for (const id of s.remove || []) shown.delete(id);
  for (const [id, v] of Object.entries(s.status || {})) {
    if (!shown.has(id)) errs.push(`${at}: status for "${id}", which is not on screen yet`);
    oneOf(v, ['active', 'ok', 'error', 'dim'], `${at} status of ${id}`);
  }
  for (const n of s.notes || []) {
    if (!shown.has(n.node)) errs.push(`${at}: note on "${n.node}", which is not on screen yet`);
    oneOf(n.side, ['right', 'left', 'above', 'below'], `${at} note side`);
    oneOf(n.tone, TONES, `${at} note tone`);
    const lines = String(n.text).split('\n');
    if (lines.length > 4 || lines.some((x) => x.length > 30)) warns.push(`${at}: note on "${n.node}" is long (keep to 4 lines of 30 characters)`);
  }
  for (const k of Object.keys(s.metrics || {})) if (!metricIds.has(k)) errs.push(`${at}: metric "${k}" is not declared in metrics`);
  for (const [id, v] of Object.entries(s.counts || {})) {
    const n = (L.nodes || {})[id];
    if (counts(n)) { if (!whole(v, 0)) errs.push(`${at}: counts for "${id}" must be a whole number, 0 or more`); }
    else if (KIT && n && n.kind !== 'tray') errs.push(`${at}: counts for "${id}" (kind ${n.kind}), which cannot show a count; only kit lanes and trays count (${countable()})`);
    else if (!n || n.kind !== 'tray') errs.push(`${at}: counts for "${id}", which is not a tray`);
    else if (!(Number.isInteger(v) && v >= 0 && v <= (n.cols || 1) * (n.rows || 1))) errs.push(`${at}: counts for "${id}" must be a whole number from 0 to ${(n.cols || 1) * (n.rows || 1)}`);
  }
  for (const [id, v] of Object.entries(s.of || {})) {
    const n = (L.nodes || {})[id];
    if (!counts(n)) errs.push(`${at}: of for "${id}"${n ? ' (kind ' + n.kind + ')' : ''}, which cannot show a count; ${KIT ? 'only kit lanes and trays count (' + countable() + ')' : 'of is for the kit look'}`);
    else if (v !== null && !whole(v, 1)) errs.push(`${at}: of for "${id}" must be a whole number, 1 or more (or null to drop the total)`);
  }
  // a count past its total cannot be drawn: the slots run out
  used = Object.assign({}, used, s.counts || {});
  total = Object.assign({}, total, s.of || {});
  for (const [id, n] of Object.entries(L.nodes || {})) {
    if (!counts(n)) continue;
    const c = used[id] != null ? used[id] : n.count, o = total[id] !== undefined ? total[id] : n.of;
    if (c != null && o != null && c > o) errs.push(`${at}: "${id}" counts ${c} of ${o}; the count cannot pass its total`);
  }
  if (s.code != null) {
    if (!L.code) errs.push(`${at}: code lights lines of the code panel, but the lesson has no code`);
    else if (!(Array.isArray(s.code) && s.code.every((x) => Number.isInteger(x) && x >= 1 && x <= codeLines))) errs.push(`${at}: code must be a list of line numbers from 1 to ${codeLines}`);
  }
  for (const r of [].concat(s.row || [])) {
    if (!L.table) errs.push(`${at}: row lights a row of the table, but the lesson has no table`);
    else if (!metricIds.has(r)) errs.push(`${at}: row "${r}" is not a metric`);
  }
  for (const f of s.flows || []) {
    for (const id of [f.from, f.to, f.burst].filter(Boolean)) if (!shown.has(id)) errs.push(`${at}: packet uses "${id}", which is not on screen yet`);
    if (f.at == null) errs.push(`${at}: a flow has no timing; wrap flows in seq(...)`);
    oneOf(f.kind, KIT ? ['req', 'res', 'event', 'error', 'batch'] : ['req', 'res', 'event', 'error', 'dead'], `${at} packet kind`);
    if (!f.burst && !(f.from && f.to)) errs.push(`${at}: a packet needs from and to, or burst`);
    // what a kit connection carries: nothing rides a dependency
    const c = f.from && f.to ? connectionOf(f.from, f.to) : null;
    if (c && !Array.isArray(c.carries)) errs.push(`${at}: engine/kit.js is older than this check (its connections do not say what they carry); refresh the engine: new_lesson.py <lesson> --force`);
    else if (c && !c.carries.length) errs.push(`${at}: a packet ${f.from} -> ${f.to} rides the ${c.id} line, which carries nothing (it shows that one part needs another; nothing is sent)`);
    else if (c && !c.carries.includes(f.kind || 'req')) warns.push(`${at}: a ${f.kind || 'req'} packet ${f.from} -> ${f.to} rides the ${c.id} line, which carries ${c.carries.join(', ')}`);
  }
  // a dependency whose needed part fails takes the part that needs it down too
  for (const l of L.links || []) {
    const c = KIT && KIT.connections[l.style];
    if (c && c.ticks && (s.status || {})[l.to] === 'error' && (s.status || {})[l.from] !== 'error') warns.push(`${at}: "${l.to}" fails and "${l.from}" depends on it; give "${l.from}" status error too`);
  }
  // beats: each holds back one thing of the step's own final picture until its sentence begins
  if (s.beats != null) {
    if (!Array.isArray(s.beats)) errs.push(`${at}: beats must be a list`);
    else {
      const said = window.Lessons.bodySentences(s.body).length, held = new Set();
      let last = 0;
      s.beats.forEach((b, k) => {
        const bat = `${at} beat ${k + 1}`;
        if (!Number.isInteger(b.sentence) || b.sentence < 1 || b.sentence > said) errs.push(`${bat}: sentence ${b.sentence} is not one of the card's ${said} body sentences`);
        else if (b.sentence < last) errs.push(`${bat}: beats are in the order of their sentences (sentence ${b.sentence} after ${last})`);
        else last = b.sentence;
        const st = (s.status || {})[b.node];
        const key = b.action + ':' + (b.action === 'note' ? b.note : b.action === 'send' ? b.flow : b.node);
        if (held.has(key)) errs.push(`${bat}: holds back the same thing as an earlier beat`);
        held.add(key);
        if (b.action === 'reveal') { if (!(s.add || []).includes(b.node)) errs.push(`${bat}: reveal "${b.node}", which the step does not add`); }
        else if (b.action === 'focus') { if (st !== 'active') errs.push(`${bat}: focus "${b.node}", whose status in the step is not active`); }
        else if (b.action === 'state') { if (!st && !Object.prototype.hasOwnProperty.call(s.counts || {}, b.node) && !Object.prototype.hasOwnProperty.call(s.of || {}, b.node)) errs.push(`${bat}: state "${b.node}", which the step gives no status, count or total`); }
        else if (b.action === 'note') { if (!(Number.isInteger(b.note) && b.note >= 0 && b.note < (s.notes || []).length)) errs.push(`${bat}: note ${b.note} is not one of the step's ${(s.notes || []).length} notes (counted from 0)`); }
        else if (b.action === 'send') { if (!(Number.isInteger(b.flow) && b.flow >= 0 && b.flow < (s.flows || []).length)) errs.push(`${bat}: packet ${b.flow} is not one of the step's ${(s.flows || []).length} packets (counted from 0)`); }
        else errs.push(`${bat}: action "${b.action}" is not one of reveal, focus, state, note, send`);
        for (const k2 of Object.keys(b)) if (!['sentence', 'action', 'node', 'note', 'flow'].includes(k2)) errs.push(`${bat}: unknown field "${k2}"`);
      });
    }
  }
  // a background paragraph (<p class="background">) is general knowledge beside the body, not part of it
  const bodyWords = words(String(s.body || '').replace(/<p\s+class="background"[^>]*>[\s\S]*?<\/p>/g, ' '));
  if (bodyWords > 90) warns.push(`${at}: body is ${bodyWords} words (aim for about 70; background paragraphs not counted)`);
  if ((s.short || '').length > 18) warns.push(`${at}: short "${s.short}" is over 18 characters`);
});
for (const l of L.learn || []) if (l.step < 1 || l.step > (L.steps || []).length) errs.push(`learn "${l.text}": step ${l.step} does not exist`);
// Overlap audit: the same placement code the page draws with, run on every step.
if (!errs.length) {
  for (const i of window.Lessons.Layout.audit(L)) (i.level === 'error' ? errs : warns).push(`${i.step ? 'step ' + i.step : 'layout'}: ${i.message}`);
}
if (warns.length) console.log(warns.map((w) => 'warning: ' + w).join('\n'));
if (errs.length) { console.log(errs.join('\n')); process.exit(1); }
console.log(`lesson OK: ${Object.keys(L.nodes).length} nodes, ${L.steps.length} steps, no overlaps${warns.length ? `, ${warns.length} warning(s)` : ''}`);
"""


# http(s) strings that are names, not addresses: nothing is ever fetched from them
NAMESPACES = {
    "http://www.w3.org/2000/svg", "http://www.w3.org/1999/xhtml", "http://www.w3.org/1999/xlink",
    "http://www.w3.org/2000/xmlns/", "http://www.w3.org/XML/1998/namespace", "http://www.w3.org/1998/Math/MathML",
}


def addresses(html: str) -> list[str]:
    """Every http(s) address in a built page, and protocol-relative ones (//host/...) where
    something would be loaded. A lesson must work offline: fonts are embedded (the kit) or fall
    back to the fonts of the machine, scripts and styles are inlined."""
    found = [u.rstrip(".,;") for u in re.findall(r"\bhttps?://[^\s\"'`)<>\\]+", html)]
    found = [u for u in found if u not in NAMESPACES]
    found += re.findall(r"(?:\b(?:src|href|srcset|poster|data)\s*=\s*[\"']?|url\(\s*[\"']?|@import\s+[\"'])//[a-z0-9.-]+\.[a-z]{2,}[^\s\"')]*", html, re.I)
    return sorted(set(found))


def offline(lesson_dir: Path) -> bool:
    found = addresses(inline(lesson_dir, False))
    for u in found:
        print(f"external address: {u}")
    if found:
        print(f"the built page would reach the network ({len(found)} address(es)); a lesson must work offline. "
              "If index.html still links Google Fonts, refresh the engine: new_lesson.py <lesson> --force")
    return not found


def check(lesson_dir: Path) -> bool:
    node = shutil.which("node")
    if not node:
        print("Node.js not found, so lesson.js could not be checked. Install Node.js, or use --no-check to build anyway.", file=sys.stderr)
        return False
    r = subprocess.run(
        [node, "-e", CHECK_JS, str(lesson_dir / "lesson.js"), str(lesson_dir / "engine")],
        capture_output=True, text=True,
    )
    out = (r.stdout + r.stderr).strip()
    print(out)
    # the address scan runs even when lesson.js has errors, so every check says whether the page is offline
    return offline(lesson_dir) & (r.returncode == 0)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("lesson_dir", type=Path)
    ap.add_argument("-o", "--out", type=Path)
    ap.add_argument("--fragment", action="store_true", help="omit the html/head/body wrapper (for artifact publishing)")
    ap.add_argument("--check-only", action="store_true")
    ap.add_argument("--no-check", action="store_true", help="build without checking lesson.js (when Node.js is unavailable)")
    args = ap.parse_args()

    d = args.lesson_dir.resolve()
    if not (d / "index.html").exists() or not (d / "lesson.js").exists():
        print(f"{d} needs index.html and lesson.js (create it with new_lesson.py)", file=sys.stderr)
        return 1
    if not args.no_check and not check(d):
        return 1
    if args.check_only:
        return 0
    out = (args.out or d / "dist" / f"{d.name}.html").resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(inline(d, args.fragment), encoding="utf-8")
    print(f"built {out} ({out.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
