/*
 * Interactive scene for step-by-step system lessons: renders one step at a time and loops its
 * packet timeline. Shapes come from shapes.js; every position (names, notes, labels, link routes)
 * comes from layout.js, which is also what the build check audits for overlaps.
 */
(function () {
  'use strict';
  const NS = (window.Lessons = window.Lessons || {});
  const { iso, r1, lerp, el, line } = NS;
  const LOOP_PAUSE = 1600;
  const MAX_ZOOM = 1.25;   // screen px per drawing unit, at most, in a look whose canvas has its own size

  const ease = (t) => 0.5 - Math.cos(Math.PI * t) / 2;
  const clamp01 = (t) => Math.max(0, Math.min(1, t));
  const at = (g, p) => g.setAttribute('transform', `translate(${r1(p[0])} ${r1(p[1])})`);

  class Scene {
    constructor(svg, lesson) {
      this.svg = svg;
      this.lesson = lesson;
      this.layout = NS.Layout.create(lesson, NS.Layout.metrics(11, lesson));
      this.nodes = this.layout.nodes;
      this.links = (lesson.links || []).map((l) => Object.assign({ style: 'sync' }, l));
      this.reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      this.playing = true;
      this.elapsed = 0;
      this.lastNow = null;
      this.flows = [];
      this.period = 1;
      this.fills = getComputedStyle(svg).getPropertyValue('--scene-fill').trim() === '1';
      this.build();
      // a canvas with its own size changes shape with the window: refit the current step
      if (this.fills && window.ResizeObserver) {
        new ResizeObserver(() => { if (this.lastBox) this.moveCamera(this.fitCamera(this.lastBox), true); }).observe(svg);
      }
      this.loop = this.loop.bind(this);
      requestAnimationFrame(this.loop);
    }

    // The frame keeps one aspect ratio (the whole lesson's) so the page never reflows;
    // each step's camera fits what is on screen, never zoomed in past 55% of the full width.
    // A look whose canvas has its own size (--scene-fill, the player layout) fits each step to that
    // canvas, magnified up to MAX_ZOOM screen pixels per drawing unit.
    fitCamera(box) {
      const full = this.full;
      const cw = this.svg.clientWidth, ch = this.svg.clientHeight;
      if (this.fills && cw > 0 && ch > 0) {
        const aspect = cw / ch;
        const w = Math.max(box.w, box.h * aspect, cw / MAX_ZOOM), h = w / aspect;
        const cx = box.x + box.w / 2, cy = box.y + box.h / 2;
        return { x: cx - w / 2, y: cy - h / 2, w, h };
      }
      const aspect = full.w / full.h;
      const w = Math.max(box.w, box.h * aspect, full.w * 0.55);
      const h = w / aspect;
      const cx = box.x + box.w / 2, cy = box.y + box.h / 2;
      return { x: cx - w / 2, y: cy - h / 2, w, h };
    }

    build() {
      const svg = this.svg;
      svg.innerHTML = '';
      // the full view holds every node and every step's notes and labels
      const ids = Object.keys(this.nodes);
      let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
      for (const state of NS.foldStates(this.lesson.steps)) {
        const b = this.layout.bounds(ids, this.layout.step(state));
        x0 = Math.min(x0, b.x); y0 = Math.min(y0, b.y); x1 = Math.max(x1, b.x + b.w); y1 = Math.max(y1, b.y + b.h);
      }
      const b = (this.full = { x: x0, y: y0, w: x1 - x0, h: y1 - y0 });
      this.cam = Object.assign({}, b);
      this.camFrom = this.camTo = null;
      this.applyCamera(b);
      svg.style.aspectRatio = `${r1(b.w)} / ${r1(b.h)}`;
      const defs = el('defs', null, svg);
      NS.defs(defs);
      // a fine grid: four cells to a world unit
      const pat = el('pattern', { id: 'iso-grid', width: r1(NS.KX), height: r1(NS.KY), patternUnits: 'userSpaceOnUse' }, defs);
      el('path', { class: 'grid-line', d: `M0 ${r1(NS.KY / 2)} L${r1(NS.KX / 2)} 0 L${r1(NS.KX)} ${r1(NS.KY / 2)} L${r1(NS.KX / 2)} ${r1(NS.KY)} Z` }, pat);
      el('rect', { class: 'grid', x: r1(b.x - b.w), y: r1(b.y - b.h), width: r1(b.w * 3), height: r1(b.h * 3), fill: 'url(#iso-grid)' }, svg);
      this.gFloor = el('g', { class: 'floor' }, svg);
      this.gLinks = el('g', { class: 'links' }, svg);
      this.gNodes = el('g', { class: 'nodes' }, svg);
      this.gPills = el('g', { class: 'pills' }, svg);
      this.gPackets = el('g', { class: 'packets' }, svg);
      this.gNotes = el('g', { class: 'notes' }, svg);
    }

    applyCamera(c) {
      this.cam = c;
      this.svg.setAttribute('viewBox', `${r1(c.x)} ${r1(c.y)} ${r1(c.w)} ${r1(c.h)}`);
    }

    moveCamera(target, instant) {
      if (instant || this.reduced) { this.camFrom = null; this.applyCamera(target); return; }
      this.camFrom = Object.assign({}, this.cam);
      this.camTo = target;
      this.camStart = null;
    }

    stepCamera(now) {
      if (!this.camFrom) return;
      if (this.camStart == null) this.camStart = now;
      const t = clamp01((now - this.camStart) / 750);
      const e = 1 - Math.pow(1 - t, 3);
      const a = this.camFrom, b = this.camTo;
      this.applyCamera({ x: lerp(a.x, b.x, e), y: lerp(a.y, b.y, e), w: lerp(a.w, b.w, e), h: lerp(a.h, b.h, e) });
      if (t >= 1) this.camFrom = null;
    }

    show(state, prev) {
      this.state = state;
      const visible = state.visible;
      const placed = this.layout.step(state);
      const M = this.layout.M;
      this.svg.classList.toggle('static', !prev);
      this.svg.classList.toggle('reduced', !!this.reduced);
      const box = this.layout.bounds([...visible], placed);
      if (box) { this.lastBox = box; this.moveCamera(this.fitCamera(box), !prev); }
      const was = prev ? prev.visible : new Set();
      const hotLinks = new Set();
      for (const f of state.flows) if (f.from && f.to) { hotLinks.add(f.from + '>' + f.to); hotLinks.add(f.to + '>' + f.from); }

      // links: along the grid, with an arrow head where the traffic goes; a dependency turns red
      // with a cross when the part it needs fails
      this.gLinks.innerHTML = '';
      for (const l of this.links) {
        if (!visible.has(l.from) || !visible.has(l.to)) continue;
        const path = this.layout.hop(l.from, l.to);
        const fresh = !was.has(l.from) || !was.has(l.to);
        const fail = NS.linkFails(l, state.status);
        const g = el('g', { class: `link link-${l.style}${hotLinks.has(l.from + '>' + l.to) ? ' hot' : ''}${fail ? ' fail' : ''}${fresh ? ' enter' : ''}` }, this.gLinks);
        NS.drawLink(g, path, l, { fail });
      }

      // nodes, back to front; the name sits on the node, or in a tag where the layout put it
      this.gFloor.innerHTML = '';
      this.gNodes.innerHTML = '';
      const order = NS.paintOrder([...visible].map((id) => this.nodes[id]).filter(Boolean));
      for (const n of order) {
        const status = (state.status && state.status[n.id]) || '';
        if (status === 'active' && NS.KINDS[n.kind].pad !== 0) el('path', { class: 'pad', d: NS.roundPath(n.pad, 12) }, this.gFloor);
        const g = el('g', { class: `node k-${n.kind} c-${n.color}${status ? ' is-' + status : ''}${was.has(n.id) ? '' : ' enter'}`, 'data-id': n.id }, this.gNodes);
        n.draw(el('g', { class: 'shape' }, g), n, state);
        if (prev && was.has(n.id)) this.countFrom(g, n, prev, state);
        if (n.name.mode === 'face') {
          const name = el('g', { class: 'name', style: `font-size:${r1(n.name.font)}px`, transform: n.name.matrix ? `matrix(${n.name.matrix.join(' ')})` : null }, g);
          for (const row of n.name.lines) el('text', { x: r1(row.x), y: r1(row.y), 'text-anchor': 'middle' }, name).textContent = row.text;
        } else if (n.name.mode === 'chip') {
          // the name in a tag; a count above the slots a part can show adds a black chip with the number
          NS.nameTag(g, n, this.layout.nameTag(n, state), M);
        }
        // an error on a block shows as a cross in place of its icon; other nodes get a badge
        if (!NS.KINDS[n.kind].ownBadge && (status === 'ok' || (status === 'error' && n.name.mode !== 'face'))) {
          const [bx, by] = n.badge;
          const badge = el('g', { class: 'badge badge-' + status }, g);
          el('circle', { cx: r1(bx), cy: r1(by), r: 7.5 }, badge);
          el('path', { d: status === 'ok' ? `M${r1(bx - 3.2)} ${r1(by + 0.2)} l2.3 2.5 l4.2 -4.9` : `M${r1(bx - 2.7)} ${r1(by - 2.7)} l5.4 5.4 M${r1(bx + 2.7)} ${r1(by - 2.7)} l-5.4 5.4` }, badge);
        }
      }

      // notes
      this.gNotes.innerHTML = '';
      for (const b of placed.notes) {
        const g = el('g', { class: 'note tone-' + (b.note.tone || 'plain') }, this.gNotes);
        el('line', { class: 'leader', x1: r1(b.ax), y1: r1(b.ay), x2: r1(b.ex), y2: r1(b.ey) }, g);
        el('circle', { class: 'leader-dot', cx: r1(b.ax), cy: r1(b.ay), r: 2.6 }, g);
        const box = NS.tag(g, b, 'note-box', b.lines.length > 1 ? 9 : null);
        b.lines.forEach((row, i) => {
          el('text', { x: r1(b.x + M.notePadX), y: r1(b.y + M.notePadY + M.noteLine * (i + 0.72)) }, box).textContent = row;
        });
      }

      // packet labels: fixed tags beside the path, lit while their packet travels
      this.gPills.innerHTML = '';
      const pillOf = {};
      const drawn = new Map();
      for (const p of placed.pills) {
        const key = p.x + ',' + p.y + p.label;
        if (!drawn.has(key)) {
          const g = el('g', { class: 'pill kind-' + p.kind }, this.gPills);
          el('line', { class: 'leader', x1: r1(p.ax), y1: r1(p.ay), x2: r1(p.cx), y2: r1(p.cy) }, g);
          const box = NS.tag(g, p, 'chip pill-chip');
          at(NS.packetShape(el('g', null, box), p.kind, 0.7).parentNode, [p.x + M.chipPad + 3, p.y + p.h / 2]);
          const room = p.w - 2 * M.chipPad - M.pillDot;
          el('text', { x: r1(p.x + M.chipPad + M.pillDot + room / 2), y: r1(p.y + p.h / 2 + 3.8), 'text-anchor': 'middle' }, box).textContent = p.label;
          drawn.set(key, g);
        }
        pillOf[p.index] = drawn.get(key);
      }

      // packets
      this.gPackets.innerHTML = '';
      this.flows = state.flows.map((f, i) => this.makeFlow(f, pillOf[i])).filter(Boolean);
      const byEdge = {};
      for (const f of this.flows) if (!f.burst) (byEdge[[f.from, f.to].sort().join('|')] = byEdge[[f.from, f.to].sort().join('|')] || []).push(f);
      for (const list of Object.values(byEdge)) list.forEach((f, k) => { f.restAt = (k + 1) / (list.length + 1); });
      this.period = Math.max(1, ...this.flows.map((f) => f.at + f.dur + (f.burstMs || 0))) + LOOP_PAUSE;
      this.elapsed = 0;
      this.render(this.reduced ? null : 0);
    }

    // A count that changes between two steps shown as slots: start the slots at the old numbers,
    // then set the new ones, so the slots fill or empty one after another (styles.css transitions
    // the registered --pl-count and --pl-of). Reduced motion shows the new numbers at once.
    countFrom(g, n, prev, state) {
      const was = NS.kitCount(n, prev), now = NS.kitCount(n, state);
      if (this.reduced || !was || !now || !was.slots || !now.slots || (was.count === now.count && was.of === now.of)) return;
      const art = g.querySelector('.kit-art');
      if (!art) return;
      const set = (k) => { art.style.setProperty('--pl-count', k.count); if (k.of != null) art.style.setProperty('--pl-of', k.of); else art.style.removeProperty('--pl-of'); };
      // a total that appears starts at the count, a total that goes away ends at it: no slot flickers
      set({ count: was.count, of: was.of != null ? was.of : now.of != null ? was.count : null });
      getComputedStyle(art).getPropertyValue('--pl-count');
      set(now);
    }

    makeFlow(f, pill) {
      const kind = f.kind || 'req';
      const g = el('g', { class: 'packet kind-' + kind }, this.gPackets);
      const flow = Object.assign({ kind, g, pill }, f);
      // a burst is a ring on the floor round the part (shapes.js burstRing), under every part
      const ring = () => el('ellipse', { class: 'burst kind-' + kind, opacity: 0 }, this.gFloor);
      if (f.burst) {
        const n = this.nodes[f.burst];
        if (!n) return null;
        flow.target = n;
        flow.dur = f.dur || 700;
        flow.ring = ring();
        return flow;
      }
      const a = this.nodes[f.from], b = this.nodes[f.to];
      if (!a || !b) return null;
      // edge to edge along the link: the packet never crosses a node, so it never runs over a name
      flow.path = this.layout.hop(f.from, f.to);
      flow.dot = el('g', { class: 'mover' }, g);
      NS.packetShape(flow.dot, kind);
      if (kind === 'error' || kind === 'dead') {
        flow.hit = b;
        flow.burstMs = 650;
        flow.ring = ring();
      }
      return flow;
    }

    render(t) {
      const lit = new Set();
      for (const f of this.flows) {
        if (t == null) { this.renderStatic(f); continue; }
        const local = (t - f.at) / f.dur;
        if (f.burst) { this.renderBurst(f, f.target, local); continue; }
        const visible = local >= 0 && local <= 1;
        if (visible) {
          at(f.dot, line.at(f.path.pts, f.path.len * ease(clamp01(local))).p);
          f.dot.style.opacity = r1(Math.min(1, local / 0.1, (1 - local) / 0.1));
          if (f.pill) lit.add(f.pill);
        } else {
          f.dot.style.opacity = 0;
        }
        if (f.ring) this.renderBurst(f, f.hit, (t - f.at - f.dur) / f.burstMs);
      }
      if (t != null) for (const f of this.flows) if (f.pill) f.pill.classList.toggle('on', lit.has(f.pill));
    }

    renderBurst(f, n, local) {
      if (local < 0 || local > 1) { f.ring.style.opacity = 0; return; }
      const r = NS.burstRing(n, ease(local));
      for (const k of ['cx', 'cy', 'rx', 'ry']) f.ring.setAttribute(k, r[k]);
      f.ring.style.opacity = r.opacity;
    }

    // Reduced motion: every packet rests on its path, spread out where several share one. A burst
    // is a moment, not a thing, so a still frame shows none (as the kit does): no ring left lying
    // round a part and across its notes.
    renderStatic(f) {
      if (f.burst) { f.ring.style.opacity = 0; return; }
      at(f.dot, line.at(f.path.pts, f.path.len * (f.restAt != null ? f.restAt : 0.5)).p);
      if (f.ring) f.ring.style.opacity = 0;
    }

    loop(now) {
      if (this.lastNow == null) this.lastNow = now;
      const dt = Math.min(100, now - this.lastNow);
      this.lastNow = now;
      this.stepCamera(now);
      if (this.playing && !this.reduced && this.flows.length) {
        this.elapsed = (this.elapsed + dt) % this.period;
        this.render(this.elapsed);
      }
      requestAnimationFrame(this.loop);
    }

    replay() { this.elapsed = 0; this.playing = true; if (!this.reduced) this.render(0); }
    setPlaying(on) { this.playing = on; }
  }

  NS.Scene = Scene;
})();
