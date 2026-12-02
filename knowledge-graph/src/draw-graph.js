// Draws the ball of notes on the graph canvas (stage coordinates).
// Every dot is a small pre-rendered sprite (a core with a soft halo). Near dots are sharp, far ones soft and dim,
// which gives depth of field. On the night theme light is additive, so overlapping glows get brighter.
import { SPHERE, SILHOUETTE, persp, projectPoint, orbitPoint } from './layout.js';
import { FOLDERS, AGENTS } from './mock.js';
import { AGENT_R, LABEL_BOX } from './timeline.js';

export function hexToRgb(hex) {
  const h = hex.trim().replace('#', '');
  const v = parseInt(h.length === 3 ? h.split('').map((c) => c + c).join('') : h, 16);
  return [(v >> 16) & 255, (v >> 8) & 255, v & 255];
}
export const rgba = (c, a) => `rgba(${c[0] | 0},${c[1] | 0},${c[2] | 0},${a})`;
export const mixRgb = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
export const TAU = Math.PI * 2;

const SPRITE = 64;       // sprite size in pixels
const CORE = 0.3;        // core radius as a share of the sprite's half size
const DOT_SCALE = 1.15;  // note size -> core radius at depth 0

// One sprite per colour and focus level: 0 sharp, 1 soft, 2 softer. Plus a pure glow per colour.
export function makeSprites(theme) {
  const make = (c, focus) => {
    const cv = document.createElement('canvas');
    cv.width = cv.height = SPRITE;
    const g = cv.getContext('2d');
    const h = SPRITE / 2;
    const gr = g.createRadialGradient(h, h, 0, h, h, h);
    const halo = theme.additive ? 0.34 : 0.14;
    if (focus === 0) {
      gr.addColorStop(0, rgba(mixRgb(c, [255, 255, 255], theme.additive ? 0.35 : 0), 1));
      gr.addColorStop(CORE * 0.8, rgba(c, 1));
      gr.addColorStop(CORE, rgba(c, 0.95));
      gr.addColorStop(CORE + 0.05, rgba(c, halo));
      gr.addColorStop(0.62, rgba(c, halo * 0.3));
      gr.addColorStop(1, rgba(c, 0));
    } else if (focus === 1) {
      gr.addColorStop(0, rgba(c, 0.95));
      gr.addColorStop(CORE * 0.7, rgba(c, 0.8));
      gr.addColorStop(CORE * 1.25, rgba(c, 0.28));
      gr.addColorStop(0.75, rgba(c, 0.05));
      gr.addColorStop(1, rgba(c, 0));
    } else if (focus === 2) {
      gr.addColorStop(0, rgba(c, 0.7));
      gr.addColorStop(CORE, rgba(c, 0.4));
      gr.addColorStop(CORE * 2, rgba(c, 0.1));
      gr.addColorStop(1, rgba(c, 0));
    } else { // glow only
      gr.addColorStop(0, rgba(c, theme.additive ? 0.55 : 0.3));
      gr.addColorStop(0.35, rgba(c, theme.additive ? 0.2 : 0.11));
      gr.addColorStop(1, rgba(c, 0));
    }
    g.fillStyle = gr;
    g.fillRect(0, 0, SPRITE, SPRITE);
    return cv;
  };
  const cols = theme.dots.map((d) => d.c);
  return {
    dot: cols.map((c) => [make(c, 0), make(c, 1), make(c, 2)]),
    glow: cols.map((c) => make(c, 3)),
    white: make(theme.additive ? [255, 255, 255] : theme.ink, 3),
  };
}

// Draw a sprite so that its core has radius r.
function spr(ctx, img, x, y, r) {
  const s = r / CORE;
  ctx.drawImage(img, x - s, y - s, s * 2, s * 2);
}

const depthAlpha = (z) => 0.2 + 0.78 * Math.min(1, Math.max(0, (z + 0.75) / 1.5));
const focusOf = (z) => (z > 0.3 ? 0 : z > -0.3 ? 1 : 2);
const dotRadius = (size, z, zoom) => size * DOT_SCALE * 0.5 * persp(z) * (0.72 + 0.28 * (z + 1)) * (0.55 + 0.45 * zoom);

export function drawGraph(ctx, f) {
  const { data, proj, theme, sprites, lit, litFolder, flash, act, saves, hubList, agents, labels, zoom, t, grown, sparks, sel, hover, reduced } = f;
  const { cx, cy } = SPHERE;
  const R = SILHOUETTE * zoom;
  const notes = data.notes, L = data.links;
  const dim = sel ? 1 - 0.74 * sel.k : 1; // everything unrelated fades while a note is selected
  const sharp = theme.additive ? 0 : 1;    // on the day theme soft dots look washed out, so use one level sharper
  const blend = theme.additive ? 'lighter' : 'source-over';

  // 1. The orb: a soft inner glow, a faint outer halo, and a rim that catches light at the top left.
  let g = ctx.createRadialGradient(cx - R * 0.18, cy - R * 0.22, 0, cx, cy, R * 1.02);
  g.addColorStop(0, rgba(theme.glow, theme.additive ? 0.34 : 0.85));
  g.addColorStop(0.55, rgba(theme.glow, theme.additive ? 0.13 : 0.4));
  g.addColorStop(1, rgba(theme.glow, 0));
  ctx.fillStyle = g;
  ctx.beginPath(); ctx.arc(cx, cy, R * 1.02, 0, TAU); ctx.fill();
  g = ctx.createRadialGradient(cx, cy, R * 0.93, cx, cy, R * 1.16);
  g.addColorStop(0, rgba(theme.lavender, 0));
  g.addColorStop(0.3, rgba(theme.lavender, theme.additive ? 0.13 : 0.1));
  g.addColorStop(1, rgba(theme.lavender, 0));
  ctx.fillStyle = g;
  ctx.beginPath(); ctx.arc(cx, cy, R * 1.16, 0, TAU); ctx.fill();
  g = ctx.createLinearGradient(cx - R, cy - R, cx + R, cy + R);
  g.addColorStop(0, rgba(theme.lavender, 0.75));
  g.addColorStop(0.5, rgba(theme.lavender, 0.22));
  g.addColorStop(1, rgba(theme.lavender, 0.1));
  ctx.strokeStyle = g; ctx.lineWidth = 1.1;
  ctx.beginPath(); ctx.arc(cx, cy, R + 4, 0, TAU); ctx.stroke();
  ctx.fillStyle = rgba(theme.dots[6].c, 0.3);
  ctx.beginPath();
  for (const [a, k, s] of data.dust) { const x = cx + Math.cos(a) * R * k, y = cy + Math.sin(a) * R * k; ctx.moveTo(x + s, y); ctx.arc(x, y, s, 0, TAU); }
  ctx.fill();

  ctx.globalCompositeOperation = blend;

  // 2. Links at rest: back half faint, front half a little stronger.
  ctx.lineWidth = 0.6;
  for (const front of [false, true]) {
    ctx.strokeStyle = rgba(theme.lavender, (front ? (theme.additive ? 0.2 : 0.3) : (theme.additive ? 0.07 : 0.12)) * dim);
    ctx.beginPath();
    for (let l = 0; l < L.length; l += 2) {
      const a = L[l] * 3, b = L[l + 1] * 3;
      if ((proj[a + 2] + proj[b + 2] >= 0) !== front) continue;
      ctx.moveTo(proj[a], proj[a + 1]); ctx.lineTo(proj[b], proj[b + 1]);
    }
    ctx.stroke();
  }

  // 3. Agents on the far side, then every dot, far to near in three passes so near dots cover far ones.
  for (const a of agents) if (a.z < 0) drawAgent(ctx, a, f);
  ctx.globalCompositeOperation = blend;
  for (let pass = 2; pass >= 0; pass--) {
    for (let i = 0; i < notes.length; i++) {
      const n = notes[i];
      if (n.spare && !(n.bornT <= t)) continue;
      const z = proj[i * 3 + 2];
      if (focusOf(z) !== pass) continue;
      const st = theme.dots[n.folder];
      const v = act[i], lv = litFolder[i] >= 0 ? lit[i] : 0;
      let r = dotRadius(n.size, z, zoom);
      if (n.spare) r *= 1 + 1.6 * Math.exp(-(t - n.bornT) / 0.22); // a new note pops in
      const base = depthAlpha(z) * st.a * dim;
      const alpha = Math.min(1, base + (1 - base) * v) * (1 - 0.85 * lv);
      if (alpha < 0.01) continue;
      ctx.globalAlpha = alpha;
      spr(ctx, sprites.dot[n.folder][v > 0.5 ? 0 : Math.max(0, pass - sharp)], proj[i * 3], proj[i * 3 + 1], r * (1 + 0.25 * v));
    }
  }
  ctx.globalAlpha = 1;

  // 4. New links growing out of saved notes.
  ctx.lineCap = 'round';
  for (const gl of grown) {
    const a = gl.a * 3, b = gl.b * 3;
    const zf = depthAlpha((proj[a + 2] + proj[b + 2]) / 2);
    const x = proj[a] + (proj[b] - proj[a]) * gl.k, y = proj[a + 1] + (proj[b + 1] - proj[a + 1]) * gl.k;
    const col = theme.folders[gl.folder];
    ctx.strokeStyle = rgba(col, (0.3 + 0.6 * gl.fresh) * gl.alpha * zf * dim);
    ctx.lineWidth = 0.9 + 1.1 * gl.fresh;
    ctx.beginPath(); ctx.moveTo(proj[a], proj[a + 1]); ctx.lineTo(x, y); ctx.stroke();
    if (gl.k < 1) { ctx.globalAlpha = gl.alpha * zf; spr(ctx, sprites.glow[gl.folder], x, y, 2.2); ctx.globalAlpha = 1; }
  }

  // 5. The pulse: it runs outward from the saved note along real links. Each link lights as the pulse passes,
  //    a bright packet rides the front, and every note flashes when it is reached.
  for (const s of saves) {
    const reg = s.region, fo = s.ev.folder, col = theme.folders[fo];
    const cid = reg.center;
    const ga = (theme.additive ? 0.3 : 0.2) * s.ph.strength * s.ph.spread * depthAlpha(proj[cid * 3 + 2]) * dim;
    if (ga > 0.003) {
      ctx.globalAlpha = ga;
      spr(ctx, sprites.glow[fo], proj[cid * 3], proj[cid * 3 + 1], SPHERE.r * zoom * 0.5 * CORE);
      ctx.globalAlpha = 1;
    }
    // Links inside the region, lit once both ends are.
    for (let k = 0; k < reg.links.length; k++) {
      const li = reg.links[k] * 2, a = L[li], b = L[li + 1];
      if (litFolder[a] !== fo || litFolder[b] !== fo) continue;
      const v = Math.min(lit[a], lit[b]);
      if (v < 0.03) continue;
      const fl = Math.max(flash[a], flash[b]);
      ctx.strokeStyle = rgba(col, (0.22 + 0.5 * v + 0.28 * fl) * v * depthAlpha((proj[a * 3 + 2] + proj[b * 3 + 2]) / 2) * dim);
      ctx.lineWidth = 0.7 + 0.9 * v + 1.2 * fl;
      ctx.beginPath(); ctx.moveTo(proj[a * 3], proj[a * 3 + 1]); ctx.lineTo(proj[b * 3], proj[b * 3 + 1]); ctx.stroke();
    }
    // Packets riding the front of the wave.
    if (s.ph.wave < 1.05 && s.ph.landed > 0 && !reduced) {
      for (let k = 0; k < reg.members.length; k++) {
        const p = reg.parent[k];
        if (p < 0) continue;
        const a0 = reg.parentArrive[k], a1 = reg.arrive[k];
        if (s.ph.wave <= a0 || s.ph.wave >= a1 || a1 - a0 < 1e-4) continue;
        const u = (s.ph.wave - a0) / (a1 - a0);
        const i = reg.members[k];
        const x0 = proj[p * 3], y0 = proj[p * 3 + 1];
        const x = x0 + (proj[i * 3] - x0) * u, y = y0 + (proj[i * 3 + 1] - y0) * u;
        const zf = depthAlpha(proj[i * 3 + 2]) * s.ph.strength * dim;
        ctx.strokeStyle = rgba(col, 0.9 * zf);
        ctx.lineWidth = 1.6;
        ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x, y); ctx.stroke();
        ctx.globalAlpha = zf;
        spr(ctx, sprites.glow[fo], x, y, 2.6);
        spr(ctx, sprites.white, x, y, 0.9);
        ctx.globalAlpha = 1;
      }
    }
    // The notes themselves, in the pulse's colour.
    for (let k = 0; k < reg.members.length; k++) {
      const i = reg.members[k];
      if (litFolder[i] !== fo) continue;
      const v = lit[i];
      if (v < 0.02) continue;
      const z = proj[i * 3 + 2], zf = depthAlpha(z) * dim, fl = flash[i];
      const r = dotRadius(notes[i].size, z, zoom) * (1 + 0.3 * v + 0.9 * fl);
      const x = proj[i * 3], y = proj[i * 3 + 1];
      if (fl > 0.05) { ctx.globalAlpha = Math.min(1, fl * zf); spr(ctx, sprites.glow[fo], x, y, r * 2.4); }
      ctx.globalAlpha = Math.min(1, v * zf * 1.15);
      spr(ctx, sprites.dot[fo][z > -0.3 ? 0 : 1], x, y, r);
      if (fl > 0.25) { ctx.globalAlpha = Math.min(1, (fl - 0.25) * zf); spr(ctx, sprites.white, x, y, r * 0.55); }
    }
    ctx.globalAlpha = 1;
  }

  // 6. Background activity from the log: a spark along a link, a ring where a search found a note.
  for (const sp of sparks) {
    const col = theme.dots[sp.folder].c;
    const fade = 1 - sp.age / sp.span;
    if (sp.kind === 'link') {
      const a = sp.notes[0] * 3, b = sp.notes[1] * 3;
      const zf = depthAlpha((proj[a + 2] + proj[b + 2]) / 2) * dim;
      const u = Math.min(1, sp.age / 0.55);
      const x = proj[a] + (proj[b] - proj[a]) * u, y = proj[a + 1] + (proj[b + 1] - proj[a + 1]) * u;
      ctx.strokeStyle = rgba(col, 0.85 * fade * zf);
      ctx.lineWidth = 1.3;
      ctx.beginPath(); ctx.moveTo(proj[a], proj[a + 1]); ctx.lineTo(x, y); ctx.stroke();
      if (u < 1) { ctx.globalAlpha = zf; spr(ctx, sprites.glow[sp.folder], x, y, 2.4); ctx.globalAlpha = 1; }
    } else {
      sp.notes.forEach((id, j) => {
        const age = sp.age - j * 0.12;
        if (age < 0 || age > 0.9) return;
        ctx.strokeStyle = rgba(col, 0.8 * (1 - age / 0.9) * depthAlpha(proj[id * 3 + 2]) * dim);
        ctx.lineWidth = 1.2;
        ctx.beginPath(); ctx.arc(proj[id * 3], proj[id * 3 + 1], 4 + 16 * (age / 0.9), 0, TAU); ctx.stroke();
      });
    }
  }

  // 7. A selected note: its links and linked notes at full strength.
  if (sel) {
    const sx = proj[sel.id * 3], sy = proj[sel.id * 3 + 1];
    ctx.strokeStyle = rgba(theme.ring, 0.75 * sel.k);
    ctx.lineWidth = 1.3;
    ctx.beginPath();
    for (const j of sel.nbrs) { ctx.moveTo(sx, sy); ctx.lineTo(proj[j * 3], proj[j * 3 + 1]); }
    ctx.stroke();
    // A packet runs out and back along each link, so the links read as live connections.
    if (!reduced) {
      sel.nbrs.forEach((j, n) => {
        const u = 0.5 - 0.5 * Math.cos(t * 1.6 + n * 1.3);
        ctx.globalAlpha = 0.9 * sel.k;
        spr(ctx, sprites.glow[notes[j].folder], sx + (proj[j * 3] - sx) * u, sy + (proj[j * 3 + 1] - sy) * u, 1.8);
      });
    }
    for (const j of sel.nbrs) {
      ctx.globalAlpha = sel.k;
      spr(ctx, sprites.dot[notes[j].folder][0], proj[j * 3], proj[j * 3 + 1], Math.max(3.4, dotRadius(notes[j].size, proj[j * 3 + 2], zoom) * 1.1));
    }
    ctx.globalAlpha = 1;
  }

  ctx.globalCompositeOperation = 'source-over';

  // 8. Saved notes: bigger, in their folder colour, with a ring.
  for (const h of hubList) {
    const x = proj[h.note * 3], y = proj[h.note * 3 + 1], z = proj[h.note * 3 + 2];
    const a = h.alpha * depthAlpha(z) * (sel && sel.id !== h.note ? dim : 1);
    const r = 5.2 * persp(z) * (0.6 + 0.4 * zoom);
    ctx.globalAlpha = a;
    ctx.globalCompositeOperation = blend;
    spr(ctx, sprites.glow[h.folder], x, y, r * 1.7);
    ctx.globalCompositeOperation = 'source-over';
    ctx.fillStyle = rgba(theme.folders[h.folder], 1);
    ctx.strokeStyle = rgba(theme.additive ? [255, 255, 255] : theme.card, 0.95);
    ctx.lineWidth = 1.4;
    ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fill(); ctx.stroke();
  }
  ctx.globalAlpha = 1;

  // 9. Selected and hovered notes.
  if (sel) {
    const x = proj[sel.id * 3], y = proj[sel.id * 3 + 1];
    const fo = notes[sel.id].folder;
    const pulse = reduced ? 0.3 : 0.5 + 0.5 * Math.sin(t * 3);
    ctx.strokeStyle = rgba(theme.ring, 0.45 * (1 - pulse) * sel.k);
    ctx.lineWidth = 2;
    ctx.beginPath(); ctx.arc(x, y, 12 + 8 * pulse, 0, TAU); ctx.stroke();
    ctx.globalCompositeOperation = blend;
    ctx.globalAlpha = sel.k; spr(ctx, sprites.glow[fo], x, y, 14); ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = 'source-over';
    ctx.fillStyle = rgba(theme.dots[fo].c, 1);
    ctx.strokeStyle = rgba(theme.additive ? [255, 255, 255] : theme.ring, 1); ctx.lineWidth = 2;
    ctx.beginPath(); ctx.arc(x, y, 7, 0, TAU); ctx.fill(); ctx.stroke();
  }
  if (hover >= 0 && !(sel && sel.id === hover)) {
    ctx.strokeStyle = rgba(theme.ink, 0.85);
    ctx.lineWidth = 1.4;
    ctx.beginPath();
    ctx.arc(proj[hover * 3], proj[hover * 3 + 1], Math.max(6, dotRadius(notes[hover].size, proj[hover * 3 + 2], zoom) + 4), 0, TAU);
    ctx.stroke();
  }

  // 10. Agents on the near side, then labels.
  for (const a of agents) if (a.z >= 0) drawAgent(ctx, a, f);
  for (const lb of labels) drawLabel(ctx, lb, theme);
}

// An agent: a disc in its own colour with its initials, trailing a short arc of its orbit. Idle agents are small.
function drawAgent(ctx, a, f) {
  const { theme, data, q, zoom, t, reduced } = f;
  if (a.vis < 0.02) return;
  const w = a.w;
  const col = theme.agentCols[a.id];
  const r = AGENT_R.ghost + (AGENT_R.full - AGENT_R.ghost) * w;
  ctx.globalCompositeOperation = 'source-over';
  if (w > 0.02 && !a.parked && !reduced) {
    const orbit = data.agents[a.id].orbit;
    const step = ((0.9 / 26) * Math.abs(orbit.period)) / TAU; // the trail covers 0.9 rad of the orbit
    let px = a.x, py = a.y;
    ctx.lineCap = 'round';
    for (let k = 1; k <= 26; k++) {
      const p = projectPoint(q, orbitPoint(orbit, t - k * step, false), zoom);
      ctx.strokeStyle = rgba(col, 0.6 * w * a.vis * (1 - k / 27) * (p[2] < 0 ? 0.35 : 1));
      ctx.lineWidth = 2.2 * (1 - k / 30);
      ctx.beginPath(); ctx.moveTo(px, py); ctx.lineTo(p[0], p[1]); ctx.stroke();
      px = p[0]; py = p[1];
    }
  }
  ctx.globalAlpha = a.vis;
  ctx.fillStyle = rgba(mixRgb(theme.ghost, col, w), 0.85 + 0.15 * w);
  ctx.beginPath(); ctx.arc(a.x, a.y, r, 0, TAU); ctx.fill();
  if (w > 0.02) {
    ctx.strokeStyle = rgba(mixRgb(col, [255, 255, 255], 0.5), w);
    ctx.lineWidth = 1.6;
    ctx.beginPath(); ctx.arc(a.x, a.y, r + 2, 0, TAU); ctx.stroke();
  }
  ctx.font = `700 ${(6.5 + 3.5 * w).toFixed(1)}px ` + theme.sans;
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.fillStyle = rgba([255, 255, 255], 0.8 + 0.2 * w);
  ctx.fillText(AGENTS[a.id].mono, a.x, a.y + 0.5);
  // Behind the ball the name fades out, so it never lies across the dots in front.
  const nameA = w * Math.max(0, Math.min(1, (a.vis - 0.55) / 0.4));
  if (nameA > 0.02) {
    ctx.font = '600 11.5px ' + theme.sans;
    ctx.textBaseline = 'top';
    ctx.lineJoin = 'round';
    ctx.lineWidth = 3;
    ctx.strokeStyle = rgba(theme.card, 0.9 * nameA);
    ctx.strokeText(a.name, a.x, a.y + r + 4);
    ctx.fillStyle = rgba(theme.ink, nameA);
    ctx.fillText(a.name, a.x, a.y + r + 4);
  }
  ctx.globalAlpha = 1;
}

function roundRect(ctx, x, y, w, h, r) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r);
  ctx.closePath();
}

function drawLabel(ctx, lb, theme) {
  const col = theme.dots[lb.folder].c;
  const { x, y } = lb.box;
  ctx.globalAlpha = lb.alpha;
  ctx.shadowColor = theme.additive ? rgba(col, 0.45) : 'rgba(24,24,27,0.12)';
  ctx.shadowBlur = theme.additive ? 10 : 6; ctx.shadowOffsetY = theme.additive ? 0 : 1;
  roundRect(ctx, x + 0.5, y + 0.5, lb.pillW, LABEL_BOX.pillH, 6);
  ctx.fillStyle = rgba(theme.card, 0.94); ctx.fill();
  ctx.shadowColor = 'transparent'; ctx.shadowBlur = 0; ctx.shadowOffsetY = 0;
  ctx.strokeStyle = rgba(col, 0.9); ctx.lineWidth = 1; ctx.stroke();
  ctx.font = theme.labelFont;
  ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
  ctx.fillStyle = rgba(theme.ink, 1);
  ctx.fillText(lb.text, x + LABEL_BOX.padX, y + LABEL_BOX.pillH / 2 + 1);
  ctx.font = theme.capFont;
  ctx.letterSpacing = '1px';
  ctx.textBaseline = 'top';
  const cap = (lb.folder < FOLDERS.length ? FOLDERS[lb.folder].name : 'Inbox').toUpperCase();
  ctx.lineJoin = 'round';
  ctx.lineWidth = 3;
  ctx.strokeStyle = rgba(theme.card, 0.92);
  ctx.strokeText(cap, x + 2, y + LABEL_BOX.pillH + 3);
  ctx.fillStyle = rgba(col, 1);
  ctx.fillText(cap, x + 2, y + LABEL_BOX.pillH + 3);
  ctx.letterSpacing = '0px';
  ctx.globalAlpha = 1;
}
