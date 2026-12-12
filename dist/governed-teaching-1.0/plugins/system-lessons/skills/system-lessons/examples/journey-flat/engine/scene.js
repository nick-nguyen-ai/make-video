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
  // A narrow screen (the stacked layout, phones) fits each step to the width of its frame. Text is
  // drawn at 11 drawing units, so a step is not zoomed out past MIN_TEXT px text to show all of it:
  // past that the camera keeps what the step is about (its focus) in view, whole, and lets the rest
  // run off the sides. A focus wider than that still fits whole: nothing it needs is ever cut.
  const MIN_TEXT = 6;
  const MIN_ZOOM = MIN_TEXT / 11;
  const NARROW_PAD = 10;   // drawing units of margin round a step on a narrow screen (26 elsewhere)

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
      this.build();
      this.size();
      // the frame changes shape with the window (and the layout with it): size it and refit the step
      if (window.ResizeObserver) new ResizeObserver(() => this.refit()).observe(svg);
      this.loop = this.loop.bind(this);
      requestAnimationFrame(this.loop);
    }

    /*
     * How the frame gets its size, from the page's CSS (--scene-fit on the svg):
     *   canvas  the frame has its own size (the player layout's centre pane)
     *   width   the frame is as wide as its column and as tall as the lesson needs at that width
     *           (the stacked layout: phones and narrow windows); never wider than the screen
     *   (none)  the frame keeps the whole lesson's aspect ratio
     */
    mode() {
      const m = getComputedStyle(this.svg).getPropertyValue('--scene-fit').trim();
      return m === 'canvas' || m === 'width' ? m : '';
    }

    // Size the frame for its mode; the camera is fitted after (refit).
    size() {
      const mode = this.mode(), s = this.svg.style;
      s.aspectRatio = mode ? '' : `${r1(this.full.w)} / ${r1(this.full.h)}`;
      if (mode !== 'width') { s.height = ''; this.sizedFor = null; return; }
      const cw = this.svg.clientWidth;
      if (!cw || this.sizedFor === cw) return;
      this.sizedFor = cw;
      // as tall as the tallest step needs at the zoom it gets at this width, within most of the screen
      let need = 0;
      for (const st of NS.foldStates(this.lesson.steps)) {
        if (!st.visible.size) continue;   // a scene step (or an empty one) has no parts to size for
        const f = this.narrowFrame(st, this.layout.step(st), cw);
        need = Math.max(need, f.whole.h * f.z);
      }
      const most = Math.max(240, window.innerHeight * 0.62);
      s.height = Math.round(Math.max(160, Math.min(need, most))) + 'px';
    }

    refit() {
      this.size();
      if (this.sceneBox) this.moveCamera(this.fitBox(this.sceneBox), true);
      else if (this.state) this.moveCamera(this.fitCamera(this.state, this.placed), true);
    }

    // A box of the drawing fitted whole into the frame, centred (a scene step).
    fitBox(box) {
      const cw = this.svg.clientWidth, ch = this.svg.clientHeight;
      const aspect = this.mode() && cw > 0 && ch > 0 ? cw / ch : this.full.w / this.full.h;
      const w = Math.max(box.w, box.h * aspect), h = w / aspect;
      return { x: box.x + box.w / 2 - w / 2, y: box.y + box.h / 2 - h / 2, w, h };
    }

    /*
     * A step on a narrow screen: the box round all of it, the box round what it is about (its
     * focus: state.focus, or else every part that is not dimmed), and the zoom. All of the step
     * when it fits with text at MIN_TEXT px or more; otherwise the focus, at MIN_TEXT px when it
     * fits so, or smaller when that is what it takes to show it whole.
     */
    narrowFrame(state, placed, cw) {
      const ids = [...state.visible];
      const whole = this.layout.bounds(ids, placed, NARROW_PAD);
      // a step with little on it is not blown up past 55% of the whole lesson's width (as elsewhere)
      const zWhole = Math.min(MAX_ZOOM, cw / Math.max(whole.w, this.full.w * 0.55));
      if (zWhole >= MIN_ZOOM) return { whole, focus: whole, z: zWhole };
      let focus = (state.focus || []).filter((id) => state.visible.has(id));
      if (!focus.length) focus = ids.filter((id) => (state.status || {})[id] !== 'dim');
      if (!focus.length) focus = ids;
      // the step's notes and labels count; links to parts outside the focus do not
      const box = this.layout.bounds(focus, { notes: placed.notes, pills: placed.pills, paths: [] }, NARROW_PAD);
      return { whole, focus: box, z: Math.max(zWhole, Math.min(MIN_ZOOM, cw / box.w)) };
    }

    // The camera for one step: the part of the drawing the frame shows.
    // Width (narrow screens): the step's frame (narrowFrame) at its zoom, centred on its focus but
    // kept inside the step where the step is bigger than the frame.
    // Canvas (the player layout): each step fitted to the canvas, magnified up to MAX_ZOOM screen
    // pixels per drawing unit.
    // Otherwise the frame keeps one aspect ratio (the whole lesson's) so the page never reflows;
    // each step's camera fits what is on screen, never zoomed in past 55% of the full width.
    fitCamera(state, placed) {
      const full = this.full, mode = this.mode();
      const cw = this.svg.clientWidth, ch = this.svg.clientHeight;
      if (mode === 'width' && cw > 0 && ch > 0) {
        const f = this.narrowFrame(state, placed, cw);
        const z = Math.min(f.z, ch / f.focus.h), w = cw / z, h = ch / z;
        // all of the step: centred on it. Its focus: centred on that, but where the step is smaller
        // than the frame the whole step stays in view, and where it is bigger the frame stays on it
        const part = f.focus !== f.whole;
        const clamp = (v, lo, hi) => Math.max(Math.min(lo, hi), Math.min(Math.max(lo, hi), v));
        const centre = (a, b, len) => (part ? clamp(b.x + b.w / 2, a.x + len / 2, a.x + a.w - len / 2) : a.x + a.w / 2);
        const cx = centre({ x: f.whole.x, w: f.whole.w }, { x: f.focus.x, w: f.focus.w }, w);
        const cy = centre({ x: f.whole.y, w: f.whole.h }, { x: f.focus.y, w: f.focus.h }, h);
        return { x: cx - w / 2, y: cy - h / 2, w, h };
      }
      const box = this.layout.bounds([...state.visible], placed);
      if (mode === 'canvas' && cw > 0 && ch > 0) {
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
        if (!b) continue;
        x0 = Math.min(x0, b.x); y0 = Math.min(y0, b.y); x1 = Math.max(x1, b.x + b.w); y1 = Math.max(y1, b.y + b.h);
      }
      // a lesson of scene steps only (no parts): its frame is the film frame the scenes are drawn in
      if (x0 === Infinity) { x0 = 0; y0 = 0; x1 = 1920; y1 = 1080; }
      const b = (this.full = { x: x0, y: y0, w: x1 - x0, h: y1 - y0 });
      this.cam = Object.assign({}, b);
      this.camFrom = this.camTo = null;
      this.applyCamera(b);
      const defs = el('defs', null, svg);
      NS.defs(defs);
      // a fine grid: four cells to a world unit (the flat view has no floor: the canvas is plain)
      if (!NS.flat) {
        const pat = el('pattern', { id: 'iso-grid', width: r1(NS.KX), height: r1(NS.KY), patternUnits: 'userSpaceOnUse' }, defs);
        el('path', { class: 'grid-line', d: `M0 ${r1(NS.KY / 2)} L${r1(NS.KX / 2)} 0 L${r1(NS.KX)} ${r1(NS.KY / 2)} L${r1(NS.KX / 2)} ${r1(NS.KY)} Z` }, pat);
        el('rect', { class: 'grid', x: r1(b.x - b.w), y: r1(b.y - b.h), width: r1(b.w * 3), height: r1(b.h * 3), fill: 'url(#iso-grid)' }, svg);
      }
      this.gFloor = el('g', { class: 'floor' }, svg);
      this.gLinks = el('g', { class: 'links' }, svg);
      this.gNodes = el('g', { class: 'nodes' }, svg);
      this.gPills = el('g', { class: 'pills' }, svg);
      this.gPackets = el('g', { class: 'packets' }, svg);
      this.gNotes = el('g', { class: 'notes' }, svg);
      this.gCode = el('g', { class: 'code' }, svg);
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

    /*
     * Draw one step. `prev` is what was on screen before (null: draw at once, no entrance).
     * opts.beats (the step's beats) and opts.landed (how many have landed; all by default): the step
     * is laid out and framed once, from its final picture, and what the beats still hold back is
     * drawn but hidden, so a beat that lands later appears in place and nothing else moves (land).
     * opts.before: the picture of the step before, for a count a `state` beat holds back.
     */
    show(state, prev, opts = {}) {
      this.gCode.innerHTML = '';
      if (opts.scene) return this.showScene(state, prev, opts);
      // after a scene step (code, timeline, screen) the diagram comes back whole: every part enters
      // again (a fade; on the page a zoom is a fade too), or is there at once (transition 'cut'); the
      // camera does not travel from the scene to it
      const back = !!this.sceneBox;
      this.sceneBox = null;
      if (back) prev = opts.transition === 'cut' ? null : { visible: new Set() };
      this.state = state;
      this.beats = opts.beats || [];
      this.before = opts.before || null;
      this.landed = opts.landed == null ? this.beats.length : Math.max(0, Math.min(this.beats.length, opts.landed));
      this.hold = NS.beatHold(this.beats, this.landed);
      const visible = state.visible;
      const placed = this.layout.step(state);
      const M = this.layout.M;
      this.svg.classList.toggle('static', !prev);
      this.svg.classList.toggle('reduced', !!this.reduced);
      this.placed = placed;
      this.prevState = prev;
      if (visible.size) this.moveCamera(this.fitCamera(state, placed), !prev || back);
      const was = prev ? prev.visible : new Set();
      const hotLinks = new Set();
      for (const f of state.flows) if (f.from && f.to) { hotLinks.add(f.from + '>' + f.to); hotLinks.add(f.to + '>' + f.from); }

      // links: along the grid, with an arrow head where the traffic goes; a dependency turns red
      // with a cross when the part it needs fails
      this.gLinks.innerHTML = '';
      this.linkEls = [];
      for (const l of this.links) {
        if (!visible.has(l.from) || !visible.has(l.to)) continue;
        const path = this.layout.hop(l.from, l.to);
        const fresh = !was.has(l.from) || !was.has(l.to);
        const fail = NS.linkFails(l, state.status);
        const g = el('g', { class: `link link-${l.style}${hotLinks.has(l.from + '>' + l.to) ? ' hot' : ''}${fail ? ' fail' : ''}${fresh ? ' enter' : ''}` }, this.gLinks);
        NS.drawLink(g, path, l, { fail });
        this.linkEls.push({ g, from: l.from, to: l.to });
      }

      // nodes, back to front; the name sits on the node, or in a tag where the layout put it
      this.gFloor.innerHTML = '';
      this.gNodes.innerHTML = '';
      this.nodeEls = new Map();
      this.padEls = new Map();
      const view = this.view();
      const order = NS.paintOrder([...visible].map((id) => this.nodes[id]).filter(Boolean));
      for (const n of order) this.nodeEls.set(n.id, this.drawNode(n, view, was.has(n.id) ? '' : ' enter', null));

      // notes
      this.gNotes.innerHTML = '';
      this.noteEls = [];
      for (const b of placed.notes) {
        const g = el('g', { class: 'note tone-' + (b.note.tone || 'plain') }, this.gNotes);
        this.noteEls.push({ g, index: state.notes.indexOf(b.note), node: b.note.node });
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
      this.pillEls = [];
      for (const p of placed.pills) {
        const key = p.x + ',' + p.y + p.label;
        if (!drawn.has(key)) {
          const g = el('g', { class: 'pill kind-' + p.kind }, this.gPills);
          el('line', { class: 'leader', x1: r1(p.ax), y1: r1(p.ay), x2: r1(p.cx), y2: r1(p.cy) }, g);
          const box = NS.tag(g, p, 'chip pill-chip');
          at(NS.packetShape(el('g', null, box), p.kind, 0.7).parentNode, [p.x + M.chipPad + 3, p.y + p.h / 2]);
          const room = p.w - 2 * M.chipPad - M.pillDot;
          el('text', { x: r1(p.x + M.chipPad + M.pillDot + room / 2), y: r1(p.y + p.h / 2 + 3.8), 'text-anchor': 'middle' }, box).textContent = p.label;
          drawn.set(key, { g, flows: [] });
          this.pillEls.push(drawn.get(key));
        }
        drawn.get(key).flows.push(p.index);
        pillOf[p.index] = drawn.get(key).g;
      }

      // packets; one a `send` beat holds back travels once, when its beat lands, and does not loop
      this.gPackets.innerHTML = '';
      const sent = new Set(this.beats.filter((b) => b.action === 'send').map((b) => b.flow));
      this.flows = state.flows.map((f, i) => this.makeFlow(f, pillOf[i], i, sent.has(i))).filter(Boolean);
      const byEdge = {};
      for (const f of this.flows) if (!f.burst) (byEdge[[f.from, f.to].sort().join('|')] = byEdge[[f.from, f.to].sort().join('|')] || []).push(f);
      for (const list of Object.values(byEdge)) list.forEach((f, k) => { f.restAt = (k + 1) / (list.length + 1); });
      const looping = this.flows.filter((f) => !f.once);
      this.period = Math.max(1, ...looping.map((f) => f.at + f.dur + (f.burstMs || 0))) + LOOP_PAUSE;
      this.elapsed = 0;
      this.clock = 0;
      this.applyHold(false);
      this.svg.setAttribute('data-beats-landed', this.landed);
      this.render(this.reduced ? null : 0);
    }

    /*
     * A scene step: a code editor and console, a timeline or a screen (shapes.js drawScene) in place
     * of the diagram, the camera on it. It fades in (opts.transition 'fade', the default, and a
     * zoom, which only a film draws) or is there at once ('cut'). A code console shows what
     * code-runs.js holds for this code; without it, a line saying to run scripts/code_runs.py (the
     * build check fails the same way).
     */
    showScene(state, prev, opts) {
      for (const g of [this.gFloor, this.gLinks, this.gNodes, this.gNotes, this.gPills, this.gPackets]) g.innerHTML = '';
      this.nodeEls = new Map(); this.padEls = new Map(); this.linkEls = []; this.noteEls = []; this.pillEls = []; this.flows = [];
      this.state = state; this.prevState = prev; this.placed = { notes: [], pills: [] };
      this.beats = []; this.landed = 0; this.hold = NS.beatHold([], 0);
      const scene = opts.scene, rows = scene.kind === 'code' ? NS.codeRows(scene) : null;
      // a run of code steps of one file shares one place (shapes.js codeRun)
      const drawn = NS.drawScene(this.gCode, scene, rows, opts.run);
      const enter = !!prev && opts.transition !== 'cut' && !this.reduced;
      this.svg.classList.toggle('static', !enter);
      if (enter) drawn.g.classList.add('enter');
      const b = drawn.geo.box;   // framed with a margin of 40 px of the film frame
      this.sceneBox = { x: b.x - 40, y: b.y - 40, w: b.w + 80, h: b.h + 80 };
      this.moveCamera(this.fitBox(this.sceneBox), true);
    }

    // The picture the nodes show now: the step's state, less the status and counts a beat still holds.
    view() {
      const state = this.state, hold = this.hold;
      if (!hold || !hold.status.size) return state;
      const status = Object.assign({}, state.status), counts = Object.assign({}, state.counts), of = Object.assign({}, state.of);
      const before = this.before || { counts: {}, of: {} };
      const own = (map, id) => !!map && Object.prototype.hasOwnProperty.call(map, id);
      for (const id of hold.status) {
        delete status[id];
        if (own(before.counts, id)) counts[id] = before.counts[id]; else delete counts[id];
        if (own(before.of, id)) of[id] = before.of[id]; else delete of[id];
      }
      return Object.assign({}, state, { status, counts, of });
    }

    // One node, with its pad, badge and name, as the view `state` has it; `old` is replaced in place.
    drawNode(n, state, cls, old) {
      const M = this.layout.M;
      const prev = this.prevState;
      const status = (state.status && state.status[n.id]) || '';
      const oldPad = this.padEls.get(n.id);
      if (oldPad) { oldPad.remove(); this.padEls.delete(n.id); }
      if (status === 'active' && NS.KINDS[n.kind].pad !== 0) {
        this.padEls.set(n.id, el('path', { class: 'pad' + (old ? ' beat-in' : ''), d: NS.roundPath(n.pad, 12), 'data-id': n.id }, this.gFloor));
      }
      const g = el('g', { class: `node k-${n.kind} c-${n.color}${status ? ' is-' + status : ''}${cls}`, 'data-id': n.id }, this.gNodes);
      if (old) { this.gNodes.insertBefore(g, old); old.remove(); }
      n.draw(el('g', { class: 'shape' }, g), n, state);
      if (old) this.countFrom(g, n, old.__state || state, state);
      else if (prev && prev.visible.has(n.id)) this.countFrom(g, n, prev, state);
      g.__state = state;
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
      return g;
    }

    /*
     * Show or hide each part as the beats that have landed allow. A part a beat holds back carries
     * data-beat="k" (k counts from 1) and is hidden; when its beat lands it appears in place, with
     * an entrance (class beat-in) when `animate`. The sync check reads data-beat.
     */
    applyHold(animate) {
      const hold = this.hold, beatOf = {};
      this.beats.forEach((b, k) => {
        const key = b.action === 'note' ? 'note:' + b.note : b.action === 'send' ? 'flow:' + b.flow : (b.action === 'reveal' ? 'node:' : 'status:') + b.node;
        if (!(key in beatOf)) beatOf[key] = k + 1;
      });
      const set = (g, hidden, beat) => {
        if (!g) return;
        if (beat) g.setAttribute('data-beat', beat);
        const was = g.style.display === 'none';
        g.style.display = hidden ? 'none' : '';
        if (was && !hidden && animate && !this.reduced) { g.classList.remove('beat-in'); void g.getBoundingClientRect(); g.classList.add('beat-in'); }
      };
      const gone = (id) => hold.nodes.has(id);
      // a part held by more than one beat (a link between two revealed parts, a held note on a
      // revealed part) appears with the last of them, so it carries that beat
      const last = (...ks) => Math.max(0, ...ks.filter(Boolean)) || undefined;
      for (const [id, g] of this.nodeEls) set(g, gone(id), beatOf['node:' + id]);
      for (const l of this.linkEls) set(l.g, gone(l.from) || gone(l.to), last(beatOf['node:' + l.from], beatOf['node:' + l.to]));
      for (const nt of this.noteEls) set(nt.g, hold.notes.has(nt.index) || gone(nt.node), last(beatOf['note:' + nt.index], beatOf['node:' + nt.node]));
      const flowHidden = (i) => {
        const f = this.state.flows[i];
        return !f || hold.flows.has(i) || [f.from, f.to, f.burst].some((id) => id && gone(id));
      };
      for (const p of this.pillEls) set(p.g, p.flows.every(flowHidden), p.flows.map((i) => beatOf['flow:' + i]).find(Boolean));
      for (const f of this.flows) {
        f.hidden = flowHidden(f.index);
        if (beatOf['flow:' + f.index]) f.g.setAttribute('data-beat', beatOf['flow:' + f.index]);
        if (f.once && !f.hidden && f.landedAt == null) f.landedAt = animate ? this.clock : -Infinity;
      }
      // a status (or count) a beat holds: the node is drawn as it was, then again when the beat lands
      const view = this.view();
      for (const [id, g] of this.nodeEls) {
        const key = (view.status[id] || '') + '|' + JSON.stringify([(view.counts || {})[id], (view.of || {})[id]]);
        if (beatOf['status:' + id]) g.setAttribute('data-beat-status', beatOf['status:' + id]);
        if (g.__key == null) { g.__key = key; continue; }
        if (g.__key === key) continue;
        const n = this.nodes[id];
        // the part stays where it is and changes look at once (no entrance: it was already there);
        // a highlight under it fades in (drawNode)
        const fresh = this.drawNode(n, view, '', g);
        fresh.style.display = g.style.display;
        if (g.getAttribute('data-beat')) fresh.setAttribute('data-beat', g.getAttribute('data-beat'));
        if (beatOf['status:' + id]) fresh.setAttribute('data-beat-status', beatOf['status:' + id]);
        fresh.setAttribute('data-landed', '1');
        fresh.__key = key;
        this.nodeEls.set(id, fresh);
      }
    }

    // Land the beats up to `k` (in order); what they held appears in place, nothing else moves.
    land(k) {
      k = Math.max(this.landed, Math.min(this.beats.length, k));
      if (k === this.landed) return;
      this.landed = k;
      this.hold = NS.beatHold(this.beats, k);
      this.applyHold(true);
      if (this.reduced) this.render(null);
      this.svg.setAttribute('data-beats-landed', k);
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

    makeFlow(f, pill, index, once) {
      const kind = f.kind || 'req';
      const g = el('g', { class: 'packet kind-' + kind }, this.gPackets);
      const flow = Object.assign({ kind, g, pill, index, once: !!once, landedAt: null, hidden: false }, f);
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
        if (f.hidden) { this.renderHidden(f); continue; }
        if (t == null) { this.renderStatic(f); continue; }
        // a packet a beat sent: once, from the moment its beat landed
        const local = f.once ? (this.clock - f.landedAt) / f.dur : (t - f.at) / f.dur;
        if (f.burst) { this.renderBurst(f, f.target, local); continue; }
        const visible = local >= 0 && local <= 1;
        if (visible) {
          at(f.dot, line.at(f.path.pts, f.path.len * ease(clamp01(local))).p);
          f.dot.style.opacity = r1(Math.min(1, local / 0.1, (1 - local) / 0.1));
          if (f.pill) lit.add(f.pill);
        } else {
          f.dot.style.opacity = 0;
        }
        if (f.ring) this.renderBurst(f, f.hit, f.once ? (this.clock - f.landedAt - f.dur) / f.burstMs : (t - f.at - f.dur) / f.burstMs);
      }
      if (t != null) for (const f of this.flows) if (f.pill) f.pill.classList.toggle('on', lit.has(f.pill));
    }

    renderHidden(f) {
      if (f.dot) f.dot.style.opacity = 0;
      if (f.ring) f.ring.style.opacity = 0;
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
        this.clock += dt;
        this.render(this.elapsed);
      }
      requestAnimationFrame(this.loop);
    }

    replay() { this.elapsed = 0; this.clock = 0; this.playing = true; if (!this.reduced) this.render(0); }
    setPlaying(on) { this.playing = on; }
  }

  NS.Scene = Scene;
})();
