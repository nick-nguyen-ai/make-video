// Line rules of the look.py audit (plan note 13, part A), measured on the path the engine draws:
//
//   node line_checks.mjs <lesson page folder>
//
// It loads the page's own engine (engine/shapes.js, kit.js, layout.js) and lesson.js, as build.py
// --check-only does, and asks the engine's Layout for every path: layout.hop(from, to) is the stretch
// the page draws a link along and a packet travels along, edge to edge, around its corner, following
// the link's "bend" (x, y or none) or the engine's own choice. No geometry is guessed here.
//
// 1. A line clears every part and every name tag it does not connect. For every step, every link whose
//    two ends are on screen, and every packet's path, must not run through another part on screen
//    (more than PART_RUN px of the path inside the part's outline: the depth the engine's own "passes
//    through" warning means) nor through any name tag on screen (more than TOL px inside the tag's box
//    grown by CLEAR, the room the engine keeps between any text and a line). That includes the tags of
//    the line's own two parts: the path is cut at each part's outline, and a tag stands outside it, so
//    a line can cross its own end's name.
// 2. A packet label fits its line: the label's tag (as wide as the engine draws it) is not longer than
//    the path it labels. ADVISORY only: the engine places a label beside its line, so a longer label can
//    still read, and pages with one have passed the visual check. It is printed, and never fails.
// 3. Parts stand clear of each other (plan note 13, 1.0.6). In every step, no two parts on screen have
//    outlines that overlap more than TOL px (the engine's separating-axis depth), and no part drawn in
//    front covers another part's name tag. The engine's own audit checks only names on a part, notes and
//    lines; when a cast part moved in the pilot (2026-12-07) the gate stood on the checker (6.7 px) and
//    only the visual checker saw it, a round later. Every finished lesson measured 0 px.
//
// Prints one JSON object: {"lines": n, "labels": n, "parts": n, "problems": [{"steps": [..], "message": ".."}],
// "advisories": [same shape],
// "error": null}. The same problem in several steps is one entry with every step.
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const PART_RUN = 4;     // px of a path inside a part before it "runs through" it (layout.js: depth > 4)
const TOL = 1.5;        // layout.js TOL: shallower than this is touching, not overlapping
const CLEAR = 4;        // layout.js CLEAR: the room text keeps from a line
const STEP_PX = 0.5;    // the path is measured every half pixel

const out = { lines: 0, labels: 0, parts: 0, problems: [], advisories: [], error: null };
try {
  const page = process.argv[2];
  global.window = { matchMedia: () => ({ matches: false }) };
  for (const f of ['shapes.js', 'kit.js', 'layout.js']) {
    const p = join(page, 'engine', f);
    if (f !== 'kit.js' || existsSync(p)) new Function('window', 'document', readFileSync(p, 'utf8'))(window, {});
  }
  new Function('window', readFileSync(join(page, 'lesson.js'), 'utf8'))(window);
  const NS = window.Lessons, L = window.LESSON;
  const layout = NS.Layout.create(L, NS.Layout.metrics(undefined, L));
  const M = layout.M;
  const nodes = layout.nodes;

  // a convex polygon (the engine's outlines are convex pieces) holds a point
  const inside = (poly, [x, y]) => {
    let sign = 0;
    for (let i = 0; i < poly.length; i++) {
      const p = poly[i], q = poly[(i + 1) % poly.length];
      const c = (q[0] - p[0]) * (y - p[1]) - (q[1] - p[1]) * (x - p[0]);
      if (c === 0) continue;
      if (sign && Math.sign(c) !== sign) return false;
      sign = Math.sign(c);
    }
    return true;
  };
  const inRect = (r, [x, y]) => x > r.x && x < r.x + r.w && y > r.y && y < r.y + r.h;
  // how many px of a path lie where `hit` says
  const runIn = (pts, hit) => {
    let run = 0;
    for (let i = 1; i < pts.length; i++) {
      const a = pts[i - 1], b = pts[i], len = Math.hypot(b[0] - a[0], b[1] - a[1]);
      for (let d = STEP_PX / 2; d < len; d += STEP_PX) {
        const t = d / len;
        if (hit([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t])) run += STEP_PX;
      }
    }
    return run;
  };
  const tagRect = (n, state) => {
    const r = layout.nameTag ? layout.nameTag(n, state).rect : n.name.rect;
    return { x: r.x - CLEAR, y: r.y - CLEAR, w: r.w + 2 * CLEAR, h: r.h + 2 * CLEAR };
  };

  const found = new Map();   // message -> steps
  const noted = new Map();   // message -> steps, advisory only
  const add = (to, step, message) => { if (!to.has(message)) to.set(message, []); to.get(message).push(step); };
  const say = (step, message) => add(found, step, message);
  const lineKeys = new Set(), labelKeys = new Set(), partKeys = new Set();
  const deepest = (as, bs) => {
    let d = 0;
    for (const a of as) for (const b of bs) d = Math.max(d, NS.Layout.depth(a, b));
    return d;
  };
  NS.foldStates(L.steps || []).forEach((state, i) => {
    const step = i + 1;
    // 3. parts stand clear of each other and of each other's name tags
    const vis = [...state.visible].map((id) => nodes[id]).filter(Boolean);
    vis.forEach((n) => partKeys.add(n.id));
    for (let a = 0; a < vis.length; a++) {
      for (let b = a + 1; b < vis.length; b++) {
        const d = deepest(vis[a].sil, vis[b].sil);
        if (d > TOL) {
          say(step, `the parts "${vis[a].label}" and "${vis[b].label}" stand on each other (${d.toFixed(1)} px); ` +
            'move one of them a grid step away (in cast.json for a cast part, then teach.py cast and the stale checks)');
        }
      }
    }
    const order = NS.paintOrder(vis);
    for (const n of vis) {
      if (!n.name || n.name.mode !== 'chip') continue;
      const tag = NS.Layout.rectPoly(layout.nameTag ? layout.nameTag(n, state).rect : n.name.rect);
      for (const o of order.slice(order.indexOf(n) + 1)) {
        const d = deepest([tag], o.sil);
        if (d > TOL) {
          say(step, `the part "${o.label}" covers the name tag of "${n.label}" (${d.toFixed(1)} px); move one of them`);
        }
      }
    }
    const paths = new Map();   // pair -> {from, to, what}
    for (const l of L.links || []) {
      if (state.visible.has(l.from) && state.visible.has(l.to) && nodes[l.from] && nodes[l.to]) {
        paths.set([l.from, l.to].sort().join('|'), { from: l.from, to: l.to, what: 'the line' });
      }
    }
    for (const f of state.flows || []) {
      if (!f.from || !f.to || !nodes[f.from] || !nodes[f.to]) continue;
      const key = [f.from, f.to].sort().join('|');
      if (!paths.has(key)) paths.set(key, { from: f.from, to: f.to, what: 'the packet path' });
    }
    for (const [key, p] of paths) {
      lineKeys.add(key);
      const pts = layout.hop(p.from, p.to).pts;
      const ends = new Set([p.from, p.to]);
      for (const id of state.visible) {
        const o = nodes[id];
        if (!o) continue;
        const through = ends.has(id) ? 0 : runIn(pts, (pt) => o.sil.some((s) => inside(s, pt)));
        if (through > PART_RUN) {
          say(step, `${p.what} ${p.from} - ${p.to} runs through the part "${o.label}" (${Math.round(through)} px); ` +
            `move one of them, or give the link a bend ("bend": "x" or "y" in the scene plan connection)`);
        }
        if (o.name && o.name.mode === 'chip') {
          const r = tagRect(o, state);
          const over = runIn(pts, (pt) => inRect(r, pt));
          if (over > TOL) {
            say(step, `${p.what} ${p.from} - ${p.to} runs through the name tag of "${o.label}" (${Math.round(over)} px ` +
              `within ${CLEAR} px of the tag); move the part, or the line, so the tag stands clear`);
          }
        }
      }
    }
    for (const f of state.flows || []) {
      if (!f.label || !f.from || !f.to || !nodes[f.from] || !nodes[f.to]) continue;
      labelKeys.add(`${f.from}>${f.to}|${f.label}`);
      const w = M.text(f.label) + 2 * M.chipPad + M.pillDot;
      const len = layout.hop(f.from, f.to).len;
      if (!Number.isFinite(w) || !Number.isFinite(len)) {
        throw new Error(`cannot measure the label "${f.label}" (${f.from} -> ${f.to}) with this page's engine; ` +
          'refresh it: new_lesson.py <page> --force');
      }
      if (w > len) {
        add(noted, step, `the label "${f.label}" (${f.from} -> ${f.to}) is ${Math.round(w)} px wide and its line ` +
          `${Math.round(len)} px long; look at it in the picture, and if it crowds a part or a tag shorten the ` +
          'label or stand the parts further apart');
      }
    }
  });
  out.lines = lineKeys.size;
  out.labels = labelKeys.size;
  out.parts = partKeys.size;
  out.problems = [...found].map(([message, steps]) => ({ steps, message }));
  out.advisories = [...noted].map(([message, steps]) => ({ steps, message }));
} catch (e) {
  out.error = `${e.name}: ${e.message}`;
}
process.stdout.write(JSON.stringify(out) + '\n');
