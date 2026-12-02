// The automatic camera: a pure function of time.
// Each save turns the ball so its note comes near the front; each question turns it so the three notes it read
// all face the viewer. A critically damped spring follows the latest target, so a new turn that starts in the
// middle of the last one carries its speed on instead of jerking. Steps are on a fixed grid from the start of
// the loop, so the same time always gives the same view.
import {
  LOOP, HOME, SPHERE, qMul, qConj, qNorm, qAxisAngle, qRotate, qSlerp, qToRotVec, qFromRotVec, projectPoint,
} from './layout.js';
import { easeInOutCubic, clamp01 } from './timeline.js';

export const CAM = {
  step: 1 / 120,          // simulation step, seconds
  k: 20,                   // spring stiffness; settles in about 0.9 s
  cutoff: (34 * Math.PI) / 180, // scripted saves turn only until the note is this close to the front
  closing: 1.5,            // last seconds of the loop: ease back to HOME so the loop restarts cleanly
  userHold: 3.5,           // after a typed update, scripted saves leave the camera alone this long
  askAfterUser: 1.2,       // a question right after a typed update turns this long after it, not never
};
const DAMP = 2 * Math.sqrt(CAM.k);

function unit(p) {
  const n = Math.hypot(p[0], p[1], p[2]) || 1;
  return [p[0] / n, p[1] / n, p[2] / n];
}

// Turn q (pre-multiplying, in view space) until world direction dir is within `cutoff` of the front (+z).
export function turnToward(q, dir, cutoff) {
  const d = qRotate(q, dir);
  const th = Math.acos(Math.max(-1, Math.min(1, d[2])));
  if (th <= cutoff) return q;
  let ax = [d[1], -d[0], 0]; // d x z
  const al = Math.hypot(ax[0], ax[1]);
  ax = al < 1e-9 ? [0, 1, 0] : [ax[0] / al, ax[1] / al, 0];
  return qNorm(qMul(qAxisAngle(ax, th - cutoff), q));
}

// Directions spread evenly over the sphere (Fibonacci), used to search for the best view of several notes.
let fib = null;
function fibDirs() {
  if (fib) return fib;
  fib = [];
  const N = 500, ga = Math.PI * (3 - Math.sqrt(5));
  for (let i = 0; i < N; i++) {
    const y = 1 - (2 * (i + 0.5)) / N, r = Math.sqrt(1 - y * y);
    fib.push([Math.cos(ga * i) * r, y, Math.sin(ga * i) * r]);
  }
  return fib;
}

// The direction that keeps the least visible of these notes as front-facing as possible.
export function bestViewDir(dirs) {
  let best = null, bestMin = -Infinity;
  for (const c of fibDirs()) {
    let m = Infinity;
    for (const d of dirs) m = Math.min(m, c[0] * d[0] + c[1] * d[1] + c[2] * d[2]);
    if (m > bestMin) { bestMin = m; best = c; }
  }
  return best;
}

function targetFor(data, ev, q) {
  if (ev.kind === 'ask') return turnToward(q, bestViewDir(ev.reads.map((id) => unit(data.positions[id]))), 0);
  // Typed updates turn all the way: it is the person's own action, so show it to them head on.
  return turnToward(q, unit(data.positions[ev.note]), ev.user ? 0 : CAM.cutoff);
}

// Small breathing sway on top of everything, so the ball never stands quite still.
function sway(tAbs) {
  return qMul(qAxisAngle([0, 1, 0], 0.07 * Math.sin((2 * Math.PI * tAbs) / 23)),
    qAxisAngle([1, 0, 0], 0.045 * Math.sin((2 * Math.PI * tAbs) / 31)));
}

// A typed update always turns the camera. A scripted save does not, if the person typed something in the last
// few seconds: their update stays in view. (Questions are postponed instead, in cameraEvents.)
function applyEvent(data, evs, st) {
  const e = evs[st.i];
  if (!e.ev.user && e.ev.kind === 'save') {
    for (let j = st.i - 1; j >= 0 && e.t - evs[j].t < CAM.userHold; j--) if (evs[j].ev.user) return;
  }
  st.target = targetFor(data, e.ev, st.q);
}

function springStep(st, dt) {
  const e = qToRotVec(qMul(st.target, qConj(st.q)));
  st.w = [
    st.w[0] + (CAM.k * e[0] - DAMP * st.w[0]) * dt,
    st.w[1] + (CAM.k * e[1] - DAMP * st.w[1]) * dt,
    st.w[2] + (CAM.k * e[2] - DAMP * st.w[2]) * dt,
  ];
  st.q = qNorm(qMul(qFromRotVec([st.w[0] * dt, st.w[1] * dt, st.w[2] * dt]), st.q));
}

// Identifies the typed updates (not just how many), so a cache never mixes up two different lists.
const liveKey = (live) => live.map((e) => e.id + '@' + e.t + '@' + e.note).join('|');

// Cache of the last grid state, so playing forward costs a few steps per frame. Results are identical with or
// without it, because the grid and the order of events are the same either way.
let memo = null;

export function autoCamera(data, live, tAbs, reduced) {
  if (reduced) {
    // No sweeping: rest at HOME, but cut straight to a typed update's note so it is never hidden on the back.
    let last = null;
    for (const ev of live) if (ev.t <= tAbs && tAbs - ev.t < 6 && (!last || ev.t > last.t)) last = ev;
    return last ? turnToward(HOME, unit(data.positions[last.note]), 0) : HOME;
  }
  const k = Math.floor(tAbs / LOOP), A = k * LOOP;
  const nTarget = Math.floor((tAbs - A) / CAM.step + 1e-9);
  const key = data.seed + ':' + k + ':' + liveKey(live);

  let st;
  if (memo && memo.key === key && memo.data === data && memo.n <= nTarget) {
    st = { n: memo.n, q: memo.q, w: memo.w, target: memo.target, i: memo.i };
  } else {
    st = { n: 0, q: HOME, w: [0, 0, 0], target: HOME, i: 0 };
  }
  const evs = memo && memo.key === key && memo.data === data ? memo.evs : cameraEvents(data, live, A);

  const apply = (time) => {
    while (st.i < evs.length && evs[st.i].t <= time) { applyEvent(data, evs, st); st.i++; }
  };
  while (st.n < nTarget) {
    apply(A + st.n * CAM.step);
    springStep(st, CAM.step);
    st.n++;
  }
  memo = { key, data, evs, n: st.n, q: st.q, w: st.w, target: st.target, i: st.i };

  // Partial step to the exact time (not cached).
  const fin = { q: st.q, w: st.w, target: st.target, i: st.i };
  const rest = tAbs - (A + st.n * CAM.step);
  if (rest > 1e-9) {
    const tmp = { ...fin };
    while (tmp.i < evs.length && evs[tmp.i].t <= A + st.n * CAM.step) { applyEvent(data, evs, tmp); tmp.i++; }
    springStep(tmp, rest);
    fin.q = tmp.q;
  }

  let q = fin.q;
  const lt = tAbs - A;
  if (lt > LOOP - CAM.closing) q = qSlerp(q, HOME, easeInOutCubic(clamp01((lt - (LOOP - CAM.closing)) / CAM.closing)));
  return qNorm(qMul(sway(tAbs), q));
}

// Camera at another moment (when a label appeared), without disturbing the playback cache.
const pastCache = new Map();
function cameraAtPast(data, live, tAbs, reduced) {
  const key = data.seed + ':' + liveKey(live) + ':' + tAbs.toFixed(4) + ':' + reduced;
  let q = pastCache.get(key);
  if (q) return q;
  const saved = memo;
  memo = null;
  q = autoCamera(data, live, tAbs, reduced);
  memo = saved;
  if (pastCache.size > 256) pastCache.clear();
  pastCache.set(key, q);
  return q;
}

// Each label keeps the side it got when it appeared: the side of the ball its note was on at that moment.
// So a label does not flip from side to side while the ball turns under it.
export function withSides(data, live, cands, reduced) {
  return cands.map((c) => {
    const q = cameraAtPast(data, live, c.since, reduced);
    return { ...c, pref: projectPoint(q, data.positions[c.note])[0] >= SPHERE.cx ? 'right' : 'left' };
  });
}

// Events that move the camera in loop k: the scripted saves and questions, and typed updates since the loop began.
function cameraEvents(data, live, A) {
  const typed = live.filter((ev) => ev.t >= A && ev.t < A + LOOP);
  const out = data.script.map((ev) => {
    let t = A + ev.t;
    if (ev.kind === 'ask') {
      // Typed just before the question: let the person see their update briefly, then turn to the question.
      for (const u of typed) if (u.t <= t && t - u.t < CAM.userHold) t = Math.max(t, u.t + CAM.askAfterUser);
    }
    return { ev, t };
  });
  for (const ev of typed) out.push({ ev, t: ev.t });
  out.sort((a, b) => a.t - b.t);
  return out;
}
