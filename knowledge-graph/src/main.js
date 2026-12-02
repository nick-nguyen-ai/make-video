// Clock, controls and the one render(t) that draws the whole page for a time t.
import { generate, makeUserEvent, AGENTS, N_NOTES } from './mock.js';
import { STAGE, GRAPH, LABEL_BOUNDS, HOME, SPHERE, projectAll, projectPoint, qMul, qAxisAngle, qFromRotVec, qNorm, qSlerp } from './layout.js';
import {
  activeSaves, activeAsk, counters, feedItems, logLines, folderCards, statusText, hubs,
  agentStates, agentObstacles, labelCandidates, placeLabels, clamp01, easeInOutCubic,
  pickNote, noteDetail, regionNote, grownLinks, autoZoom, ambientSparks,
} from './timeline.js';
import { autoCamera, withSides, turnToward } from './camera.js';
import { drawGraph, hexToRgb, makeSprites } from './draw-graph.js';
import { drawSignal, drawAskLines } from './draw-signals.js';
import { createPanels } from './panels.js';

function startApp() {
  const params = new URLSearchParams(location.search);
  const seed = parseInt(params.get('seed') || '7', 10) || 7;
  const data = generate(seed);
  const live = []; // updates typed on this page, each with its absolute time
  let liveSeq = 0;
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const root = document.documentElement;

  // ---- theme: night by default, day on request. All colours come from tokens.css. ----
  const FOLDER_IDS = ['people', 'sources', 'projects', 'ideas', 'daily', 'decisions'];
  function readTheme() {
    const css = getComputedStyle(root);
    const v = (name) => css.getPropertyValue(name).trim();
    const folders = FOLDER_IDS.map((id) => hexToRgb(v('--f-' + id)));
    const additive = v('--blend') === 'lighter';
    const th = {
      additive, folders,
      dots: [...folders.map((c) => ({ c, a: 1 })), { c: hexToRgb(v('--dot-dark')), a: additive ? 0.8 : 0.95 }, { c: hexToRgb(v('--dot-pale')), a: additive ? 0.7 : 0.8 }],
      lavender: hexToRgb(v('--lavender')), glow: hexToRgb(v('--glow')), ink: hexToRgb(v('--ink')), card: hexToRgb(v('--card-bg')),
      ring: hexToRgb(v('--agent-ring')), ghost: hexToRgb(v('--ghost')),
      agentCols: AGENTS.map((a) => hexToRgb(v('--agent-' + a.id))),
      sans: v('--font-sans'), mono: v('--font-mono'),
    };
    th.labelFont = '600 11px ' + th.sans;
    th.capFont = '8px ' + th.mono;
    return th;
  }
  try { const saved = localStorage.getItem('kg-theme'); if (saved === 'light' || saved === 'dark') root.dataset.look = saved; } catch { /* storage blocked: fine */ }
  if (params.get('theme') === 'light' || params.get('theme') === 'dark') root.dataset.look = params.get('theme');
  let theme = readTheme();
  let sprites = makeSprites(theme);
  const themeBtn = document.getElementById('theme-toggle');
  function setTheme(name) {
    root.dataset.look = name;
    try { localStorage.setItem('kg-theme', name); } catch { /* storage blocked: fine */ }
    theme = readTheme();
    sprites = makeSprites(theme);
    themeBtn.textContent = name === 'light' ? 'NIGHT' : 'DAY';
    needsDraw = true;
  }
  themeBtn.textContent = root.dataset.look === 'light' ? 'NIGHT' : 'DAY';
  themeBtn.addEventListener('click', () => setTheme(root.dataset.look === 'light' ? 'dark' : 'light'));

  // ---- stage, canvases ----
  const stage = document.getElementById('stage');
  const gCanvas = document.getElementById('graph');
  const oCanvas = document.getElementById('overlay');
  const gctx = gCanvas.getContext('2d');
  const octx = oCanvas.getContext('2d');
  let fit = 1, dpr = 1;

  function resize() {
    fit = Math.min(window.innerWidth / STAGE.W, window.innerHeight / STAGE.H);
    dpr = window.devicePixelRatio || 1;
    const ox = (window.innerWidth - STAGE.W * fit) / 2, oy = (window.innerHeight - STAGE.H * fit) / 2;
    stage.style.transform = `translate(${ox}px, ${oy}px) scale(${fit})`;
    const k = fit * dpr;
    gCanvas.width = Math.round(GRAPH.w * k); gCanvas.height = Math.round(GRAPH.h * k);
    oCanvas.width = Math.round(STAGE.W * k); oCanvas.height = Math.round(STAGE.H * k);
    needsDraw = true;
  }

  // Page element -> stage pixels (the stage is scaled with a CSS transform).
  function toStage(node) {
    const r = node.getBoundingClientRect(), s = stage.getBoundingClientRect();
    return { x: (r.left - s.left) / fit, y: (r.top - s.top) / fit, w: r.width / fit, h: r.height / fit };
  }

  // ---- text measuring for labels and agent names ----
  const mctx = document.createElement('canvas').getContext('2d');
  const cache = new Map();
  const measureWith = (font, extra) => (text) => {
    const key = font + '|' + text;
    let w = cache.get(key);
    if (w === undefined) { mctx.font = font; w = mctx.measureText(text).width + extra * text.length; cache.set(key, w); }
    return w;
  };
  const measure = measureWith(theme.labelFont, 0);
  const measureCap = measureWith(theme.capFont, 1);
  const measureName = measureWith('600 11.5px ' + theme.sans, 0);

  const panels = createPanels(document);
  const nAll = data.notes.length;
  const proj = new Float64Array(nAll * 3);
  const lit = new Float32Array(nAll), flash = new Float32Array(nAll), act = new Float32Array(nAll);
  const litFolder = new Int8Array(nAll);
  let lastLabels = [];
  let hover = -1;

  // ---- view: the automatic camera, with the person's drag, zoom and selection on top ----
  // While dragging, and for a few seconds after, the person's view wins; then it eases back to the automatic one.
  // A selected note puts the camera in 'focus': it turns and zooms from the view on screen to the note and its
  // linked notes, and stays there until the note is closed.
  const VIEW = { hold: 3.5, back: 1.6, sens: 0.0065, friction: 3.5, focusTurn: 0.9, zMin: 0.6, zMax: 3.2 };
  const view = { mode: 'auto', q: HOME, zoom: 1, vel: [0, 0, 0], released: 0, shown: HOME, shownZoom: 1, last: null, moved: 0 };
  let sel = null; // { id, nbrs, pref, ms }
  function userWeight(ms) {
    if (view.mode === 'auto') return 0;
    if (view.mode === 'drag' || view.mode === 'focus') return 1;
    if (sel) return 1; // after moving around a selected note, keep the person's view
    const s = (ms - view.released) / 1000;
    if (s < VIEW.hold) return 1;
    const w = 1 - easeInOutCubic(clamp01((s - VIEW.hold) / VIEW.back));
    if (w <= 0) view.mode = 'auto';
    return Math.max(0, w);
  }
  function camera(tAbs) {
    if (view.mode === 'focus') {
      const k = reduced ? 1 : easeInOutCubic(clamp01((performance.now() - view.start) / (VIEW.focusTurn * 1000)));
      view.q = qSlerp(view.from, view.to, k);
      view.zoom = Math.exp(Math.log(view.zFrom) + (Math.log(view.zTo) - Math.log(view.zFrom)) * k);
    }
    const auto = autoCamera(data, live, tAbs, reduced);
    const az = reduced ? 1 : autoZoom(data, live, tAbs);
    const w = userWeight(performance.now());
    view.shown = w > 0 ? qSlerp(auto, view.q, w) : auto;
    view.shownZoom = w > 0 ? Math.exp(Math.log(az) * (1 - w) + Math.log(view.zoom) * w) : az;
    return view;
  }
  const isBorn = (j) => j < N_NOTES || data.notes[j].bornT <= now();
  const unitPos = (id) => { const p = data.positions[id], n = Math.hypot(p[0], p[1], p[2]) || 1; return [p[0] / n, p[1] / n, p[2] / n]; };
  // Zoom so that the note's linked notes spread out around it.
  function focusZoom(id, nbrs) {
    const p = data.positions[id];
    let far = 0.06;
    for (const j of nbrs) { const o = data.positions[j]; far = Math.max(far, Math.hypot(o[0] - p[0], o[1] - p[1], o[2] - p[2])); }
    return Math.min(3.2, Math.max(1.4, 0.62 / far));
  }
  function select(id) {
    if (!(id >= 0 && id < nAll) || !isBorn(id)) return;
    const nbrs = data.adj[id].filter(isBorn);
    const to = turnToward(view.shown, unitPos(id), 0);
    sel = { id, nbrs, ms: performance.now() };
    view.from = view.shown; view.to = to; view.zFrom = view.shownZoom; view.zTo = focusZoom(id, nbrs);
    view.start = performance.now();
    view.mode = 'focus'; view.vel = [0, 0, 0];
    setHash('#note-' + id);
    needsDraw = true;
  }
  function deselect() {
    if (!sel) return;
    sel = null;
    panels.detail(null);
    setHash('');
    handBack();
  }
  // The selected note is kept in the address (#note-123), so a link can open the page on one note.
  function setHash(h) {
    try { if (location.hash !== h) history.replaceState(null, '', h || location.pathname + location.search); } catch { /* sandboxed: fine */ }
  }
  function selectFromHash() {
    const m = /^#note-(\d+)$/.exec(location.hash);
    const id = m ? parseInt(m[1], 10) : -1;
    if (id >= 0 && id < nAll && isBorn(id)) { if (!sel || sel.id !== id) select(id); } else if (sel) deselect();
  }
  function handBack() { // start easing back to the automatic camera now
    if (view.mode === 'auto') return;
    view.q = view.shown; view.zoom = view.shownZoom;
    view.mode = 'hold';
    view.vel = [0, 0, 0];
    view.released = performance.now() - VIEW.hold * 1000;
    needsDraw = true;
  }

  function render(tAbs) {
    if (!(tAbs >= 0)) tAbs = 0;

    // 1. Panels first, so a signal can start from where the newest message really is.
    panels.update({
      counters: counters(data, live, tAbs),
      feed: feedItems(data, live, tAbs),
      log: logLines(data, live, tAbs),
      cards: folderCards(data, live, tAbs),
      status: statusText(data, tAbs),
    });

    // 2. Where every note is now. Notes drift a little so the ball never looks frozen; notes not yet created
    //    are parked off screen.
    camera(tAbs);
    const q = view.shown, zoom = view.shownZoom;
    projectAll(data.positions, q, proj, zoom);
    const br = reduced ? 0 : 1.1 * zoom;
    for (let i = 0; i < nAll; i++) {
      if (i >= N_NOTES && !(data.notes[i].bornT <= tAbs)) { proj[i * 3] = -1e5; proj[i * 3 + 1] = -1e5; proj[i * 3 + 2] = -9; continue; }
      if (br) { proj[i * 3] += Math.sin(tAbs * 0.8 + i * 1.7) * br; proj[i * 3 + 1] += Math.cos(tAbs * 0.67 + i * 2.3) * br; }
    }

    // 3. The pulse of each save: a note lights when the wave, travelling along links, reaches it, with a flash
    //    that dies away. A later save wins on shared notes once its wave gets there.
    lit.fill(0); flash.fill(0); litFolder.fill(-1);
    const saves = activeSaves(data, live, tAbs);
    for (const s of saves) {
      const reg = s.region = data.regions.get(regionNote(s.ev));
      for (let k = 0; k < reg.members.length; k++) {
        const since = reduced ? s.ph.landed : (s.ph.wave - reg.arrive[k]) * s.ph.waveSec;
        if (since <= 0) continue;
        const i = reg.members[k];
        lit[i] = clamp01(since / (reduced ? 0.3 : 0.08)) * s.ph.strength;
        flash[i] = reduced ? 0 : Math.exp(-since / 0.22) * s.ph.strength;
        litFolder[i] = s.ev.folder;
      }
    }

    // 4. How active each note is otherwise: just saved, being read by a question, or touched by the log.
    act.fill(0);
    const hubList = hubs(data, live, tAbs);
    for (const h of hubList) act[h.note] = Math.max(act[h.note], h.alpha);
    const ask = activeAsk(data, tAbs);
    if (ask) for (const id of ask.ev.reads) act[id] = Math.max(act[id], ask.ph.presence);
    const sparks = reduced ? [] : ambientSparks(data, tAbs);
    for (const sp of sparks) for (const id of sp.notes) act[id] = Math.max(act[id], 1 - sp.age / sp.span);

    // 5. Agents and labels. With a note selected, only it and its named linked notes are labelled.
    const agents = agentStates(data, live, tAbs, proj, reduced, q, zoom);
    let cands;
    if (sel) {
      const n = data.notes[sel.id];
      cands = [{ note: sel.id, folder: n.folder, text: n.title, alpha: 1, pref: 'right' }];
      for (const j of sel.nbrs) {
        const m = data.notes[j];
        if (cands.length < 6) cands.push({ note: j, folder: m.folder, text: m.title, alpha: 1, pref: proj[j * 3] < SPHERE.cx ? 'left' : 'right' });
      }
    } else {
      cands = withSides(data, live, labelCandidates(data, live, tAbs), reduced);
    }
    if (hover >= 0 && !cands.some((c) => c.note === hover)) {
      const n = data.notes[hover];
      cands.unshift({ note: hover, folder: n.folder, text: n.title, alpha: 1, pref: proj[hover * 3] < SPHERE.cx ? 'left' : 'right', front: true });
    }
    const labels = placeLabels(cands, proj, measure, measureCap, agentObstacles(agents, measureName), LABEL_BOUNDS);
    lastLabels = labels;
    panels.detail(sel ? noteDetail(data, live, tAbs, sel.id) : null, select);

    // 6. Graph canvas, drawn in stage coordinates.
    const k = fit * dpr;
    gctx.setTransform(1, 0, 0, 1, 0, 0);
    gctx.globalCompositeOperation = 'source-over';
    gctx.clearRect(0, 0, gCanvas.width, gCanvas.height);
    gctx.setTransform(k, 0, 0, k, -GRAPH.x * k, -GRAPH.y * k);
    drawGraph(gctx, {
      data, proj, theme, sprites, lit, litFolder, flash, act, saves, hubList, agents, labels, q, zoom, t: tAbs, reduced,
      grown: grownLinks(data, live, tAbs), sparks, hover,
      sel: sel ? { id: sel.id, nbrs: sel.nbrs, k: reduced ? 1 : easeInOutCubic(clamp01((performance.now() - sel.ms) / 500)) } : null,
    });

    // 7. Overlay: signals that cross from the panels into the graph.
    octx.setTransform(1, 0, 0, 1, 0, 0);
    octx.clearRect(0, 0, oCanvas.width, oCanvas.height);
    octx.setTransform(k, 0, 0, k, 0, 0);
    if (!reduced) {
      for (const s of saves) {
        if (s.ph.landed > 0.7) continue;
        const node = panels.feedElement(s.key);
        let p0;
        if (node) { const r = toStage(node); p0 = [r.x, r.y + r.h / 2]; } else p0 = [GRAPH.x + GRAPH.w / 4, GRAPH.y + GRAPH.h];
        const id = s.ev.note;
        const tx = proj[id * 3], ty = proj[id * 3 + 1];
        // Zoomed in, a note can lie outside the panel: no signal is drawn to it. With a note open, signals are faint.
        if (tx < GRAPH.x || tx > GRAPH.x + GRAPH.w || ty < GRAPH.y + 30 || ty > GRAPH.y + GRAPH.h) continue;
        octx.globalAlpha = (0.25 + 0.75 * clamp01((proj[id * 3 + 2] + 0.1) / 0.3)) * (sel ? 0.2 : 1); // into the far side it dims
        drawSignal(octx, p0, [proj[id * 3], proj[id * 3 + 1]], s.ph, theme.folders[s.ev.folder], zoom, Math.round(s.start * 10));
        octx.globalAlpha = 1;
      }
    }
    if (ask && !ask.ph.searching) {
      const node = panels.feedElement(ask.key + ':a');
      const avatar = node && node.querySelector('.answer-cap i');
      if (avatar) {
        // The lines leave from the answering agent's avatar. A line to a note on the far side fades out.
        const r = toStage(avatar);
        const targets = ask.ev.reads.map((id) => ({ p: [proj[id * 3], proj[id * 3 + 1]], col: theme.folders[data.notes[id].folder],
          vis: clamp01((proj[id * 3 + 2] + 0.1) / 0.3) }));
        drawAskLines(octx, [r.x + r.w / 2, r.y + r.h / 2], targets, ask.ph);
      }
    }
    lastT = tAbs;
  }

  // ---- clock ----
  const frozen = params.has('t') ? parseFloat(params.get('t')) : null;
  let paused = frozen !== null;
  let pausedAt = frozen !== null ? frozen : 0;
  let origin = performance.now();
  let lastT = 0, needsDraw = true;
  const now = () => (paused ? pausedAt : (performance.now() - origin) / 1000);
  const seek = (t) => { pausedAt = Math.max(0, t); origin = performance.now() - pausedAt * 1000; needsDraw = true; };
  const setPaused = (p) => { if (p === paused) return; if (p) pausedAt = now(); else origin = performance.now() - pausedAt * 1000; paused = p; needsDraw = true; };

  let lastFrameMs = performance.now();
  function frame() {
    const ms = performance.now(), dt = Math.min(0.05, (ms - lastFrameMs) / 1000);
    lastFrameMs = ms;
    // Momentum after a flick: keep turning, slowing down.
    if (view.mode === 'hold' && (view.vel[0] || view.vel[1])) {
      view.q = qNorm(qMul(qFromRotVec([view.vel[0] * dt, view.vel[1] * dt, 0]), view.q));
      const k = Math.exp(-VIEW.friction * dt);
      view.vel = [view.vel[0] * k, view.vel[1] * k, 0];
      if (Math.hypot(view.vel[0], view.vel[1]) < 0.01) view.vel = [0, 0, 0];
    }
    if (view.mode !== 'auto' || sel) needsDraw = true;
    if (!paused || needsDraw) { needsDraw = false; render(now()); }
    requestAnimationFrame(frame);
  }

  // ---- pointer: drag to rotate, wheel to zoom, hover to see a name, click to open a note ----
  const stageXY = (e) => { const s = stage.getBoundingClientRect(); return [(e.clientX - s.left) / fit, (e.clientY - s.top) / fit]; };
  const pickAt = (e) => {
    const [x, y] = stageXY(e);
    const tol = (e.pointerType === 'touch' ? 18 : 8) / fit; // at least this many screen pixels
    return pickNote(proj, data.notes, x, y, tol, lastLabels);
  };
  const takeOver = () => { view.q = view.shown; view.zoom = view.shownZoom; }; // start from what is on screen, so nothing jumps
  gCanvas.addEventListener('pointerdown', (e) => {
    try { gCanvas.setPointerCapture(e.pointerId); } catch { /* pointer already gone: drag still works inside the canvas */ }
    takeOver();
    view.mode = 'drag';
    view.vel = [0, 0, 0];
    view.last = { x: e.clientX, y: e.clientY, ms: performance.now() };
    view.moved = 0;
    gCanvas.classList.add('dragging');
    needsDraw = true;
  });
  gCanvas.addEventListener('pointermove', (e) => {
    if (view.mode !== 'drag' || !view.last) {
      const id = e.pointerType === 'touch' ? -1 : pickAt(e);
      if (id !== hover) { hover = id; gCanvas.classList.toggle('hovering', id >= 0); needsDraw = true; }
      return;
    }
    const ms = performance.now();
    const dx = (e.clientX - view.last.x) / fit, dy = (e.clientY - view.last.y) / fit;
    view.moved += Math.hypot(dx, dy);
    const sens = VIEW.sens / Math.max(1, view.zoom); // zoomed in, the same drag turns the ball less
    const ax = dy * sens, ay = dx * sens; // vertical drag tips the ball, horizontal drag spins it
    view.q = qNorm(qMul(qMul(qAxisAngle([1, 0, 0], ax), qAxisAngle([0, 1, 0], ay)), view.q));
    const dts = Math.max(0.008, (ms - view.last.ms) / 1000);
    view.vel = [view.vel[0] * 0.5 + (ax / dts) * 0.5, view.vel[1] * 0.5 + (ay / dts) * 0.5, 0];
    view.last = { x: e.clientX, y: e.clientY, ms };
    if (hover >= 0) { hover = -1; gCanvas.classList.remove('hovering'); }
    needsDraw = true;
  });
  const endDrag = (e) => {
    if (view.mode !== 'drag') return;
    gCanvas.classList.remove('dragging');
    if (view.moved < 4) { // a click, not a drag: open the note under it, or close the open one
      const id = e && e.type === 'pointerup' ? pickAt(e) : -1;
      if (id >= 0) { select(id); return; }
      view.mode = 'hold';
      if (sel) deselect(); else handBack();
      return;
    }
    view.mode = 'hold';
    view.released = performance.now();
    // No momentum if the pointer had stopped before it was let go, or if motion is reduced.
    if (reduced || !view.last || performance.now() - view.last.ms > 90) view.vel = [0, 0, 0];
    needsDraw = true;
  };
  gCanvas.addEventListener('pointerup', endDrag);
  gCanvas.addEventListener('pointercancel', endDrag);
  gCanvas.addEventListener('pointerleave', () => { if (hover >= 0) { hover = -1; gCanvas.classList.remove('hovering'); needsDraw = true; } });
  gCanvas.addEventListener('dblclick', (e) => { if (pickAt(e) < 0) { if (sel) deselect(); else handBack(); } });
  gCanvas.addEventListener('wheel', (e) => {
    e.preventDefault();
    if (view.mode !== 'drag') { takeOver(); view.mode = 'hold'; view.vel = [0, 0, 0]; }
    view.released = performance.now();
    view.zoom = Math.min(VIEW.zMax, Math.max(VIEW.zMin, view.zoom * Math.exp(-e.deltaY * 0.0015)));
    needsDraw = true;
  }, { passive: false });
  document.getElementById('detail-close').addEventListener('click', deselect);
  panels.onPick(select);

  // ---- typing an update ----
  const form = document.getElementById('composer');
  const input = document.getElementById('composer-input');
  function submitUpdate(text) {
    if (!String(text).trim()) return null;
    setPaused(false);
    const ev = makeUserEvent(data, text, now(), ++liveSeq);
    live.push(ev);
    if (sel) { sel = null; panels.detail(null); setHash(''); }
    handBack(); // let the camera turn to the new note
    needsDraw = true;
    return ev;
  }
  form.addEventListener('submit', (e) => {
    e.preventDefault();
    if (submitUpdate(input.value)) input.value = '';
    input.focus(); // keep typing; also keeps Space from reaching the pause shortcut
  });

  window.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') { deselect(); return; }
    // Keys typed into a field or pressed on a button belong to that control, not to the page shortcuts.
    if (e.target.closest && e.target.closest('input, textarea, select, button, a, form')) return;
    if (e.code === 'Space') { e.preventDefault(); setPaused(!paused); }
    else if (paused && e.code === 'ArrowRight') seek(pausedAt + 0.1);
    else if (paused && e.code === 'ArrowLeft') seek(pausedAt - 0.1);
  });
  window.addEventListener('resize', resize);

  window.kg = {
    seek: (t) => { setPaused(true); seek(t); },
    play: () => setPaused(false),
    pause: () => setPaused(true),
    update: (text) => submitUpdate(text),
    renderAt: (t) => { setPaused(true); seek(t); render(t); needsDraw = false; }, // draw one frame now (frame checks, recording)
    select, deselect, setTheme,
    get t() { return lastT; },
    get viewMode() { return view.mode; },
    get zoom() { return view.shownZoom; },
    get selected() { return sel ? sel.id : -1; },
    data, live,
  };

  // ?say=some text opens the page with that update already typed (handy for a link, and for checking frames).
  const say = params.get('say');
  if (say && say.trim()) live.push(makeUserEvent(data, say, frozen !== null ? Math.max(0, frozen - parseFloat(params.get('ago') || '1.2')) : 0.4, ++liveSeq));

  resize();
  window.addEventListener('hashchange', selectFromHash);
  selectFromHash();
  document.fonts && document.fonts.ready.then(() => { cache.clear(); needsDraw = true; });
  requestAnimationFrame(frame);
}

startApp();
