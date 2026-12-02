// Pure functions of time. Nothing here keeps state between frames.
// Two kinds of time:
//   tAbs  absolute seconds since the page started (or the seek value). Feed, log, counters, agents, typed updates.
//   lt    time inside the scripted loop (tAbs mod LOOP). Scripted signals, regions, hubs, labels.
import { LOOP, FLY, SPHERE, AGENT_BOUNDS, orbitPoint, projectPoint } from './layout.js';
import { FOLDERS, CARD_FOLDERS, CARD_BASE, AGENT_NAMES } from './mock.js';
import { hash01 } from './prng.js';

export const SAVE = { fly: FLY, spreadEnd: 1.3, hold: 1.7, end: 2.9 };
export const ASK = { reach: 0.4, reachEnd: 0.9, read: 2.6, end: 3.2 };
export const LABEL = { delay: 0.15, fadeIn: 0.25, stay: 3.2, userStay: 6.0, fadeOut: 0.5 };
export const USER_HUB_STAY = 30; // a typed note keeps its hub look this long
export const MAX_LABELS = 4;

export const clamp01 = (v) => (v < 0 ? 0 : v > 1 ? 1 : v);
export const easeInOutCubic = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
export const easeOutCubic = (x) => 1 - Math.pow(1 - x, 3);
export const loopTime = (tAbs) => ((tAbs % LOOP) + LOOP) % LOOP;
export const loopIndex = (tAbs) => Math.floor(tAbs / LOOP);

// ---------- phases ----------

export function savePhase(ev, t) {
  const l = t - ev.t;
  if (l < 0 || l >= SAVE.end) return null;
  return {
    local: l,
    flying: l < SAVE.fly,
    fly: easeInOutCubic(clamp01(l / SAVE.fly)),
    spread: easeOutCubic(clamp01((l - SAVE.fly) / (SAVE.spreadEnd - SAVE.fly))),
    wave: Math.max(0, (l - SAVE.fly) / (SAVE.spreadEnd - SAVE.fly)), // linear and unclamped: where the pulse front is
    waveSec: SAVE.spreadEnd - SAVE.fly,
    landed: Math.max(0, l - SAVE.fly),
    strength: l < SAVE.hold ? 1 : 1 - easeInOutCubic(clamp01((l - SAVE.hold) / (SAVE.end - SAVE.hold))),
    ring: clamp01((l - SAVE.fly) / 0.3),
  };
}

export function askPhase(ev, t) {
  const l = t - ev.t;
  if (l < 0 || l >= ASK.end) return null;
  const alpha = l < ASK.read ? 1 : 1 - easeInOutCubic(clamp01((l - ASK.read) / (ASK.end - ASK.read)));
  return {
    local: l,
    searching: l < ASK.reach,
    reach: easeOutCubic(clamp01((l - ASK.reach) / (ASK.reachEnd - ASK.reach))),
    presence: easeInOutCubic(clamp01((l - ASK.reach) / 0.25)) * alpha,
    alpha,
  };
}

// Hubs and labels of the loop fade out in its last 1.5 s so the loop restarts cleanly.
export function closingFade(lt) {
  return 1 - easeInOutCubic(clamp01((lt - (LOOP - 1.5)) / 1.5));
}

// ---------- events in absolute time ----------

// Scripted events repeated every loop, plus typed events, with absolute time in [t0, t1].
export function eventsAbs(data, live, t0, t1) {
  const out = [];
  for (let k = Math.floor(t0 / LOOP); k <= Math.floor(t1 / LOOP); k++) {
    for (const ev of data.script) {
      const te = ev.t + k * LOOP;
      if (te >= t0 && te <= t1) out.push({ ev, t: te, key: k + ':' + ev.id });
    }
  }
  for (const ev of live) if (ev.t >= t0 && ev.t <= t1) out.push({ ev, t: ev.t, key: ev.id });
  out.sort((a, b) => a.t - b.t);
  return out;
}

// Saves whose signal or region is on screen now: scripted ones from this loop, typed ones by absolute time.
export function activeSaves(data, live, tAbs) {
  const lt = loopTime(tAbs), k = loopIndex(tAbs);
  const out = [];
  for (const ev of data.saves) {
    const ph = savePhase(ev, lt);
    if (ph) out.push({ ev, ph, start: ev.t + k * LOOP, key: k + ':' + ev.id });
  }
  for (const ev of live) {
    const ph = savePhase(ev, tAbs);
    if (ph) out.push({ ev, ph, start: ev.t, key: ev.id });
  }
  out.sort((a, b) => a.start - b.start);
  return out;
}

export function activeAsk(data, tAbs) {
  const lt = loopTime(tAbs), k = loopIndex(tAbs);
  for (const ev of data.script) {
    if (ev.kind !== 'ask') continue;
    const ph = askPhase(ev, lt);
    if (ph) return { ev, ph, key: k + ':' + ev.id };
  }
  return null;
}

// ---------- counters, feed, log, cards ----------

export function counters(data, live, tAbs) {
  const lt = loopTime(tAbs), k = loopIndex(tAbs);
  let notes = k * data.perLoop.saves, links = k * data.perLoop.links;
  for (const ev of data.saves) if (ev.t + SAVE.fly <= lt) { notes++; links += ev.linksAdded; }
  for (const ev of live) if (ev.t + SAVE.fly <= tAbs) { notes++; links += ev.linksAdded; }
  return {
    notes: data.base.notes + Math.floor(tAbs * data.base.noteRate) + notes,
    links: data.base.links + Math.floor(tAbs * data.base.linkRate) + links,
    day: data.base.day + Math.floor(tAbs / 20),
  };
}

// The note whose region lights up: for a typed update that is the hub it was filed beside.
export const regionNote = (ev) => (ev.hub !== undefined ? ev.hub : ev.note);

// New links growing out of saved notes. Scripted ones last until the loop closes; typed ones stay.
export function grownLinks(data, live, tAbs) {
  const lt = loopTime(tAbs), cf = closingFade(lt);
  const out = [];
  const add = (ev, targets, l, alpha) => {
    targets.forEach((b, j) => {
      const k = easeOutCubic(clamp01((l - j * 0.06) / 0.45));
      if (k > 0) out.push({ a: ev.note, b, folder: ev.folder, k, alpha, fresh: clamp01(1 - (l - j * 0.06) / 1.2) });
    });
  };
  for (const ev of data.saves) { const l = lt - (ev.t + SAVE.fly); if (l >= 0) add(ev, ev.grow, l, cf); }
  for (const ev of live) { const l = tAbs - (ev.t + SAVE.fly); if (l >= 0) add(ev, ev.links, l, 1); }
  return out;
}

// The camera pushes in a little on each save (more on a typed one) and eases back.
export function autoZoom(data, live, tAbs) {
  let z = 0;
  for (const s of activeSaves(data, live, tAbs)) {
    const l = s.ph.local;
    const env = l < SAVE.hold ? easeInOutCubic(clamp01((l - 0.1) / 0.7)) : 1 - easeInOutCubic(clamp01((l - SAVE.hold) / (SAVE.end - SAVE.hold)));
    z = Math.max(z, env * (s.ev.user ? 0.16 : 0.06));
  }
  return 1 + z;
}

function agentName(ev) {
  return ev.agent >= 0 ? AGENT_NAMES[ev.agent] : 'You';
}

// Feed items, oldest first. Each has a key, a start time and p (0..1, its entry animation).
export function feedItems(data, live, tAbs, n = 7) {
  const items = [];
  for (const e of eventsAbs(data, live, tAbs - LOOP, tAbs)) {
    const ev = e.ev;
    if (ev.kind === 'save') {
      const text = ev.user ? ev.text : data.notes[ev.note].feed;
      items.push({ key: e.key, kind: 'save', t: e.t, who: agentName(ev), text, user: !!ev.user, note: ev.note });
    } else {
      items.push({ key: e.key, kind: 'ask', t: e.t, who: agentName(ev), text: ev.question });
      if (e.t + ASK.reach <= tAbs) {
        items.push({ key: e.key + ':a', kind: 'answer', t: e.t + ASK.reach, text: ev.answer, who: agentName(ev), agent: ev.agent,
          chips: ev.reads.map((id) => data.notes[id].folder) });
      }
    }
  }
  return items.slice(-n).map((it) => ({ ...it, p: clamp01((tAbs - it.t) / 0.25) }));
}

const SEARCH_WORDS = ['pricing', 'Leo', 'deadline', 'Mira', 'launch', 'survey', 'beta', 'refunds', 'EU', 'design'];

function clockLabel(i, seed) {
  const h = 8 + Math.floor(hash01(i, seed + 11) * 11), m = Math.floor(hash01(i, seed + 12) * 60);
  return String(h).padStart(2, '0') + ':' + String(m).padStart(2, '0');
}

// Background activity, one small event every LOG_STEP seconds. Every event names real notes, so the log line and
// the spark in the graph are the same thing: { kind, notes, folder, text }.
const N_REAL = (data) => data.notes.length - data.notes.filter((n) => n.spare).length;
const ambientCache = new Map();
function ambientLine(data, i) {
  const key = data.seed + ':' + i;
  const hit = ambientCache.get(key);
  if (hit) return hit;
  const r = (s) => hash01(i, data.seed * 97 + s);
  const n = data.nReal || (data.nReal = N_REAL(data));
  const nLinks = data.links.length / 2;
  const colourOf = (ids) => { for (const id of ids) if (data.notes[id].folder < FOLDERS.length) return data.notes[id].folder; return data.notes[ids[0]].folder; };
  const base = (f) => f.split('/').pop();
  const anyFiled = (s) => { for (let k = 0; k < 6; k++) { const id = Math.floor(r(s + k) * n); if (data.notes[id].folder < FOLDERS.length && !data.notes[id].named) return id; } return Math.floor(r(s) * n); };
  const kind = r(1);
  let out;
  if (kind < 0.5) {
    // A link between two notes that really are linked; prefer one with a coloured end.
    let li = Math.floor(r(2) * nLinks);
    for (let k = 0; k < 4; k++) {
      const c = Math.floor(r(20 + k) * nLinks);
      if (data.notes[data.links[c * 2]].folder < FOLDERS.length || data.notes[data.links[c * 2 + 1]].folder < FOLDERS.length) { li = c; break; }
    }
    const a = data.links[li * 2], b = data.links[li * 2 + 1];
    out = { kind: 'link', notes: [a, b], text: `link: ${base(data.notes[a].file)} ↔ ${base(data.notes[b].file)}` };
  } else if (kind < 0.72) {
    const a = anyFiled(30);
    const found = [a, ...data.adj[a].filter((j) => j < n).slice(0, 1 + Math.floor(r(5) * 3))];
    out = { kind: 'search', notes: found, text: `search: "${SEARCH_WORDS[Math.floor(r(4) * SEARCH_WORDS.length)]}" → ${found.length} notes` };
  } else if (kind < 0.86) {
    const a = anyFiled(40);
    out = { kind: 'saved', notes: [a], text: `saved: ${data.notes[a].file}` };
  } else if (kind < 0.94) {
    const a = anyFiled(50);
    out = { kind: 'fix', notes: [a], text: `fixed broken link: [[${data.notes[a].title}]]` };
  } else {
    const a = anyFiled(60);
    out = { kind: 'merge', notes: [a], text: `merged duplicate: ${data.notes[a].title} v2` };
  }
  out.folder = colourOf(out.notes);
  if (ambientCache.size > 400) ambientCache.clear();
  ambientCache.set(key, out);
  return out;
}

export const LOG_STEP = 0.4;

// Background events of the last moments, for the sparks in the graph: [{ kind, notes, age }].
export function ambientSparks(data, tAbs, span = 1.4) {
  const out = [];
  const i1 = Math.floor(tAbs / LOG_STEP);
  for (let i = i1; i >= 0 && i * LOG_STEP > tAbs - span; i--) {
    const a = ambientLine(data, i);
    out.push({ kind: a.kind, notes: a.notes, folder: a.folder, age: tAbs - i * LOG_STEP, span });
  }
  return out;
}

// Log lines, newest first.
export function logLines(data, live, tAbs, n = 10) {
  const lines = [];
  const i1 = Math.floor(tAbs / LOG_STEP);
  for (let i = i1; i > i1 - n - 1; i--) {
    const a = ambientLine(data, i);
    lines.push({ key: 'l' + i, t: i * LOG_STEP, folder: a.folder, clock: clockLabel(i, data.seed), text: a.text, note: a.notes[0] });
  }
  for (const e of eventsAbs(data, live, tAbs - 10, tAbs)) {
    const ev = e.ev;
    const land = e.t + SAVE.fly;
    if (ev.kind !== 'save' || land > tAbs) continue;
    lines.push({ key: 's' + e.key, t: land, folder: ev.folder, clock: clockLabel(Math.round(land * 10), data.seed + 1),
      text: `saved: ${data.notes[ev.note].file}`, save: true, note: ev.note });
  }
  lines.sort((a, b) => b.t - a.t);
  return lines.slice(0, n).map((l) => ({ ...l, p: clamp01((tAbs - l.t) / 0.25) }));
}

export function folderCards(data, live, tAbs) {
  const k = loopIndex(tAbs), lt = loopTime(tAbs);
  const recent = eventsAbs(data, live, tAbs - LOOP, tAbs).filter((e) => e.ev.kind === 'save' && e.t + SAVE.fly <= tAbs);
  return CARD_FOLDERS.map((fid) => {
    const fi = FOLDERS.findIndex((f) => f.id === fid);
    let count = CARD_BASE[fid] + k * (data.perLoop.folder[fid] || 0);
    for (const ev of data.saves) if (ev.folder === fi && ev.t + SAVE.fly <= lt) count++;
    for (const ev of live) if (ev.folder === fi && ev.t + SAVE.fly <= tAbs) count++;
    const last = recent.filter((e) => e.ev.folder === fi).pop();
    let file = { people: 'Mira.md', projects: 'Q1 plan.md', decisions: 'hire-designer.md', ideas: 'podcast.md' }[fid];
    let tint = 0;
    if (last) {
      file = last.ev.user ? last.ev.label : data.notes[last.ev.note].file.split('/').pop();
      const d = tAbs - (last.t + SAVE.fly);
      tint = d < 1.2 ? 1 : 1 - easeInOutCubic(clamp01((d - 1.2) / 0.6));
    }
    return { id: fid, folder: fi, name: FOLDERS[fi].name, count, file, tint };
  });
}

export function statusText(data, tAbs) {
  const a = activeAsk(data, tAbs);
  if (!a) return 'AGENTS SAVING NOTES';
  return a.ph.searching ? 'SEARCHING' : 'READING 3 NOTES';
}

// ---------- hubs ----------

// Notes that were saved and keep their bigger, coloured look.
export function hubs(data, live, tAbs) {
  const lt = loopTime(tAbs);
  const cf = closingFade(lt);
  const out = new Map();
  const put = (note, folder, alpha) => {
    const prev = out.get(note);
    if (!prev || prev.alpha < alpha) out.set(note, { note, folder, alpha });
  };
  for (const ev of data.saves) {
    const l = lt - (ev.t + SAVE.fly);
    if (l >= 0) put(ev.note, ev.folder, clamp01(l / 0.2) * cf);
  }
  for (const ev of live) {
    const l = tAbs - (ev.t + SAVE.fly);
    if (l >= 0 && l < USER_HUB_STAY + 1) put(ev.note, ev.folder, clamp01(l / 0.2) * (1 - clamp01((l - USER_HUB_STAY) / 1)));
  }
  return [...out.values()].filter((h) => h.alpha > 0.01);
}

// ---------- agents ----------

function envelope(s) {
  if (s < 0) return 0;
  if (s < 0.3) return s / 0.3;
  if (s < 6) return 1;
  if (s < 6.5) return 1 - (s - 6) / 0.5;
  return 0;
}

// Position, how active (0 ghost .. 1 named), how visible (behind the ball = faint), and the ask move.
// q is the camera orientation, zoom the camera zoom. Zoomed in, agents fade out as they leave the panel.
export function agentStates(data, live, tAbs, proj, reduced, q, zoom = 1) {
  const recent = eventsAbs(data, live, tAbs - 7, tAbs);
  const ask = activeAsk(data, tAbs);
  return data.agents.map((a) => {
    let w = 0;
    for (const e of recent) if (e.ev.agent === a.id) w = Math.max(w, envelope(tAbs - e.t));
    let parked = false;
    let [x, y, z] = projectPoint(q, orbitPoint(a.orbit, tAbs, reduced), zoom);
    let vis = 0.35 + 0.65 * clamp01((z + 0.25) / 0.35);
    if (zoom > 1.001) {
      const out = Math.max(AGENT_BOUNDS.x0 - x, x - AGENT_BOUNDS.x1, AGENT_BOUNDS.y0 - y, y - AGENT_BOUNDS.y1);
      vis *= 1 - clamp01((out + 24) / 24);
    }
    if (ask && ask.ev.agent === a.id) {
      const l = ask.ph.local;
      const b = l < ASK.reach ? 0 : l < ASK.reachEnd ? easeInOutCubic((l - ASK.reach) / (ASK.reachEnd - ASK.reach))
        : l < ASK.read ? 1 : 1 - easeInOutCubic(clamp01((l - ASK.read) / (ASK.end - ASK.read)));
      const id = ask.ev.reads[0];
      const nx = proj[id * 3], ny = proj[id * 3 + 1];
      // Park beside the note, on the side away from the sphere's centre.
      let dx = nx - SPHERE.cx, dy = ny - SPHERE.cy;
      const len = Math.hypot(dx, dy) || 1;
      dx /= len; dy /= len;
      const clampX = (v) => Math.min(AGENT_BOUNDS.x1, Math.max(AGENT_BOUNDS.x0, v));
      const clampY = (v) => Math.min(AGENT_BOUNDS.y1, Math.max(AGENT_BOUNDS.y0, v));
      const tx = clampX(nx + dx * 34 + 6), ty = clampY(ny + dy * 34 - 22);
      x = x + (tx - x) * b; y = y + (ty - y) * b;
      w = Math.max(w, b);
      vis = vis + (1 - vis) * b;
      parked = b > 0.02;
      if (parked) z = Math.max(z, 0); // beside the note it is reading, it is drawn in front
    }
    return { id: a.id, name: a.name, x, y, z, w, vis, parked };
  });
}

export const AGENT_R = { ghost: 7, full: 13 };

// Boxes that labels must not cover: each agent's disc and, when shown, its name.
export function agentObstacles(agents, measureName) {
  const boxes = [];
  for (const a of agents) {
    const r = AGENT_R.ghost + (AGENT_R.full - AGENT_R.ghost) * a.w;
    boxes.push({ x: a.x - r - 3, y: a.y - r - 3, w: 2 * r + 6, h: 2 * r + 6 });
    if (a.w > 0.02) {
      const nw = measureName(a.name);
      boxes.push({ x: a.x - nw / 2 - 3, y: a.y + r + 2, w: nw + 6, h: 16 });
    }
  }
  return boxes;
}

// ---------- labels ----------

function labelAlpha(l, stay) {
  if (l < LABEL.delay) return 0;
  if (l < LABEL.delay + LABEL.fadeIn) return (l - LABEL.delay) / LABEL.fadeIn;
  const end = LABEL.delay + LABEL.fadeIn + stay;
  if (l < end) return 1;
  return 1 - clamp01((l - end) / LABEL.fadeOut);
}

// Which labels want to be shown now, highest priority first. Ask labels > typed > scripted (oldest first).
export function labelCandidates(data, live, tAbs) {
  const lt = loopTime(tAbs);
  const cf = closingFade(lt);
  const ask = activeAsk(data, tAbs);
  const askP = ask ? ask.ph.presence : 0;
  const c = [];
  if (ask && askP > 0.01) {
    const since = loopIndex(tAbs) * LOOP + ask.ev.t + ASK.reach;
    ask.ev.reads.forEach((id, i) => c.push({ note: id, folder: data.notes[id].folder, text: data.notes[id].label, alpha: askP * cf, pri: 0, order: i, since }));
  }
  for (const ev of live) {
    const a = labelAlpha(tAbs - (ev.t + SAVE.fly), LABEL.userStay);
    if (a > 0.01) c.push({ note: ev.note, folder: ev.folder, text: ev.label, alpha: a, pri: 1, order: ev.t, since: ev.t + SAVE.fly });
  }
  for (const ev of data.saves) {
    const a = labelAlpha(lt - (ev.t + SAVE.fly), LABEL.stay) * (1 - askP) * cf;
    if (a > 0.01) c.push({ note: ev.note, folder: ev.folder, text: data.notes[ev.note].label, alpha: a, pri: 2, order: ev.t, since: loopIndex(tAbs) * LOOP + ev.t + SAVE.fly });
  }
  c.sort((p, q) => p.pri - q.pri || p.order - q.order);
  const seen = new Set();
  return c.filter((x) => (seen.has(x.note) ? false : (seen.add(x.note), true))).slice(0, MAX_LABELS);
}

export const LABEL_BOX = { pillH: 22, capH: 12, gap: 12, padX: 8 };

const overlap = (a, b, m = 0) => a.x < b.x + b.w + m && b.x < a.x + a.w + m && a.y < b.y + b.h + m && b.y < a.y + a.h + m;

// Place each label beside its note. Fixed order, so the result depends only on the inputs.
// The first choice is the side facing away from the ball's centre, which only changes when the note crosses
// the middle, so labels do not flip sides while the ball turns. Labels of notes turning to the back fade out.
// measure(text) -> width of the label text, measureCap(text) -> width of the folder caption.
export function placeLabels(cands, proj, measure, measureCap, obstacles, bounds) {
  const placed = [];
  for (const c0 of cands) {
    const x = proj[c0.note * 3], y = proj[c0.note * 3 + 1], z = proj[c0.note * 3 + 2];
    const c = { ...c0, alpha: c0.alpha * clamp01((z + 0.1) / 0.3) };
    if (c.alpha < 0.01) continue;
    const pillW = measure(c.text) + 2 * LABEL_BOX.padX;
    const w = Math.max(pillW, measureCap(folderName(c.folder).toUpperCase()) + 4);
    const h = LABEL_BOX.pillH + LABEL_BOX.capH;
    const g = LABEL_BOX.gap;
    const right = c.pref ? c.pref === 'right' : x >= SPHERE.cx;
    const ax = right ? x + g : x - g - w, ay = y - LABEL_BOX.pillH / 2;
    const fits = (b) => !(b.x < bounds.x0 || b.y < bounds.y0 || b.x + b.w > bounds.x1 || b.y + b.h > bounds.y1)
      && !placed.some((p) => overlap(b, p.box, 4)) && !obstacles.some((o) => overlap(b, o, 0));
    // First choice: beside the note on its own side. If something is in the way, slide up or down just past it
    // (nearest first, at most 70 px), so the label glides out of the way instead of jumping to another side.
    const ys = [ay];
    for (const o of [...placed.map((p) => p.box), ...obstacles]) {
      if (o.x < ax + w + 4 && ax < o.x + o.w + 4) ys.push(o.y + o.h + 5, o.y - h - 5);
    }
    ys.sort((a, b) => Math.abs(a - ay) - Math.abs(b - ay));
    let box = null, side = null;
    for (const yy of ys) {
      if (Math.abs(yy - ay) > 70) break;
      const b = { x: ax, y: yy, w, h };
      if (fits(b)) { box = b; side = 'away'; break; }
    }
    if (!box) {
      const others = [
        { x: x - w / 2, y: y - g - h, side: 'above' },
        { x: x - w / 2, y: y + g, side: 'below' },
        { x: right ? x - g - w : x + g, y: ay, side: 'toward' },
      ];
      for (const s of others) {
        const b = { x: s.x, y: s.y, w, h };
        if (fits(b)) { box = b; side = s.side; break; }
      }
    }
    if (box) placed.push({ ...c, box, side, pillW, anchor: [x, y] });
  }
  return placed;
}

// ---------- picking and details ----------

// Which note is under the pointer (stage coordinates). Labels count first, then dots: front-facing dots win over
// ones on the far side, and among those the nearest. tol is the minimum hit radius in stage pixels.
export function pickNote(proj, notes, x, y, tol, labels) {
  for (let i = (labels || []).length - 1; i >= 0; i--) {
    const b = labels[i].box;
    if (x >= b.x && x <= b.x + b.w && y >= b.y && y <= b.y + b.h) return labels[i].note;
  }
  let front = -1, frontD = Infinity, any = -1, anyD = Infinity;
  for (let i = 0; i < notes.length; i++) {
    const dx = proj[i * 3] - x, dy = proj[i * 3 + 1] - y, d = Math.hypot(dx, dy);
    if (d > Math.max(tol, notes[i].size * 0.65 + 2)) continue;
    if (proj[i * 3 + 2] > -0.2 && d < frontD) { front = i; frontD = d; }
    if (d < anyD) { any = i; anyD = d; }
  }
  return front >= 0 ? front : any;
}

const folderName = (f) => (f < FOLDERS.length ? FOLDERS[f].name : 'Inbox');

// Everything the detail view shows about one note at time tAbs. Who saved it and when come from the same events
// as the feed and the log, so they agree at any time.
export function noteDetail(data, live, tAbs, id) {
  const n = data.notes[id];
  let last = null;
  for (const e of eventsAbs(data, live, tAbs - 2 * LOOP, tAbs)) {
    if (e.ev.kind === 'save' && e.ev.note === id && e.t + SAVE.fly <= tAbs) last = e;
  }
  const linked = data.adj[id].map((j) => ({ id: j, title: data.notes[j].title, folder: data.notes[j].folder, folderName: folderName(data.notes[j].folder), named: !!data.notes[j].named }))
    .sort((a, b) => (b.named - a.named) || a.title.localeCompare(b.title));
  return {
    id, title: n.title, file: n.file, folder: n.folder, folderName: folderName(n.folder), summary: n.summary, named: !!n.named,
    saved: last ? { who: agentName(last.ev), agent: last.ev.agent, ago: Math.max(0, Math.floor(tAbs - (last.t + SAVE.fly))), text: last.ev.user ? last.ev.text : null } : null,
    linked,
  };
}
