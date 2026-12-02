/*
 * Isometric shapes for system lessons: projection, the node kinds and how each is drawn,
 * plus the two pure helpers every renderer needs (seq for packet timing, foldStates for steps).
 * No animation and no timers here, so the interactive page and the video renderer share this file.
 *
 * World coordinates: x runs toward the lower right of the screen, y toward the lower left,
 * z straight up. One world unit is one grid cell.
 */
(function () {
  'use strict';
  const NS = (window.Lessons = window.Lessons || {});
  const SVGNS = 'http://www.w3.org/2000/svg';
  const U = 34;
  const KX = Math.cos(Math.PI / 6) * U;
  const KY = 0.5 * U;

  const iso = (x, y, z = 0) => [(x - y) * KX, (x + y) * KY - z * U];
  const r1 = (n) => Math.round(n * 10) / 10;
  const pts = (list) => list.map(([x, y]) => r1(x) + ',' + r1(y)).join(' ');
  const lerp = (a, b, t) => a + (b - a) * t;

  function el(tag, attrs, parent) {
    const node = document.createElementNS(SVGNS, tag);
    if (attrs) for (const k in attrs) if (attrs[k] != null) node.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(node);
    return node;
  }

  /* ---------- shapes ---------- */

  // Box with its three visible faces: front-left (y max), front-right (x max), top.
  function prism(g, x, y, hx, hy, z0, z1, extra = '') {
    const A = [x - hx, y - hy], B = [x + hx, y - hy], C = [x + hx, y + hy], D = [x - hx, y + hy];
    el('polygon', { class: 'face face-left ' + extra, points: pts([iso(...D, z0), iso(...C, z0), iso(...C, z1), iso(...D, z1)]) }, g);
    el('polygon', { class: 'face face-right ' + extra, points: pts([iso(...B, z0), iso(...C, z0), iso(...C, z1), iso(...B, z1)]) }, g);
    el('polygon', { class: 'face face-top ' + extra, points: pts([iso(...A, z1), iso(...B, z1), iso(...C, z1), iso(...D, z1)]) }, g);
  }

  function drawBox(g, n) {
    prism(g, n.x, n.y, n.hx, n.hy, 0, n.h);
    // server-rack slots on the right face
    for (const f of [0.34, 0.62]) {
      const z = n.h * f;
      el('line', { class: 'detail', x1: iso(n.x + n.hx, n.y - n.hy * 0.72, z)[0], y1: iso(n.x + n.hx, n.y - n.hy * 0.72, z)[1], x2: iso(n.x + n.hx, n.y + n.hy * 0.2, z)[0], y2: iso(n.x + n.hx, n.y + n.hy * 0.2, z)[1] }, g);
    }
    const led = iso(n.x + n.hx, n.y + n.hy * 0.55, n.h * 0.48);
    el('circle', { class: 'led', cx: r1(led[0]), cy: r1(led[1]), r: 2.4 }, g);
  }

  function drawDb(g, n) {
    const rx = Math.SQRT2 * n.r * KX, ry = Math.SQRT2 * n.r * KY;
    const [cx, yb] = iso(n.x, n.y, 0);
    const yt = iso(n.x, n.y, n.h)[1];
    const l = cx - rx, r = cx + rx;
    el('path', { class: 'face face-left', d: `M${r1(l)} ${r1(yt)} L${r1(l)} ${r1(yb)} A${r1(rx)} ${r1(ry)} 0 0 0 ${r1(cx)} ${r1(yb + ry)} L${r1(cx)} ${r1(yt + ry)} A${r1(rx)} ${r1(ry)} 0 0 1 ${r1(l)} ${r1(yt)} Z` }, g);
    el('path', { class: 'face face-right', d: `M${r1(cx)} ${r1(yt + ry)} L${r1(cx)} ${r1(yb + ry)} A${r1(rx)} ${r1(ry)} 0 0 0 ${r1(r)} ${r1(yb)} L${r1(r)} ${r1(yt)} A${r1(rx)} ${r1(ry)} 0 0 1 ${r1(cx)} ${r1(yt + ry)} Z` }, g);
    for (const f of [0.36, 0.68]) {
      const yz = iso(n.x, n.y, n.h * f)[1];
      el('path', { class: 'detail', d: `M${r1(l)} ${r1(yz)} A${r1(rx)} ${r1(ry)} 0 0 0 ${r1(r)} ${r1(yz)}` }, g);
    }
    el('ellipse', { class: 'face face-top', cx: r1(cx), cy: r1(yt), rx: r1(rx), ry: r1(ry) }, g);
  }

  function drawQueue(g, n, state) {
    prism(g, n.x, n.y, n.hx, n.hy, 0, n.h);
    const depth = (state.queues && state.queues[n.id]) || 0;
    const step = 0.62, cube = { hx: Math.min(0.34, n.hx - 0.12), hy: 0.24, h: 0.42 };
    const cap = Math.max(1, Math.floor((n.hy * 2 - 0.2) / step));
    const count = Math.min(depth, cap);
    // newest message at the back (small y), drawn first so nearer ones overlap it
    const firstY = n.y + n.hy - 0.38;
    const slots = [];
    for (let i = 0; i < count; i++) slots.push(firstY - i * step);
    slots.sort((a, b) => a - b);
    for (const y of slots) prism(g, n.x, y, cube.hx, cube.hy, n.h, n.h + cube.h, 'msg');
    if (depth > cap) {
      const p = iso(n.x - n.hx, n.y - n.hy, n.h + 0.3);
      const t = el('text', { class: 'overflow', x: r1(p[0]), y: r1(p[1]) }, g);
      t.textContent = '+' + (depth - cap);
    }
  }

  function drawClient(g, n) {
    prism(g, n.x, n.y, n.hx, n.hy, 0, n.h);
    // screen: a quad standing on the back edge, leaning back a little
    const P = screenQuad(n);
    const quad = (u0, u1, v0, v1) => pts([P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)]);
    el('polygon', { class: 'screen-frame', points: quad(0, 1, 0, 1) }, g);
    el('polygon', { class: 'screen', points: quad(0.07, 0.93, 0.08, 0.92) }, g);
    el('polygon', { class: 'screen-line', points: quad(0.14, 0.62, 0.72, 0.8) }, g);
    el('polygon', { class: 'screen-line', points: quad(0.14, 0.48, 0.58, 0.65) }, g);
    el('polygon', { class: 'screen-btn', points: quad(0.48, 0.86, 0.16, 0.34) }, g);
  }

  // A point on the laptop screen: u across, v up.
  function screenQuad(n) {
    const x0 = n.x - n.hx + 0.06, x1 = n.x - n.hx - 0.22;
    const ya = n.y - n.hy + 0.06, yb = n.y + n.hy - 0.06;
    const z0 = n.h, z1 = n.h + 1.2;
    return (u, v) => iso(lerp(x0, x1, v), lerp(ya, yb, u), lerp(z0, z1, v));
  }

  const PERSON_W = 0.42 * KX * 1.4;
  function drawPerson(g, n) {
    // a simple standing figure: body cylinder + head
    const [cx, cy] = iso(n.x, n.y, 0);
    const bodyTop = iso(n.x, n.y, 0.95)[1];
    const w = PERSON_W;
    el('ellipse', { class: 'shadow', cx: r1(cx), cy: r1(cy), rx: r1(w * 1.2), ry: r1(w * 0.6) }, g);
    el('path', { class: 'face face-left', d: `M${r1(cx - w)} ${r1(cy)} L${r1(cx - w * 0.8)} ${r1(bodyTop)} Q${r1(cx)} ${r1(bodyTop - w * 0.6)} ${r1(cx + w * 0.8)} ${r1(bodyTop)} L${r1(cx + w)} ${r1(cy)} Q${r1(cx)} ${r1(cy + w * 0.5)} ${r1(cx - w)} ${r1(cy)} Z` }, g);
    const head = iso(n.x, n.y, 1.35);
    el('circle', { class: 'face face-top', cx: r1(head[0]), cy: r1(head[1]), r: r1(w * 0.62) }, g);
  }

  /*
   * Node kinds. `face` says whether the top can carry the node's name
   * ('diamond' or 'ellipse'); kinds without one get a name chip beside them.
   */
  const KINDS = {
    client: { hx: 0.95, hy: 0.75, h: 0.14, top: 1.45, draw: drawClient },
    person: { hx: 0.4, hy: 0.4, h: 1.0, top: 1.7, draw: drawPerson },
    service: { hx: 1.15, hy: 1.15, h: 1.05, face: 'diamond', draw: drawBox },
    worker: { hx: 1.0, hy: 1.0, h: 0.85, face: 'diamond', draw: drawBox },
    external: { hx: 1.15, hy: 1.15, h: 1.05, face: 'diamond', draw: drawBox },
    cache: { hx: 1.0, hy: 1.0, h: 0.55, face: 'diamond', draw: drawBox },
    db: { r: 1.15, h: 1.25, face: 'ellipse', draw: drawDb },
    queue: { hx: 0.55, hy: 1.9, h: 0.22, top: 0.75, draw: drawQueue },
    dlq: { hx: 0.75, hy: 0.75, h: 0.28, top: 0.8, draw: drawQueue },
  };

  function normalizeNode(id, raw) {
    const kind = KINDS[raw.kind] ? raw.kind : 'service';
    const k = KINDS[kind];
    const n = Object.assign({ id, kind }, k, raw);
    n.r = n.r || 0.85;
    n.hx = n.hx || n.r;
    n.hy = n.hy || n.r;
    n.top = raw.top != null ? raw.top : k.top != null ? k.top : n.h;
    return n;
  }

  /*
   * seq(...flows): lay packets out one after another.
   * Each item: { from, to, kind, label, dur } or { burst: nodeId, kind }.
   * `with: true` starts an item together with the previous one; `wait` adds a pause before it.
   */
  function seq(...items) {
    let cursor = 0, prevStart = 0;
    return items.map((it) => {
      const dur = it.dur || (it.burst ? 700 : 1100);
      const start = it.with ? prevStart : cursor + (it.wait != null ? it.wait : 140);
      cursor = Math.max(cursor, start + dur + (it.kind === 'error' || it.kind === 'dead' ? 450 : 0));
      prevStart = start;
      return Object.assign({}, it, { at: start, dur });
    });
  }

  /*
   * Steps are cumulative: `add` / `remove` change which nodes are on screen, `metrics` and
   * `queues` carry forward. `status`, `notes` and `flows` belong to one step only.
   */
  function foldStates(steps) {
    const out = [];
    let visible = new Set(), metrics = {}, queues = {};
    for (const s of steps) {
      visible = new Set(visible);
      (s.add || []).forEach((id) => visible.add(id));
      (s.remove || []).forEach((id) => visible.delete(id));
      metrics = Object.assign({}, metrics, s.metrics || {});
      queues = Object.assign({}, queues, s.queues || {});
      out.push({ visible, metrics, queues, status: s.status || {}, notes: s.notes || [], flows: s.flows || [] });
    }
    return out;
  }

  Object.assign(NS, { U, KX, KY, PACKET_Z: 0.02,   /* packets ride the link line, so "beside the path" is beside the link too */ PERSON_W, iso, r1, pts, lerp, el, KINDS, normalizeNode, screenQuad, seq, foldStates });
})();
