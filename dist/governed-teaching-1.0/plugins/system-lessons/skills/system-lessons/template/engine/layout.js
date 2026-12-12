/*
 * Text placement, link routes and the overlap audit for system lessons. Pure geometry, no DOM:
 * the interactive page, the video renderer and the build check all call the same code,
 * so what the check passes is exactly what gets drawn.
 *
 * The rules (learned from lessons that never overlap):
 *   - a node's name is written ON the node when it fits (on the front of a block, along a queue's
 *     lane, slanted along the left face of a tray or cube); otherwise it becomes a tag in the
 *     first free spot beside the node;
 *   - a link follows the grid: straight when both ends share a grid line, one corner otherwise (in
 *     the flat view two corners, the turn half way, and links that leave one side of a part spread
 *     along that side);
 *   - a note sits beside its node, on the side the lesson names, or the first free side;
 *   - a packet travels along its link from the edge of one node to the edge of the next, never
 *     across a node, so it cannot run over a name; its label is a fixed tag beside that path;
 *   - no text may touch a node, another text, a link or a packet's path.
 *
 * Layout.create(lesson, metrics) -> layout;  layout.step(state) -> { notes, pills, issues }
 * Layout.audit(lesson, font)     -> [{ step, level, message }]  for every step of the lesson
 */
(function () {
  'use strict';
  const NS = window.Lessons;
  const { iso, PACKET_Z, ICON, SHADOW, line, normalizeNode, padPoly, foldStates, paintOrder } = NS;

  const TOL = 1.5;          // overlaps shallower than this (px) are treated as touching
  const CLEAR = 4;          // breathing room every note and label keeps from what is around it
  const SIDES = ['right', 'left', 'above', 'below'];
  const PILL_CLEAR = 12;    // flat view: px a label keeps from its own path (a film's failure packet is 9.75 across its radius)
  const REGION_PAD = 0.5;   // flat view: grid cells of room a region keeps round the parts it holds
  const PORT_STEP = 0.5;    // flat view: grid cells between links that leave one side of a part
  const CHIP_SIDES = ['above', 'below', 'right', 'left'];

  // Every size derives from the font size, so a renderer only chooses that. Text is measured by
  // its widest likely letters: the monospaced face of the paper look, or the sans of the coral look.
  function metrics(font, lesson) {
    font = font || 11;
    const theme = lesson && lesson.theme;
    // coral and player set labels in a sans face, paper in a monospaced one; both are measured by
    // their widest likely letters. The kit's bold Instrument Sans is measured letter by letter.
    const em = theme === 'coral' || theme === 'player' || theme === 'kit' ? 0.58 : 0.61;
    const text = theme === 'kit' ? (s) => kitWidth(s) * font * KIT_SLACK : (s) => String(s).length * font * em;
    // flat view: a note's spaces are widened by NOTE_SPACE em (kit.css, import_kit.py FLAT_ENGINE_CSS),
    // since the face's own 0.21 em space next to 0.6 em digits and signs reads as none ("0 1 2", "x % 2")
    const spaced = theme === 'kit' && lesson.view === 'flat';
    const noteText = spaced ? (s) => text(s) + (String(s).split(' ').length - 1) * NOTE_SPACE * font * KIT_SLACK : text;
    return {
      font, em, ch: font * em, text, noteText, line: font * 1.22, nameFont: font * 1.15,
      chipH: font + 10, chipPad: font * 0.85, pillDot: font * 1.15,
      noteLine: font * 1.4, notePadX: font, notePadY: font * 0.62,
      gap: font * 0.9,
      // the number chip in a kit name tag (.tag-n): JetBrains Mono, whose letters are 0.6 em wide
      numFont: font * 0.95, numCh: font * 0.95 * 0.6, numPad: font * 0.5, numGap: font * 0.55, numInset: font * 0.4, numH: font * 1.3,
    };
  }
  /*
   * Bold Instrument Sans (the kit look's names, notes and labels): the advance of each printable
   * ASCII letter from the space to "~", in hundredths of an em, measured in Chrome
   * (getComputedTextLength of the letter written ten times at 100 px). Any other letter counts as
   * 0.9 em, as wide as the widest the kit draws (an arrow is 0.87). A flat 0.58 em a letter left notes about a sixth wider than their text; summed
   * advances land within a few percent, and KIT_SLACK keeps a box from ever being too small.
   */
  const KIT_ADVANCE = [21,28,45,73,65,79,77,24,35,35,42,52,25,45,25,32,69,39,57,59,63,58,63,58,61,63,28,28,51,53,51,59,87,74,64,75,76,63,59,76,72,25,41,72,59,89,72,80,67,81,67,65,68,70,74,108,72,71,63,46,44,46,55,52,35,55,63,56,63,58,38,63,62,26,27,57,27,95,62,60,63,63,40,51,42,59,54,82,60,54,51,46,23,40,55];
  const KIT_SLACK = 1.04;
  const NOTE_SPACE = 0.12;   // em added to each space of a note in the flat view (word-spacing in kit.css)
  function kitWidth(s) {
    let w = 0;
    for (const ch of String(s)) { const c = ch.charCodeAt(0); w += c >= 32 && c < 127 ? KIT_ADVANCE[c - 32] : 90; }
    return w / 100;
  }

  /* ---------- geometry ---------- */

  const rectPoly = (r) => [[r.x, r.y], [r.x + r.w, r.y], [r.x + r.w, r.y + r.h], [r.x, r.y + r.h]];
  const grow = (r, m) => ({ x: r.x - m, y: r.y - m, w: r.w + 2 * m, h: r.h + 2 * m });
  // a circle as a regular 12-gon around it
  const circlePoly = ({ x, y, r }) => Array.from({ length: 12 }, (_, i) => [x + (r / Math.cos(Math.PI / 12)) * Math.cos((i * Math.PI) / 6), y + (r / Math.cos(Math.PI / 12)) * Math.sin((i * Math.PI) / 6)]);

  function bboxOf(polys) {
    let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    for (const p of polys) for (const [x, y] of p) { x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y); }
    return { x0, y0, x1, y1 };
  }

  // How deep two convex polygons overlap (separating-axis test); 0 when they do not.
  function depth(a, b) {
    let min = Infinity;
    for (const poly of [a, b]) {
      for (let i = 0; i < poly.length; i++) {
        const p = poly[i], q = poly[(i + 1) % poly.length];
        let nx = q[1] - p[1], ny = p[0] - q[0];
        const len = Math.hypot(nx, ny);
        if (!len) continue;
        nx /= len; ny /= len;
        let a0 = Infinity, a1 = -Infinity, b0 = Infinity, b1 = -Infinity;
        for (const [x, y] of a) { const d = x * nx + y * ny; a0 = Math.min(a0, d); a1 = Math.max(a1, d); }
        for (const [x, y] of b) { const d = x * nx + y * ny; b0 = Math.min(b0, d); b1 = Math.max(b1, d); }
        const o = Math.min(a1, b1) - Math.max(a0, b0);
        if (o <= 0) return 0;
        min = Math.min(min, o);
      }
    }
    return min;
  }

  function inside(poly, [x, y]) {
    let sign = 0;
    for (let i = 0; i < poly.length; i++) {
      const p = poly[i], q = poly[(i + 1) % poly.length];
      const c = (q[0] - p[0]) * (y - p[1]) - (q[1] - p[1]) * (x - p[0]);
      if (c === 0) continue;
      if (sign && Math.sign(c) !== sign) return false;
      sign = Math.sign(c);
    }
    return true;
  }

  // A thin quad along one straight stretch of a path.
  function pathPoly(p, q) {
    const len = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1;
    const ux = (q[0] - p[0]) / len, uy = (q[1] - p[1]) / len, w = 1.5;
    return [[p[0] - uy * w, p[1] + ux * w], [q[0] - uy * w, q[1] + ux * w], [q[0] + uy * w, q[1] - ux * w], [p[0] + uy * w, p[1] - ux * w]];
  }
  const stretches = (l) => l.slice(1).map((q, i) => pathPoly(l[i], q));

  /* ---------- names ---------- */

  // One line, or the most even two-line split at a space.
  function wraps(label) {
    const words = String(label).split(/\s+/).filter(Boolean);
    const out = [[words.join(' ')]];
    let best = null;
    for (let i = 1; i < words.length; i++) {
      const a = words.slice(0, i).join(' '), b = words.slice(i).join(' ');
      const m = Math.max(a.length, b.length);
      if (!best || m < best.m) best = { m, lines: [a, b] };
    }
    if (best) out.push(best.lines);
    return out;
  }

  /*
   * A node's name on the node itself. On a block or a drum it is centred on the front, under the
   * icon on the top face, and may ride up over the front edge when the front alone is too small.
   * A queue writes its name along its lane (shapes.js draws that). Null when it does not fit.
   */
  function faceName(n, M) {
    const face = NS.KINDS[n.kind].face;
    if (face === 'lane') return NS.laneCaption(n, 0) ? { mode: 'lane' } : null;
    if (face === 'left') return leftName(n, M);
    if (face !== 'front' && face !== 'drum') return null;
    const c = iso(n.x, n.y, n.h);
    const frontTop = face === 'drum' ? c[1] + NS.drum(n).ry : NS.corners(n, n.h)[2][1];
    const frontBot = frontTop + n.h * NS.U;
    const hasIcon = !!NS.ICONS[n.icon || NS.KINDS[n.kind].icon];
    const ceiling = hasIcon ? c[1] + ICON.dy + ICON.size / 2 + 3 : c[1] - 8;
    for (const scale of [1, 0.9, 0.8]) {
      const f = M.nameFont * scale, ch = f * 0.61, lh = f * 1.2;
      for (const lines of wraps(n.label)) {
        const h = lines.length * lh, w = Math.max(...lines.map((s) => s.length)) * ch;
        // the outline's lower edge is drawn SHADOW px above the silhouette's
        const fits = (top) => rectPoly(grow({ x: c[0] - w / 2, y: top, w, h: h + SHADOW }, 2.5)).every((p) => inside(n.sil[0], p));
        let top = (frontTop + frontBot) / 2 - h / 2;
        while (top > ceiling && !fits(top)) top -= 1;
        if (top < ceiling || !fits(top)) continue;
        return {
          mode: 'face', font: f, rect: { x: c[0] - w / 2, y: top, w, h },
          lines: lines.map((text, i) => ({ text, x: c[0], y: top + i * lh + lh / 2 + f * 0.35 })),
        };
      }
    }
    return null;
  }

  /*
   * A name slanted along the left face (the face toward the lower left of the screen). It sits
   * in the middle of the face's length and near its top edge, where a lower node standing in
   * front leaves it readable. `matrix` maps the text's own flat coordinates onto the face.
   */
  function leftName(n, M) {
    const L = NS.corners(n, n.h)[3];
    const k = NS.KX / NS.U, sl = NS.KY / NS.U;
    const room = 2 * n.hx * NS.U, tall = n.h * NS.U;
    const text = String(n.label);
    for (const scale of [1.2, 1.08, 1, 0.9, 0.8]) {
      const f = M.nameFont * scale, w = text.length * f * M.em;
      if (w + 8 > room || f + 5 > tall) continue;
      const u = (room - w) / 2, v = Math.min((tall - f) / 2, 5);
      const at = (a, b) => [L[0] + a * k, L[1] + a * sl + b];
      const poly = [at(u, v), at(u + w, v), at(u + w, v + f), at(u, v + f)];
      const b = bboxOf([poly]);
      return {
        mode: 'face', font: f, poly, rect: { x: b.x0, y: b.y0, w: b.x1 - b.x0, h: b.y1 - b.y0 },
        matrix: [k, sl, 0, 1, L[0], L[1]].map((x) => Math.round(x * 1000) / 1000),
        lines: [{ text, x: u + w / 2, y: v + f * 0.84 }],
      };
    }
    return null;
  }

  // A name tag's width: the name, and a number chip after it when the part counts past its slots.
  const numWidth = (num, M) => String(num).length * M.numCh + 2 * M.numPad;
  const tagWidth = (label, num, M) => M.text(label) + 2 * M.chipPad + (num ? M.numGap + numWidth(num, M) + M.numInset - M.chipPad : 0);

  function chipRect(n, side, M) {
    // a tag whose number changes from step to step keeps the room of its widest number
    const w = tagWidth(n.label, n.maxNum, M), h = M.chipH;
    const b = n.pbox, cx = iso(n.x, n.y, 0)[0], my = (n.sbox.y0 + n.sbox.y1) / 2;
    if (side === 'below') return { x: cx - w / 2, y: b.y1 + 7, w, h };
    if (side === 'right') return { x: b.x1 + 7, y: my - h / 2, w, h };
    if (side === 'left') return { x: b.x0 - 7 - w, y: my - h / 2, w, h };
    const rect = { x: cx - w / 2, y: iso(n.x, n.y, n.top)[1] - 11 - h, w, h };
    // long or wide shapes rise above their centre: lift the tag clear of the node's own outline
    while (n.sil.some((s) => depth(rectPoly(rect), s) > TOL)) rect.y -= 2;
    return rect;
  }

  /* ---------- layout ---------- */

  function create(lesson, M) {
    NS.useLook(lesson);
    M = M || metrics(null, lesson);
    const nodes = {};
    for (const id in lesson.nodes) {
      const n = (nodes[id] = normalizeNode(id, lesson.nodes[id]));
      n.sil = NS.KINDS[n.kind].sil(n);
      n.sbox = bboxOf(n.sil);
      n.pad = padPoly(n);                       // the highlight under the node while it is active
      n.pbox = bboxOf(n.sil.concat([n.pad]));
      // a kit part draws its own pad under it while active, wider than the footprint: text keeps off it
      n.kitPad = NS.KINDS[n.kind].padSil ? NS.KINDS[n.kind].padSil(n) : null;
    }
    const all = Object.values(nodes);
    const issues = [];
    const states = foldStates(lesson.steps || []);
    // which nodes are ever on screen in the same step (a lesson may swap one node for another)
    const together = new Set();
    for (const st of states) { const v = [...st.visible]; for (const a of v) for (const b of v) together.add(a + '|' + b); }
    // the widest number a counting kit part ever shows in its name tag
    for (const n of all) {
      n.maxNum = '';
      for (const st of [{}].concat(states)) {
        const k = NS.kitCount(n, st);
        if (k && k.text && numWidth(k.text, M) > (n.maxNum ? numWidth(n.maxNum, M) : 0)) n.maxNum = k.text;
      }
    }
    const meet = (a, b) => !(lesson.steps || []).length || together.has(a.id + '|' + b.id);
    const hitsNode = (poly, skip) => all.filter((o) => o !== skip && o.sil.some((s) => depth(poly, s) > TOL));
    // flat view: a link leaves a part along x (right or left) when its far end is further away
    // along x, else along y (below or above), unless its `bend` says which (flatRoute, below)
    const flatAlong = (a, b, link) => {
      const f = link ? nodes[link.from] : a, t = link ? nodes[link.to] : b;
      if (link && (link.bend === 'x' || link.bend === 'y') && Math.abs(f.x - t.x) > 0.05 && Math.abs(f.y - t.y) > 0.05) return link.bend;
      return Math.abs(t.x - f.x) >= Math.abs(t.y - f.y) ? 'x' : 'y';
    };
    const linkSides = (n) => new Set((lesson.links || []).filter((l) => l.bend !== 'none' && (l.from === n.id || l.to === n.id) && nodes[l.from] && nodes[l.to]).map((l) => {
      const o = nodes[l.from === n.id ? l.to : l.from];
      return flatAlong(n, o, l) === 'x' ? (o.x > n.x ? 'right' : 'left') : (o.y > n.y ? 'below' : 'above');
    }));

    // names: on the node where they fit, otherwise a tag in the first free spot
    for (const n of all) {
      const want = n.labelAt;
      n.name = (!want || want === 'face') && faceName(n, M);
      if (want === 'face' && !n.name) issues.push({ level: 'error', message: `the name "${n.label}" does not fit on the ${n.kind} "${n.id}"; shorten it or drop labelAt` });
    }
    for (const n of all) {
      if (n.name || n.region) continue;
      let sides = n.labelAt && n.labelAt !== 'face' ? [n.labelAt] : NS.KINDS[n.kind].chipSides || CHIP_SIDES;
      // flat view: a name goes on a side no link leaves from, where it can
      if (NS.flat && sides.length > 1) { const used = linkSides(n); sides = sides.filter((x) => !used.has(x)).concat(sides.filter((x) => used.has(x))); }
      let pick = null;
      for (const side of sides) {
        const rect = chipRect(n, side, M), poly = rectPoly(rect);
        const hit = hitsNode(poly, n).filter((o) => meet(n, o)).map((o) => `"${o.label}"`)
          .concat(all.filter((o) => o !== n && meet(n, o) && o.name && o.name.mode === 'chip' && depth(poly, rectPoly(o.name.rect)) > TOL).map((o) => `the name of "${o.label}"`));
        if (!pick || hit.length < pick.hit.length) pick = { side, rect, hit };
        if (!hit.length) break;
      }
      n.name = { mode: 'chip', side: pick.side, rect: pick.rect, text: n.label };
      if (pick.hit.length) issues.push({ level: 'error', message: `the name of "${n.label}" overlaps ${pick.hit.join(' and ')}; move the nodes apart` });
    }
    // flat view: a region (an area part with `holds`) is drawn round the parts it holds, their
    // names, pads and notes, with REGION_PAD to spare; its name is a tab on its upper left corner.
    // `extra` is what else it must hold: the notes on its parts, once they are placed (below).
    const regions = all.filter((n) => n.region);
    function placeRegion(n, extra) {
      const polys = extra.slice();
      for (const id of n.holds || []) {
        const o = nodes[id];
        if (!o || o.region) continue;
        polys.push(...o.sil, o.pad);
        if (o.kitPad) polys.push(o.kitPad);
        if (o.name && o.name.mode === 'chip') polys.push(rectPoly(o.name.rect));
      }
      const b = polys.length ? bboxOf(polys) : { x0: n.x * NS.KX - 60, y0: n.y * NS.KY - 40, x1: n.x * NS.KX + 60, y1: n.y * NS.KY + 40 };
      const m = REGION_PAD * NS.KX, r = (n.region = { x: b.x0 - m, y: b.y0 - m, w: b.x1 - b.x0 + 2 * m, h: b.y1 - b.y0 + 2 * m });
      n.x = (r.x + r.w / 2) / NS.KX;
      n.y = (r.y + r.h / 2) / NS.KY;
      n.pad = rectPoly(r);
      n.sbox = n.pbox = bboxOf([n.pad]);
      const w = tagWidth(n.label, null, M), h = M.chipH;
      n.name = { mode: 'chip', side: 'tab', rect: { x: r.x, y: r.y - 0.75 * h, w, h }, text: n.label };
      // its dashed edge: text keeps off it as off a line (the top edge starts after the tab)
      const t = n.name.rect, c = [[t.x + t.w, r.y], [r.x + r.w, r.y], [r.x + r.w, r.y + r.h], [r.x, r.y + r.h], [r.x, t.y + t.h]];
      n.edge = c.slice(1).map((q, i) => pathPoly(c[i], q));
      n.box = bboxOf([n.pad, rectPoly(t)]);
      n.cx = iso(n.x, n.y, 0)[0];
      n.my = r.y + r.h / 2;
    }
    for (const n of regions) placeRegion(n, []);
    for (const n of all) {
      const polys = n.sil.concat([n.pad], n.name.mode === 'chip' ? [rectPoly(n.name.rect)] : []);
      n.box = bboxOf(polys);
      n.cx = iso(n.x, n.y, 0)[0];
      n.my = (n.sbox.y0 + n.sbox.y1) / 2;
      // status badge: on the back edge of the top, short of the corner where arrows arrive; or on the corner of the name tag
      const [back, right] = NS.corners(n, n.h);
      const d = NS.KINDS[n.kind].face === 'drum' ? NS.drum(n) : null;
      n.badge = n.name.mode === 'chip' ? [n.name.rect.x + n.name.rect.w - 1, n.name.rect.y + 1] : d ? [d.cx + d.rx * 0.5, d.yt - d.ry * 0.9] : [back[0] + (right[0] - back[0]) * 0.3, back[1] + (right[1] - back[1]) * 0.3 - 6];
      // where a burst ring is centred: around the icon, or on the middle of the node
      n.burst = n.name.mode === 'face' ? [n.cx, iso(n.x, n.y, n.h)[1] + ICON.dy] : [n.cx, n.my];
    }
    // two nodes standing on the same ground
    for (let i = 0; i < all.length; i++) for (let j = i + 1; j < all.length; j++) {
      const a = all[i], b = all[j];
      if (a.region || b.region) continue;
      if (meet(a, b) && Math.abs(a.x - b.x) < a.hx + b.hx && Math.abs(a.y - b.y) < a.hy + b.hy) issues.push({ level: 'error', message: `"${a.label}" and "${b.label}" stand on the same ground; move one` });
    }

    // A name tag as one step shows it: its box (inside the room the layout keeps for it), where the
    // name is written and, when the part counts past its slots, the number chip.
    function nameTag(n, state) {
      const k = NS.kitCount(n, state), num = k && k.text ? k.text : null;
      const room = n.name.rect, w = tagWidth(n.label, num, M);
      const x = n.name.side === 'left' ? room.x + room.w - w : n.name.side === 'right' ? room.x : room.x + (room.w - w) / 2;
      const rect = { x, y: room.y, w, h: room.h };
      if (!num) return { rect, num: null, textX: x + w / 2 };
      const nw = numWidth(num, M), nx = x + w - M.numInset - nw;
      return { rect, num, textX: x + M.chipPad + M.text(n.label) / 2, numRect: { x: nx, y: room.y + (room.h - M.numH) / 2, w: nw, h: M.numH } };
    }

    function noteRect(n, note, side) {
      const lines = String(note.text).split('\n');
      const w = Math.max(...lines.map((s) => (M.noteText || M.text)(s))) + 2 * M.notePadX;
      const h = lines.length * M.noteLine + 2 * M.notePadY;
      const b = n.box, s = n.sbox;
      // the leader starts just inside the node's own edge, on the side facing the note, where no name is written
      const edge = (dx, dy, fallback) => {
        let px = n.cx, py = n.my;
        const within = (qx, qy) => n.sil.some((poly) => inside(poly, [qx, qy]));
        if (!within(px, py)) return fallback;
        while (within(px + dx * 2, py + dy * 2)) { px += dx * 2; py += dy * 2; }
        return [px - dx, py - dy];
      };
      let x, y, ax, ay, ex, ey;
      if (NS.KINDS[n.kind].noteAt === 'corners') {
        // a long slab: the note hangs off the corner on that side, its leader starts on the face there
        const [T, R, F, L] = NS.corners(n, n.h), [, Rb, Fb, Lb] = NS.corners(n, 0);
        if (side === 'left') { x = L[0] - M.gap - w; y = Lb[1] + 4; ax = F[0] + (L[0] - F[0]) * 0.72; ay = Fb[1] + (Lb[1] - Fb[1]) * 0.72 - Math.min(n.h * NS.U * 0.4, 14); ex = x + w; ey = y + h / 2; }
        else if (side === 'above') { x = T[0] - w / 2; y = iso(n.x - n.hx, n.y - n.hy, n.top)[1] - M.gap - 8 - h; [ax, ay] = iso(n.x - n.hx + 0.2, n.y - n.hy + 0.2, n.h); ex = T[0]; ey = y + h; }
        else if (side === 'below') { x = F[0] - w / 2; y = Fb[1] + SHADOW + M.gap; [ax, ay] = [Fb[0], Fb[1] - 6]; ex = F[0]; ey = y; }
        else { x = R[0] + M.gap; y = Rb[1] + 4; ax = F[0] + (R[0] - F[0]) * 0.72; ay = Fb[1] + (Rb[1] - Fb[1]) * 0.72 - Math.min(n.h * NS.U * 0.4, 14); ex = x; ey = y + h / 2; }
      } else if (side === 'left') { x = b.x0 - M.gap - w; y = n.my - h / 2; [ax, ay] = edge(-1, 0, [s.x0 + 3, n.my]); ex = x + w; ey = n.my; }
      else if (side === 'above') { x = n.cx - w / 2; y = b.y0 - M.gap - h; [ax, ay] = edge(0, -1, [n.cx, s.y0 + 3]); ex = n.cx; ey = y + h; }
      else if (side === 'below') { x = n.cx - w / 2; y = b.y1 + M.gap; [ax, ay] = edge(0, 1, [n.cx, s.y1 - 6]); ex = n.cx; ey = y; }
      else { x = b.x1 + M.gap; y = n.my - h / 2; [ax, ay] = edge(1, 0, [s.x1 - 3, n.my]); ex = x; ey = n.my; }
      const dx = note.dx || 0, dy = note.dy || 0;
      return { x: x + dx, y: y + dy, w, h, lines, ax, ay, ex: ex + dx, ey: ey + dy, side };
    }

    /*
     * Where a note may go: the side the lesson names, or each side in turn. A note above or below
     * a node whose name tag sits on that side would have its leader run through the tag, so those
     * sides are tried again with the leader beside the tag, on its left and on its right.
     */
    function noteSpots(n, note) {
      const sides = note.side ? [note.side] : SIDES, out = sides.map((side) => noteRect(n, note, side));
      const tag = n.name.mode === 'chip' ? n.name.rect : null;
      const within = (x, y) => n.sil.some((poly) => inside(poly, [x, y]));
      for (const side of sides) {
        if (!tag || (side !== 'above' && side !== 'below') || n.name.side !== side) continue;
        const dir = side === 'below' ? 1 : -1;
        // left of the tag, then right of it; a little closer when the tag is as wide as the node
        for (const pair of [[tag.x - 8, tag.x - 5], [tag.x + tag.w + 8, tag.x + tag.w + 5]]) {
          for (const lx of pair) {
            // the leader leaves the node's outline straight above (or below) that point
            let ay = null;
            for (let y = dir < 0 ? n.sbox.y0 : n.sbox.y1, k = 0; k < n.sbox.y1 - n.sbox.y0; y -= dir, k++) if (within(lx, y)) { ay = y - dir; break; }
            if (ay == null) continue;
            const r = noteRect(n, note, side);
            out.push(Object.assign(r, { x: r.x + lx - r.ex, ex: lx, ax: lx, ay }));
            break;
          }
        }
      }
      return out;
    }

    /*
     * A link's path over the floor, in world coordinates. Two nodes on one grid line are joined
     * straight. Otherwise the path follows the grid and turns one corner: the corner that passes
     * fewer other nodes, then the one nearer the viewer (a line there is hidden least). A link can
     * choose with `bend`: 'x' leaves its `from` along x first, 'y' along y first, 'none' cuts
     * straight across. Both directions of a pair use the same path.
     */
    /*
     * The flat view's routes: a link turns two corners, half way between its ends (it leaves along
     * flatAlong), so it runs beside parts, not along them. Links that leave the same side of one
     * part are spread along that side, PORT_STEP apart, in the order of their far ends.
     */
    let ports = null;
    function portOffsets() {
      const sides = {}, out = {};
      for (const l of lesson.links || []) {
        const a = nodes[l.from], b = nodes[l.to];
        if (!a || !b || l.bend === 'none' || lesson.routing === 'straight') continue;
        const along = flatAlong(a, b, l);
        for (const [p, q] of [[a, b], [b, a]]) {
          const side = p.id + (along === 'x' ? (q.x > p.x ? ' right' : ' left') : (q.y > p.y ? ' below' : ' above'));
          (sides[side] = sides[side] || { n: p, along, list: [] }).list.push({ key: p.id + '>' + q.id, q });
        }
      }
      for (const s of Object.values(sides)) {
        const k = s.along === 'x' ? 'y' : 'x', count = s.list.length;
        s.list.sort((u, v) => u.q[k] - v.q[k]);
        const room = 1.8 * (s.along === 'x' ? s.n.hy : s.n.hx);
        const gap = Math.min(PORT_STEP, room / count);
        s.list.forEach((e, i) => { out[e.key] = (i - (count - 1) / 2) * gap; });
      }
      return out;
    }
    function flatRoute(a, b, link, bend) {
      if (bend === 'none') return [[a.x, a.y], [b.x, b.y]];
      ports = ports || portOffsets();
      const along = flatAlong(a, b, link), oa = ports[a.id + '>' + b.id] || 0, ob = ports[b.id + '>' + a.id] || 0;
      if (along === 'x') {
        const p = [a.x, a.y + oa], q = [b.x, b.y + ob], m = (a.x + b.x) / 2;
        return Math.abs(p[1] - q[1]) < 0.05 ? [p, q] : [p, [m, p[1]], [m, q[1]], q];
      }
      const p = [a.x + oa, a.y], q = [b.x + ob, b.y], m = (a.y + b.y) / 2;
      return Math.abs(p[0] - q[0]) < 0.05 ? [p, q] : [p, [p[0], m], [q[0], m], q];
    }
    const over = (o, p, q) => Math.max(p[0], q[0]) > o.x - o.hx - 0.1 && Math.min(p[0], q[0]) < o.x + o.hx + 0.1 && Math.max(p[1], q[1]) > o.y - o.hy - 0.1 && Math.min(p[1], q[1]) < o.y + o.hy + 0.1;
    const routes = {};
    function route(fromId, toId) {
      const first = fromId < toId ? fromId : toId, second = first === fromId ? toId : fromId;
      const key = first + '|' + second;
      if (!routes[key]) {
        const a = nodes[first], b = nodes[second];
        const link = (lesson.links || []).find((l) => (l.from === first && l.to === second) || (l.from === second && l.to === first));
        const bend = (link && link.bend) || (lesson.routing === 'straight' ? 'none' : 'auto');
        if (NS.flat) {
          routes[key] = flatRoute(a, b, link, bend);
          return first === fromId ? routes[key] : routes[key].slice().reverse();
        }
        let mid = null;
        if (bend !== 'none' && Math.abs(a.x - b.x) > 0.05 && Math.abs(a.y - b.y) > 0.05) {
          if (bend === 'x' || bend === 'y') {
            const f = nodes[link.from], t = nodes[link.to];
            mid = bend === 'x' ? [t.x, f.y] : [f.x, t.y];
          } else {
            const cost = (c) => all.filter((o) => o !== a && o !== b && (over(o, [a.x, a.y], c) || over(o, c, [b.x, b.y]))).length;
            const c1 = [b.x, a.y], c2 = [a.x, b.y], k1 = cost(c1), k2 = cost(c2);
            const near = (c) => c[0] + c[1], left = (c) => c[1] - c[0];
            mid = k1 !== k2 ? (k1 < k2 ? c1 : c2) : near(c1) !== near(c2) ? (near(c1) > near(c2) ? c1 : c2) : left(c1) >= left(c2) ? c1 : c2;
          }
        }
        routes[key] = [[a.x, a.y]].concat(mid ? [mid] : [], [[b.x, b.y]]);
      }
      return first === fromId ? routes[key] : routes[key].slice().reverse();
    }

    // The visible stretch of that path on screen: from the edge of one node to the edge of the other.
    const hops = {};
    function hop(fromId, toId) {
      const key = fromId + '>' + toId;
      if (hops[key]) return hops[key];
      const a = nodes[fromId], b = nodes[toId];
      const full = route(fromId, toId).map(([x, y]) => iso(x, y, PACKET_Z));
      const total = line.length(full) || 1;
      const within = (n, pt) => n.sil.some((s) => inside(s, pt));
      let d0 = 0, d1 = total;
      while (d0 < total * 0.45 && within(a, line.at(full, d0).p)) d0 += 2;
      while (d1 > total * 0.55 && within(b, line.at(full, d1).p)) d1 -= 2;
      const gap = Math.min(5, total * 0.04);
      const pts = line.slice(full, Math.min(d0 + gap, total * 0.48), Math.max(d1 - gap, total * 0.52));
      return (hops[key] = { p: pts[0], q: pts[pts.length - 1], pts, len: line.length(pts) });
    }

    // Everything text must stay clear of in one step.
    function step(state) {
      const vis = [...state.visible].map((id) => nodes[id]).filter(Boolean);
      const out = { notes: [], pills: [], paths: [], issues: [] };
      const fixed = [];
      for (const n of vis) {
        for (const s of n.sil) fixed.push({ poly: s, what: `"${n.label}"` });
        for (const e of n.edge || []) fixed.push({ poly: e, what: `the edge of "${n.label}"`, line: true });
        if (n.name.mode === 'chip') fixed.push({ poly: rectPoly(n.name.rect), what: `the name of "${n.label}"`, tag: true });
        if (state.status && state.status[n.id] === 'active') fixed.push({ poly: n.kitPad || n.pad, what: `the highlight under "${n.label}"`, floor: true });
        // a kit part's ok badge stands beside the part, outside its outline: text keeps off it too
        const badge = state.status && state.status[n.id] === 'ok' && NS.KINDS[n.kind].kit ? NS.kitBadge(n) : null;
        if (badge) fixed.push({ poly: circlePoly(badge), what: `the ok badge of "${n.label}"` });
      }
      // the lines text must stay off: every visible link, and every packet's path in this step
      const lanes = {};
      const lane = (from, to) => {
        const key = [from, to].sort().join('|');
        if (lanes[key] || !nodes[from] || !nodes[to]) return;
        const pts = hop(from, to).pts;
        out.paths.push(pts);
        lanes[key] = stretches(pts).map((poly) => ({ poly, what: `the line ${from} - ${to}`, line: true }));
      };
      for (const l of lesson.links || []) if (state.visible.has(l.from) && state.visible.has(l.to)) lane(l.from, l.to);
      for (const f of state.flows || []) if (f.from && f.to) lane(f.from, f.to);
      for (const list of Object.values(lanes)) fixed.push(...list);
      const placed = [];
      const clashes = (rect, slot) => {
        const poly = rectPoly(grow(rect, CLEAR)), hit = [];
        let total = 0;
        // A label's leader must not run under a node or under other text. A note's leader starts
        // inside its own node, so it is held to name tags and other notes (its own tag too: a
        // leader through the name it points past reads as pointing at the name).
        if (rect.ax != null) {
          const note = rect.ex != null;
          const leader = pathPoly([rect.ax, rect.ay], note ? [rect.ex, rect.ey] : [rect.cx, rect.cy]);
          for (const o of fixed.concat(placed)) {
            if (o.line || o.floor || (note && !o.tag && !o.note)) continue;
            const d = depth(leader, o.poly);
            if (d > TOL) { hit.push('has a leader that would cross ' + o.what); total += d; }
          }
        }
        for (const o of fixed.concat(placed)) {
          if (slot && o.slot === slot) continue;
          const d = depth(poly, o.poly);
          if (d > TOL) { hit.push('overlaps ' + o.what); total += d; }
        }
        return { hit: [...new Set(hit)], total };
      };
      const choose = (candidates, slot) => {
        let pick = null;
        for (const c of candidates) {
          const r = clashes(c, slot);
          if (!pick || r.total < pick.r.total) pick = { c, r };
          if (!r.hit.length) break;
        }
        return pick;
      };

      // names hidden by a node in front (one drawn later)
      const order = paintOrder(vis);
      for (const n of vis) {
        const poly = n.name.mode === 'face' ? n.name.poly || rectPoly(n.name.rect) : n.name.mode === 'lane' ? n.sil[0] : null;
        if (!poly) continue;
        for (const o of order.slice(order.indexOf(n) + 1)) if (o.sil.some((s) => depth(poly, s) > TOL)) out.issues.push({ level: 'error', message: `"${o.label}" covers ${n.name.mode === 'lane' ? 'the lane of' : 'the name on'} "${n.label}"; move them apart` });
      }

      for (const note of state.notes || []) {
        const n = nodes[note.node];
        if (!n) continue;
        // notes that replace each other over time share a `slot`, and so may share a spot
        const pick = choose(noteSpots(n, note), note.slot);
        const box = Object.assign({ note }, pick.c);
        out.notes.push(box);
        placed.push({ poly: rectPoly(box), what: `the note "${box.lines[0]}"`, slot: note.slot, note: true });
        // later notes and labels keep off this note's leader
        placed.push({ poly: pathPoly([box.ax, box.ay], [box.ex, box.ey]), what: `the leader of the note "${box.lines[0]}"`, slot: note.slot, line: true });
        if (pick.r.hit.length) out.issues.push({ level: 'error', message: `the note "${box.lines[0]}" on "${n.label}" ${pick.r.hit.join(' and ')}; ${note.side ? 'try another side, or dx / dy' : 'no side is free: move the nodes apart or shorten the note'}` });
      }

      // how close a box comes to a path (px)
      const nearPath = (r, pts) => {
        let d = Infinity;
        for (let i = 1; i < pts.length; i++) {
          const [x0, y0] = pts[i - 1], [x1, y1] = pts[i], n = Math.max(1, Math.ceil(Math.hypot(x1 - x0, y1 - y0) / 2));
          for (let k = 0; k <= n; k++) {
            const x = x0 + ((x1 - x0) * k) / n, y = y0 + ((y1 - y0) * k) / n;
            d = Math.min(d, Math.hypot(Math.max(r.x - x, 0, x - r.x - r.w), Math.max(r.y - y, 0, y - r.y - r.h)));
          }
        }
        return d;
      };
      const seen = {};
      (state.flows || []).forEach((f, index) => {
        if (!f.from || !f.to) return;
        const a = nodes[f.from], b = nodes[f.to];
        if (!a || !b) return;
        const path = hop(f.from, f.to);
        // a packet flying through an unrelated node
        for (const o of vis) if (o !== a && o !== b && stretches(path.pts).some((s) => o.sil.some((sil) => depth(s, sil) > 4))) {
          const key = [f.from, f.to].sort().join('|') + o.id;
          if (!seen[key]) out.issues.push({ level: 'warn', message: `the path ${f.from} -> ${f.to} passes through "${o.label}"; move one of them, or give the link a bend` });
          seen[key] = true;
        }
        if (!f.label) return;
        const key = f.from + '>' + f.to + '|' + f.label;
        if (seen[key]) { out.pills.push(Object.assign({}, seen[key], { index })); return; }
        const w = M.text(f.label) + 2 * M.chipPad + M.pillDot, h = M.chipH;
        // nearest spot first: beside the middle of the path, then along it, then further out
        const candidates = [];
        for (const extra of [0, 16, 34, 54, 78, 104]) for (const t of [0.5, 0.35, 0.65, 0.2, 0.8]) {
          const { p: m, u } = line.at(path.pts, path.len * t);
          let nx = u[1], ny = -u[0];
          if (ny > 0) { nx = -nx; ny = -ny; }   // the upper side first
          const off = (Math.abs(nx) * w) / 2 + (Math.abs(ny) * h) / 2 + (NS.flat ? PILL_CLEAR : 9);
          for (const s of [1, -1]) {
            const cx = m[0] + nx * (off + extra) * s, cy = m[1] + ny * (off + extra) * s;
            const c = { x: cx - w / 2, y: cy - h / 2, w, h, ax: m[0], ay: m[1], cx, cy, far: extra >= 54 };
            // flat view: a route turns corners, so the label keeps clear of every leg, not only its own
            if (NS.flat && nearPath(c, path.pts) < PILL_CLEAR) continue;
            candidates.push(c);
          }
        }
        const pick = choose(candidates);
        const pill = Object.assign({ index, label: f.label, kind: f.kind || 'req' }, pick.c);
        seen[key] = pill;
        out.pills.push(pill);
        placed.push({ poly: rectPoly(pill), what: `the label "${f.label}"` });
        placed.push({ poly: pathPoly([pill.ax, pill.ay], [pill.cx, pill.cy]), what: `the leader of "${f.label}"`, line: true });
        if (pick.r.hit.length) out.issues.push({ level: 'error', message: `the label "${f.label}" (${f.from} -> ${f.to}) has no free spot beside its path: the best one ${pick.r.hit.join(' and ')}; move the nodes apart, shorten or drop the label` });
        else if (pill.far) out.issues.push({ level: 'warn', message: `the label "${f.label}" (${f.from} -> ${f.to}) only fits far from its path, on a long leader; give the path more room or put the label on another hop` });
      });
      return out;
    }

    // Screen box around these nodes, the links between them, and a step's notes, labels and paths.
    function bounds(ids, stepLayout, pad) {
      const polys = [], among = new Set(ids);
      for (const l of lesson.links || []) if (among.has(l.from) && among.has(l.to) && nodes[l.from] && nodes[l.to]) polys.push(hop(l.from, l.to).pts);
      for (const id of ids) {
        const n = nodes[id];
        if (!n) continue;
        polys.push(...n.sil, n.pad);
        if (n.name.mode === 'chip') polys.push(rectPoly(n.name.rect));
      }
      if (stepLayout) for (const r of stepLayout.notes.concat(stepLayout.pills)) polys.push(rectPoly(r));
      if (stepLayout) polys.push(...(stepLayout.paths || []));
      if (!polys.length) return null;
      const b = bboxOf(polys), m = pad == null ? 26 : pad;
      return { x: b.x0 - m, y: b.y0 - m, w: b.x1 - b.x0 + 2 * m, h: b.y1 - b.y0 + 2 * m };
    }

    // the notes on a region's parts, in every step, are inside it too: placed once without the
    // region's edge, then the region is drawn round them (so the edge never runs through a note)
    if (regions.length) {
      const extra = new Map(regions.map((n) => [n, []]));
      for (const n of regions) n.edge = null;
      for (const st of states) for (const b of step(st).notes) for (const n of regions) if ((n.holds || []).includes(b.note.node)) extra.get(n).push(rectPoly(b));
      for (const n of regions) placeRegion(n, extra.get(n));
    }

    return { M, nodes, issues, step, bounds, hop, nameTag };
  }

  // Every overlap in a lesson, step by step. An empty list means every step is clean.
  function audit(lesson, font) {
    const layout = create(lesson, metrics(font, lesson));
    const found = layout.issues.map((i) => Object.assign({ step: 0 }, i));
    const said = new Set();
    foldStates(lesson.steps || []).forEach((state, i) => {
      for (const issue of layout.step(state).issues) {
        const repeat = issue.message.includes('" covers ') || issue.message.includes('passes through');
        if (repeat && said.has(issue.message)) continue;
        said.add(issue.message);
        found.push(Object.assign({ step: i + 1 }, issue));
      }
    });
    return found;
  }

  NS.Layout = { metrics, create, audit, rectPoly, depth };
})();
