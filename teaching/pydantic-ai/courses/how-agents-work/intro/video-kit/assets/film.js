/*
 * Seekable renderer for a system lesson: draws the lesson's isometric world once, then builds one
 * paused GSAP timeline from window.PLAN (assets/schedule.js). Every visible property is a tween on
 * that timeline, so any frame can be rendered on its own.
 *
 * Shapes, link routes and text placement are the lesson engine's own files (assets/lesson/shapes.js
 * and layout.js, copied unchanged): names sit on their nodes, links follow the grid, notes and packet
 * labels go where the layout finds free space, and scripts/build.mjs audits every step for overlaps
 * with the same code.
 *
 * A lesson in the kit look (theme: 'kit') is drawn with the design-system kit, as on its page: the
 * engine's kit.js supplies the drawings and kit.css (copied from the lesson, linked by index.html)
 * their colours and fonts, under html[data-art="kit"]. compositions/diagram.html ties the engine's
 * own parts (names, notes, lines, packets) to the kit's tokens.
 */
(function () {
  'use strict';
  const NS = window.Lessons;
  const { r1, el, line } = NS;

  const W = 1920, H = 1080;
  const BOX = { x: 120, y: 330, w: 1680, h: 690 };   // where the camera fits each step, in frame px
  const MAX_SCALE = 2.9;
  const FADE_TOP = 325, FADE_SIDE = 110;              // the world fades out above / beside these (diagram.html mask)
  const FONT = 13;                                    // svg units; the camera scales it 1.5x to 2.9x
  const DOTS = 12;                                    // kit look: the canvas dots, one every DOTS units
  const isKit = (LESSON) => LESSON.theme === 'kit' && !!NS.KIT;
  // text is measured in the face it is drawn in: the kit's sans, or the paper look's mono
  const textMetrics = (LESSON) => NS.Layout.metrics(FONT, isKit(LESSON) ? LESSON : null);

  // The part of the world a box of content is framed in: fitted into BOX, never past MAX_SCALE.
  function viewOf(b) {
    const s = Math.min(BOX.w / b.w, BOX.h / b.h, MAX_SCALE);
    const cx = b.x + b.w / 2, cy = b.y + b.h / 2;
    return { x: cx - (BOX.x + BOX.w / 2) / s, y: cy - (BOX.y + BOX.h / 2) / s, w: W / s, h: H / s, s };
  }

  // What one shot frames: its focus nodes, the notes on them, and the labels of packets between them.
  function shotBox(layout, step, sl, shot) {
    return layout.bounds(shot.focus, shot.notes === false ? null : {
      notes: sl.notes.filter((b) => shot.focus.includes(b.note.node)),
      pills: sl.pills.filter((p) => { const f = step.flows[p.index]; return shot.focus.includes(f.from) && shot.focus.includes(f.to); }),
    }, 30);
  }
  const shotsOf = (step) => (step.shots.length ? step.shots : [{ at: step.scene.start, focus: step.focus, notes: true }]);

  // The state the layout places text for, from one step of the plan, with the counts the lesson's
  // own fold gives that step (`lesson`: NS.foldStates of the lesson's steps).
  // A node that is active at any moment of the step keeps its highlight pad clear of text all step.
  const stateOf = (step, lesson) => {
    const status = {};
    for (const st of step.status || []) for (const id in st.map) if (st.map[id] === 'active') status[id] = 'active';
    const own = lesson[step.index] || {};
    return { visible: new Set(step.visible), notes: step.notes, flows: step.flows, status, counts: own.counts || {}, of: own.of || {} };
  };

  /*
   * When each node is on screen: a list of { in, out } (seconds; out is Infinity while it stays).
   * A node lands at its step's `enter` time and leaves at the start of the step that removes it;
   * a node removed and added again gets a second span.
   */
  function nodeSpans(PLAN) {
    const spans = {};
    let shown = new Set();
    for (const step of PLAN.steps) {
      const now = new Set(step.visible);
      for (const id of shown) if (!now.has(id)) spans[id][spans[id].length - 1].out = step.scene.start;
      for (const id of now) if (!shown.has(id)) (spans[id] = spans[id] || []).push({ in: step.enter[id] ?? step.scene.start, out: Infinity });
      shown = now;
    }
    return spans;
  }
  // Where two lists of spans overlap: when a link between two nodes can show.
  function bothSpans(a = [], b = []) {
    const out = [];
    for (const x of a) for (const y of b) {
      const s = { in: Math.max(x.in, y.in), out: Math.min(x.out, y.out) };
      if (s.in < s.out) out.push(s);
    }
    return out.sort((p, q) => p.in - q.in);
  }

  function build(stage, PLAN, LESSON) {
    const tl = gsap.timeline({ paused: true });
    const kit = isKit(LESSON);
    // the kit's tokens apply under html[data-art="kit"] (index.html sets it; so does the film), and
    // the composition's own kit rules key on the same mark on its root (the renderer scopes them)
    if (kit) {
      document.documentElement.setAttribute('data-art', 'kit');
      (stage.parentElement || stage).setAttribute('data-art', 'kit');
    }
    const layout = NS.Layout.create(LESSON, textMetrics(LESSON));
    const M = layout.M, nodes = layout.nodes;
    const folded = NS.foldStates(LESSON.steps);
    const states = PLAN.steps.map((step) => stateOf(step, folded));
    const placed = states.map((st) => layout.step(st));
    const spans = nodeSpans(PLAN);

    const camera = (b) => { const v = viewOf(b); return `${r1(v.x)} ${r1(v.y)} ${r1(v.w)} ${r1(v.h)}`; };

    /* ---------- world ---------- */
    const svg = el('svg', { class: 'world', width: W, height: H, viewBox: `0 0 ${W} ${H}` });
    stage.appendChild(svg);
    const full = layout.bounds(Object.keys(nodes), null);
    const defs = el('defs', null, svg);
    NS.defs(defs);
    if (kit) {
      // the kit's canvas: a square field of dots, in the world so it moves with the camera
      const pat = el('pattern', { id: 'film-grid', width: DOTS, height: DOTS, patternUnits: 'userSpaceOnUse' }, defs);
      el('circle', { class: 'grid-dot', cx: DOTS / 2, cy: DOTS / 2, r: 0.85 }, pat);
    } else {
      const pat = el('pattern', { id: 'film-grid', width: r1(NS.KX), height: r1(NS.KY), patternUnits: 'userSpaceOnUse' }, defs);
      el('path', { class: 'grid-line', d: `M0 ${r1(NS.KY / 2)} L${r1(NS.KX / 2)} 0 L${r1(NS.KX)} ${r1(NS.KY / 2)} L${r1(NS.KX / 2)} ${r1(NS.KY)} Z` }, pat);
    }
    el('rect', { x: r1(full.x - 2000), y: r1(full.y - 1500), width: r1(full.w + 4000), height: r1(full.h + 3000), fill: 'url(#film-grid)' }, svg);
    const gFloor = el('g', { class: 'floor' }, svg);
    const gLinks = el('g', { class: 'links' }, svg);
    const gNodes = el('g', { class: 'nodes' }, svg);
    const gPills = el('g', { class: 'pills' }, svg);
    const gPackets = el('g', { class: 'packets' }, svg);
    const gNotes = el('g', { class: 'notes' }, svg);

    /* ---------- nodes: the name is on the node, or in a tag where the layout put it ---------- */
    const view = {};
    const order = NS.paintOrder(Object.values(nodes));
    for (const n of order) {
      const base = `node k-${n.kind} c-${n.color}`;
      const pad = el('path', { class: 'pad', d: NS.roundPath(n.pad, 12), opacity: 0, visibility: NS.KINDS[n.kind].pad === 0 ? 'hidden' : null }, gFloor);
      const g = el('g', { class: base, id: 'node-' + n.id }, gNodes);
      const drop = el('g', { class: 'drop' }, g);
      const body = el('g', { class: 'body' }, drop);
      const shape = el('g', { class: 'shape' }, body);
      n.draw(shape, n, {});
      // a kit drawing carries its state on the drawing itself (.pl redeclares its colours), and has
      // its own tick and cross
      const art = shape.querySelector('.kit-art');
      const own = !!NS.KINDS[n.kind].ownBadge;
      // a kit lane or tray that counts: per step, slots on the drawing or the number in the name tag
      const counts = art ? PLAN.steps.map((step, i) => (step.visible.includes(n.id) ? NS.kitCount(n, states[i]) : undefined)) : [];
      const tags = [];   // { g, key, from: step index } one name tag per run of steps that show the same one
      if (n.name.mode === 'face') {
        const name = el('g', { class: 'name', style: `font-size:${r1(n.name.font)}px`, transform: n.name.matrix ? `matrix(${n.name.matrix.join(' ')})` : null }, body);
        for (const row of n.name.lines) el('text', { x: r1(row.x), y: r1(row.y), 'text-anchor': 'middle' }, name).textContent = row.text;
      } else if (n.name.mode === 'chip') {
        // drawn by the engine, as on the page: the name, and the number chip when the part counts past its slots
        PLAN.steps.forEach((step, i) => {
          if (!step.visible.includes(n.id)) return;
          const t = layout.nameTag(n, states[i]), key = t.num || '';
          if (tags.length && tags[tags.length - 1].key === key) return;
          tags.push({ g: NS.nameTag(body, n, t, M), key, from: i });
        });
        if (!tags.length) tags.push({ g: NS.nameTag(body, n, layout.nameTag(n, {}), M), key: '', from: 0 });
        tags.forEach((t, k) => { if (k) gsap.set(t.g, { attr: { visibility: 'hidden' } }); });
      }
      const [bx, by] = n.badge;
      const badges = {};
      for (const kind of own ? [] : ['ok', 'error']) {
        const badge = el('g', { class: 'badge badge-' + kind, opacity: 0 }, body);
        el('circle', { cx: r1(bx), cy: r1(by), r: 9 }, badge);
        el('path', { d: kind === 'ok' ? `M${r1(bx - 4)} ${r1(by)} l2.9 3.1 l5.2 -6` : `M${r1(bx - 3.4)} ${r1(by - 3.4)} l6.8 6.8 M${r1(bx + 3.4)} ${r1(by - 3.4)} l-6.8 6.8` }, badge);
        badges[kind] = { g: badge, origin: `${r1(bx)} ${r1(by)}` };
      }
      // an error on a block shows as a cross in place of its icon, so it needs no badge
      if (n.name.mode === 'face') delete badges.error;
      if (own && art) {
        // the kit's tick pops in like the film's own badges
        const tick = art.querySelector('use[href="#pl-badge"]');
        if (tick) badges.ok = { g: tick, kit: true };
      }
      view[n.id] = { g, drop, body, pad, badges, base, art, counts, tags };
      // on screen while the lesson shows it: lands with a drop, leaves with a fade when a step removes it
      const sp = spans[n.id] || [];
      gsap.set(drop, { opacity: sp.length && sp[0].in <= 0 ? 1 : 0 });
      for (const s of sp) {
        if (s.in > 0) tl.fromTo(drop, { opacity: 0, y: -26 }, { opacity: 1, y: 0, duration: 0.6, ease: 'expo.out', immediateRender: false }, s.in);
        if (s.out < Infinity) tl.to(drop, { opacity: 0, duration: 0.35, ease: 'power2.in' }, s.out);
      }
    }

    /* ---------- status, and the counts of kit lanes and trays ---------- */
    const timeline = {}; // node -> [{t, s}]
    PLAN.steps.forEach((step, i) => {
      for (const st of step.status) {
        for (const id of step.visible) (timeline[id] = timeline[id] || []).push({ t: st.at, s: st.map[id] || '' });
      }
      // a node the step removes drops its state (its highlight pad must not stay behind)
      if (i) for (const id of PLAN.steps[i - 1].visible) if (!step.visible.includes(id)) timeline[id].push({ t: step.scene.start, s: '' });
    });
    // A count changes when the step's status lands, as on the page: slots fill or empty one after
    // another (--pl-count and --pl-of eased on the timeline), or the name tag swaps to the new number.
    // The drawing's class carries both its state and whether it shows slots (NS.kitArtClass).
    const countAt = {}; // node -> [{t, k}]
    for (const n of order) {
      const v = view[n.id];
      if (!v.art || !v.counts.some(Boolean)) continue;
      const list = (countAt[n.id] = []);
      let was = null;
      PLAN.steps.forEach((step, i) => {
        const k = v.counts[i];
        if (k === undefined) return;   // not on screen: it keeps its last count until it shows again
        const t = step.status[0].at;
        list.push({ t, k });
        const same = was && k && was.count === k.count && was.of === k.of && was.slots === k.slots;
        if (k && k.slots && !same) {
          const to = { '--pl-count': k.count, '--pl-of': k.of != null ? k.of : k.count };
          if (was && was.slots) {
            // a total that appears starts at the count, one that goes away ends at it: no slot flickers
            tl.fromTo(v.art, { '--pl-count': was.count, '--pl-of': was.of != null ? was.of : was.count },
              Object.assign({ duration: 0.65, ease: 'power1.inOut', immediateRender: false }, to), t);
          } else if (was) tl.set(v.art, to, t);
          else gsap.set(v.art, to);
        } else if (was && was.slots && !(k && k.slots)) tl.set(v.art, { '--pl-count': 0, '--pl-of': 0 }, t);   // no slots: none filled
        was = k;
      });
      // the name tag that goes with each run of steps
      for (let k = 1; k < v.tags.length; k++) {
        const t = PLAN.steps[v.tags[k].from].status[0].at;
        tl.set(v.tags[k - 1].g, { attr: { visibility: 'hidden' } }, t);
        tl.set(v.tags[k].g, { attr: { visibility: 'visible' } }, t);
      }
    }
    for (const n of order) {
      const v = view[n.id];
      if (!v.art) continue;
      // the drawing's class: one event list of state and slots changes, in time order
      const events = (timeline[n.id] || []).map((e) => ({ t: e.t, s: e.s })).concat((countAt[n.id] || []).map((e) => ({ t: e.t, k: e.k })));
      events.sort((a, b) => a.t - b.t);
      let s = '', slots = false, cls = NS.kitArtClass(n, '', false);
      const first = (countAt[n.id] || [])[0];
      if (first && first.k && first.k.slots) { slots = true; cls = NS.kitArtClass(n, '', true); }
      v.art.setAttribute('class', cls);
      for (const e of events) {
        if ('s' in e) s = e.s; else slots = !!(e.k && e.k.slots);
        const next = NS.kitArtClass(n, s, slots);
        if (next !== cls) tl.set(v.art, { attr: { class: next } }, e.t);
        cls = next;
      }
    }
    for (const id in timeline) {
      const v = view[id];
      let prev = '';
      for (const { t, s } of timeline[id].sort((a, b) => a.t - b.t)) {
        if (s === prev) continue;
        tl.set(v.g, { attr: { class: v.base + (s ? ' is-' + s : '') } }, t);
        if ((s === 'dim') !== (prev === 'dim')) tl.to(v.body, { opacity: s === 'dim' ? 0.35 : 1, duration: 0.35, ease: 'power2.inOut' }, t);
        if ((s === 'active') !== (prev === 'active')) tl.to(v.pad, { opacity: s === 'active' ? 1 : 0, duration: 0.3, ease: 'power2.out' }, t);
        for (const kind of ['ok', 'error']) {
          if (!v.badges[kind] || (s === kind) === (prev === kind)) continue;
          const b = v.badges[kind];
          if (b.kit) {
            // shown by the state class; only the pop is the film's
            if (s === kind) tl.fromTo(b.g, { scale: 0.4, transformOrigin: '50% 50%' }, { scale: 1, duration: 0.45, ease: 'back.out(2)', transformOrigin: '50% 50%', immediateRender: false }, t);
            continue;
          }
          if (s === kind) tl.fromTo(b.g, { opacity: 0, scale: 0.4, svgOrigin: b.origin }, { opacity: 1, scale: 1, duration: 0.45, ease: 'back.out(2)', svgOrigin: b.origin }, t);
          else tl.to(b.g, { opacity: 0, duration: 0.2 }, t);
        }
        prev = s;
      }
    }

    /* ---------- links: along the grid, with an arrow head where the traffic goes ---------- */
    // drawn by the engine's own drawLink (shapes.js), as on the page: line, the kit's marks along it
    // (a stream's channel, a stop bar, a dependency's ticks, a copy's chevrons), heads, and the cross
    // a dependency shows when the part it needs fails
    const linkEls = {};
    for (const l of LESSON.links || []) {
      const style = l.style || 'sync';
      const path = layout.hop(l.from, l.to);
      const kitLine = kit ? NS.KIT.connections[style] : null;
      const base = `link link-${style}`;
      // the wrapper fades the link in; the inner group carries the look (faded, or full ink while hot)
      const wrap = el('g', null, gLinks);
      const g = el('g', { class: base }, wrap);
      const drawn = NS.drawLink(g, path, Object.assign({}, l, { style }));
      const stroke = drawn.line, heads = drawn.heads;
      linkEls[l.from + '>' + l.to] = linkEls[l.to + '>' + l.from] = { g, base, link: l, cross: drawn.cross };
      // on screen while both ends are: it lands just after the later end, and leaves with the first to go
      const sp = bothSpans(spans[l.from], spans[l.to]);
      const solid = kitLine ? !kitLine.dash && !kitLine.channel && !drawn.marks.length : style === 'sync';
      const len = line.length(drawn.body);
      gsap.set(wrap, { opacity: sp.length && sp[0].in <= 0 ? 1 : 0 });
      sp.forEach((s, k) => {
        const t = s.in;
        if (t > 0 && solid) {
          // a solid link draws itself from one end, then its arrow heads land
          tl.set(wrap, { opacity: 1 }, t + 0.25);
          tl.fromTo(stroke, { attr: { 'stroke-dasharray': `${r1(len)} ${r1(len)}`, 'stroke-dashoffset': r1(len) } }, { attr: { 'stroke-dashoffset': 0 }, duration: 0.5, ease: 'power2.out', immediateRender: k === 0 }, t + 0.25);
          if (heads.length) tl.fromTo(heads, { opacity: 0 }, { opacity: 1, duration: 0.2, ease: 'power2.out', immediateRender: k === 0 }, t + 0.6);
        } else if (t > 0) {
          tl.fromTo(wrap, { opacity: 0 }, { opacity: 1, duration: 0.5, ease: 'power2.out', immediateRender: false }, t + 0.25);
        }
        if (s.out < Infinity) tl.to(wrap, { opacity: 0, duration: 0.3, ease: 'power2.in' }, s.out);
      });
    }
    for (const step of PLAN.steps) {
      const hot = new Set();
      for (const f of step.flows) if (f.from && f.to) hot.add(linkEls[f.from + '>' + f.to]);
      for (const h of hot) {
        if (!h) continue;
        tl.set(h.g, { attr: { class: h.base + ' hot' } }, step.scene.start);
        if (step.index < PLAN.steps.length - 1) tl.set(h.g, { attr: { class: h.base } }, step.scene.end);
      }
    }
    // a dependency turns red with its cross while the part it needs is in error (nothing rides it, so it is never hot)
    for (const h of new Set(Object.values(linkEls))) {
      if (!h.cross) continue;
      let was = false;
      for (const { t, s } of (timeline[h.link.to] || []).slice().sort((a, b) => a.t - b.t)) {
        const fail = s === 'error';
        if (fail === was) continue;
        tl.set(h.g, { attr: { class: h.base + (fail ? ' fail' : '') } }, t);
        tl.set(h.cross, { attr: { visibility: fail ? 'visible' : 'hidden' } }, t);
        was = fail;
      }
    }

    /* ---------- packets: unlabelled; failures burst on the node they hit ---------- */
    for (const step of PLAN.steps) {
      for (const f of step.flows) {
        const kind = f.kind || 'req';
        // a burst: the engine's ring on the floor round the part (shapes.js burstRing), under every part
        const burst = (n, at, dur, id) => {
          const a = NS.burstRing(n, 0), b = NS.burstRing(n, 1);
          const ring = el('ellipse', { class: `burst kind-${kind}`, cx: a.cx, cy: a.cy, rx: a.rx, ry: a.ry, opacity: 0, id }, gFloor);
          tl.fromTo(ring, { attr: { rx: a.rx, ry: a.ry }, opacity: 0.95 }, { attr: { rx: b.rx, ry: b.ry }, opacity: 0, duration: dur, ease: 'power2.out', immediateRender: false }, at);
        };
        if (f.burst) {
          for (const [k, delay] of [[0, 0], [1, 0.16]]) burst(nodes[f.burst], f.t0 + delay, 0.8, `${f.key}-r${k}`);
          continue;
        }
        const b = nodes[f.to];
        // edge to edge along the link: the packet never crosses a node, so it never runs over a name
        const pts = layout.hop(f.from, f.to).pts, total = line.length(pts) || 1;
        const g = el('g', { class: 'packet kind-' + kind, id: f.key, opacity: 0 }, gPackets);
        NS.packetShape(g, kind, 1.5);
        // each straight stretch takes its share of the time; speed is continuous round the corner
        let at = f.t0;
        for (let k = 1; k < pts.length; k++) {
          const share = Math.hypot(pts[k][0] - pts[k - 1][0], pts[k][1] - pts[k - 1][1]) / total;
          const ease = pts.length === 2 ? 'sine.inOut' : k === 1 ? 'sine.in' : k === pts.length - 1 ? 'sine.out' : 'none';
          tl.fromTo(g, { x: pts[k - 1][0], y: pts[k - 1][1] }, { x: pts[k][0], y: pts[k][1], duration: f.dur * share, ease, immediateRender: k === 1 }, at);
          at += f.dur * share;
        }
        tl.fromTo(g, { opacity: 0 }, { opacity: 1, duration: 0.12, immediateRender: false }, f.t0);
        tl.to(g, { opacity: 0, duration: 0.14 }, f.t0 + f.dur - 0.1);
        if (kind === 'error' || kind === 'dead') burst(b, f.t0 + f.dur, 0.65);
      }
    }

    /* ---------- packet labels: fixed pills beside the path, landing as their packet leaves ---------- */
    PLAN.steps.forEach((step, i) => {
      const last = step.index === PLAN.steps.length - 1;
      const drawn = new Map();
      for (const p of placed[i].pills) {
        const key = p.x + ',' + p.y + p.label;
        const t0 = step.flows[p.index].t0;
        if (drawn.has(key)) continue;
        drawn.set(key, true);
        const g = el('g', { class: 'pill kind-' + p.kind, id: `${step.scene.id}-p${p.index}`, opacity: 0 }, gPills);
        el('line', { class: 'leader', x1: r1(p.ax), y1: r1(p.ay), x2: r1(p.cx), y2: r1(p.cy) }, g);
        // the tag carries a small copy of its packet, then the text
        const box = NS.tag(g, p, 'chip pill-chip');
        NS.packetShape(el('g', { transform: `translate(${r1(p.x + M.chipPad + 3.5)} ${r1(p.y + p.h / 2)})` }, box), p.kind, 0.82);
        const room = p.w - 2 * M.chipPad - M.pillDot;
        el('text', { x: r1(p.x + M.chipPad + M.pillDot + room / 2), y: r1(p.y + p.h / 2 + FONT * 0.35), 'text-anchor': 'middle' }, box).textContent = p.label;
        const origin = `${r1(p.cx)} ${r1(p.cy)}`;
        tl.fromTo(g, { opacity: 0, scale: 0.9, svgOrigin: origin }, { opacity: 1, scale: 1, duration: 0.3, ease: 'expo.out', svgOrigin: origin }, t0);
        if (!last) tl.to(g, { opacity: 0, duration: 0.25, ease: 'power2.in' }, Math.max(t0 + 0.4, step.scene.end - 0.3));
      }
    });

    /* ---------- notes ---------- */
    PLAN.steps.forEach((step, i) => {
      const last = step.index === PLAN.steps.length - 1;
      for (const b of placed[i].notes) {
        const note = b.note;
        const g = el('g', { class: 'note tone-' + (note.tone || 'plain'), id: note.key, opacity: 0 }, gNotes);
        el('line', { class: 'leader', x1: r1(b.ax), y1: r1(b.ay), x2: r1(b.ex), y2: r1(b.ey) }, g);
        el('circle', { class: 'leader-dot', cx: r1(b.ax), cy: r1(b.ay), r: 3 }, g);
        const box = NS.tag(g, b, 'note-box', b.lines.length > 1 ? 10 : null);
        const [shadow, rect] = box.querySelectorAll('rect');
        const texts = b.lines.map((row, k) => {
          const t = el('text', { x: r1(b.x + M.notePadX), y: r1(b.y + M.notePadY + M.noteLine * (k + 0.72)) }, box);
          t.textContent = row;
          return t;
        });
        const origin = `${r1(b.ex)} ${r1(b.ey)}`;
        tl.fromTo(g, { opacity: 0, scale: 0.94, svgOrigin: origin }, { opacity: 1, scale: 1, duration: 0.35, ease: 'expo.out', svgOrigin: origin }, note.at);
        if (note.lineAt) {
          // revealed line by line: the box starts one line tall and grows with each line, so it never
          // stands half empty. It grows away from its leader: upward above a node, downward below it,
          // both ways beside it.
          const tall = (k) => M.notePadY * 2 + M.noteLine * (k + 1);
          const lift = (k) => (b.side === 'above' ? b.h - tall(k) : b.side === 'below' ? 0 : (b.h - tall(k)) / 2);
          const frame = (k) => ({ height: r1(tall(k)), y: r1(b.y + lift(k)) });
          const under = (k) => ({ height: r1(tall(k)), y: r1(b.y + lift(k) + 2) });
          gsap.set(rect, { attr: frame(0) });
          gsap.set(shadow, { attr: under(0) });
          texts.forEach((t, k) => {
            const when = note.lineAt[k] ?? note.at;
            tl.fromTo(t, { opacity: 0 }, { opacity: 1, duration: 0.18, ease: 'power2.out' }, when);
            if (k > 0) tl.to(rect, { attr: frame(k), duration: 0.2, ease: 'power2.out' }, when - 0.05);
            if (k > 0) tl.to(shadow, { attr: under(k), duration: 0.2, ease: 'power2.out' }, when - 0.05);
          });
          if (b.side !== 'below') {
            // the lines ride with the box while it is short
            gsap.set(texts, { y: lift(0) });
            for (let k = 1; k < texts.length; k++) tl.to(texts, { y: lift(k), duration: 0.2, ease: 'power2.out' }, (note.lineAt[k] ?? note.at) - 0.05);
          }
        }
        if (!last || note.until < step.scene.end) tl.to(g, { opacity: 0, duration: 0.25, ease: 'power2.in' }, Math.max(note.at + 0.4, note.until - 0.3));
      }
    });

    /* ---------- camera ---------- */
    PLAN.steps.forEach((step, i) => {
      const sl = placed[i];
      const shots = shotsOf(step);
      const vb = camera(shotBox(layout, step, sl, shots[0]));
      // later shots inside the step follow the action
      shots.slice(1).forEach((shot) => {
        tl.to(svg, { attr: { viewBox: camera(shotBox(layout, step, sl, shot)) }, duration: 1.1, ease: 'power2.inOut' }, shot.at);
      });
      if (step.index === 0) tl.set(svg, { attr: { viewBox: vb } }, 0);
      else tl.to(svg, { attr: { viewBox: vb }, duration: 1.2, ease: 'power2.inOut' }, step.scene.start);
    });

    /* ---------- titles ---------- */
    const texts = document.createElement('div');
    texts.className = 'texts';
    stage.appendChild(texts);
    PLAN.steps.forEach((step) => {
      const s = step.scene;
      const last = step.index === PLAN.steps.length - 1;
      const box = document.createElement('div');
      box.className = 'step-text';
      box.id = 'text-' + s.id;
      const h = document.createElement('h1');
      // the diagram under the title band is masked out, so world labels passing beneath never show
      h.setAttribute('data-layout-allow-overlap', '');
      const words = step.title.split(' ').map((w) => {
        const span = document.createElement('span');
        span.className = 'w';
        span.textContent = w;
        h.appendChild(span);
        h.appendChild(document.createTextNode(' '));
        return span;
      });
      box.appendChild(h);
      let key = null;
      if (step.key) {
        key = document.createElement('p');
        key.className = 'key';
        key.setAttribute('data-layout-allow-overlap', '');
        key.textContent = step.key.text;
        box.appendChild(key);
      }
      texts.appendChild(box);
      if (step.index === 0) gsap.set(words, { opacity: 1, filter: 'blur(0px)' });
      else tl.fromTo(words, { opacity: 0, filter: 'blur(6px)' }, { opacity: 1, filter: 'blur(0px)', duration: 0.13, ease: 'power2.out', stagger: 0.067 }, s.start + 0.12);
      if (key) tl.fromTo(key, { opacity: 0, filter: 'blur(8px)' }, { opacity: 1, filter: 'blur(0px)', duration: 0.2, ease: 'power2.out' }, step.key.at);
      if (!last) {
        const out = key ? words.concat([key]) : words;
        tl.to(out, { opacity: 0, filter: 'blur(6px)', duration: 0.18, ease: 'power2.in', stagger: 0.02 }, s.end - 0.3);
      }
    });

    // hold the full length even where nothing moves
    tl.set({}, {}, PLAN.total);
    return tl;
  }

  // Every overlap in the film, for scripts/build.mjs: the lesson's own audit on the film's states.
  function audit(PLAN, LESSON) {
    const layout = NS.Layout.create(LESSON, textMetrics(LESSON));
    const found = layout.issues.map((i) => Object.assign({ step: 0 }, i));
    const folded = NS.foldStates(LESSON.steps);
    PLAN.steps.forEach((step, i) => {
      const sl = layout.step(stateOf(step, folded));
      for (const issue of sl.issues) found.push(Object.assign({ step: i + 1 }, issue));
      // text the camera cuts: a note or label that is on screen during a shot but only partly inside it
      const shots = shotsOf(step);
      const texts = sl.notes.map((b) => ({ r: b, what: `the note "${b.lines[0]}"`, from: b.note.at, to: b.note.until }))
        .concat(sl.pills.map((p) => ({ r: p, what: `the label "${p.label}"`, from: step.flows[p.index].t0, to: step.scene.end })));
      shots.forEach((shot, k) => {
        const start = (k === 0 ? step.scene.start : shot.at) + 1.1;
        const end = k + 1 < shots.length ? shots[k + 1].at : step.scene.end - 0.3;
        const v = viewOf(shotBox(layout, step, sl, shot));
        const x0 = v.x + FADE_SIDE / v.s, x1 = v.x + (W - FADE_SIDE) / v.s, y0 = v.y + FADE_TOP / v.s, y1 = v.y + v.h;
        for (const t of texts) {
          const seen = Math.min(end, t.to) - Math.max(start, t.from);
          if (seen < 0.5) continue;
          const r = t.r;
          const whole = r.x >= x0 && r.x + r.w <= x1 && r.y >= y0 && r.y + r.h <= y1;
          const gone = r.x + r.w < v.x || r.x > v.x + v.w || r.y + r.h < v.y + (FADE_TOP - 45) / v.s || r.y > v.y + v.h;
          if (!whole && !gone) found.push({ step: i + 1, level: 'warn', message: `${t.what} is cut by the frame edge for ${seen.toFixed(1)} s in shot ${k + 1}; add its node to that shot's focus, or time it for another shot` });
        }
      });
    });
    return found;
  }

  window.Film = { build, audit, FONT };
})();
