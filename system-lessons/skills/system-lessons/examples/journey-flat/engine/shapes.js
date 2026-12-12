/*
 * Shapes for system lessons: the isometric projection, the node kinds and how each is drawn,
 * the small drawing parts every renderer shares (label boxes, arrow heads, packets), and the two
 * pure helpers for steps (seq for packet timing, foldStates for what is on screen).
 * No animation and no timers here, so the interactive page and the video renderer share this file.
 *
 * The look: rounded blocks with an ink outline, an icon on top and the name on the front; queues
 * are dashed lanes on the floor; every label is a paper tag with a hard ink shadow. For lessons
 * about data and algorithms there are trays (a slab that carries a count of small cubes, its
 * name on the left face, the right face striped) and single cubes with a value on the face.
 *
 * World coordinates: x runs toward the lower right of the screen, y toward the lower left,
 * z straight up. One world unit is one grid cell.
 *
 * The flat view (a kit lesson with view: 'flat') looks at the same world straight from the front:
 * x runs to the right, y down the screen, z up it, one grid cell FLAT px square, and every kit part
 * is drawn face-on (the flat drawings of engine/kit.js). Only iso() and the art itself know.
 */
(function () {
  'use strict';
  const NS = (window.Lessons = window.Lessons || {});
  const SVGNS = 'http://www.w3.org/2000/svg';
  // The projection. The classic looks use true isometric (30 degrees); the design-system kit draws
  // at 2:1 (one cell is 2 wide for 1 high), so a kit lesson switches with useLook() before layout.
  let U = 34;
  let KX = Math.cos(Math.PI / 6) * U;
  let KY = 0.5 * U;
  const PROJECTIONS = { iso: { U: 34, KX: Math.cos(Math.PI / 6) * 34, KY: 17 }, kit: { U: 30, KX: 30, KY: 15 }, flat: { U: 48, KX: 48, KY: 48 } };
  const ROUND = 7;        // corner radius of blocks (px)
  const SHADOW = 5;       // how far a block's drop shadow reaches below it (px); part of its outline for the audit
  const PAD = 0.3;        // how far the highlight under an active node reaches past its footprint (units)
  const ICON = { size: 20, dy: -5 };
  const PERSON_W = 8.5;   // half the width of a standing figure (px)

  // The one projection every drawing, route and check goes through; the flat view looks from the front.
  let flat = false;
  const iso = (x, y, z = 0) => (flat ? [x * KX, y * KY - z * U] : [(x - y) * KX, (x + y) * KY - z * U]);
  const r1 = (n) => Math.round(n * 10) / 10;
  const pts = (list) => list.map(([x, y]) => r1(x) + ',' + r1(y)).join(' ');
  const lerp = (a, b, t) => a + (b - a) * t;
  const mix = (p, q, t) => [lerp(p[0], q[0], t), lerp(p[1], q[1], t)];
  const P = (p) => r1(p[0]) + ' ' + r1(p[1]);

  function el(tag, attrs, parent) {
    const node = document.createElementNS(SVGNS, tag);
    if (attrs) for (const k in attrs) if (attrs[k] != null) node.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(node);
    return node;
  }

  /* ---------- paths ---------- */

  // A polygon (or an open line) with its corners rounded. `r` is one radius, or one per corner.
  function roundPath(points, radius, close = true) {
    const n = points.length;
    let d = '';
    for (let i = 0; i < n; i++) {
      const p = points[i], r = Array.isArray(radius) ? radius[i] : radius;
      if (!r || (!close && (i === 0 || i === n - 1))) { d += (i ? 'L' : 'M') + P(p); continue; }
      const a = points[(i - 1 + n) % n], b = points[(i + 1) % n];
      const la = Math.hypot(a[0] - p[0], a[1] - p[1]) || 1, lb = Math.hypot(b[0] - p[0], b[1] - p[1]) || 1;
      const s = mix(p, a, Math.min(r, la / 2) / la), e = mix(p, b, Math.min(r, lb / 2) / lb);
      d += (i ? 'L' : 'M') + P(s) + 'Q' + P(p) + ' ' + P(e);
    }
    return d + (close ? 'Z' : '');
  }

  // Lines made of several straight stretches (a link that turns a corner).
  const line = {
    length(l) { let s = 0; for (let i = 1; i < l.length; i++) s += Math.hypot(l[i][0] - l[i - 1][0], l[i][1] - l[i - 1][1]); return s; },
    // The point `d` px along the line, and the direction of travel there.
    at(l, d) {
      for (let i = 1; i < l.length; i++) {
        const a = l[i - 1], b = l[i], len = Math.hypot(b[0] - a[0], b[1] - a[1]);
        if (d <= len || i === l.length - 1) {
          const t = len ? Math.max(0, Math.min(1, d / len)) : 0;
          return { p: mix(a, b, t), u: len ? [(b[0] - a[0]) / len, (b[1] - a[1]) / len] : [1, 0] };
        }
        d -= len;
      }
      return { p: l[0], u: [1, 0] };
    },
    // The stretch between two distances along the line.
    slice(l, d0, d1) {
      const out = [line.at(l, d0).p];
      let s = 0;
      for (let i = 1; i < l.length - 1; i++) {
        s += Math.hypot(l[i][0] - l[i - 1][0], l[i][1] - l[i - 1][1]);
        if (s > d0 + 0.5 && s < d1 - 0.5) out.push(l[i]);
      }
      out.push(line.at(l, d1).p);
      return out;
    },
  };

  /* ---------- icons: drawn in a 24 px box around 0,0 ---------- */

  const ICONS = {
    server: [['rect', { x: -10, y: -9.5, width: 20, height: 8, rx: 2.2 }], ['rect', { x: -10, y: 1.5, width: 20, height: 8, rx: 2.2 }], ['path', { class: 'dot', d: 'M-6 -5.5h.01M-6 5.5h.01' }], ['path', { d: 'M0 -5.5h6M0 5.5h6' }]],
    gear: [['path', { class: 'teeth', d: 'M0 -10.2v3M0 7.2v3M-10.2 0h3M7.2 0h3M-7.2 -7.2l2.1 2.1M5.1 5.1l2.1 2.1M-7.2 7.2l2.1 -2.1M5.1 -5.1l2.1 -2.1' }], ['circle', { r: 6.4 }], ['circle', { r: 2.4 }]],
    cloud: [['path', { d: 'M-6.5 7a4 4 0 0 1 -.6 -7.95a6.5 6.5 0 0 1 12.5 -1.2a4.6 4.6 0 0 1 .1 9.15z' }]],
    bolt: [['path', { d: 'M2 -10.5l-8.5 11.5h6l-1.5 9.5l8.5 -11.5h-6z' }]],
    db: [['ellipse', { cx: 0, cy: -6, rx: 8.5, ry: 3.4 }], ['path', { d: 'M-8.5 -6v12a8.5 3.4 0 0 0 17 0v-12M-8.5 0a8.5 3.4 0 0 0 17 0' }]],
    globe: [['circle', { r: 9.5 }], ['path', { d: 'M-9.5 0h19M0 -9.5a14 14 0 0 1 0 19a14 14 0 0 1 0 -19' }]],
    lock: [['rect', { x: -7.5, y: -1.5, width: 15, height: 11, rx: 2.2 }], ['path', { d: 'M-4.5 -1.5v-3.5a4.5 4.5 0 0 1 9 0v3.5' }]],
    mail: [['rect', { x: -10, y: -7, width: 20, height: 14, rx: 2.2 }], ['path', { d: 'M-9.5 -5.5l9.5 7l9.5 -7' }]],
    code: [['path', { d: 'M-4 -6l-6 6l6 6M4 -6l6 6l-6 6' }]],
    box: [['path', { d: 'M0 -10l9 5v10l-9 5l-9 -5v-10zM-9 -5l9 5l9 -5M0 0v10' }]],
  };

  function icon(g, n, at) {
    const name = n.icon || NS.KINDS[n.kind].icon;
    const where = `translate(${r1(at[0])} ${r1(at[1] + ICON.dy)})`;
    if (ICONS[name]) {
      const ig = el('g', { class: 'icon', transform: where }, g);
      for (const [tag, attrs] of ICONS[name]) el(tag, attrs, ig);
    }
    // what an error status shows in place of the icon
    el('path', { class: 'icon icon-x', transform: where, d: 'M-7 -7l14 14M7 -7l-14 14' }, g);
  }

  /* ---------- node shapes ---------- */

  const corners = (n, z) => [iso(n.x - n.hx, n.y - n.hy, z), iso(n.x + n.hx, n.y - n.hy, z), iso(n.x + n.hx, n.y + n.hy, z), iso(n.x - n.hx, n.y + n.hy, z)];
  // The outline of a box seen from the front: back, right, right-bottom, front-bottom, left-bottom, left.
  function hex(n, top) {
    const [T, R, , L] = corners(n, top), [, Rb, Fb, Lb] = corners(n, 0);
    return [T, R, Rb, Fb, Lb, L];
  }
  const dropped = (poly) => poly.map(([x, y], i) => (i >= 2 && i <= 4 ? [x, y + SHADOW] : [x, y]));

  // A rounded block: shadow, sides (the right one a little darker), top, a light rim, ink outline.
  function body(g, n, cls) {
    const [T, R, F, L] = corners(n, n.h), [, Rb, Fb] = corners(n, 0);
    const outline = roundPath(hex(n, n.h), ROUND);
    el('path', { class: 'blk-shadow', d: outline, transform: `translate(0 ${SHADOW})` }, g);
    el('path', { class: 'blk-side ' + (cls || ''), d: outline }, g);
    el('path', { class: 'blk-shade', d: roundPath([F, R, Rb, Fb], ROUND) }, g);
    el('path', { class: 'blk-top ' + (cls || ''), d: roundPath([T, R, F, L], ROUND) }, g);
    el('path', { class: 'blk-rim', d: roundPath([mix(L, F, 0.16), F, mix(R, F, 0.16)], ROUND, false), transform: 'translate(0 1.4)' }, g);
    el('path', { class: 'blk-line', d: outline }, g);
  }

  function drawBlock(g, n) {
    body(g, n);
    icon(g, n, iso(n.x, n.y, n.h));
  }

  const drum = (n) => ({ rx: Math.SQRT2 * n.r * KX, ry: Math.SQRT2 * n.r * KY, cx: iso(n.x, n.y, 0)[0], yb: iso(n.x, n.y, 0)[1], yt: iso(n.x, n.y, n.h)[1] });

  function drawDb(g, n) {
    const { rx, ry, cx, yb, yt } = drum(n);
    const outline = `M${r1(cx - rx)} ${r1(yt)}V${r1(yb)}A${r1(rx)} ${r1(ry)} 0 0 0 ${r1(cx + rx)} ${r1(yb)}V${r1(yt)}A${r1(rx)} ${r1(ry)} 0 0 0 ${r1(cx - rx)} ${r1(yt)}Z`;
    el('path', { class: 'blk-shadow', d: outline, transform: `translate(0 ${SHADOW})` }, g);
    el('path', { class: 'blk-side', d: outline }, g);
    el('path', { class: 'blk-shade', d: `M${r1(cx)} ${r1(yt + ry)}V${r1(yb + ry)}A${r1(rx)} ${r1(ry)} 0 0 0 ${r1(cx + rx)} ${r1(yb)}V${r1(yt)}A${r1(rx)} ${r1(ry)} 0 0 1 ${r1(cx)} ${r1(yt + ry)}Z` }, g);
    el('ellipse', { class: 'blk-top', cx: r1(cx), cy: r1(yt), rx: r1(rx), ry: r1(ry) }, g);
    const a = 0.94;   // the rim stops short of the sides
    el('path', { class: 'blk-rim', d: `M${r1(cx - rx * a)} ${r1(yt + ry * 0.34)}A${r1(rx)} ${r1(ry)} 0 0 0 ${r1(cx + rx * a)} ${r1(yt + ry * 0.34)}`, transform: 'translate(0 1.4)' }, g);
    el('path', { class: 'blk-line', d: outline + `M${r1(cx - rx)} ${r1(yt)}A${r1(rx)} ${r1(ry)} 0 0 0 ${r1(cx + rx)} ${r1(yt)}` }, g);
    icon(g, n, [cx, yt]);
  }

  /*
   * A queue is a dashed lane on the floor. Waiting messages are dots in a row along it, and its
   * name is written along its edge, with the number waiting when there is room
   * ("EXPORT QUEUE · 1,200"). More messages than fit fill the row: the caption carries the count.
   */
  const LANE = { step: 0.44, row: -0.2, text: 0.42, font: 9.5, track: 1.2, inset: 0.32 };
  const laneLong = (n) => (n.hy >= n.hx ? 'y' : 'x');
  function laneCaption(n, depth) {
    const room = 2 * Math.max(n.hx, n.hy) * U - 2 * LANE.inset * U;
    const label = String(n.label).toUpperCase();
    const tries = depth > 0 ? [label + ' · ' + Number(depth).toLocaleString('en-US'), label] : [label];
    for (const text of tries) if (text.length * (LANE.font * 0.6 + LANE.track) <= room) return text;
    return null;
  }
  function drawLane(g, n, state) {
    const { x, y, hx, hy } = n;
    el('path', { class: 'lane', d: roundPath(corners(n, 0), 9) }, g);
    const depth = (state.queues && state.queues[n.id]) || 0;
    const along = laneLong(n), half = Math.max(hx, hy);
    const cap = Math.max(1, Math.floor((2 * half - 0.5) / LANE.step));
    // the next message out sits at the near end; the rest queue up behind it
    for (let i = Math.min(depth, cap) - 1; i >= 0; i--) {
      const d = half - 0.34 - i * LANE.step;
      const at = along === 'y' ? iso(x + LANE.row, y + d) : iso(x + d, y + LANE.row);
      el('circle', { class: 'msg', cx: r1(at[0]), cy: r1(at[1]), r: 4.6 }, g);
    }
    if (n.name && n.name.mode !== 'lane') return;
    const text = laneCaption(n, depth);
    if (!text) return;
    const a = KX / U, b = KY / U;
    // written flat on the floor, reading left to right on screen
    const at = along === 'y' ? iso(x + LANE.text, y + hy - LANE.inset) : iso(x - hx + LANE.inset, y + LANE.text);
    const m = along === 'y' ? [a, -b, a, b] : [a, b, -a, b];
    el('text', { class: 'lane-name', transform: `matrix(${m.map((v) => Math.round(v * 1000) / 1000).join(' ')} ${r1(at[0])} ${r1(at[1])})` }, g).textContent = text;
  }

  // A laptop: a thin slab with a screen standing on its back edge, leaning back a little.
  function drawClient(g, n) {
    body(g, n);
    const Q = screenQuad(n);
    const quad = (u0, u1, v0, v1) => [Q(u0, v0), Q(u1, v0), Q(u1, v1), Q(u0, v1)];
    el('path', { class: 'screen-frame', d: roundPath(quad(0, 1, 0, 1), 4) }, g);
    el('path', { class: 'screen', d: roundPath(quad(0.08, 0.92, 0.1, 0.9), 2) }, g);
    el('polygon', { class: 'screen-line', points: pts(quad(0.16, 0.62, 0.7, 0.79)) }, g);
    el('polygon', { class: 'screen-line', points: pts(quad(0.16, 0.48, 0.54, 0.63)) }, g);
    el('polygon', { class: 'screen-btn', points: pts(quad(0.5, 0.84, 0.2, 0.38)) }, g);
  }

  // A point on the laptop screen: u across, v up.
  function screenQuad(n) {
    const x0 = n.x - n.hx + 0.1, x1 = n.x - n.hx - 0.2;
    const ya = n.y - n.hy + 0.1, yb = n.y + n.hy - 0.1;
    const z0 = n.h, z1 = n.h + 1.2;
    return (u, v) => iso(lerp(x0, x1, v), lerp(ya, yb, u), lerp(z0, z1, v));
  }

  // A standing figure: a rounded body and a head. `s` scales it; feet at world (x, y, z).
  function figure(g, x, y, z, s, color) {
    const [cx, cy] = iso(x, y, z);
    const w = PERSON_W * s, top = cy - 26 * s;
    const fg = el('g', { class: 'fig c-' + color }, g);
    el('path', { class: 'fig-body', d: `M${r1(cx - w)} ${r1(cy - 3 * s)}V${r1(top + w)}Q${r1(cx - w)} ${r1(top)} ${r1(cx)} ${r1(top)}Q${r1(cx + w)} ${r1(top)} ${r1(cx + w)} ${r1(top + w)}V${r1(cy - 3 * s)}Q${r1(cx + w)} ${r1(cy + 3 * s)} ${r1(cx)} ${r1(cy + 3 * s)}Q${r1(cx - w)} ${r1(cy + 3 * s)} ${r1(cx - w)} ${r1(cy - 3 * s)}Z` }, fg);
    el('circle', { class: 'fig-head', cx: r1(cx), cy: r1(top - 4.5 * s), r: r1(6.2 * s) }, fg);
  }
  const figureBox = (x, y, z, s) => { const [cx, cy] = iso(x, y, z); return { x: cx - PERSON_W * s - 1, y: cy - 38 * s, w: 2 * PERSON_W * s + 2, h: 42 * s }; };
  const boxPoly = (r) => [[r.x, r.y], [r.x + r.w, r.y], [r.x + r.w, r.y + r.h], [r.x, r.y + r.h]];

  function drawPerson(g, n) {
    const [cx, cy] = iso(n.x, n.y, 0);
    el('ellipse', { class: 'fig-shadow', cx: r1(cx), cy: r1(cy + 2), rx: 13, ry: 6 }, g);
    figure(g, n.x, n.y, 0, 1, n.color || 'violet');
  }

  // Several people on a slab: the many users of a system.
  const CROWD_COLORS = ['violet', 'blue', 'orange', 'green', 'sand', 'pink'];
  function crowdSpots(n) {
    const count = Math.max(1, Math.min(9, n.count || 9)), cols = Math.min(3, count), rows = Math.ceil(count / cols);
    const out = [];
    for (let i = 0; i < count; i++) {
      const c = i % cols, r = Math.floor(i / cols);
      out.push({ x: n.x + (cols > 1 ? lerp(-0.62, 0.62, c / (cols - 1)) : 0) * n.hx, y: n.y + (rows > 1 ? lerp(-0.62, 0.62, r / (rows - 1)) : 0) * n.hy, color: CROWD_COLORS[(c * 2 + r * 3) % CROWD_COLORS.length] });
    }
    return out.sort((a, b) => a.x + a.y - (b.x + b.y));
  }
  function drawCrowd(g, n) {
    body(g, n);
    for (const p of crowdSpots(n)) figure(g, p.x, p.y, n.h, 0.8, p.color);
  }

  /* ---------- trays and cubes: counting things ---------- */

  // One cell of a tray is `cell` wide; its cube is `cube` wide and `rise` tall.
  const TRAY = { cell: 0.7, margin: 0.3, min: 0.9, cube: 0.24, rise: 0.44 };
  // Half the width and depth of a tray with that many cells. Its left face is never too short for a name.
  const traySize = (cols, rows) => ({ hx: Math.max(TRAY.min, (cols * TRAY.cell) / 2 + TRAY.margin), hy: (rows * TRAY.cell) / 2 + TRAY.margin });

  // A box with flat faces: the left face plain, the right face striped, the top light.
  // The faces are cut to the rounded outline, so no colour shows past a corner.
  function facedBox(g, n, cls, clipId) {
    const [T, R, F, L] = corners(n, n.h), [, Rb, Fb, Lb] = corners(n, 0);
    const outline = roundPath(hex(n, n.h), n.round == null ? ROUND : n.round);
    let faces = g;
    if (clipId) {
      el('path', { d: outline }, el('clipPath', { id: clipId }, g));
      faces = el('g', { 'clip-path': `url(#${clipId})` }, g);
    }
    el('polygon', { class: cls + '-left', points: pts([L, F, Fb, Lb]) }, faces);
    el('polygon', { class: cls + '-right', points: pts([F, R, Rb, Fb]) }, faces);
    el('polygon', { class: 'hatch', fill: 'url(#hatch)', points: pts([F, R, Rb, Fb]) }, faces);
    el('polygon', { class: cls + '-top', points: pts([T, R, F, L]) }, faces);
    return { outline, T, R, F, L, Fb };
  }

  // A small cube standing at world (x, y, z): white, with a striped right face.
  function unitCube(g, x, y, z) {
    const c = { x, y, hx: TRAY.cube, hy: TRAY.cube, h: z + TRAY.rise, round: 0 };
    const [T, R, F, L] = corners(c, c.h), [, Rb, Fb, Lb] = corners(c, z);
    const cg = el('g', { class: 'cube' }, g);
    el('polygon', { class: 'cube-left', points: pts([L, F, Fb, Lb]) }, cg);
    el('polygon', { class: 'cube-right', points: pts([F, R, Rb, Fb]) }, cg);
    el('polygon', { class: 'hatch', fill: 'url(#hatch)', points: pts([F, R, Rb, Fb]) }, cg);
    el('polygon', { class: 'cube-top', points: pts([T, R, F, L]) }, cg);
    el('path', { class: 'cube-line', d: `M${P(T)}L${P(R)}L${P(Rb)}L${P(Fb)}L${P(Lb)}L${P(L)}ZM${P(L)}L${P(F)}L${P(R)}M${P(F)}L${P(Fb)}` }, cg);
  }

  // Where each cell of a tray is, back row first.
  function trayCells(n) {
    const out = [];
    for (let r = 0; r < n.rows; r++) for (let c = 0; c < n.cols; c++) out.push({ x: n.x + (c - (n.cols - 1) / 2) * TRAY.cell, y: n.y + (r - (n.rows - 1) / 2) * TRAY.cell });
    return out;
  }
  const trayCount = (n, state) => {
    const set = state && state.counts && state.counts[n.id];
    return Math.max(0, Math.min(n.cols * n.rows, set != null ? set : n.count != null ? n.count : n.cols * n.rows));
  };

  // A tray: a slab whose top carries one small cube per thing counted.
  function drawTray(g, n, state) {
    const b = facedBox(g, n, 'tray', 'clip-' + n.id);
    el('path', { class: 'blk-shadow', d: b.outline, transform: `translate(0 ${SHADOW})` }, g);
    g.insertBefore(g.lastChild, g.firstChild);
    el('path', { class: 'tray-edge', d: `M${P(b.F)}L${P(mix(b.R, b.F, 0.04))}` }, g);
    el('path', { class: 'blk-line', d: b.outline }, g);
    const cubes = el('g', { class: 'cubes' }, g);
    trayCells(n).slice(0, trayCount(n, state)).forEach((c) => unitCube(cubes, c.x, c.y, n.h));
  }

  // One cube with its value on the left face: an array item, a tree or graph node.
  function drawCube(g, n) {
    const b = facedBox(g, n, 'cube', 'clip-' + n.id);
    el('path', { class: 'blk-shadow', d: b.outline, transform: `translate(0 ${SHADOW})` }, g);
    g.insertBefore(g.lastChild, g.firstChild);
    el('path', { class: 'cube-line', d: b.outline + `M${P(b.L)}L${P(b.F)}L${P(b.R)}M${P(b.F)}L${P(b.Fb)}` }, g);
  }

  // The stripes of a striped face, and in a kit lesson the kit's own drawings. Each renderer puts this in its <defs> once.
  function defs(parent) {
    const pat = el('pattern', { id: 'hatch', width: 6.4, height: 6.4, patternUnits: 'userSpaceOnUse', patternTransform: 'rotate(-52)' }, parent);
    el('line', { class: 'hatch-line', x1: 0, y1: 3.2, x2: 6.4, y2: 3.2 }, pat);
    if (look === 'kit' && NS.KIT) {
      // the kit's drawings, the flat view's among them (they live in the same defs)
      const g = el('g', { class: 'kit-defs' }, parent);
      g.innerHTML = NS.KIT.defs;
    }
  }

  /* ---------- the design-system kit (engine/kit.js, generated by scripts/import_kit.py) ---------- */

  let look = 'iso';
  // Call before laying a lesson out: a kit lesson draws in the kit's projection, or in the flat
  // view when it asks for one (view: 'flat'; build.py allows it with the kit look only).
  function useLook(lesson) {
    look = lesson && lesson.theme === 'kit' ? 'kit' : 'iso';
    flat = look === 'kit' && lesson.view === 'flat' && !!(NS.KIT && NS.KIT.flat);
    ({ U, KX, KY } = PROJECTIONS[flat ? 'flat' : look]);
  }

  // The kit's drawings for the view: isometric ones are made for a 2 x 2 cell footprint in a 168
  // unit box, standing on (64, 92); flat ones are in film px, centred on (0, 0), scaled to the world.
  const kitArt = () => (flat ? NS.KIT.flat : NS.KIT);
  const kitScale = () => (flat ? NS.KIT.flat.scale : KX / NS.KIT.unit);
  const kitPoint = (n, [px, py]) => {
    const [gx, gy] = iso(n.x, n.y, 0), s = kitScale(), [ox, oy] = kitArt().ground;
    return [gx + (px - ox) * s, gy + (py - oy) * s];
  };

  /*
   * The count a kit lane or tray shows in a state: the lesson sets it per step with
   * `counts: { id: 3 }` and the optional total with `of: { id: 8 }` (both carry forward), or on the
   * node itself with `count` and `of`. Up to KIT.maxSlots (8) it is drawn as slots on the part,
   * filled for each one used and, when there is a total, dashed for each one still free; above
   * that the part shows no slots and its name tag carries the number ("50", or "12/50", or "0/50"),
   * and so does 0 with no total ("0"), which as slots would show nothing at all.
   * Null when the node shows no count.
   */
  function kitCount(n, state) {
    const c = look === 'kit' && NS.KIT ? NS.KIT.components[n.kind] : null;
    if (!c || !c.count) return null;
    // a step's value wins over the node's own; a step can drop a total again with `of: { id: null }`
    const pick = (map, own) => (map && Object.prototype.hasOwnProperty.call(map, n.id) ? map[n.id] : own != null ? own : null);
    const count = pick(state && state.counts, n.count), of = pick(state && state.of, n.of);
    if (count == null) return null;
    // 0 with no total would be an empty part with nothing to read: it is a number too ("Retries 0")
    const slots = count <= NS.KIT.maxSlots && (of == null ? count > 0 : of <= NS.KIT.maxSlots);
    return { count, of, slots, text: slots ? null : of != null ? `${count}/${of}` : String(count) };
  }

  // The class of a kit drawing: its fill and variant, how it shows its count (k, from kitCount) and
  // its state. Slots: pl-counting (the decoration steps aside and the glyph moves to the far end).
  // A number in the name tag: pl-number (no slots and no decoration either, whatever the number,
  // 0 included; the glyph stays). The kit puts the state on the same element as the fill, so a
  // failed yellow part turns grey.
  function kitArtClass(n, status, k) {
    const c = NS.KIT.components[n.kind];
    const shows = k ? (k.slots ? ' pl-counting' : ' pl-number') : '';
    return `kit-art pl${flat ? ' pf' : ''} pl-f-${c.fill}${c.outside ? ' pl-outside' : ''}${shows}${status ? ' is-' + status : ''}`;
  }

  function drawKit(g, n, state) {
    const c = NS.KIT.components[n.kind], [gx, gy] = iso(n.x, n.y, 0), s = kitScale(), [ox, oy] = kitArt().ground;
    const status = state && state.status && state.status[n.id];
    const k = kitCount(n, state), slots = k && k.slots;
    const art = el('g', {
      class: kitArtClass(n, status, k),
      transform: `translate(${r1(gx - ox * s)} ${r1(gy - oy * s)}) scale(${Math.round(s * 1e4) / 1e4})`,
      // the slot drawing reads these: filled up to the count, dashed up to the total
      style: slots ? `--pl-count: ${k.count};${k.of != null ? ` --pl-of: ${k.of};` : ''}` : null,
    }, g);
    const use = (id, cls) => el('use', { href: '#' + id, class: cls || null }, art);
    if (flat) return drawFlat(art, n, c, use);
    use('pl-shadow');
    use('pl-padd');
    use('pl-' + c.base);
    // a part that can count always carries its slots: none shows until --pl-count or --pl-of says
    // so, and a renderer that draws a part once (the video) sets them as the count changes
    if (c.count && NS.KIT.bases[c.base].slots) use(NS.KIT.bases[c.base].slots);
    use('g-' + c.glyph, 'pl-s-' + c.base);
    use('pl-xmark', 'pl-s-' + c.base);
    // the ok badge, beside the part (kitBadgeShift)
    const [bx, by] = kitBadgeShift(c.base);
    if (bx || by) el('use', { href: '#pl-badge' }, el('g', { transform: `translate(${r1(bx)} ${r1(by)})` }, art));
    else use('pl-badge');
  }

  /*
   * A kit part in the flat view: its pad (shown while active), the face-on drawing, its count slots,
   * the glyph, the red cross that takes the glyph's place on a failure, and the ok badge on its upper
   * right corner. A region (an area base) is drawn round the parts it holds instead (layout.js).
   */
  function drawFlat(art, n, c, use) {
    const b = NS.KIT.flat.bases[c.base];
    if (n.region) {
      const [gx, gy] = iso(n.x, n.y, 0), s = kitScale(), r = n.region;
      const at = (x, y) => [(x - gx) / s, (y - gy) / s];
      el('path', { class: 'pf-region', d: roundPath([at(r.x, r.y), at(r.x + r.w, r.y), at(r.x + r.w, r.y + r.h), at(r.x, r.y + r.h)], 16) }, art);
      return;
    }
    use('pf-pad-' + c.base);
    use('pf-' + c.base);
    if (c.count && b.slots) use(b.slots);
    use('g-' + c.glyph, 'pf-s-' + c.base);
    use('pf-xmark', 'pf-s-' + c.base);
    el('use', { href: '#pf-badge' }, el('g', { transform: `translate(${r1(b.badge[0])} ${r1(b.badge[1])})` }, art));
  }

  /*
   * How far the ok badge moves from the drawings' one spot (KIT.badge.at), in drawing units, so it
   * sits beside every base the same way: off the part's upper right, its circle KIT.badge.gap from
   * the outline. It slides along the line through that spot square to the parts' upper right edges
   * (they run 2 : 1), towards the part or away from it, until its edge is that far from the outline.
   * So it never lands on a laptop's screen or a cylinder's rim, and never hangs high above a lane.
   */
  const badgeShifts = {};
  function kitBadgeShift(base) {
    if (badgeShifts[base]) return badgeShifts[base];
    const b = NS.KIT.badge, sil = NS.KIT.bases[base].sil;
    if (!b) return (badgeShifts[base] = [0, 0]);
    const [px, py] = b.at, want = b.r + b.gap, ux = -1 / Math.sqrt(5), uy = 2 / Math.sqrt(5);
    // how far a point is from the outline (negative inside it)
    const away = (x, y) => {
      let edge = Infinity, inside = false;
      for (let i = 0, j = sil.length - 1; i < sil.length; j = i++) {
        const [ax, ay] = sil[j], [qx, qy] = sil[i];
        if ((ay > y) !== (qy > y) && x < ((qx - ax) * (y - ay)) / (qy - ay) + ax) inside = !inside;
        const dx = qx - ax, dy = qy - ay, t = Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy || 1)));
        edge = Math.min(edge, Math.hypot(x - ax - t * dx, y - ay - t * dy));
      }
      return inside ? -edge : edge;
    };
    const miss = (t) => away(px + ux * t, py + uy * t) - want;
    // come in from well outside (t grows towards the part) to the first point that close, then
    // halve the last step; a line that passes the part takes its closest point
    let t = -128, best = t;
    while (t < 256 && miss(t) > 0) { if (miss(t) < miss(best)) best = t; t += 2; }
    if (t >= 256) t = best;
    else for (let lo = t - 2, hi = t, k = 0; k < 30; k++) { t = (lo + hi) / 2; if (miss(t) > 0) lo = t; else hi = t; }
    return (badgeShifts[base] = [ux * t, uy * t]);
  }
  // The ok badge of a kit part on screen: its centre and radius (the layout keeps text off it).
  function kitBadge(n) {
    const c = NS.KIT.components[n.kind], b = NS.KIT.badge;
    if (!c || !b) return null;
    if (flat) {
      const [x, y] = kitPoint(n, NS.KIT.flat.bases[c.base].badge);
      return { x, y, r: NS.KIT.flat.badge.r * kitScale() };
    }
    const [sx, sy] = kitBadgeShift(c.base);
    const [x, y] = kitPoint(n, [b.at[0] + sx, b.at[1] + sy]);
    return { x, y, r: b.r * kitScale() };
  }

  // Every kit component becomes a node kind named by its id: { kind: 'agent' }. Kit ids can share a
  // name with a classic kind (service, queue, crowd), so the kit has its own table, used in a kit lesson.
  // Lessons written before the kit could count may borrow the classic tray (cubes that fill and
  // empty); new kit lessons count with the kit's own lanes and trays (kitCount). Nothing else
  // from the classic table.
  const KIT_KINDS = {};
  const KIT_BORROWS = ['tray'];
  const kindsNow = () => (look === 'kit' ? KIT_KINDS : KINDS);
  function registerKit() {
    for (const id of KIT_BORROWS) if (!NS.KIT.components[id]) KIT_KINDS[id] = KINDS[id];
    for (const [id, c] of Object.entries(NS.KIT.components)) {
      KIT_KINDS[id] = {
        kit: true, hx: 1, hy: 1, h: 0, color: 'grey', pad: 0, ownBadge: true, base: c.base,
        chipSides: c.label === 'above' ? ['above', 'below', 'right', 'left'] : ['below', 'above', 'right', 'left'],
        draw: drawKit,
        // what the drawing covers (a region covers nothing: parts stand inside it)
        sil: (n) => (n.region ? [] : [kitArt().bases[c.base].sil.map((p) => kitPoint(n, p))]),
        // the pad the kit draws under an active part (#pl-padd, or the flat base's own), wider than the part
        padSil: (n) => {
          const pad = n.region ? null : flat ? NS.KIT.flat.bases[c.base].pad : NS.KIT.pad;
          return pad ? pad.map((p) => kitPoint(n, p)) : null;
        },
      };
    }
  }

  /*
   * Draw order, back to front. A node is in front of another when it lies wholly beyond it
   * along x or along y; the middle of a long node says nothing about that, so the order is
   * worked out from the footprints.
   */
  function paintOrder(list) {
    // flat: nothing stands behind anything; regions go first, under the parts they hold
    if (flat) return list.slice().sort((a, b) => (b.region ? 1 : 0) - (a.region ? 1 : 0));
    const front = (a, b) => a.x - a.hx >= b.x + b.hx - 0.01 || a.y - a.hy >= b.y + b.hy - 0.01;
    const rest = list.slice().sort((a, b) => a.x + a.y - (b.x + b.y)), out = [];
    while (rest.length) {
      let i = rest.findIndex((a) => !rest.some((b) => b !== a && front(a, b) && !front(b, a)));
      if (i < 0) i = 0;
      out.push(rest.splice(i, 1)[0]);
    }
    return out;
  }

  /*
   * Node kinds. `face` says where the node's own name is written: 'front' (on the front of a
   * block, under the icon on its top), 'drum' (the same on a cylinder), 'lane' (along a queue)
   * or 'left' (slanted along the left face of a tray or a cube).
   * Kinds without a face, and names that do not fit, get a name tag beside the node, tried in the
   * order of `chipSides` (default: above, below, right, left). `top` is how high the node reaches.
   * `sil` is what the node covers on screen, as convex polygons: the overlap audit works on these.
   */
  const boxSil = (n) => [dropped(hex(n, Math.max(n.h, n.top)))];
  const KINDS = {
    client: { hx: 0.95, hy: 0.75, h: 0.16, top: 1.45, color: 'grey', draw: drawClient, sil: (n) => { const Q = screenQuad(n); return [dropped(hex(n, n.h)), [Q(0, 0), Q(1, 0), Q(1, 1), Q(0, 1)]]; } },
    person: { hx: 0.3, hy: 0.3, h: 1.1, top: 1.15, color: 'violet', draw: drawPerson, sil: (n) => [boxPoly(figureBox(n.x, n.y, 0, 1))] },
    crowd: { hx: 1.45, hy: 1.45, h: 0.16, top: 1.12, color: 'grey', chipSides: ['below', 'left', 'right', 'above'], draw: drawCrowd, sil: boxSil },
    service: { hx: 1.15, hy: 1.15, h: 1.05, face: 'front', icon: 'server', color: 'blue', draw: drawBlock, sil: boxSil },
    worker: { hx: 1.0, hy: 1.0, h: 0.9, face: 'front', icon: 'gear', color: 'green', draw: drawBlock, sil: boxSil },
    external: { hx: 1.15, hy: 1.15, h: 1.05, face: 'front', icon: 'cloud', color: 'sand', draw: drawBlock, sil: boxSil },
    cache: { hx: 1.0, hy: 1.0, h: 0.7, face: 'front', icon: 'bolt', color: 'orange', draw: drawBlock, sil: boxSil },
    db: { r: 1.15, h: 1.25, face: 'drum', icon: 'db', color: 'violet', draw: drawDb, sil: (n) => {
      const { rx, ry, cx, yb, yt } = drum(n), p = [];
      for (let i = 0; i <= 8; i++) p.push([cx + rx * Math.cos(Math.PI + (i * Math.PI) / 8), yt + ry * Math.sin(Math.PI + (i * Math.PI) / 8)]);
      for (let i = 0; i <= 8; i++) p.push([cx + rx * Math.cos((i * Math.PI) / 8), yb + SHADOW + ry * Math.sin((i * Math.PI) / 8)]);
      return [p];
    } },
    queue: { hx: 0.62, hy: 1.9, h: 0, top: 0.16, face: 'lane', color: 'grey', chipSides: ['below', 'left', 'right', 'above'], draw: drawLane, sil: (n) => [hex(n, n.top)] },
    dlq: { hx: 0.62, hy: 1.55, h: 0, top: 0.16, face: 'lane', color: 'red', chipSides: ['below', 'left', 'right', 'above'], draw: drawLane, sil: (n) => [hex(n, n.top)] },
    tray: { cols: 1, rows: 1, h: 0.9, face: 'left', color: 'grey', pad: 0, noteAt: 'corners', draw: drawTray, sil: boxSil },
    cube: { hx: 0.5, hy: 0.5, h: 1.0, round: 4, face: 'left', color: 'grey', pad: 0, draw: drawCube, sil: boxSil },
  };
  const COLORS = ['blue', 'green', 'sand', 'orange', 'violet', 'pink', 'grey', 'red'];

  function normalizeNode(id, raw) {
    const table = kindsNow();
    const kind = table[raw.kind] ? raw.kind : 'service';
    const k = table[kind];
    const n = Object.assign({ id, kind }, k, raw);
    if (k.kit && flat) {
      // a flat drawing has a fixed size too: the half width and height of its box, and its top edge
      // as a height (z runs up the screen). A region is sized round the parts it holds (layout.js).
      const b = NS.KIT.flat.bases[k.base], s = kitScale();
      if (k.base === 'area') Object.assign(n, { region: {}, x: raw.x || 0, y: raw.y || 0 });
      n.hx = (b.half[0] * s) / KX;
      n.hy = (b.half[1] * s) / KY;
      n.h = n.top = (b.top * s) / U;
      return n;
    }
    if (k.kit) {
      // a kit drawing has a fixed size: its height comes from the drawing, not from lesson.js
      n.hx = n.hy = 1;
      n.h = n.top = (NS.KIT.bases[k.base].top * kitScale()) / U;
      return n;
    }
    if (kind === 'tray') {
      // a tray is as large as its cells
      n.cols = Math.max(1, Math.round(n.cols));
      n.rows = Math.max(1, Math.round(n.rows));
      const size = traySize(n.cols, n.rows);
      n.hx = raw.hx || size.hx;
      n.hy = raw.hy || size.hy;
      n.top = raw.top != null ? raw.top : n.h + TRAY.rise;
      return n;
    }
    n.r = n.r || 0.85;
    n.hx = n.hx || n.r;
    n.hy = n.hy || n.r;
    n.top = raw.top != null ? raw.top : k.top != null ? k.top : n.h;
    return n;
  }

  // The floor under a node, a little wider than its footprint: the highlight of an active node.
  // Kinds that show "active" on themselves (trays, cubes) have no highlight: `pad: 0`.
  const padPoly = (n) => {
    const m = NS.KINDS[n.kind].pad === 0 ? 0 : PAD;
    return [iso(n.x - n.hx - m, n.y - n.hy - m), iso(n.x + n.hx + m, n.y - n.hy - m), iso(n.x + n.hx + m, n.y + n.hy + m), iso(n.x - n.hx - m, n.y + n.hy + m)];
  };

  /* ---------- parts every renderer draws the same way ---------- */

  // A paper tag: the box every name, note and packet label is written in, on a hard ink shadow.
  function tag(parent, r, cls, rx) {
    const g = el('g', { class: 'tag ' + (cls || '') }, parent);
    const a = { x: r1(r.x), width: r1(r.w), height: r1(r.h), rx: rx == null ? r1(r.h / 2) : rx };
    el('rect', Object.assign({ class: 'tag-shadow', y: r1(r.y + 2) }, a), g);
    el('rect', Object.assign({ class: 'tag-box', y: r1(r.y) }, a), g);
    return g;
  }

  /*
   * A node's name tag as one state shows it (`t` is layout.nameTag(n, state)): the name, and, for a
   * kit lane or tray counting past its slots, the number in a black chip after it (.tag-n). M is
   * the layout's text metrics. The page and the video both draw name tags with this.
   */
  function nameTag(parent, n, t, M) {
    // a region's name is a tab on its corner (the flat view)
    const g = tag(parent, t.rect, n.region ? 'chip label tab' : 'chip label');
    el('text', { x: r1(t.textX), y: r1(t.rect.y + t.rect.h / 2 + M.font * 0.35), 'text-anchor': 'middle' }, g).textContent = n.name.text;
    if (t.num) {
      const r = t.numRect, ng = el('g', { class: 'tag-n' }, g);
      el('rect', { x: r1(r.x), y: r1(r.y), width: r1(r.w), height: r1(r.h), rx: r1(r.h / 2) }, ng);
      el('text', { x: r1(r.x + r.w / 2), y: r1(r.y + r.h / 2 + M.numFont * 0.345), 'text-anchor': 'middle', style: `font-size:${r1(M.numFont)}px` }, ng).textContent = t.num;
    }
    return g;
  }

  /*
   * A burst marks the part a failure lands on (or a `burst` item of seq()): a ring on the floor
   * round the part's footprint that widens and fades as `t` runs from 0 to 1. It lies on the floor,
   * under every part, so it never covers one. The page and the video both draw bursts with this:
   * the attributes of an <ellipse class="burst kind-...">.
   */
  function burstRing(n, t) {
    if (flat) {
      // flat: a rounded ring round the part's box
      const [cx, cy] = iso(n.x, n.y, 0), g = 0.3 + 1.2 * t;
      return { cx: r1(cx), cy: r1(cy), rx: r1((n.hx + g) * KX), ry: r1((n.hy + g) * KY), opacity: r1(Math.max(0, 1 - t)) };
    }
    const [cx, cy] = iso(n.x, n.y, 0), r = (Math.hypot(n.hx, n.hy) + 0.25 + 1.2 * t) * Math.SQRT2;
    return { cx: r1(cx), cy: r1(cy), rx: r1(r * KX), ry: r1(r * KY), opacity: r1(Math.max(0, 1 - t)) };
  }

  // An arrow head whose tip is the end (or the start) of a line.
  function arrowHead(parent, l, atStart) {
    const total = line.length(l);
    const { p, u } = line.at(l, atStart ? 0 : total);
    const d = atStart ? [-u[0], -u[1]] : u, len = 8.5, half = 3.7;
    const bx = p[0] - d[0] * len, by = p[1] - d[1] * len;
    return el('path', { class: 'link-head', d: `M${P(p)}L${r1(bx - d[1] * half)} ${r1(by + d[0] * half)}L${r1(bx + d[1] * half)} ${r1(by - d[0] * half)}Z` }, parent);
  }

  const turn = (u) => Math.round((Math.atan2(u[1], u[0]) * 180) / Math.PI * 100) / 100;

  // The arrows a link shows: its own `arrows`, else its kit connection's, else by classic style.
  function linkArrows(l) {
    const kit = look === 'kit' && NS.KIT ? NS.KIT.connections[l.style] : null;
    return l.arrows || (kit ? kit.arrows : l.style === 'sync' || l.style === 'external' ? 'both' : 'end');
  }

  /*
   * One link, drawn into `g` along `path` (a hop from layout.js): its line, the marks the kit draws
   * along some lines, its arrow heads, and the cross on a failed dependency. The page and the video
   * both draw links with this. `opts.fail` marks a dependency whose needed part has failed.
   *   double (stream)    an inner channel down the line
   *   stop-bar (blocked) a bar across the middle
   *   ticked (depends)   short strokes across the line, an open arrow head at the part needed
   *   chevron (copy)     a chevron every few px pointing from the source to the copy
   * Returns the line, the heads and the cross, for a renderer that animates them.
   */
  function drawLink(g, path, l, opts = {}) {
    const kit = look === 'kit' && NS.KIT ? NS.KIT.connections[l.style] : null;
    const arrows = linkArrows(l), open = arrows === 'open-end';
    const body = line.slice(path.pts, arrows === 'both' ? 5 : 0, path.len - (arrows === 'none' ? 0 : open ? 1 : 5));
    const d = roundPath(body, 9, false);
    const out = { line: el('path', { class: 'link-line', d }, g), heads: [], marks: [], cross: null, body };
    if (kit && kit.channel) out.marks.push(el('path', { class: 'link-channel', d }, g));
    if (kit && kit.bar) {
      const { p, u } = line.at(path.pts, path.len / 2);
      out.marks.push(el('path', { class: 'link-bar', d: `M${r1(p[0] - u[1] * 12)} ${r1(p[1] + u[0] * 12)}L${r1(p[0] + u[1] * 12)} ${r1(p[1] - u[0] * 12)}` }, g));
    }
    if (kit && kit.ticks && path.len > 40) {
      // the ticks start just after the dependent part and stop short of the arrow head
      out.marks.push(el('path', { class: 'link-tick', d: roundPath(line.slice(path.pts, 7, path.len - 17), 9, false) }, g));
    }
    if (kit && kit.chevrons) {
      // where the path turns a corner a chevron would sit on the bend: leave that one out
      const bends = [];
      for (let i = 1, s = 0; i < path.pts.length - 1; i++) { s += Math.hypot(path.pts[i][0] - path.pts[i - 1][0], path.pts[i][1] - path.pts[i - 1][1]); bends.push(s); }
      for (let s = kit.chevrons; s < path.len - 20; s += kit.chevrons) {
        if (bends.some((b) => Math.abs(b - s) < 12)) continue;
        const { p, u } = line.at(path.pts, s);
        out.marks.push(el('use', { href: '#cp-ch', class: 'link-chev', transform: `translate(${r1(p[0])} ${r1(p[1])}) rotate(${turn(u)})` }, g));
      }
    }
    if (open) {
      const { p, u } = line.at(path.pts, path.len);
      out.heads.push(el('use', { href: '#ah-open', class: 'link-open', transform: `translate(${r1(p[0])} ${r1(p[1])}) rotate(${turn(u)})` }, g));
    } else if (arrows !== 'none') out.heads.push(arrowHead(g, path.pts, false));
    if (arrows === 'both') out.heads.push(arrowHead(g, path.pts, true));
    if (kit && kit.ticks) {
      // a failed dependency: the line goes red and carries the kit's cross in its middle
      const { p } = line.at(path.pts, path.len / 2);
      out.cross = el('use', { href: '#ln-xb', class: 'link-x', transform: `translate(${r1(p[0])} ${r1(p[1])})`, visibility: opts.fail ? null : 'hidden' }, g);
    }
    return out;
  }
  // A dependency fails with the part it needs: the link's `to` has status error.
  const linkFails = (l, status) => {
    const kit = look === 'kit' && NS.KIT ? NS.KIT.connections[l.style] : null;
    return !!(kit && kit.ticks && status && status[l.to] === 'error');
  };

  // A packet: requests and responses are dots, events and dead letters are squares, a batch is three dots.
  // A failure in a kit lesson carries the kit's cross.
  function packetShape(parent, kind, s = 1) {
    if (kind === 'event' || kind === 'dead') return el('rect', { class: 'dot', x: r1(-4.9 * s), y: r1(-4.9 * s), width: r1(9.8 * s), height: r1(9.8 * s), rx: r1(look === 'kit' ? 0 : 2.4 * s) }, parent);
    if (kind === 'batch') {
      const g = el('g', { class: 'dot-batch' }, parent);
      for (const dx of [-8, 0, 8]) el('circle', { class: 'dot', cx: r1(dx * s), r: r1(4.2 * s) }, g);
      return g;
    }
    const dot = el('circle', { class: 'dot', r: r1((look === 'kit' && kind === 'error' ? 6.5 : 5.5) * s) }, parent);
    if (look === 'kit' && kind === 'error') el('path', { class: 'dot-x', d: `M${r1(-2.6 * s)} ${r1(-2.6 * s)}l${r1(5.2 * s)} ${r1(5.2 * s)}M${r1(2.6 * s)} ${r1(-2.6 * s)}l${r1(-5.2 * s)} ${r1(5.2 * s)}` }, parent);
    return dot;
  }

  // A kit lesson may name packets by their kit ids: request, response, event, failure, batch.
  const PACKET_ALIAS = { request: 'req', response: 'res', failure: 'error' };

  /*
   * seq(...flows): lay packets out one after another.
   * Each item: { from, to, kind, label, dur } or { burst: nodeId, kind }.
   * `with: true` starts an item together with the previous one; `wait` adds a pause before it.
   */
  function seq(...items) {
    let cursor = 0, prevStart = 0;
    return items.map((it) => {
      if (PACKET_ALIAS[it.kind]) it = Object.assign({}, it, { kind: PACKET_ALIAS[it.kind] });
      const dur = it.dur || (it.burst ? 700 : 1100);
      const start = it.with ? prevStart : cursor + (it.wait != null ? it.wait : 140);
      cursor = Math.max(cursor, start + dur + (it.kind === 'error' || it.kind === 'dead' ? 450 : 0));
      prevStart = start;
      return Object.assign({}, it, { at: start, dur });
    });
  }

  /*
   * Steps are cumulative: `add` / `remove` change which nodes are on screen, `metrics`, `queues`
   * (messages waiting in a queue), `counts` (cubes on a tray, or the count on a kit lane or tray)
   * and `of` (the total a kit lane or tray counts against) carry forward.
   * `status`, `notes` and `flows` belong to one step only.
   */
  function foldStates(steps) {
    const out = [];
    let visible = new Set(), metrics = {}, queues = {}, counts = {}, of = {};
    for (const s of steps) {
      visible = new Set(visible);
      (s.add || []).forEach((id) => visible.add(id));
      (s.remove || []).forEach((id) => visible.delete(id));
      metrics = Object.assign({}, metrics, s.metrics || {});
      queues = Object.assign({}, queues, s.queues || {});
      counts = Object.assign({}, counts, s.counts || {});
      of = Object.assign({}, of, s.of || {});
      // what the step is about: the parts it adds, lights, moves packets between, notes or counts on
      // (a narrow screen keeps these in view when the whole step does not fit; scene.js)
      const focus = new Set(s.add || []);
      for (const [id, st] of Object.entries(s.status || {})) if (st !== 'dim') focus.add(id);
      for (const f of s.flows || []) for (const id of [f.from, f.to, f.burst]) if (id) focus.add(id);
      for (const n of s.notes || []) focus.add(n.node);
      for (const id of Object.keys(s.counts || {}).concat(Object.keys(s.of || {}))) focus.add(id);
      out.push({ visible, metrics, queues, counts, of, status: s.status || {}, notes: s.notes || [], flows: s.flows || [], focus: [...focus].filter((id) => visible.has(id)) });
    }
    return out;
  }

  /*
   * Beats: a step's fields describe its final picture; a beat holds one thing of that picture back
   * until the sentence it belongs to is spoken (or, with the voice off, read). See "Beats" in
   * references/lesson-format.md. Pure, so the page, the checks and the video share it.
   *   { sentence: 2, action: 'reveal', node: 'agent' }   a part the step adds appears
   *   { sentence: 3, action: 'focus', node: 'model' }    the part's status (active) lights up
   *   { sentence: 3, action: 'state', node: 'program' }  the part's status (ok, error, dim) or count changes
   *   { sentence: 4, action: 'note', note: 0 }           the step's note number 0 appears
   *   { sentence: 4, action: 'send', flow: 1 }           the step's packet number 1 travels, once
   * beatHold(beats, landed): what is still held back once the first `landed` beats have landed.
   */
  function beatHold(beats, landed) {
    const hold = { nodes: new Set(), status: new Set(), notes: new Set(), flows: new Set() };
    (beats || []).forEach((b, k) => {
      if (k < landed) return;
      if (b.action === 'reveal') hold.nodes.add(b.node);
      else if (b.action === 'focus' || b.action === 'state') hold.status.add(b.node);
      else if (b.action === 'note') hold.notes.add(b.note);
      else if (b.action === 'send') hold.flows.add(b.flow);
    });
    return hold;
  }

  // The sentences of a step card's body, as the voice script splits them (the same rule as
  // facts.sentences in the teaching plugin): code is written `name`, so a full stop inside a code
  // name never splits. Background paragraphs (<p class="background">) are not part of the card.
  const SENTENCE = /(?<=[.!?])["')\]]?\s+(?=[A-Z`"'(])/;
  const ENTITY = { amp: '&', lt: '<', gt: '>', quot: '"', '#39': "'", '#x27': "'", nbsp: ' ' };
  const plain = (html) => String(html || '').replace(/<code>([\s\S]*?)<\/code>/g, '`$1`').replace(/<[^>]+>/g, ' ')
    .replace(/&(amp|lt|gt|quot|#39|#x27|nbsp);/g, (m, k) => ENTITY[k]).replace(/\s+/g, ' ').trim();
  function bodySentences(body) {
    const paras = String(body || '').replace(/<p\s+class="background"[^>]*>[\s\S]*?<\/p>/g, '').split(/<\/p>/);
    const out = [];
    for (const p of paras) for (const s of plain(p).split(SENTENCE)) if (s.trim()) out.push(s.trim());
    return out;
  }
  // Reading pace, for beats with the voice off: a beat lands when a reader who started with the
  // title reaches its sentence (READ_LEAD, then READ_MS a word). Milliseconds from the step's start.
  const READ_MS = 300, READ_LEAD = 800;
  const wordCount = (t) => String(t).split(/\s+/).filter(Boolean).length;
  function readTimes(step) {
    const before = [wordCount(plain(step.title))];
    for (const s of bodySentences(step.body)) before.push(before[before.length - 1] + wordCount(s));
    // before[n - 1] is the words read before body sentence n
    return (step.beats || []).map((b) => READ_LEAD + READ_MS * (before[Math.min(before.length - 1, Math.max(0, b.sentence - 1))] || 0));
  }

  /* ---------- code scenes (plan/15 part B; reference sheet section E) ----------
   * A step may show code instead of the diagram (step.scene = { kind: 'code', file, lines, mark,
   * console: { run: [...] } }): an editor, and a console with the program's real output, which
   * scripts/code_runs.py writes to code-runs.js (window.LESSON_RUNS). Drawn in the pixels of a
   * 1920 x 1080 film frame, under the film's title in its text column: the film shows it at that
   * size, the page fits it to its frame. JetBrains Mono's letters are 0.6 em wide, so every width
   * here is exact, and the build check and the film audit measure the same drawing.
   */
  const CODE = {
    area: { x: 192, y: 300, w: 1536, h: 740 },
    // the editor and console, as one group, are centred in the frame and may be as wide as it holds
    // with these margins: the editor grows to its longest line (at least edW), the console to its
    // longest row (at least conW), side by side while they fit, else the console goes below
    frame: { w: 1920, margin: 120 },
    font: 34, ch: 0.6, pitch: 62, bar: 58, top: 16, bottom: 24, gutter: 100, num: 64, right: 28,
    edW: 960, conW: 536, gap: 40, radius: 16, depth: 8, label: 28, markBar: 8,
    con: { font: 30, prompt: 32, pitch: 44, first: 104, padX: 28, bottom: 30, labelAt: 50 },
  };
  const PY_KEYWORDS = new Set(('False None True and as assert async await break class continue def del elif else except ' +
    'finally for from global if import in is lambda nonlocal not or pass raise return try while with yield').split(' '));
  // A line of Python in coloured pieces, each at its column: keywords and decorators bold, strings
  // green, comments dim, the rest in the code ink.
  function codeTokens(text) {
    const out = [];
    const re = /([rRbBuUfF]{0,2}(?:"(?:[^"\\]|\\.)*"?|'(?:[^'\\]|\\.)*'?))|(#.*$)|(@[A-Za-z_][\w.]*)|([A-Za-z_]\w*)|(\s+)|([^\sA-Za-z_#"'@]+|.)/g;
    let m;
    while ((m = re.exec(text))) {
      if (m[5]) continue;
      const kind = m[1] ? 'str' : m[2] ? 'com' : m[3] ? 'deco' : m[4] ? (PY_KEYWORDS.has(m[4]) ? 'kw' : 'name') : 'ink';
      out.push({ text: m[0], col: m.index, kind });
    }
    return out;
  }
  // What identifies one run: the file, the program and what is typed at the prompt. code_runs.py
  // writes the same string (json.dumps with separators (',', ':') and ensure_ascii off).
  const runKey = (scene) => JSON.stringify([scene.file, scene.lines, (scene.console || {}).run || []]);
  // The console of a code step: what is typed at the prompt and what the program printed, from
  // code-runs.js. state: 'none' (no console), 'ok', 'missing' (no code-runs.js), 'stale' (the code
  // or the input changed since it ran).
  function codeConsole(scene, runs) {
    if (!scene || !scene.console) return { state: 'none', rows: null };
    runs = runs === undefined ? (typeof window !== 'undefined' ? window.LESSON_RUNS : null) : runs;
    if (!runs || !Array.isArray(runs.runs)) return { state: 'missing', rows: [] };
    const hit = runs.runs.find((r) => r.key === runKey(scene));
    if (!hit) return { state: 'stale', rows: [] };
    return { state: 'ok', rows: hit.output.map((r) => ({ text: r.text, kind: r.kind })) };
  }
  // The console rows a code scene draws: what code-runs.js holds, a line saying to run
  // code_runs.py when it is missing or stale, or null for no console.
  function codeRows(scene, runs) {
    const con = codeConsole(scene, runs);
    return con.state === 'ok' ? con.rows : con.state === 'none' ? null
      : [{ text: con.state === 'missing' ? 'not run yet: run code_runs.py' : 'out of date: run code_runs.py', kind: 'out' }];
  }
  // The run a code step belongs to: it and the code steps right before and after it that show the
  // same file. They share one editor and console place, so a cut or fade between them moves nothing.
  function codeRun(steps, i) {
    const sc = (k) => (steps[k] && steps[k].scene && steps[k].scene.kind === 'code' ? steps[k].scene : null);
    const me = sc(i);
    if (!me) return null;
    let a = i, b = i;
    while (sc(a - 1) && sc(a - 1).file === me.file) a -= 1;
    while (sc(b + 1) && sc(b + 1).file === me.file) b += 1;
    const out = [];
    for (let k = a; k <= b; k += 1) out.push(sc(k));
    return out;
  }
  // Where everything of a code scene goes, and what does not fit (issues: one sentence each).
  // rows: the console's rows ({ text, kind: in | out | value }), or null for no console. The editor
  // is as wide as its longest line (at least CODE.edW), the console as its longest row (at least
  // CODE.conW); the two sit side by side while they fit the frame's width inside its margins, else
  // the console goes under the editor. The group is centred in the frame's width and in the area's
  // height, as the camera centres a diagram.
  // run (codeRun): the code steps of the same file in a row. The place is laid out for all of them:
  // the editor as wide and tall as the run's widest and longest code, the console's room kept where
  // any of them has a console. Each step draws its own lines and console in that one place.
  function codeLayout(scene, rows, run) {
    const A = CODE.area, C = CODE.con, F = CODE.frame, lines = scene.lines || [], n = lines.length, cw = CODE.font * CODE.ch;
    const issues = [];
    const most = F.w - 2 * F.margin;                                   // the widest the group may be
    const others = (run || []).filter((s) => s && s !== scene);
    const allLines = [lines].concat(others.map((s) => s.lines || []));
    const allRows = [rows].concat(others.map((s) => codeRows(s))).filter(Boolean);
    const longest = Math.max(0, ...allLines.map((ls) => Math.max(0, ...ls.map((l) => l.length))));
    const nBox = Math.max(...allLines.map((ls) => ls.length));
    const edW = Math.min(most, Math.max(CODE.edW, Math.ceil(CODE.gutter + longest * cw + CODE.right)));
    const edH = CODE.bar + CODE.top + nBox * CODE.pitch + CODE.bottom;
    const hasCon = allRows.length > 0;
    const conH = hasCon ? Math.max(...allRows.map((rs) => C.first + C.pitch * Math.max(0, rs.length - 1) + C.bottom)) : 0;
    const rowW = (r) => r.text.length * (r.kind === 'in' ? C.prompt : C.font) * CODE.ch;
    const conNeed = hasCon ? Math.ceil(Math.max(0, ...allRows.map((rs) => Math.max(0, ...rs.map(rowW)))) + 2 * C.padX) : 0;
    const beside = !hasCon || edW + CODE.gap + Math.max(CODE.conW, conNeed) <= most;
    const conW = !hasCon ? 0 : beside ? Math.max(CODE.conW, conNeed) : Math.min(most, Math.max(edW, conNeed));
    const groupW = !hasCon ? edW : beside ? edW + CODE.gap + conW : Math.max(edW, conW);
    const groupH = !hasCon ? edH : beside ? Math.max(edH, conH) : edH + CODE.depth + CODE.gap + conH;
    const x0 = Math.round((F.w - groupW) / 2);
    const top = A.y + Math.max(0, Math.round((A.h - groupH - CODE.depth) / 2));
    const ed = { x: x0, y: top, w: edW, h: edH };
    const fits = Math.floor((ed.w - CODE.gutter - CODE.right) / cw);
    const holds = Math.floor((most - CODE.gutter - CODE.right) / cw);
    const rowsOf = (top) => lines.map((text, i) => {
      const y = top + CODE.bar + CODE.top + i * CODE.pitch;
      return { text, top: y, base: y + 44, x: ed.x + CODE.gutter, w: text.length * cw };
    });
    const out = { ed, lines: rowsOf(ed.y), con: null, rows: [], issues, fits, beside };
    out.lines.forEach((l, i) => {
      if (l.text.length > fits) issues.push(`line ${i + 1} is ${l.text.length} characters; the editor holds ${holds} at ${CODE.font} px (the frame's width): split the line`);
      if (/\t/.test(l.text)) issues.push(`line ${i + 1} has a tab; indent with spaces`);
    });
    if (scene.mark && lines[scene.mark - 1] != null && lines[scene.mark - 1].trim() === '') issues.push(`the mark is on line ${scene.mark}, a blank line; mark a line with code on it`);
    const tallest = Math.floor((A.h - CODE.bar - CODE.top - CODE.bottom - CODE.depth) / CODE.pitch);
    if (ed.y + ed.h + CODE.depth > A.y + A.h) issues.push(`${nBox} lines do not fit the editor's height; it holds ${tallest}`);
    if (rows) {
      const ownH = C.first + C.pitch * Math.max(0, rows.length - 1) + C.bottom;
      const con = beside ? { x: ed.x + ed.w + CODE.gap, y: top, w: conW, h: ownH } : { x: x0, y: top + edH + CODE.depth + CODE.gap, w: conW, h: ownH };
      out.con = con;
      out.rows = rows.map((r, k) => {
        const size = r.kind === 'in' ? C.prompt : C.font;
        return Object.assign({}, r, { size, x: con.x + C.padX, base: con.y + C.first + C.pitch * k, w: r.text.length * size * CODE.ch });
      });
      out.rows.forEach((r, k) => {
        if (r.x + r.w > con.x + con.w - C.padX) issues.push(`console row ${k + 1} ("${r.text.slice(0, 24)}") is ${r.text.length} characters; the console holds ${Math.floor((con.w - 2 * C.padX) / (r.size * CODE.ch))} at ${r.size} px`);
      });
      if (con.y + con.h + CODE.depth > A.y + A.h) issues.push(beside ? `the console's ${rows.length} rows do not fit its height`
        : `the editor is too wide for the console beside it, and with the console under it the ${nBox} lines and ${rows.length} console rows do not fit the frame's height: shorten the longest line to ${Math.floor((most - CODE.gap - Math.max(CODE.conW, conNeed) - CODE.gutter - CODE.right) / cw)} characters, or show fewer lines`);
      const apart = con.x >= ed.x + ed.w || ed.x >= con.x + con.w || con.y >= ed.y + ed.h + CODE.depth || ed.y >= con.y + con.h + CODE.depth;
      if (!apart) issues.push('the editor and the console overlap');
    }
    // every size of text it draws, in frame px
    out.sizes = [{ what: 'the file name', px: CODE.label }, { what: 'the code', px: CODE.font }]
      .concat(rows ? [{ what: 'the console label', px: CODE.label }].concat(out.rows.map((r) => ({ what: 'the console', px: r.size }))) : []);
    // the group's box, with the console's room a run keeps (the page frames it, so the camera holds still too)
    out.box = { x: x0, y: top, w: groupW, h: groupH + CODE.depth };
    return out;
  }
  // A rounded box, with its side band below it (the flat view's one hint of depth).
  function codeBox(g, r, cls) {
    el('rect', { class: 'cs-side', x: r.x, y: r.y + CODE.depth, width: r.w, height: r.h, rx: CODE.radius }, g);
    return el('rect', { class: cls, x: r.x, y: r.y, width: r.w, height: r.h, rx: CODE.radius }, g);
  }
  function codeText(g, x, y, size, text, cls, anchor) {
    const t = el('text', { class: cls, x: r1(x), y: r1(y), 'font-size': size, 'text-anchor': anchor || null }, g);
    t.textContent = text;
    return t;
  }
  /*
   * Draw a code scene into `parent`. Returns the parts a film moves: lines (one group a line),
   * mark (the yellow band and bar; moved with markAt(line), hidden with markAt(null)), rows (one
   * text a console row) and the console box.
   */
  function drawCode(parent, scene, rows, geo) {
    geo = geo || codeLayout(scene, rows);
    const g = el('g', { class: 'code-scene' }, parent);
    const ed = geo.ed, cw = CODE.font * CODE.ch;
    codeBox(g, ed, 'cs-box');
    el('path', { class: 'cs-bar', d: `M${ed.x + CODE.radius} ${ed.y}H${ed.x + ed.w - CODE.radius}A${CODE.radius} ${CODE.radius} 0 0 1 ${ed.x + ed.w} ${ed.y + CODE.radius}V${ed.y + CODE.bar}H${ed.x}V${ed.y + CODE.radius}A${CODE.radius} ${CODE.radius} 0 0 1 ${ed.x + CODE.radius} ${ed.y}Z` }, g);
    for (let i = 0; i < 3; i++) el('circle', { class: 'cs-dot', cx: ed.x + 30 + i * 26, cy: ed.y + CODE.bar / 2, r: 8 }, g);
    if (scene.file) codeText(g, ed.x + ed.w / 2, ed.y + 39, CODE.label, scene.file, 'cs-file', 'middle');
    // the marked line: a yellow tint across the editor and a yellow bar at its left edge
    const mark = el('g', { class: 'cs-mark' }, g);
    el('rect', { class: 'cs-band', x: ed.x, y: 0, width: ed.w, height: CODE.pitch }, mark);
    el('rect', { class: 'cs-markbar', x: ed.x, y: 0, width: CODE.markBar, height: CODE.pitch }, mark);
    const markTop = (line) => (line && geo.lines[line - 1] ? geo.lines[line - 1].top : null);
    const markAt = (line) => {
      const y = markTop(line);
      mark.setAttribute('visibility', y == null ? 'hidden' : 'visible');
      if (y != null) mark.setAttribute('transform', `translate(0 ${r1(y)})`);
    };
    markAt(scene.mark);
    const lines = geo.lines.map((l, i) => {
      const lg = el('g', { class: 'cs-line' }, g);
      codeText(lg, ed.x + CODE.num, l.base, CODE.font, String(i + 1), 'cs-num', 'end');
      if (l.text.trim()) {
        const t = el('text', { class: 'cs-code', y: r1(l.base), 'font-size': CODE.font }, lg);
        for (const tok of codeTokens(l.text)) el('tspan', { class: 'cs-' + tok.kind, x: r1(l.x + tok.col * cw) }, t).textContent = tok.text;
      }
      return lg;
    });
    let con = null, conRows = [];
    if (geo.con) {
      con = el('g', { class: 'cs-console' }, g);
      codeBox(con, geo.con, 'cs-box');
      codeText(con, geo.con.x + CODE.con.padX, geo.con.y + CODE.con.labelAt, CODE.label, 'console', 'cs-label');
      conRows = geo.rows.map((r) => codeText(con, r.x, r.base, r.size, r.text, r.kind === 'in' ? 'cs-in' : r.kind === 'value' ? 'cs-val' : 'cs-out'));
    }
    return { g, geo, lines, mark, markAt, markTop, console: con, rows: conRows };
  }

  /* ---------- scene parts shared by the timeline and the screen (plan/15 part B) ----------
   * Drawn like the code scene: in the pixels of a 1920 x 1080 film frame, in the area under the
   * title (CODE.area), from the kit's tokens (import_kit.py SCENE_CSS). Text is measured as it is
   * drawn: bold Instrument Sans with the layout's letter table (looked up when called, since
   * layout.js loads after this file), JetBrains Mono at 0.6 em a letter.
   */
  const sansW = (s, px) => NS.Layout.metrics(px, { theme: 'kit' }).text(String(s));
  const monoW = (s, px) => String(s).length * px * CODE.ch;
  const box = (x, y, w, h) => ({ x, y, w, h });
  const meets = (a, b, gap = 0) => a.x < b.x + b.w + gap && b.x < a.x + a.w + gap && a.y < b.y + b.h + gap && b.y < a.y + a.h + gap;
  // the text boxes a scene draws: { r, what, own } where own names the shape it sits on, if any
  function textBox(x, base, w, px, anchor) {
    const left = anchor === 'middle' ? x - w / 2 : anchor === 'end' ? x - w : x;
    return box(left, base - px * 0.78, w, px);
  }
  // Every text that touches another text or a shape it does not sit on, one sentence each.
  function clashes(texts, shapes) {
    const out = [];
    texts.forEach((a, i) => {
      for (const b of texts.slice(i + 1)) if (meets(a.r, b.r, 4)) out.push(`${a.what} and ${b.what} overlap`);
      for (const s of shapes) if (s.id !== a.own && meets(a.r, s.r, 4)) out.push(`${a.what} runs into ${s.what}`);
    });
    return out;
  }
  const rrPath = (x, y, w, h, r) => `M${r1(x + r)} ${r1(y)}H${r1(x + w - r)}A${r} ${r} 0 0 1 ${r1(x + w)} ${r1(y + r)}V${r1(y + h - r)}A${r} ${r} 0 0 1 ${r1(x + w - r)} ${r1(y + h)}H${r1(x + r)}A${r} ${r} 0 0 1 ${r1(x)} ${r1(y + h - r)}V${r1(y + r)}A${r} ${r} 0 0 1 ${r1(x + r)} ${r1(y)}Z`;
  // a part with the flat view's side band under it
  function solidBox(g, r, rad, cls, side) {
    el('path', { class: side || 'sc-side', d: rrPath(r.x, r.y + CODE.depth, r.w, r.h, rad) }, g);
    return el('path', { class: cls, d: rrPath(r.x, r.y, r.w, r.h, rad) }, g);
  }
  // the kit's green tick and red cross in a circle (the sheet's states)
  function okMark(g, cx, cy, rad, cls) {
    const m = el('g', { class: cls || 'sc-ok' }, g);
    el('circle', { cx: r1(cx), cy: r1(cy), r: rad }, m);
    const k = rad / 15;
    el('path', { d: `M${r1(cx - 7 * k)} ${r1(cy)}l${r1(4.5 * k)} ${r1(5.5 * k)}l${r1(10 * k)} ${r1(-11 * k)}` }, m);
    return m;
  }
  function failMark(g, cx, cy, rad) {
    const m = el('g', { class: 'sc-fail' }, g), d = rad * 0.4;
    el('circle', { cx: r1(cx), cy: r1(cy), r: rad }, m);
    el('path', { d: `M${r1(cx - d)} ${r1(cy - d)}L${r1(cx + d)} ${r1(cy + d)}M${r1(cx + d)} ${r1(cy - d)}L${r1(cx - d)} ${r1(cy + d)}` }, m);
    return m;
  }
  function sceneText(g, x, y, px, text, cls, anchor) {
    const t = el('text', { class: cls, x: r1(x), y: r1(y), 'font-size': px, 'text-anchor': anchor || null }, g);
    t.textContent = text;
    return t;
  }

  /* ---------- timeline scenes (reference sheet section F) ----------
   * step.scene = { kind: 'timeline', lanes: [{ id, label }], until, unit, bars: [{ lane, from, to,
   * label, state, note }], dots: [{ lane, at }], stop: { lane, at, label }, history: { title, rows:
   * [{ text, of }] } }. One story per picture: named lanes on a time axis, bars for work (done: a
   * green tick; running: the yellow pad of "now"; stopped: cut by the stop; replay: a ghost), event
   * dots on a lane of their own, the red stop that greys its lane after it, and a history log whose
   * newest row is marked.
   */
  const TL = {
    font: 28, axisH: 62, axisLine: 46, laneH: 96, laneGap: 16, namePad: 20, endPad: 30, barTop: 20, barH: 56,
    barPad: 12, tick: 15, dotY: 34, dot: 8, gap: 40, rowH: 48, head: 66, histPad: 24, numW: 22, numGap: 16,
    ofGap: 24, histBottom: 14, minTick: 60, noteDx: 10, noteGap: 18, noteBase: 78,
  };
  const BAR_STATES = ['done', 'running', 'stopped', 'replay'];
  function timelineLayout(scene) {
    const A = CODE.area, F = TL.font, issues = [], texts = [], shapes = [];
    const lanes = scene.lanes || [], bars = scene.bars || [], dots = scene.dots || [];
    const hist = scene.history && (scene.history.rows || []).length ? scene.history : null;
    const ends = bars.map((b) => b.to).concat(dots.map((d) => d.at), scene.stop ? [scene.stop.at] : []);
    const until = scene.until != null ? scene.until : Math.ceil(Math.max(1, ...ends.filter((v) => typeof v === 'number')));
    const unit = scene.unit == null ? 's' : String(scene.unit);
    // the history log: as wide as its widest row
    let hw = 0;
    if (hist) {
      const ofW = Math.max(0, ...hist.rows.map((r) => (r.of ? sansW(r.of, F) : 0)));
      const textW = Math.max(...hist.rows.map((r) => monoW(r.text, F)));
      hw = Math.ceil(Math.max(TL.histPad + TL.numW + TL.numGap + textW + (ofW ? TL.ofGap + ofW : 0) + TL.histPad,
        TL.histPad + sansW(hist.title || 'history', F) + 70));
    }
    const laneW = A.w - (hist ? hw + TL.gap : 0);
    const nameW = Math.ceil(Math.max(0, ...lanes.map((l) => sansW(l.label, F)))) + 2 * TL.namePad;
    const lanesH = lanes.length * TL.laneH + Math.max(0, lanes.length - 1) * TL.laneGap;
    const histH = hist ? TL.head + hist.rows.length * TL.rowH + TL.histBottom : 0;
    const tall = Math.max(TL.axisH + lanesH, hist ? TL.axisH + histH : 0) + CODE.depth;
    const top = A.y + Math.max(0, Math.round((A.h - tall) / 2));
    if (top + tall > A.y + A.h) issues.push(`${lanes.length} lanes${hist ? ` and ${hist.rows.length} history rows` : ''} do not fit the frame's height under the title`);
    const ax0 = A.x + nameW, ax1 = A.x + laneW - TL.endPad;
    const tx = (t) => ax0 + (Math.max(0, Math.min(until, t)) / until) * (ax1 - ax0);
    // the axis: a tick a unit, or every 2, 5, 10 ... units where the labels would crowd
    let step = 1;
    for (const s of [1, 2, 5, 10, 20, 50, 100]) { step = s; if (((ax1 - ax0) / until) * s >= TL.minTick) break; }
    const axisY = top + TL.axisLine;
    const ticks = [];
    for (let t = 0; t <= until + 1e-9; t += step) {
      const label = `${Math.round(t * 100) / 100}${unit}`, x = tx(t);
      ticks.push({ x, label });
      texts.push({ r: textBox(x, axisY - 16, monoW(label, F), F, 'middle'), what: `the time "${label}"`, mono: true });
    }
    if (ax1 - ax0 < 240) issues.push(`the lanes leave ${Math.round(ax1 - ax0)} px for the time axis; shorten the lane names or the history rows`);
    const laneAt = {};
    const lanesOut = lanes.map((l, i) => {
      const y = top + TL.axisH + i * (TL.laneH + TL.laneGap);
      const o = { id: l.id, label: l.label, x: A.x, y, w: laneW, h: TL.laneH, nameX: A.x + TL.namePad, nameBase: y + 58 };
      laneAt[l.id] = o;
      texts.push({ r: textBox(o.nameX, o.nameBase, sansW(l.label, F), F), what: `the lane name "${l.label}"` });
      return o;
    });
    const dotLanes = new Set(dots.map((d) => d.lane));
    const barsOut = bars.map((b, i) => {
      const lane = laneAt[b.lane];
      if (!lane) return null;
      const x0 = tx(b.from), x1 = tx(b.to), y = lane.y + TL.barTop;
      const o = { i, lane: b.lane, label: b.label, state: b.state, x: x0, y, w: x1 - x0, h: TL.barH, base: y + 38, cx: (x0 + x1) / 2, note: b.note || null };
      const what = `the bar "${b.label}" on ${lane.label}`;
      const need = sansW(b.label, F) + 2 * TL.barPad;
      if (need > o.w) issues.push(`${what} is ${Math.round(o.w)} px wide; its label needs ${Math.round(need)} px at ${F} px: make it longer (from, to) or the label shorter`);
      if (dotLanes.has(b.lane)) issues.push(`${what} shares its lane with event dots; give the dots a lane of their own`);
      shapes.push({ r: box(x0, y, o.w, o.h + CODE.depth), what, id: 'bar' + i, lane: b.lane });
      texts.push({ r: textBox(o.cx, o.base, sansW(b.label, F), F, 'middle'), what: `the label "${b.label}"`, own: 'bar' + i });
      if (b.state === 'done') shapes.push({ r: box(x1 - 4 - TL.tick, y - TL.tick, 2 * TL.tick, 2 * TL.tick), what: `the tick on "${b.label}"`, id: 'bar' + i, lane: b.lane });
      return o;
    });
    // bars on one lane never touch (their ticks included)
    shapes.forEach((a, i) => { for (const b of shapes.slice(i + 1)) if (a.lane === b.lane && a.id.replace(/\D/g, '') !== b.id.replace(/\D/g, '') && meets(a.r, b.r, 6)) issues.push(`${a.what} and ${b.what} touch; leave a gap between them`); });
    const dotsOut = dots.map((d) => laneAt[d.lane] ? { lane: d.lane, x: tx(d.at), y: laneAt[d.lane].y + TL.dotY } : null);
    const dotLines = [...dotLanes].filter((id) => laneAt[id]).map((id) => {
      const xs = dotsOut.filter((d) => d && d.lane === id).map((d) => d.x);
      return { lane: id, x0: Math.min(...xs), x1: ax1, y: laneAt[id].y + TL.dotY };
    });
    for (const d of dotsOut) if (d) shapes.push({ r: box(d.x - TL.dot, d.y - TL.dot, 2 * TL.dot, 2 * TL.dot), what: 'an event dot', id: 'dot' });
    let stop = null;
    if (scene.stop && laneAt[scene.stop.lane]) {
      const lane = laneAt[scene.stop.lane], x = tx(scene.stop.at), label = scene.stop.label || 'stops';
      stop = { lane: scene.stop.lane, x, y: lane.y, h: lane.h, x1: lane.x + lane.w, label, labelX: x + 26, base: lane.y + 58 };
      const lw = sansW(label, F);
      texts.push({ r: textBox(stop.labelX, stop.base, lw, F), what: `the stop label "${label}"` });
      shapes.push({ r: box(x - 12, lane.y + 12, 26, lane.h - 24), what: 'the stop mark', id: 'stop' });
      if (stop.labelX + lw > stop.x1 - 10) issues.push(`the stop label "${label}" runs past the end of ${lane.label}; stop earlier or shorten the label`);
      for (const b of barsOut) if (b && b.lane === stop.lane && b.x > x + 1) issues.push(`the bar "${b.label}" starts after ${lane.label} stops; a stopped lane does no more work`);
    }
    // a replay bar's note: a dashed arrow down from the event lane, its words beside it in that lane
    const notes = [];
    for (const b of barsOut) {
      if (!b || !b.note) continue;
      const from = laneAt[[...dotLanes][0]];
      if (!from) { issues.push(`the bar "${b.label}" has a note, which reads from a lane of event dots, and the scene has none`); continue; }
      if (from.y >= b.y) { issues.push(`the note on "${b.label}" points down from the event lane, so that lane must be above ${laneAt[b.lane].label}`); continue; }
      const x = b.x + TL.noteDx, y0 = from.y + TL.dotY + 8, y1 = b.y - 2;
      const n = { x, y0, y1, text: b.note, textX: x - TL.noteGap, base: from.y + TL.noteBase };
      notes.push(n);
      const w = sansW(b.note, F);
      texts.push({ r: textBox(n.textX, n.base, w, F, 'end'), what: `the note "${b.note}"` });
      if (n.textX - w < from.nameX + sansW(from.label, F) + 16) issues.push(`the note "${b.note}" does not fit between the lane name and its arrow; shorten it or start "${b.label}" later`);
      shapes.push({ r: box(x - 3, y0 + 12, 6, y1 - y0 - 12), what: `the arrow to "${b.label}"`, id: 'note' });
    }
    let histOut = null;
    if (hist) {
      const x = A.x + laneW + TL.gap, y = top + TL.axisH;
      histOut = { x, y, w: hw, h: histH, title: hist.title || 'history', titleBase: y + 44, rows: hist.rows.map((r, k) => {
        const rt = y + TL.head + k * TL.rowH;
        return { text: r.text, of: r.of || '', top: rt, base: rt + 33, numX: x + TL.histPad + TL.numW, textX: x + TL.histPad + TL.numW + TL.numGap, ofX: x + hw - TL.histPad };
      }) };
    }
    issues.push(...clashes(texts, shapes));
    const sizes = [{ what: 'the timeline text', px: F }];
    const right = histOut ? histOut.x + histOut.w : A.x + laneW;
    return {
      kind: 'timeline', until, unit, tx, axis: { x0: ax0, x1: ax1, y: axisY, ticks }, lanes: lanesOut, bars: barsOut.filter(Boolean),
      dots: dotsOut.filter(Boolean), dotLines, stop, notes, hist: histOut, issues, sizes,
      box: { x: A.x, y: top + 4, w: right - A.x, h: tall - 4 },
    };
  }
  function drawTimeline(parent, scene, geo) {
    geo = geo || timelineLayout(scene);
    const g = el('g', { class: 'timeline-scene' }, parent), F = TL.font, ax = geo.axis;
    const axis = el('g', { class: 'tl-axis' }, g);
    el('path', { class: 'tl-axis-line', d: `M${r1(ax.x0)} ${r1(ax.y)}H${r1(ax.x1)}` }, axis);
    for (const t of ax.ticks) {
      el('path', { class: 'tl-axis-line', d: `M${r1(t.x)} ${r1(ax.y - 6)}V${r1(ax.y + 6)}` }, axis);
      sceneText(axis, t.x, ax.y - 16, F, t.label, 'tl-time', 'middle');
    }
    const lanes = geo.lanes.map((l) => {
      const lg = el('g', { class: 'tl-lane' }, g);
      el('path', { class: 'tl-lane-box', d: rrPath(l.x, l.y, l.w, l.h, 10) }, lg);
      sceneText(lg, l.nameX, l.nameBase, F, l.label, 'tl-name');
      return lg;
    });
    // the event lanes: a line from the first event on, a dot each
    const dotLayer = el('g', { class: 'tl-events' }, g);
    for (const d of geo.dotLines) el('path', { class: 'tl-history-line', d: `M${r1(d.x0)} ${r1(d.y)}H${r1(d.x1)}` }, dotLayer);
    const dots = geo.dots.map((d) => el('circle', { class: 'tl-dot', cx: r1(d.x), cy: r1(d.y), r: TL.dot }, dotLayer));
    // the stop: the lane greys after it, a red cut, the word
    let stop = null;
    if (geo.stop) {
      const s = geo.stop;
      stop = el('g', { class: 'tl-stop' }, g);
      el('rect', { class: 'tl-stopped', x: r1(s.x + 6), y: r1(s.y + 3), width: r1(s.x1 - s.x - 9), height: r1(s.h - 6) }, stop);
      el('path', { class: 'tl-cut', d: `M${r1(s.x)} ${r1(s.y + 14)}l-10 16l14 8l-12 18l12 8l-8 16` }, stop);
      sceneText(stop, s.labelX, s.base, F, s.label, 'tl-stop-label');
    }
    const bars = geo.bars.map((b) => {
      const bg = el('g', { class: 'tl-bar is-' + b.state }, g);
      if (b.state === 'running') el('path', { class: 'tl-pad', d: rrPath(b.x - 8, b.y - 8, b.w + 16, b.h + CODE.depth + 16, 12) }, bg);
      if (b.state === 'replay') el('path', { class: 'tl-ghost', d: rrPath(b.x, b.y, b.w, b.h, 8) }, bg);
      else solidBox(bg, b, 8, 'tl-bar-face');
      sceneText(bg, b.cx, b.base, F, b.label, b.state === 'replay' ? 'tl-ghost-label' : 'tl-bar-label', 'middle');
      if (b.state === 'done') okMark(bg, b.x + b.w - 4, b.y, TL.tick);
      return bg;
    });
    // the stop's cut sits over the bar it cuts
    if (stop) g.appendChild(stop);
    const notes = geo.notes.map((n) => {
      const ng = el('g', { class: 'tl-note' }, g);
      el('path', { class: 'tl-note-line', d: `M${r1(n.x)} ${r1(n.y0)}V${r1(n.y1 - 10)}` }, ng);
      el('path', { class: 'tl-note-head', d: `M${r1(n.x - 8)} ${r1(n.y1 - 14)}L${r1(n.x)} ${r1(n.y1)}L${r1(n.x + 8)} ${r1(n.y1 - 14)}Z` }, ng);
      sceneText(ng, n.textX, n.base, F, n.text, 'tl-note-text', 'end');
      return ng;
    });
    // the history log: numbered rows, the newest one marked (markAt moves the mark to row k)
    let rows = [], mark = null, markAt = () => {};
    if (geo.hist) {
      const h = geo.hist, hg = el('g', { class: 'tl-log' }, g);
      solidBox(hg, h, 12, 'tl-log-box', 'tl-log-side');
      sceneText(hg, h.x + TL.histPad, h.titleBase, F, h.title, 'tl-log-title');
      el('use', { href: '#g-message-list', class: 'tl-log-glyph', transform: `translate(${r1(h.x + h.w - 49)} ${r1(h.y + 19)}) scale(1.25)` }, hg);
      mark = el('g', { class: 'tl-mark' }, hg);
      el('rect', { class: 'tl-mark-band', x: r1(h.x + 3), y: 0, width: r1(h.w - 6), height: TL.rowH - 2 }, mark);
      el('rect', { class: 'tl-mark-bar', x: r1(h.x + 3), y: 0, width: 6, height: TL.rowH - 2 }, mark);
      markAt = (k) => {
        const r = h.rows[k];
        mark.setAttribute('visibility', r ? 'visible' : 'hidden');
        if (r) mark.setAttribute('transform', `translate(0 ${r1(r.top)})`);
      };
      rows = h.rows.map((r, k) => {
        const rg = el('g', { class: 'tl-row' }, hg);
        sceneText(rg, r.numX, r.base, F, String(k + 1), 'tl-row-num', 'end');
        sceneText(rg, r.textX, r.base, F, r.text, 'tl-row-text');
        if (r.of) sceneText(rg, r.ofX, r.base, F, r.of, 'tl-row-of', 'end');
        return rg;
      });
      markAt(h.rows.length - 1);
      rows.forEach((rg, k) => rg.classList.toggle('is-new', k === h.rows.length - 1));
    }
    return { g, geo, lanes, bars, dots, stop, notes, rows, mark, markAt, markTop: (k) => (geo.hist && geo.hist.rows[k] ? geo.hist.rows[k].top : null) };
  }

  /* ---------- screen scenes (reference sheet section G) ----------
   * step.scene = { kind: 'screen', device: 'phone' | 'browser', title, rows, active, button, tap,
   * state, address }: a plain phone or browser seen up close, no real product drawn. Grey row
   * placeholders (active: the one row in the yellow of "now"), a yellow button, a tap ring on it,
   * and a state in the middle: loading (a spinner), done (a green tick), error (a red cross).
   */
  const SCREENS = {
    phone: {
      w: 375, h: 705, r: 50, padX: 39, titleBase: 123, title: 42, rowTop: 165, rowPitch: 66, rowH: 33,
      rowW: [297, 240, 270, 225, 282, 255], button: { x: 39, y: 570, w: 297, h: 84, r: 18, font: 34, padX: 30 },
      tap: [300, 612], state: [187.5, 390, 51],
    },
    browser: {
      w: 1300, h: 732, r: 22, bar: 86, padX: 62, titleBase: 174, title: 46, rowTop: 216, rowPitch: 140, rowH: 112,
      rowW: [340, 400, 280, 360], button: { x: 62, y: 614, w: 300, h: 84, r: 18, font: 34, padX: 30 },
      tap: [326, 656], state: [650, 470, 60], address: { x: 186, y: 18, w: 930, h: 50, font: 30 },
    },
  };
  const SCREEN_STATES = ['loading', 'done', 'error'];
  // how many letters of this text fit `room` px: its own average letter, so "about N characters"
  const fitChars = (text, w, room) => Math.max(1, Math.floor((room * String(text).length) / Math.max(1, w)));
  function screenLayout(scene) {
    const A = CODE.area, D = SCREENS[scene.device] || SCREENS.phone, issues = [], texts = [], shapes = [];
    const x = A.x + Math.round((A.w - D.w) / 2), y = A.y + Math.max(0, Math.round((A.h - D.h - CODE.depth) / 2));
    const device = { x, y, w: D.w, h: D.h };
    if (y + D.h + CODE.depth > A.y + A.h) issues.push('the screen does not fit the frame under the title');
    const out = { kind: 'screen', device, D, issues, rows: [], button: null, tap: null, state: null, address: null };
    const inner = D.w - 2 * D.padX;
    out.title = { x: x + D.padX, base: y + D.titleBase, text: scene.title || '' };
    const tw = sansW(out.title.text, D.title);
    texts.push({ r: textBox(out.title.x, out.title.base, tw, D.title), what: `the title "${out.title.text}"` });
    if (tw > inner) issues.push(`the title "${out.title.text}" is ${Math.round(tw)} px; the ${scene.device} holds ${Math.round(inner)} px at ${D.title} px, about ${fitChars(out.title.text, tw, inner)} characters of it: shorten it`);
    const n = Number.isInteger(scene.rows) ? scene.rows : 0;
    for (let k = 0; k < n; k++) {
      const top = y + D.rowTop + k * D.rowPitch;
      const r = scene.device === 'browser'
        ? { x: x + D.padX, y: top, w: D.w - 2 * D.padX, h: D.rowH, bar: { x: x + D.padX + 31, y: top + 39, w: D.rowW[k % D.rowW.length], h: 34 } }
        : { x: x + D.padX, y: top, w: D.rowW[k % D.rowW.length], h: D.rowH };
      r.active = scene.active === k + 1;
      out.rows.push(r);
      shapes.push({ r: box(r.x, r.y, r.w, r.h), what: `row ${k + 1}`, id: 'row' + k });
    }
    if (scene.device === 'browser') {
      const a = D.address;
      out.address = { x: x + a.x, y: y + a.y, w: a.w, h: a.h, text: scene.address || '', tx: x + a.x + 30, base: y + a.y + 35, font: a.font };
      if (scene.address) {
        const aw = monoW(scene.address, a.font);
        if (aw > a.w - 60) issues.push(`the address "${scene.address}" is ${Math.round(aw)} px; the address bar holds ${a.w - 60} px at ${a.font} px, ${Math.floor((a.w - 60) / (a.font * CODE.ch))} characters: shorten it`);
      }
    }
    if (scene.button) {
      const b = D.button, bw = sansW(scene.button, b.font);
      out.button = { x: x + b.x, y: y + b.y, w: b.w, h: b.h, r: b.r, text: scene.button, tx: x + b.x + b.padX, base: y + b.y + b.h / 2 + b.font * 0.36, font: b.font };
      shapes.push({ r: box(out.button.x, out.button.y, b.w, b.h), what: 'the button', id: 'button' });
      texts.push({ r: textBox(out.button.tx, out.button.base, bw, b.font), what: `the button's "${scene.button}"`, own: 'button' });
      const room = (scene.tap ? D.tap[0] - 36 : b.x + b.w - b.padX) - b.x - b.padX;
      if (bw > room) issues.push(`the button's "${scene.button}" is ${Math.round(bw)} px; the button holds ${Math.round(room)} px at ${b.font} px${scene.tap ? ' beside the tap' : ''}, about ${fitChars(scene.button, bw, room)} characters of it: shorten it`);
      if (scene.tap) out.tap = { x: x + D.tap[0], y: y + D.tap[1] };
    }
    if (scene.state) {
      const [cx, cy, rad] = D.state;
      out.state = { kind: scene.state, x: x + cx, y: y + cy, r: rad };
      shapes.push({ r: box(x + cx - rad, y + cy - rad, 2 * rad, 2 * rad), what: `the ${scene.state} mark`, id: 'state' });
    }
    // shapes do not touch one another either
    shapes.forEach((a, i) => { for (const b of shapes.slice(i + 1)) if (meets(a.r, b.r, 8)) issues.push(`${a.what} and ${b.what} overlap: show fewer rows`); });
    if (n && y + D.rowTop + n * D.rowPitch > y + D.h - 30) issues.push(`${n} rows do not fit the ${scene.device}`);
    issues.push(...clashes(texts, shapes));
    out.sizes = [{ what: 'the screen title', px: D.title }].concat(scene.button ? [{ what: 'the button', px: D.button.font }] : [], scene.address ? [{ what: 'the address', px: D.address.font }] : []);
    out.box = { x, y, w: D.w, h: D.h + CODE.depth };
    return out;
  }
  function drawScreen(parent, scene, geo) {
    geo = geo || screenLayout(scene);
    const g = el('g', { class: 'screen-scene is-' + (scene.device === 'browser' ? 'browser' : 'phone') }, parent);
    const d = geo.device, D = geo.D;
    // the frame and everything drawn on it (scaled with the zoom); text is a layer of its own, so a
    // film can hold it back until the screen is at its own size
    const art = el('g', { class: 'sc-art' }, g), words = el('g', { class: 'sc-words' }, g);
    solidBox(art, d, D.r, 'sc-frame');
    if (scene.device === 'browser') {
      el('path', { class: 'sc-bar', d: `M${r1(d.x + D.r)} ${r1(d.y)}H${r1(d.x + d.w - D.r)}A${D.r} ${D.r} 0 0 1 ${r1(d.x + d.w)} ${r1(d.y + D.r)}V${r1(d.y + D.bar)}H${r1(d.x)}V${r1(d.y + D.r)}A${D.r} ${D.r} 0 0 1 ${r1(d.x + D.r)} ${r1(d.y)}Z` }, art);
      for (let i = 0; i < 3; i++) el('circle', { class: 'sc-dot', cx: r1(d.x + 46 + i * 37), cy: r1(d.y + D.bar / 2), r: 11 }, art);
      const a = geo.address;
      el('path', { class: 'sc-address', d: rrPath(a.x, a.y, a.w, a.h, a.h / 2) }, art);
      if (a.text) sceneText(words, a.tx, a.base, a.font, a.text, 'sc-address-text');
    } else el('rect', { class: 'sc-notch', x: r1(d.x + d.w / 2 - 45), y: r1(d.y + 24), width: 90, height: 15, rx: 7.5 }, art);
    sceneText(words, geo.title.x, geo.title.base, D.title, geo.title.text, 'sc-title');
    const rows = geo.rows.map((r) => {
      const rg = el('g', { class: 'sc-row-g' }, art);
      if (r.bar) {
        el('path', { class: 'sc-row-box' + (r.active ? ' is-active' : ''), d: rrPath(r.x, r.y, r.w, r.h, 16) }, rg);
        el('rect', { class: 'sc-row' + (r.active ? ' is-active' : ''), x: r1(r.bar.x), y: r1(r.bar.y), width: r.bar.w, height: r.bar.h, rx: 9 }, rg);
      } else el('rect', { class: 'sc-row' + (r.active ? ' is-active' : ''), x: r1(r.x), y: r1(r.y), width: r.w, height: r.h, rx: 9 }, rg);
      return rg;
    });
    let button = null, tap = null, state = null, spinner = null;
    if (geo.button) {
      const b = geo.button;
      button = el('path', { class: 'sc-button', d: rrPath(b.x, b.y, b.w, b.h, b.r) }, art);
      sceneText(words, b.tx, b.base, b.font, b.text, 'sc-button-label');
    }
    if (geo.tap) {
      tap = el('g', { class: 'sc-tap' }, art);
      el('circle', { class: 'sc-tap-ring', cx: r1(geo.tap.x), cy: r1(geo.tap.y), r: 21 }, tap);
      el('circle', { class: 'sc-tap-ring sc-tap-outer', cx: r1(geo.tap.x), cy: r1(geo.tap.y), r: 33 }, tap);
      el('circle', { class: 'sc-tap-dot', cx: r1(geo.tap.x), cy: r1(geo.tap.y), r: 10.5 }, tap);
    }
    if (geo.state) {
      const s = geo.state;
      state = el('g', { class: 'sc-state is-' + s.kind }, art);
      if (s.kind === 'done') okMark(state, s.x, s.y, s.r, 'sc-ok');
      else if (s.kind === 'error') failMark(state, s.x, s.y, s.r);
      else {
        const rr = s.r * 0.88;
        spinner = el('path', { class: 'sc-spinner', d: `M${r1(s.x - rr)} ${r1(s.y)}A${r1(rr)} ${r1(rr)} 0 1 1 ${r1(s.x)} ${r1(s.y + rr)}` }, state);
      }
    }
    return { g, geo, art, words, rows, button, tap, state, spinner };
  }

  // A step's scene of any kind: where it goes and what does not fit (issues, sizes, box), and its drawing.
  const SCENE_KINDS = ['code', 'timeline', 'screen'];
  function sceneLayout(scene, rows, run) {
    if (scene.kind === 'timeline') return timelineLayout(scene);
    if (scene.kind === 'screen') return screenLayout(scene);
    return codeLayout(scene, rows, run);
  }
  function drawScene(parent, scene, rows, run) {
    if (scene.kind === 'timeline') return drawTimeline(parent, scene);
    if (scene.kind === 'screen') return drawScreen(parent, scene);
    return drawCode(parent, scene, rows, run ? codeLayout(scene, rows, run) : undefined);
  }
  // The device a zoom goes into: the screen of a kit part (mobile-app: a phone, browser: a browser).
  const ZOOM_PARTS = { 'mobile-app': 'phone', browser: 'browser' };

  // the projection can change (useLook), so these are read live
  for (const [k, get] of Object.entries({ U: () => U, KX: () => KX, KY: () => KY, look: () => look, flat: () => flat, KINDS: kindsNow })) Object.defineProperty(NS, k, { get, configurable: true });
  Object.assign(NS, {
    useLook, registerKit, PROJECTIONS,
    ROUND, SHADOW, ICON, PERSON_W,
    PACKET_Z: 0.02,   /* packets ride the link line, so "beside the path" is beside the link too */
    iso, r1, pts, lerp, el, roundPath, line, corners, drum,
    COLORS, ICONS, normalizeNode, padPoly, laneLong, laneCaption, LANE, screenQuad,
    TRAY, traySize, trayCells, trayCount, defs, paintOrder, kitCount, kitBadge,
    tag, nameTag, kitArtClass, burstRing, arrowHead, linkArrows, drawLink, linkFails, packetShape, seq, foldStates,
    beatHold, bodySentences, readTimes, READ_MS, READ_LEAD,
    CODE, codeTokens, runKey, codeConsole, codeRows, codeRun, codeLayout, drawCode,
    TL, BAR_STATES, timelineLayout, drawTimeline, SCREENS, SCREEN_STATES, screenLayout, drawScreen,
    SCENE_KINDS, sceneLayout, drawScene, ZOOM_PARTS,
  });
})();
