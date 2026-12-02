/*
 * Text placement and the overlap audit for system lessons. Pure geometry, no DOM:
 * the interactive page, the video renderer and the build check all call the same code,
 * so what the check passes is exactly what gets drawn.
 *
 * The rules (learned from lessons that never overlap):
 *   - a node's name is written ON the node (its top face) when it fits; otherwise it becomes a
 *     chip in the first free spot beside the node (above, below, right, left);
 *   - a note sits beside its node, on the side the lesson names, or the first free side;
 *   - a packet travels from the edge of one node to the edge of the next, never across a node,
 *     so it cannot run over a name; its label is a fixed pill beside the middle of that path;
 *   - no text may touch a node, another text, a link or a packet's path.
 *
 * Layout.create(lesson, metrics) -> layout;  layout.step(state) -> { notes, pills, issues }
 * Layout.audit(lesson, font)     -> [{ step, level, message }]  for every step of the lesson
 */
(function () {
  'use strict';
  const NS = window.Lessons;
  const { iso, KX, KY, PACKET_Z, PERSON_W, normalizeNode, screenQuad, foldStates } = NS;

  const TOL = 1.5;          // overlaps shallower than this (px) are treated as touching
  const CLEAR = 4;          // breathing room every note and label keeps from what is around it
  const SIDES = ['right', 'left', 'above', 'below'];
  const CHIP_SIDES = ['above', 'below', 'right', 'left'];

  // Every size derives from the font size, so a renderer only chooses that.
  function metrics(font) {
    font = font || 11;
    return {
      font, ch: font * 0.61, line: font * 1.22,
      chipH: font + 9, chipPad: font * 0.75,
      noteLine: font * 1.36, notePadX: font, notePadY: font * 0.6,
      gap: font * 1.45,
    };
  }

  /* ---------- geometry ---------- */

  const rectPoly = (r) => [[r.x, r.y], [r.x + r.w, r.y], [r.x + r.w, r.y + r.h], [r.x, r.y + r.h]];
  const grow = (r, m) => ({ x: r.x - m, y: r.y - m, w: r.w + 2 * m, h: r.h + 2 * m });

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

  /* ---------- nodes ---------- */

  // What a node covers on screen, as convex polygons.
  function silhouette(n) {
    const { x, y, hx, hy } = n;
    const hex = (z0, z1) => [iso(x - hx, y - hy, z1), iso(x + hx, y - hy, z1), iso(x + hx, y - hy, z0), iso(x + hx, y + hy, z0), iso(x - hx, y + hy, z0), iso(x - hx, y + hy, z1)];
    if (n.kind === 'db') {
      const rx = Math.SQRT2 * n.r * KX, ry = Math.SQRT2 * n.r * KY;
      const [cx, yb] = iso(x, y, 0);
      const yt = iso(x, y, n.h)[1];
      const p = [];
      for (let i = 0; i <= 8; i++) p.push([cx + rx * Math.cos(Math.PI + (i * Math.PI) / 8), yt + ry * Math.sin(Math.PI + (i * Math.PI) / 8)]);
      for (let i = 0; i <= 8; i++) p.push([cx + rx * Math.cos((i * Math.PI) / 8), yb + ry * Math.sin((i * Math.PI) / 8)]);
      return [p];
    }
    if (n.kind === 'client') {
      const P = screenQuad(n);
      return [hex(0, n.h), [P(0, 0), P(1, 0), P(1, 1), P(0, 1)]];
    }
    if (n.kind === 'person') {
      const [cx, cy] = iso(x, y, 0);
      const top = iso(x, y, 1.35)[1] - PERSON_W * 0.62;
      return [rectPoly({ x: cx - PERSON_W, y: top, w: PERSON_W * 2, h: cy + PERSON_W * 0.5 - top })];
    }
    return [hex(0, Math.max(n.h, n.top))];
  }

  // Where a name can sit on the node: a test for "is this rectangle inside the top face".
  function faceOf(n) {
    const face = NS.KINDS[n.kind].face;
    if (face === 'diamond') {
      const poly = [iso(n.x - n.hx, n.y - n.hy, n.h), iso(n.x + n.hx, n.y - n.hy, n.h), iso(n.x + n.hx, n.y + n.hy, n.h), iso(n.x - n.hx, n.y + n.hy, n.h)];
      return { center: iso(n.x, n.y, n.h), holds: (r) => rectPoly(r).every((p) => inside(poly, p)) };
    }
    if (face === 'ellipse') {
      const rx = Math.SQRT2 * n.r * KX, ry = Math.SQRT2 * n.r * KY;
      const c = iso(n.x, n.y, n.h);
      return { center: c, holds: (r) => rectPoly(r).every(([px, py]) => ((px - c[0]) / rx) ** 2 + ((py - c[1]) / ry) ** 2 <= 1) };
    }
    return null;
  }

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

  function faceName(n, M) {
    const face = faceOf(n);
    if (!face) return null;
    for (const scale of [1, 0.9]) {
      const f = M.font * scale, ch = f * 0.61, line = f * 1.22;
      for (const lines of wraps(n.label)) {
        const placed = lines.map((text, i) => {
          const cy = face.center[1] + (i - (lines.length - 1) / 2) * line;
          return { text, x: face.center[0], y: cy + f * 0.35, rect: { x: face.center[0] - (text.length * ch) / 2, y: cy - f * 0.55, w: text.length * ch, h: f * 1.1 } };
        });
        if (placed.every((l) => face.holds(grow(l.rect, 2.5)))) {
          const bb = bboxOf(placed.map((l) => rectPoly(l.rect)));
          return { mode: 'face', font: f, lines: placed, rect: { x: bb.x0, y: bb.y0, w: bb.x1 - bb.x0, h: bb.y1 - bb.y0 } };
        }
      }
    }
    return null;
  }

  function chipRect(n, side, M) {
    const w = n.label.length * M.ch + 2 * M.chipPad, h = M.chipH;
    const b = n.sbox, cx = iso(n.x, n.y, 0)[0], my = (b.y0 + b.y1) / 2;
    if (side === 'below') return { x: cx - w / 2, y: b.y1 + 8, w, h };
    if (side === 'right') return { x: b.x1 + 8, y: my - h / 2, w, h };
    if (side === 'left') return { x: b.x0 - 8 - w, y: my - h / 2, w, h };
    return { x: cx - w / 2, y: iso(n.x, n.y, n.top)[1] - 12 - h, w, h };
  }

  /* ---------- layout ---------- */

  function create(lesson, M) {
    M = M || metrics();
    const nodes = {};
    for (const id in lesson.nodes) {
      const n = (nodes[id] = normalizeNode(id, lesson.nodes[id]));
      n.sil = silhouette(n);
      n.sbox = bboxOf(n.sil);
    }
    const all = Object.values(nodes);
    const issues = [];
    const hitsNode = (poly, skip) => all.filter((o) => o !== skip && o.sil.some((s) => depth(poly, s) > TOL));

    // names: on the face where they fit, otherwise a chip in the first free spot
    for (const n of all) {
      const want = n.labelAt;
      n.name = (!want || want === 'face') && faceName(n, M);
      if (want === 'face' && !n.name) issues.push({ level: 'error', message: `the name "${n.label}" does not fit on the ${n.kind} "${n.id}"; shorten it or drop labelAt` });
    }
    for (const n of all) {
      if (n.name) continue;
      const sides = n.labelAt && n.labelAt !== 'face' ? [n.labelAt] : CHIP_SIDES;
      let pick = null;
      for (const side of sides) {
        const rect = chipRect(n, side, M), poly = rectPoly(rect);
        const hit = hitsNode(poly, n).map((o) => `"${o.label}"`)
          .concat(all.filter((o) => o !== n && o.name && o.name.mode === 'chip' && depth(poly, rectPoly(o.name.rect)) > TOL).map((o) => `the name of "${o.label}"`));
        if (!pick || hit.length < pick.hit.length) pick = { side, rect, hit };
        if (!hit.length) break;
      }
      n.name = { mode: 'chip', side: pick.side, rect: pick.rect, text: n.label };
      if (pick.hit.length) issues.push({ level: 'error', message: `the name of "${n.label}" overlaps ${pick.hit.join(' and ')}; move the nodes apart` });
    }
    for (const n of all) {
      const polys = n.sil.concat(n.name.mode === 'chip' ? [rectPoly(n.name.rect)] : []);
      n.box = bboxOf(polys);
      n.cx = iso(n.x, n.y, 0)[0];
      n.my = (n.sbox.y0 + n.sbox.y1) / 2;
      // status badge: the right corner of the top face, or the chip's corner
      const corner = iso(n.x + n.hx, n.y - n.hy, n.h);
      n.badge = n.name.mode === 'chip' ? [n.name.rect.x + n.name.rect.w, n.name.rect.y] : [corner[0] - 2, corner[1] - 9];
      // where a burst ring is centred: on the front of the node, clear of a name on its top face
      n.burst = n.name.mode === 'face' ? [n.cx, Math.max(n.sbox.y1 - (n.sbox.y1 - n.sbox.y0) * 0.27, n.name.rect.y + n.name.rect.h + 19)] : iso(n.x, n.y, n.top * 0.6);
    }
    // two nodes standing on the same ground
    for (let i = 0; i < all.length; i++) for (let j = i + 1; j < all.length; j++) {
      const a = all[i], b = all[j];
      if (Math.abs(a.x - b.x) < a.hx + b.hx && Math.abs(a.y - b.y) < a.hy + b.hy) issues.push({ level: 'error', message: `"${a.label}" and "${b.label}" stand on the same ground; move one` });
    }

    function noteRect(n, note, side) {
      const lines = String(note.text).split('\n');
      const w = Math.max(...lines.map((s) => s.length)) * M.ch + 2 * M.notePadX;
      const h = lines.length * M.noteLine + 2 * M.notePadY;
      const b = n.box;
      let x, y, ax, ay, ex, ey;
      if (side === 'left') { x = b.x0 - M.gap - w; y = n.my - h / 2; ax = b.x0 + (n.cx - b.x0) * 0.45; ay = n.my; ex = x + w; ey = n.my; }
      else if (side === 'above') { x = n.cx - w / 2; y = b.y0 - M.gap - h; ax = n.cx; ay = b.y0 - 3; ex = n.cx; ey = y + h; }
      else if (side === 'below') { x = n.cx - w / 2; y = b.y1 + M.gap; ax = n.cx; ay = b.y1 - 6; ex = n.cx; ey = y; }
      else { x = b.x1 + M.gap; y = n.my - h / 2; ax = b.x1 - (b.x1 - n.cx) * 0.45; ay = n.my; ex = x; ey = n.my; }
      const dx = note.dx || 0, dy = note.dy || 0;
      return { x: x + dx, y: y + dy, w, h, lines, ax, ay, ex: ex + dx, ey: ey + dy, side };
    }

    // The visible stretch of a packet's path: from the edge of one node to the edge of the other.
    function hop(fromId, toId) {
      const a = nodes[fromId], b = nodes[toId];
      const p = iso(a.x, a.y, PACKET_Z), q = iso(b.x, b.y, PACKET_Z);
      const at = (t) => [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t];
      const within = (n, pt) => n.sil.some((s) => inside(s, pt));
      let t0 = 0, t1 = 1;
      while (t0 < 0.45 && within(a, at(t0))) t0 += 0.01;
      while (t1 > 0.55 && within(b, at(t1))) t1 -= 0.01;
      const gap = Math.min(0.04, 6 / (Math.hypot(q[0] - p[0], q[1] - p[1]) || 1));
      return { p: at(Math.min(t0 + gap, 0.48)), q: at(Math.max(t1 - gap, 0.52)) };
    }

    // Everything text must stay clear of in one step.
    function step(state) {
      const vis = [...state.visible].map((id) => nodes[id]).filter(Boolean);
      const out = { notes: [], pills: [], issues: [] };
      const fixed = [];
      for (const n of vis) {
        for (const s of n.sil) fixed.push({ poly: s, what: `"${n.label}"` });
        if (n.name.mode === 'chip') fixed.push({ poly: rectPoly(n.name.rect), what: `the name of "${n.label}"` });
      }
      // the lines text must stay off: every visible link, and every packet's path in this step
      const lanes = {};
      const lane = (from, to) => {
        const key = [from, to].sort().join('|');
        if (!lanes[key] && nodes[from] && nodes[to]) { const h = hop(from, to); lanes[key] = { poly: pathPoly(h.p, h.q), what: `the line ${from} - ${to}`, line: true }; }
      };
      for (const l of lesson.links || []) if (state.visible.has(l.from) && state.visible.has(l.to)) lane(l.from, l.to);
      for (const f of state.flows || []) if (f.from && f.to) lane(f.from, f.to);
      fixed.push(...Object.values(lanes));
      const placed = [];
      const clashes = (rect, slot) => {
        const poly = rectPoly(grow(rect, CLEAR)), hit = [];
        let total = 0;
        // a label's leader must not run under a node or under other text
        if (rect.ax != null) {
          const leader = pathPoly([rect.ax, rect.ay], [rect.cx, rect.cy]);
          for (const o of fixed.concat(placed)) {
            if (o.line) continue;
            const d = depth(leader, o.poly);
            if (d > TOL) { hit.push('has a leader that would cross ' + o.what); total += d; }
          }
        }
        for (const o of fixed.concat(placed)) {
          if (slot && o.slot === slot) continue; const d = depth(poly, o.poly); if (d > TOL) { hit.push('overlaps ' + o.what); total += d; } }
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

      // names hidden by a node in front
      for (const n of vis) {
        if (n.name.mode !== 'face') continue;
        const poly = rectPoly(n.name.rect);
        for (const o of vis) if (o !== n && o.sil.some((s) => depth(poly, s) > TOL)) out.issues.push({ level: 'error', message: `"${o.label}" covers the name on "${n.label}"; move them apart` });
      }

      for (const note of state.notes || []) {
        const n = nodes[note.node];
        if (!n) continue;
        // notes that replace each other over time share a `slot`, and so may share a spot
        const pick = choose((note.side ? [note.side] : SIDES).map((side) => noteRect(n, note, side)), note.slot);
        const box = Object.assign({ note }, pick.c);
        out.notes.push(box);
        placed.push({ poly: rectPoly(box), what: `the note "${box.lines[0]}"`, slot: note.slot });
        if (pick.r.hit.length) out.issues.push({ level: 'error', message: `the note "${box.lines[0]}" on "${n.label}" ${pick.r.hit.join(' and ')}; ${note.side ? 'try another side, or dx / dy' : 'no side is free: move the nodes apart or shorten the note'}` });
      }

      const seen = {};
      (state.flows || []).forEach((f, index) => {
        if (!f.from || !f.to) return;
        const a = nodes[f.from], b = nodes[f.to];
        if (!a || !b) return;
        const { p, q } = hop(f.from, f.to);
        // a packet flying through an unrelated node
        const lane = pathPoly(p, q);
        for (const o of vis) if (o !== a && o !== b && o.sil.some((s) => depth(lane, s) > 4)) {
          const key = [f.from, f.to].sort().join('|') + o.id;
          if (!seen[key]) out.issues.push({ level: 'warn', message: `the path ${f.from} -> ${f.to} passes through "${o.label}"; move one of them` });
          seen[key] = true;
        }
        if (!f.label) return;
        const key = f.from + '>' + f.to + '|' + f.label;
        if (seen[key]) { out.pills.push(Object.assign({}, seen[key], { index })); return; }
        const w = f.label.length * M.ch + 2 * M.chipPad, h = M.chipH;
        const len = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1;
        let nx = (q[1] - p[1]) / len, ny = -(q[0] - p[0]) / len;
        if (ny > 0) { nx = -nx; ny = -ny; }   // the upper side first
        const off = (Math.abs(nx) * w) / 2 + (Math.abs(ny) * h) / 2 + 8;
        // nearest spot first: beside the middle of the path, then along it, then further out
        const candidates = [];
        for (const extra of [0, 16, 34, 54, 78, 104]) for (const t of [0.5, 0.35, 0.65, 0.2, 0.8]) for (const s of [1, -1]) {
          const mx = p[0] + (q[0] - p[0]) * t, my = p[1] + (q[1] - p[1]) * t;
          const cx = mx + nx * (off + extra) * s, cy = my + ny * (off + extra) * s;
          candidates.push({ x: cx - w / 2, y: cy - h / 2, w, h, ax: mx, ay: my, cx, cy });
        }
        const pick = choose(candidates);
        const pill = Object.assign({ index, label: f.label, kind: f.kind || 'req' }, pick.c);
        seen[key] = pill;
        out.pills.push(pill);
        placed.push({ poly: rectPoly(pill), what: `the label "${f.label}"` });
        placed.push({ poly: pathPoly([pill.ax, pill.ay], [pill.cx, pill.cy]), what: `the leader of "${f.label}"`, line: true });
        if (pick.r.hit.length) out.issues.push({ level: 'error', message: `the label "${f.label}" (${f.from} -> ${f.to}) has no free spot beside its path: the best one ${pick.r.hit.join(' and ')}; move the nodes apart, shorten or drop the label` });
      });
      return out;
    }

    // Screen box around these nodes and a step's notes and labels.
    function bounds(ids, stepLayout, pad) {
      const polys = [];
      for (const id of ids) {
        const n = nodes[id];
        if (!n) continue;
        polys.push(...n.sil);
        if (n.name.mode === 'chip') polys.push(rectPoly(n.name.rect));
      }
      if (stepLayout) for (const r of stepLayout.notes.concat(stepLayout.pills)) polys.push(rectPoly(r));
      if (!polys.length) return null;
      const b = bboxOf(polys), m = pad == null ? 26 : pad;
      return { x: b.x0 - m, y: b.y0 - m, w: b.x1 - b.x0 + 2 * m, h: b.y1 - b.y0 + 2 * m };
    }

    return { M, nodes, issues, step, bounds, hop };
  }

  // A thin quad along a packet's path, clear of both ends.
  function pathPoly(p, q) {
    const len = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1;
    const ux = (q[0] - p[0]) / len, uy = (q[1] - p[1]) / len, w = 1.5;
    return [[p[0] - uy * w, p[1] + ux * w], [q[0] - uy * w, q[1] + ux * w], [q[0] + uy * w, q[1] - ux * w], [p[0] + uy * w, p[1] - ux * w]];
  }

  // Every overlap in a lesson, step by step. An empty list means every step is clean.
  function audit(lesson, font) {
    const layout = create(lesson, metrics(font));
    const found = layout.issues.map((i) => Object.assign({ step: 0 }, i));
    const said = new Set();
    foldStates(lesson.steps || []).forEach((state, i) => {
      for (const issue of layout.step(state).issues) {
        const repeat = issue.message.includes('covers the name') || issue.message.includes('passes through');
        if (repeat && said.has(issue.message)) continue;
        said.add(issue.message);
        found.push(Object.assign({ step: i + 1 }, issue));
      }
    });
    return found;
  }

  NS.Layout = { metrics, create, audit, rectPoly, depth };
})();
