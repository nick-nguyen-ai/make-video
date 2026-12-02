// Geometry: stage constants, links between neighbours, regions, projection, agent orbits.

export const LOOP = 40; // seconds in one scripted loop

export const STAGE = { W: 1080, H: 1348 };
export const GRAPH = { x: 23, y: 163, w: 1034, h: 774 }; // graph panel, stage pixels
export const SPHERE = { cx: 540, cy: 553, r: 318 };
export const LABEL_BOUNDS = { x0: GRAPH.x + 10, y0: GRAPH.y + 34, x1: GRAPH.x + GRAPH.w - 10, y1: GRAPH.y + GRAPH.h - 8 };
// Where an agent's centre may be, so its disc, ring and name stay inside the panel and below the caption band.
export const AGENT_BOUNDS = { x0: GRAPH.x + 58, y0: GRAPH.y + 52, x1: GRAPH.x + GRAPH.w - 58, y1: GRAPH.y + GRAPH.h - 36 };

// Perspective: the viewer sits VIEW_D sphere radii from the centre. Points at depth 0 keep scale 1.
export const VIEW_D = 5;
export const persp = (z) => VIEW_D / (VIEW_D - z);
// Radius of the sphere's outline on screen (slightly larger than r because of perspective).
export const SILHOUETTE = SPHERE.r * VIEW_D / Math.sqrt(VIEW_D * VIEW_D - 1);
// Agent orbit radii, in sphere radii. Any orbit of radius rho projects to at most rho*D/sqrt(D^2-rho^2) radii,
// which for these values keeps every agent inside AGENT_BOUNDS from every viewing angle.
export const ORBIT_RHO = [1.0, 1.03];

// ---------- quaternions [w, x, y, z] ----------
export function qMul(a, b) {
  return [
    a[0] * b[0] - a[1] * b[1] - a[2] * b[2] - a[3] * b[3],
    a[0] * b[1] + a[1] * b[0] + a[2] * b[3] - a[3] * b[2],
    a[0] * b[2] - a[1] * b[3] + a[2] * b[0] + a[3] * b[1],
    a[0] * b[3] + a[1] * b[2] - a[2] * b[1] + a[3] * b[0],
  ];
}
export const qConj = (q) => [q[0], -q[1], -q[2], -q[3]];
export function qNorm(q) {
  const n = Math.hypot(q[0], q[1], q[2], q[3]) || 1;
  return [q[0] / n, q[1] / n, q[2] / n, q[3] / n];
}
export function qAxisAngle(axis, ang) {
  const s = Math.sin(ang / 2);
  return [Math.cos(ang / 2), axis[0] * s, axis[1] * s, axis[2] * s];
}
export function qRotate(q, v) {
  const [w, x, y, z] = q;
  const tx = 2 * (y * v[2] - z * v[1]), ty = 2 * (z * v[0] - x * v[2]), tz = 2 * (x * v[1] - y * v[0]);
  return [v[0] + w * tx + (y * tz - z * ty), v[1] + w * ty + (z * tx - x * tz), v[2] + w * tz + (x * ty - y * tx)];
}
// Rotation vector (axis * angle, shortest way round) of a quaternion, and back.
export function qToRotVec(q) {
  let [w, x, y, z] = q;
  if (w < 0) { w = -w; x = -x; y = -y; z = -z; }
  const s = Math.hypot(x, y, z);
  if (s < 1e-9) return [2 * x, 2 * y, 2 * z];
  const ang = 2 * Math.atan2(s, w);
  return [(x / s) * ang, (y / s) * ang, (z / s) * ang];
}
export function qFromRotVec(v) {
  const a = Math.hypot(v[0], v[1], v[2]);
  if (a < 1e-12) return qNorm([1, v[0] / 2, v[1] / 2, v[2] / 2]);
  return qAxisAngle([v[0] / a, v[1] / a, v[2] / a], a);
}
export function qSlerp(a, b, t) {
  let d = a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3];
  if (d < 0) { b = [-b[0], -b[1], -b[2], -b[3]]; d = -d; }
  if (d > 0.9995) return qNorm([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t, a[3] + (b[3] - a[3]) * t]);
  const th = Math.acos(d), s = Math.sin(th);
  const wa = Math.sin((1 - t) * th) / s, wb = Math.sin(t * th) / s;
  return [a[0] * wa + b[0] * wb, a[1] * wa + b[1] * wb, a[2] * wa + b[2] * wb, a[3] * wa + b[3] * wb];
}
// Angle between two orientations, in radians.
export function qAngle(a, b) {
  const d = Math.abs(a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3]);
  return 2 * Math.acos(Math.min(1, d));
}

// Resting view: tipped forward a little so the top of the ball shows.
export const HOME = qAxisAngle([1, 0, 0], 0.16);

function dist2(p, q) {
  const dx = p[0] - q[0], dy = p[1] - q[1], dz = p[2] - q[2];
  return dx * dx + dy * dy + dz * dz;
}

// k nearest neighbours in 3D plus a few long links. Returns a flat Int32Array [a0, b0, a1, b1, ...] with a < b.
export function nearestLinks(positions, k, longLinks, rng) {
  const n = positions.length;
  const seen = new Set();
  const out = [];
  const add = (a, b) => {
    if (a === b) return;
    if (a > b) { const t = a; a = b; b = t; }
    const key = a * 100000 + b;
    if (seen.has(key)) return;
    seen.add(key);
    out.push(a, b);
  };
  const best = new Array(k);
  const bestD = new Float64Array(k);
  for (let i = 0; i < n; i++) {
    bestD.fill(Infinity);
    for (let j = 0; j < n; j++) {
      if (j === i) continue;
      const d = dist2(positions[i], positions[j]);
      if (d < bestD[k - 1]) {
        let m = k - 1;
        while (m > 0 && bestD[m - 1] > d) { bestD[m] = bestD[m - 1]; best[m] = best[m - 1]; m--; }
        bestD[m] = d; best[m] = j;
      }
    }
    for (let m = 0; m < k; m++) add(i, best[m]);
  }
  let made = 0, guard = 0;
  while (made < longLinks && guard++ < longLinks * 20) {
    const a = Math.floor(rng() * n), b = Math.floor(rng() * n);
    if (dist2(positions[a], positions[b]) < 0.5) continue; // long ones only
    const before = out.length;
    add(a, b);
    if (out.length > before) made++;
  }
  return Int32Array.from(out);
}

// The area that lights up around a note. Hop = distance ring, so the wave spreads evenly outward.
export const FLY = 0.5; // seconds a signal takes from the feed to its note

// The area that lights up around a note, and how the pulse travels through it.
// arrive[i] (0..1) is when the pulse reaches member i: the length of the shortest path along real links from the
// centre, so the wave runs link by link at constant speed. parent[i] is the note it arrives from (-1: no path,
// the note just lights by distance). grow lists nearby notes not yet linked to the centre: new links grow to them.
export function buildRegion(positions, links, center, target) {
  const n = positions.length;
  const d = new Float64Array(n);
  for (let i = 0; i < n; i++) d[i] = Math.sqrt(dist2(positions[center], positions[i]));
  const sorted = Array.from(d).sort((a, b) => a - b);
  const radius = Math.min(0.62, Math.max(0.3, sorted[Math.min(target, n - 1)]));
  const members = [];
  const local = new Int32Array(n).fill(-1);
  for (let i = 0; i < n; i++) if (d[i] <= radius) { local[i] = members.length; members.push(i); }
  const m = members.length;
  const nb = members.map(() => []);
  const inLinks = [];
  const nextToCenter = new Set();
  for (let l = 0; l < links.length; l += 2) {
    const A = links[l], B = links[l + 1], a = local[A], b = local[B];
    if (A === center) nextToCenter.add(B);
    if (B === center) nextToCenter.add(A);
    if (a < 0 || b < 0) continue;
    inLinks.push(l >> 1);
    const w = Math.sqrt(dist2(positions[A], positions[B]));
    nb[a].push([b, w]); nb[b].push([a, w]);
  }
  const path = new Float64Array(m).fill(Infinity);
  const parent = new Int32Array(m).fill(-1);
  const done = new Uint8Array(m);
  path[local[center]] = 0;
  for (let it = 0; it < m; it++) {
    let u = -1, best = Infinity;
    for (let i = 0; i < m; i++) if (!done[i] && path[i] < best) { best = path[i]; u = i; }
    if (u < 0) break;
    done[u] = 1;
    for (const [v, w] of nb[u]) if (path[u] + w < path[v]) { path[v] = path[u] + w; parent[v] = members[u]; }
  }
  // Scale so that 9 notes in 10 are reached within the spread; the few at the end of long winding paths arrive last.
  const finite = Array.from(path).filter(Number.isFinite).sort((a, b) => a - b);
  const span = Math.max(radius * 0.8, finite[Math.floor(finite.length * 0.9)] || radius);
  const arrive = new Float32Array(m), parentArrive = new Float32Array(m);
  for (let i = 0; i < m; i++) {
    arrive[i] = Number.isFinite(path[i]) ? Math.min(1, path[i] / span) : Math.min(1, d[members[i]] / radius);
  }
  for (let i = 0; i < m; i++) parentArrive[i] = parent[i] >= 0 ? arrive[local[parent[i]]] : 0;
  const near = members.filter((i) => i !== center && !nextToCenter.has(i)).sort((a, b) => d[a] - d[b]);
  const grow = [];
  for (let k = 2; k < near.length && grow.length < 16; k += 3) grow.push(near[k]);
  return {
    center, radius, members: Int32Array.from(members), arrive, parent, parentArrive,
    links: Int32Array.from(inLinks), grow: Int32Array.from(grow),
  };
}

// Project every note for the camera orientation q (world -> view, +z faces the viewer).
// out[i*3] = x, out[i*3+1] = y (stage pixels), out[i*3+2] = view depth (-1 back .. +1 front).
export function projectAll(positions, q, out, zoom = 1) {
  const [w, x, y, z] = q;
  const m00 = 1 - 2 * (y * y + z * z), m01 = 2 * (x * y - w * z), m02 = 2 * (x * z + w * y);
  const m10 = 2 * (x * y + w * z), m11 = 1 - 2 * (x * x + z * z), m12 = 2 * (y * z - w * x);
  const m20 = 2 * (x * z - w * y), m21 = 2 * (y * z + w * x), m22 = 1 - 2 * (x * x + y * y);
  const { cx, cy } = SPHERE;
  const r = SPHERE.r * zoom;
  for (let i = 0; i < positions.length; i++) {
    const p = positions[i];
    const vx = m00 * p[0] + m01 * p[1] + m02 * p[2];
    const vy = m10 * p[0] + m11 * p[1] + m12 * p[2];
    const vz = m20 * p[0] + m21 * p[1] + m22 * p[2];
    const f = VIEW_D / (VIEW_D - vz);
    out[i * 3] = cx + vx * r * f;
    out[i * 3 + 1] = cy - vy * r * f;
    out[i * 3 + 2] = vz;
  }
  return out;
}

export function projectPoint(q, p, zoom = 1) {
  const v = qRotate(q, p);
  const f = persp(v[2]) * zoom;
  return [SPHERE.cx + v[0] * SPHERE.r * f, SPHERE.cy - v[1] * SPHERE.r * f, v[2]];
}

// An agent's position in world space at absolute time: a circle of radius rho around the ball.
export function orbitPoint(orbit, tAbs, reduced) {
  const th = orbit.phase + (reduced ? 0 : (2 * Math.PI * tAbs) / orbit.period);
  const c = Math.cos(th) * orbit.rho, s = Math.sin(th) * orbit.rho;
  return [orbit.u[0] * c + orbit.w[0] * s, orbit.u[1] * c + orbit.w[1] * s, orbit.u[2] * c + orbit.w[2] * s];
}
