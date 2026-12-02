/*
 * Seekable renderer for a system lesson: draws the lesson's isometric world once, then builds one
 * paused GSAP timeline from window.PLAN (assets/schedule.js). Every visible property is a tween on
 * that timeline, so any frame can be rendered on its own.
 *
 * Shapes, link routes and text placement are the lesson engine's own files (assets/lesson/shapes.js
 * and layout.js, copied unchanged): names sit on their nodes, links follow the grid, notes and packet
 * labels go where the layout finds free space, and scripts/build.mjs audits every step for overlaps
 * with the same code.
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

  function chip(parent, text, rect, cls) {
    const g = NS.tag(parent, rect, 'chip ' + (cls || ''));
    el('text', { x: r1(rect.x + rect.w / 2), y: r1(rect.y + rect.h / 2 + FONT * 0.35), 'text-anchor': 'middle' }, g).textContent = text;
    return g;
  }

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

  // The state the layout places text for, from one step of the plan.
  // A node that is active at any moment of the step keeps its highlight pad clear of text all step.
  const stateOf = (step) => {
    const status = {};
    for (const st of step.status || []) for (const id in st.map) if (st.map[id] === 'active') status[id] = 'active';
    return { visible: new Set(step.visible), notes: step.notes, flows: step.flows, status };
  };

  function build(stage, PLAN, LESSON) {
    const tl = gsap.timeline({ paused: true });
    const layout = NS.Layout.create(LESSON, NS.Layout.metrics(FONT));
    const M = layout.M, nodes = layout.nodes;
    const placed = PLAN.steps.map((step) => layout.step(stateOf(step)));

    const camera = (b) => { const v = viewOf(b); return `${r1(v.x)} ${r1(v.y)} ${r1(v.w)} ${r1(v.h)}`; };

    /* ---------- world ---------- */
    const svg = el('svg', { class: 'world', width: W, height: H, viewBox: `0 0 ${W} ${H}` });
    stage.appendChild(svg);
    const full = layout.bounds(Object.keys(nodes), null);
    const defs = el('defs', null, svg);
    NS.defs(defs);
    const pat = el('pattern', { id: 'film-grid', width: r1(NS.KX), height: r1(NS.KY), patternUnits: 'userSpaceOnUse' }, defs);
    el('path', { class: 'grid-line', d: `M0 ${r1(NS.KY / 2)} L${r1(NS.KX / 2)} 0 L${r1(NS.KX)} ${r1(NS.KY / 2)} L${r1(NS.KX / 2)} ${r1(NS.KY)} Z` }, pat);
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
      n.draw(el('g', { class: 'shape' }, body), n, {});
      if (n.name.mode === 'face') {
        const name = el('g', { class: 'name', style: `font-size:${r1(n.name.font)}px`, transform: n.name.matrix ? `matrix(${n.name.matrix.join(' ')})` : null }, body);
        for (const row of n.name.lines) el('text', { x: r1(row.x), y: r1(row.y), 'text-anchor': 'middle' }, name).textContent = row.text;
      } else if (n.name.mode === 'chip') {
        chip(body, n.name.text, n.name.rect, 'label');
      }
      const [bx, by] = n.badge;
      const badges = {};
      for (const kind of ['ok', 'error']) {
        const badge = el('g', { class: 'badge badge-' + kind, opacity: 0 }, body);
        el('circle', { cx: r1(bx), cy: r1(by), r: 9 }, badge);
        el('path', { d: kind === 'ok' ? `M${r1(bx - 4)} ${r1(by)} l2.9 3.1 l5.2 -6` : `M${r1(bx - 3.4)} ${r1(by - 3.4)} l6.8 6.8 M${r1(bx + 3.4)} ${r1(by - 3.4)} l-6.8 6.8` }, badge);
        badges[kind] = { g: badge, origin: `${r1(bx)} ${r1(by)}` };
      }
      // an error on a block shows as a cross in place of its icon, so it needs no badge
      if (n.name.mode === 'face') delete badges.error;
      view[n.id] = { g, drop, body, pad, badges, base };
      const t0 = PLAN.nodeEnter[n.id];
      if (t0 == null) gsap.set(drop, { opacity: 0 });
      else if (t0 <= 0) gsap.set(drop, { opacity: 1 });
      else tl.fromTo(drop, { opacity: 0, y: -26 }, { opacity: 1, y: 0, duration: 0.6, ease: 'expo.out' }, t0);
    }

    /* ---------- status ---------- */
    const timeline = {}; // node -> [{t, s}]
    for (const step of PLAN.steps) {
      for (const st of step.status) {
        for (const id of step.visible) (timeline[id] = timeline[id] || []).push({ t: st.at, s: st.map[id] || '' });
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
          if (s === kind) tl.fromTo(b.g, { opacity: 0, scale: 0.4, svgOrigin: b.origin }, { opacity: 1, scale: 1, duration: 0.45, ease: 'back.out(2)', svgOrigin: b.origin }, t);
          else tl.to(b.g, { opacity: 0, duration: 0.2 }, t);
        }
        prev = s;
      }
    }

    /* ---------- links: along the grid, with an arrow head where the traffic goes ---------- */
    const linkEls = {};
    for (const l of LESSON.links || []) {
      const style = l.style || 'sync';
      const path = layout.hop(l.from, l.to);
      const arrows = l.arrows || (style === 'sync' || style === 'external' ? 'both' : 'end');
      const base = `link link-${style}`;
      // the wrapper fades the link in; the inner group carries the look (faded, or full ink while hot)
      const wrap = el('g', null, gLinks);
      const g = el('g', { class: base }, wrap);
      const body = line.slice(path.pts, arrows === 'both' ? 5 : 0, path.len - (arrows === 'none' ? 0 : 5));
      const stroke = el('path', { class: 'link-line', d: NS.roundPath(body, 9, false) }, g);
      const heads = [];
      if (arrows !== 'none') heads.push(NS.arrowHead(g, path.pts, false));
      if (arrows === 'both') heads.push(NS.arrowHead(g, path.pts, true));
      linkEls[l.from + '>' + l.to] = linkEls[l.to + '>' + l.from] = { g, base };
      const t = Math.max(PLAN.nodeEnter[l.from] ?? Infinity, PLAN.nodeEnter[l.to] ?? Infinity);
      if (t === Infinity) { gsap.set(wrap, { opacity: 0 }); continue; }
      if (t <= 0) continue;
      if (style === 'sync') {
        // a solid link draws itself from one end, then its arrow heads land
        const len = line.length(body);
        gsap.set(wrap, { opacity: 0 });
        tl.set(wrap, { opacity: 1 }, t + 0.25);
        tl.fromTo(stroke, { attr: { 'stroke-dasharray': `${r1(len)} ${r1(len)}`, 'stroke-dashoffset': r1(len) } }, { attr: { 'stroke-dashoffset': 0 }, duration: 0.5, ease: 'power2.out' }, t + 0.25);
        if (heads.length) tl.fromTo(heads, { opacity: 0 }, { opacity: 1, duration: 0.2, ease: 'power2.out' }, t + 0.6);
      } else {
        tl.fromTo(wrap, { opacity: 0 }, { opacity: 1, duration: 0.5, ease: 'power2.out' }, t + 0.25);
      }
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

    /* ---------- packets: unlabelled; failures burst on the node they hit ---------- */
    for (const step of PLAN.steps) {
      for (const f of step.flows) {
        const kind = f.kind || 'req';
        if (f.burst) {
          const c = nodes[f.burst].burst;
          for (const [k, delay] of [[0, 0], [1, 0.16]]) {
            const ring = el('circle', { class: `burst kind-${kind}`, cx: r1(c[0]), cy: r1(c[1]), r: 10, opacity: 0, id: `${f.key}-r${k}` }, gPackets);
            tl.fromTo(ring, { attr: { r: 8 }, opacity: 0.95 }, { attr: { r: 30 }, opacity: 0, duration: 0.8, ease: 'power2.out', immediateRender: false }, f.t0 + delay);
          }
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
        if (kind === 'error' || kind === 'dead') {
          const c = b.burst;
          const ring = el('circle', { class: `burst kind-${kind}`, cx: r1(c[0]), cy: r1(c[1]), r: 10, opacity: 0 }, gPackets);
          tl.fromTo(ring, { attr: { r: 8 }, opacity: 0.95 }, { attr: { r: 28 }, opacity: 0, duration: 0.65, ease: 'power2.out', immediateRender: false }, f.t0 + f.dur);
        }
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
    const layout = NS.Layout.create(LESSON, NS.Layout.metrics(FONT));
    const found = layout.issues.map((i) => Object.assign({ step: 0 }, i));
    PLAN.steps.forEach((step, i) => {
      const sl = layout.step(stateOf(step));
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
