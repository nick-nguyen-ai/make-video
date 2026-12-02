// Signals on the overlay canvas, which covers the whole card: an update flying from the feed into the graph as a
// comet, its impact, and the lines an answer draws to the notes it read.
import { SPHERE, SILHOUETTE } from './layout.js';
import { rgba, mixRgb, TAU } from './draw-graph.js';
import { ASK } from './timeline.js';
import { hash01 } from './prng.js';

// Length of the straight segment p0-p1 that lies inside the ball's circle.
function chordInside(p0, p1, O, R) {
  const dx = p1[0] - p0[0], dy = p1[1] - p0[1];
  const fx = p0[0] - O[0], fy = p0[1] - O[1];
  const a = dx * dx + dy * dy, b = 2 * (fx * dx + fy * dy), c = fx * fx + fy * fy - R * R;
  const disc = b * b - 4 * a * c;
  if (disc <= 0 || a === 0) return 0;
  const s = Math.sqrt(disc);
  const t1 = Math.max(0, (-b - s) / (2 * a)), t2 = Math.min(1, (-b + s) / (2 * a));
  return t2 > t1 ? (t2 - t1) * Math.sqrt(a) : 0;
}

// Control point of the curved path. Bends away from the centre; sweeps around the rim for far targets.
export function signalControl(p0, p1, zoom = 1) {
  const O = [SPHERE.cx, SPHERE.cy], R = SILHOUETTE * zoom;
  const mx = (p0[0] + p1[0]) / 2, my = (p0[1] + p1[1]) / 2;
  const dx = p1[0] - p0[0], dy = p1[1] - p0[1];
  const len = Math.hypot(dx, dy) || 1;
  let nx = -dy / len, ny = dx / len;
  if (nx * (mx - O[0]) + ny * (my - O[1]) < 0) { nx = -nx; ny = -ny; }
  if (chordInside(p0, p1, O, R) > 1.2 * R) {
    let ox = mx - O[0], oy = my - O[1];
    let ol = Math.hypot(ox, oy);
    if (ol < 1) { ox = nx; oy = ny; ol = 1; }
    return [O[0] + (ox / ol) * R * 1.35, O[1] + (oy / ol) * R * 1.35];
  }
  return [mx + nx * 0.25 * len, my + ny * 0.25 * len];
}

const quad = (p0, c, p1, u) => {
  const v = 1 - u;
  return [v * v * p0[0] + 2 * v * u * c[0] + u * u * p1[0], v * v * p0[1] + 2 * v * u * c[1] + u * u * p1[1]];
};

function glowDot(ctx, x, y, r, col, a) {
  const g = ctx.createRadialGradient(x, y, 0, x, y, r);
  g.addColorStop(0, rgba(col, a));
  g.addColorStop(0.4, rgba(col, a * 0.35));
  g.addColorStop(1, rgba(col, 0));
  ctx.fillStyle = g;
  ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fill();
}

// seed: any number that differs per event, so each comet sheds its sparks differently.
export function drawSignal(ctx, p0, p1, ph, col, zoom, seed) {
  const c = signalControl(p0, p1, zoom);
  const hot = mixRgb(col, [255, 255, 255], 0.65);
  ctx.lineCap = 'round';
  if (ph.flying) {
    const u = ph.fly;
    // The message lets go of the feed.
    if (ph.local < 0.3) {
      const k = ph.local / 0.3;
      ctx.strokeStyle = rgba(col, 0.8 * (1 - k));
      ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.arc(p0[0], p0[1], 3 + 16 * k, 0, TAU); ctx.stroke();
    }
    // Tail: wide and bright at the head, thinning to nothing.
    const u0 = Math.max(0, u - 0.42), SEG = 22;
    let prev = quad(p0, c, p1, u0);
    for (let s = 1; s <= SEG; s++) {
      const k = s / SEG;
      const pt = quad(p0, c, p1, u0 + (u - u0) * k);
      ctx.strokeStyle = rgba(col, 0.16 * k);
      ctx.lineWidth = 2 + 9 * k * k;
      ctx.beginPath(); ctx.moveTo(prev[0], prev[1]); ctx.lineTo(pt[0], pt[1]); ctx.stroke();
      ctx.strokeStyle = rgba(mixRgb(col, [255, 255, 255], 0.5 * k), Math.pow(k, 1.3) * 0.95);
      ctx.lineWidth = 0.5 + 3 * Math.pow(k, 1.6);
      ctx.beginPath(); ctx.moveTo(prev[0], prev[1]); ctx.lineTo(pt[0], pt[1]); ctx.stroke();
      prev = pt;
    }
    // Sparks shed along the way.
    for (let j = 0; j < 9; j++) {
      const born = 0.08 + j * 0.09 + 0.05 * hash01(j, seed);
      if (u < born) continue;
      const age = u - born;
      if (age > 0.3) continue;
      const at = quad(p0, c, p1, born), nx = quad(p0, c, p1, born + 0.01);
      const tx = nx[0] - at[0], ty = nx[1] - at[1], tl = Math.hypot(tx, ty) || 1;
      const side = (hash01(j, seed + 7) - 0.5) * 2;
      const x = at[0] + (-ty / tl) * side * 46 * age + tx / tl * 10 * age;
      const y = at[1] + (tx / tl) * side * 46 * age + ty / tl * 10 * age + 30 * age * age;
      ctx.fillStyle = rgba(hot, 0.9 * (1 - age / 0.3));
      ctx.beginPath(); ctx.arc(x, y, 1.3 * (1 - age / 0.4), 0, TAU); ctx.fill();
    }
    const h = quad(p0, c, p1, u);
    glowDot(ctx, h[0], h[1], 20, col, 0.55);
    ctx.fillStyle = rgba(hot, 1);
    ctx.beginPath(); ctx.arc(h[0], h[1], 3.6, 0, TAU); ctx.fill();
  } else if (ph.landed < 0.7) {
    // Impact: a flash and two rings.
    const k = ph.landed / 0.7;
    glowDot(ctx, p1[0], p1[1], 34 * (1 - k * 0.5), hot, 0.8 * (1 - k) * (1 - k));
    for (const d of [0, 0.18]) {
      const e = (k - d) / (1 - d);
      if (e <= 0) continue;
      const eo = 1 - Math.pow(1 - e, 3);
      ctx.strokeStyle = rgba(col, 0.9 * (1 - e));
      ctx.lineWidth = 2.2 * (1 - e) + 0.4;
      ctx.beginPath(); ctx.arc(p1[0], p1[1], 6 + 40 * eo, 0, TAU); ctx.stroke();
    }
  }
}

// Lines from the answering agent to each note it read: they grow, then packets run along them.
export function drawAskLines(ctx, p0, targets, ph) {
  const run = (ph.local - ASK.reach) / 1.2;
  ctx.lineCap = 'round';
  for (const t of targets) {
    const a = ph.alpha * (t.vis === undefined ? 1 : t.vis);
    if (a < 0.01) continue;
    const ex = p0[0] + (t.p[0] - p0[0]) * ph.reach, ey = p0[1] + (t.p[1] - p0[1]) * ph.reach;
    ctx.strokeStyle = rgba(t.col, 0.1 * a);
    ctx.lineWidth = 5;
    ctx.beginPath(); ctx.moveTo(p0[0], p0[1]); ctx.lineTo(ex, ey); ctx.stroke();
    const g = ctx.createLinearGradient(p0[0], p0[1], t.p[0], t.p[1]);
    g.addColorStop(0, rgba(t.col, 0.25 * a));
    g.addColorStop(1, rgba(t.col, 0.95 * a));
    ctx.strokeStyle = g;
    ctx.lineWidth = 1.2;
    ctx.beginPath(); ctx.moveTo(p0[0], p0[1]); ctx.lineTo(ex, ey); ctx.stroke();
    if (run >= 0) {
      for (let j = 0; j < 3; j++) {
        const u = (((run + j / 3) % 1) + 1) % 1;
        if (u > ph.reach) continue;
        const x = p0[0] + (t.p[0] - p0[0]) * u, y = p0[1] + (t.p[1] - p0[1]) * u;
        glowDot(ctx, x, y, 7, t.col, 0.6 * a);
        ctx.fillStyle = rgba(mixRgb(t.col, [255, 255, 255], 0.6), a);
        ctx.beginPath(); ctx.arc(x, y, 1.7, 0, TAU); ctx.fill();
      }
    }
    if (ph.reach > 0.98) glowDot(ctx, t.p[0], t.p[1], 12, t.col, 0.7 * a);
  }
}
