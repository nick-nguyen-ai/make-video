// Mock data: notes, links, agents, the scripted loop, and matching typed text to a note.
import { mulberry32 } from './prng.js';
import { LOOP, FLY, nearestLinks, buildRegion, ORBIT_RHO } from './layout.js';
import { hash01 } from './prng.js';

export const FOLDERS = [
  { id: 'people', name: 'People', lon: 35, lat: 10, share: 0.06,
    words: ['joined', 'editor', 'hire', 'hired', 'team', 'designer', 'manager', 'owns', 'covers', 'person', 'colleague', 'contact', 'meet', 'met'] },
  { id: 'sources', name: 'Sources', lon: 0, lat: 68, share: 0.06,
    words: ['article', 'report', 'rival', 'competitor', 'survey', 'source', 'paper', 'read', 'link', 'blog', 'study', 'research', 'news', 'launched', 'reviews'] },
  { id: 'projects', name: 'Projects', lon: -72, lat: 25, share: 0.055,
    words: ['launch', 'project', 'deadline', 'beta', 'api', 'site', 'ship', 'release', 'milestone', 'sprint', 'scope', 'moved', 'roadmap', 'build'] },
  { id: 'ideas', name: 'Ideas', lon: 4, lat: -14, share: 0.08, spread: true,
    words: ['idea', 'maybe', 'could', 'what', 'course', 'newsletter', 'podcast', 'try', 'experiment', 'brainstorm', 'referral', 'concept'] },
  { id: 'daily', name: 'Daily', lon: -48, lat: -45, share: 0.045,
    words: ['today', 'standup', 'daily', 'retro', 'meeting', 'yesterday', 'tomorrow', 'morning', 'notes', 'journal', 'week'] },
  { id: 'decisions', name: 'Decisions', lon: 62, lat: -35, share: 0.05,
    words: ['decided', 'decide', 'decision', 'price', 'pricing', 'agreed', 'approve', 'approved', 'discount', 'discounts', 'budget', 'policy'] },
];
export const UNFILED_DARK = 6;
export const UNFILED_PALE = 7;
export const CARD_FOLDERS = ['people', 'projects', 'decisions', 'ideas'];
export const CARD_BASE = { people: 42, projects: 18, decisions: 27, ideas: 33 };

// [label on the graph, what the feed says was saved, file]
const NAMED_CONTENT = {
  people: [['Mira · editor', 'Mira is our editor', 'People/Mira.md'], ['Leo · design', 'Leo joined, does design', 'People/Leo.md'],
    ['Ana · support', 'Ana covers support', 'People/Ana.md'], ['Tom · sales', 'Tom owns sales calls', 'People/Tom.md']],
  sources: [['rival +20% · source', 'rival raised prices 20%', 'Sources/rival-prices.md'], ['survey · source', 'user survey results in', 'Sources/survey.md'],
    ['framework · source', 'new agent framework launched', 'Sources/framework.md'], ['reviews · source', 'reviews summary saved', 'Sources/reviews.md']],
  projects: [['launch → March 3', 'launch moved to March 3', 'Projects/Launch.md'], ['beta · 40 users', 'beta reached 40 users', 'Projects/Beta.md'],
    ['site · redesign', 'site redesign started', 'Projects/Site.md'], ['API · v2', 'API v2 scoped', 'Projects/API-v2.md']],
  ideas: [['idea · onboarding course', 'idea, an onboarding course', 'Ideas/course.md'], ['idea · newsletter', 'idea, a weekly newsletter', 'Ideas/newsletter.md'],
    ['idea · referral', 'idea, referral credits', 'Ideas/referral.md'], ['idea · podcast', 'idea, a short podcast', 'Ideas/podcast.md']],
  daily: [['daily · Nov 28', 'daily note written', 'Daily/Nov 28.md'], ['standup · Nov 29', 'standup notes saved', 'Daily/standup.md'],
    ['daily · Nov 29', 'daily note written', 'Daily/Nov 29.md'], ['retro · Nov 30', 'retro notes saved', 'Daily/retro.md']],
  decisions: [['decided: $49', 'price set at $49', 'Decisions/price-49.md'], ['decided: no discounts', 'no discounts after launch', 'Decisions/no-discounts.md'],
    ['decided: EU first', 'EU launches first', 'Decisions/eu-first.md'], ['decided: hire designer', 'hire a designer', 'Decisions/hire-designer.md']],
};

// Coding agents that write to the shared notes. Names are plain text; avatars are our own initials and colours
// (tokens.css, --agent-<id>), not the products' logos. All actions on the page are demo data.
export const AGENTS = [
  { id: 'claude', name: 'Claude Code', mono: 'CC' },
  { id: 'pi', name: 'Pi', mono: 'Pi' },
  { id: 'codex', name: 'Codex', mono: 'Cx' },
  { id: 'gemini', name: 'Gemini CLI', mono: 'Gm' },
  { id: 'cursor', name: 'Cursor', mono: 'Cu' },
  { id: 'aider', name: 'Aider', mono: 'Ai' },
];
export const AGENT_NAMES = AGENTS.map((a) => a.name);
const QUESTIONS = [
  { agent: 'Claude Code', q: 'draft the launch email', closer: 'Draft ready for your yes.' },
  { agent: 'Pi', q: 'what am I working on?', closer: 'Next: pick one to finish today.' },
  { agent: 'Codex', q: 'sum up pricing so far', closer: 'Summary pinned to Decisions.' },
  { agent: 'Gemini CLI', q: 'brief the new hire', closer: 'Brief ready to share.' },
];

// Titles for the notes that are not part of the script, built from two word lists so they read like real
// note names. The first names of each folder are the ones the live log uses, so a file named in the log is also
// a note you can click.
const FIRST = ['Sam', 'Kai', 'Priya', 'Jonas', 'Elena', 'Omar', 'Lina', 'Theo', 'Nora', 'Ravi', 'Ines', 'Felix', 'Maya', 'Hugo', 'Sofia', 'Ken',
  'Aiko', 'Bruno', 'Clara', 'Dev', 'Esra', 'Finn', 'Greta', 'Ivan'];
const LAST = ['Berg', 'Okafor', 'Silva', 'Novak', 'Haddad', 'Lund', 'Moreau', 'Tanaka', 'Weber', 'Costa', 'Reyes', 'Kim'];
const TOPICS = ['pricing', 'onboarding', 'billing', 'search', 'mobile', 'support', 'security', 'docs', 'growth', 'churn', 'API', 'data export',
  'SSO', 'reporting', 'integrations', 'trials', 'hiring', 'brand', 'partners', 'performance', 'roadmap', 'retention', 'webhooks', 'analytics'];
const TITLE_PARTS = {
  people: { plain: FIRST, a: FIRST, b: LAST, join: (a, b) => `${a} ${b}` },
  sources: { plain: ['g2-reviews', 'market-map'], a: TOPICS, b: ['survey', 'analyst note', 'teardown', 'interview', 'report', 'forum thread'], join: (a, b) => `${a} ${b}` },
  projects: { plain: ['Q1 plan', 'hiring'], a: TOPICS, b: ['revamp', 'v2', 'pilot', 'migration', 'cleanup'], join: (a, b) => `${a} ${b}` },
  ideas: { plain: ['bot-course', 'webinar'], a: TOPICS, b: ['experiment', 'workshop', 'newsletter', 'template', 'challenge', 'guide'], join: (a, b) => `${a} ${b}` },
  decisions: { plain: ['vendor'], a: TOPICS, b: ['policy', 'owner', 'budget', 'timeline', 'scope'], join: (a, b) => `${a} ${b}` },
  inbox: { plain: [], a: ['meeting notes', 'call notes', 'todo', 'draft', 'reading list', 'open questions', 'follow-ups', 'scratch', 'links', 'review'],
    b: TOPICS, join: (a, b) => `${a}, ${b}` },
};
// Daily notes are dated, counting back from Nov 27.
function dailyTitle(k) {
  const d = new Date(Date.UTC(2026, 10, 27 - k));
  return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric', timeZone: 'UTC' });
}
function noteTitle(key, k) {
  if (key === 'daily') return dailyTitle(k);
  const t = TITLE_PARTS[key];
  if (k < t.plain.length) return t.plain[k];
  const j = k - t.plain.length, n = t.a.length * t.b.length;
  const base = t.join(t.a[j % t.a.length], t.b[Math.floor(j / t.a.length) % t.b.length]);
  const round = Math.floor(j / n);
  const MONTHS = ['', ' · Oct', ' · Sep', ' · Aug', ' · Jul', ' · Jun', ' · May'];
  return round < MONTHS.length ? base + MONTHS[round] : `${base} (${round + 1})`;
}
const SUMMARY = {
  people: (t) => `Contact note for ${t}: role, what they own, how to reach them.`,
  sources: (t) => `Reference material saved from ${t}, with the passages agents cite.`,
  projects: (t) => `Working notes for the ${t} project: scope, owners, open tasks.`,
  ideas: (t) => `Idea under discussion: ${t}. Not decided yet.`,
  daily: (t) => `Daily log for ${t}: what changed and what is blocked.`,
  decisions: (t) => `Record of the decision on ${t}, with who agreed and why.`,
  inbox: (t) => `Unsorted note (${t}), waiting to be filed into a folder.`,
};
const ASK_TIMES = [8.5, 17.5, 26.5, 35.0];
const SAVE_ORDER = ['people', 'projects', 'sources', 'decisions', 'daily', 'ideas'];
const GENERIC_WORDS = new Set(['idea', 'daily', 'decided', 'source', 'md', 'people', 'projects', 'sources', 'ideas', 'decisions', 'notes', 'saved', 'written']);

export const N_NOTES = 1250;
export const SPARES = 48; // empty slots that typed updates turn into new notes
export const REGION_TARGET = 150;

function dirFromLonLat(lon, lat) {
  const a = (lon * Math.PI) / 180, b = (lat * Math.PI) / 180;
  return [Math.cos(b) * Math.sin(a), Math.sin(b), Math.cos(b) * Math.cos(a)];
}
function randomDir(rng) {
  const z = 2 * rng() - 1, ph = 2 * Math.PI * rng(), s = Math.sqrt(1 - z * z);
  return [s * Math.cos(ph), z, s * Math.sin(ph)];
}
function coneDir(rng, axis, maxDeg) {
  const cosMax = Math.cos((maxDeg * Math.PI) / 180);
  const ct = 1 - rng() * (1 - cosMax), st = Math.sqrt(1 - ct * ct), ph = 2 * Math.PI * rng();
  const helper = Math.abs(axis[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0];
  let u = [axis[1] * helper[2] - axis[2] * helper[1], axis[2] * helper[0] - axis[0] * helper[2], axis[0] * helper[1] - axis[1] * helper[0]];
  const ul = Math.hypot(u[0], u[1], u[2]);
  u = u.map((v) => v / ul);
  const w = [axis[1] * u[2] - axis[2] * u[1], axis[2] * u[0] - axis[0] * u[2], axis[0] * u[1] - axis[1] * u[0]];
  return [0, 1, 2].map((k) => axis[k] * ct + (u[k] * Math.cos(ph) + w[k] * Math.sin(ph)) * st);
}
const scale3 = (v, s) => [v[0] * s, v[1] * s, v[2] * s];

// Mostly a shell near the surface (that is what gives the dense rim), some notes inside.
function shellPoint(rng, interiorShare) {
  const d = randomDir(rng);
  const r = rng() < interiorShare ? 0.85 * Math.cbrt(rng()) : 1 - 0.13 * rng() * rng();
  return scale3(d, r);
}

function noteSize(rng) {
  const u = rng();
  if (u < 0.55) return 2 + rng();
  if (u < 0.93) return 3.4 + 1.6 * rng();
  return 5.2 + 1.8 * rng();
}

export function tokens(text) {
  return String(text).toLowerCase().replace(/[^a-z0-9$+ ]+/g, ' ').split(/\s+/).filter((w) => w.length > 1 || w === '$');
}

export function generate(seed = 7) {
  const rng = mulberry32(seed);
  const notes = [];
  const counts = FOLDERS.map((f) => Math.round(f.share * N_NOTES));
  FOLDERS.forEach((f, fi) => {
    const axis = dirFromLonLat(f.lon, f.lat);
    for (let i = 0; i < counts[fi]; i++) {
      const pos = f.spread ? shellPoint(rng, 0.45) : scale3(coneDir(rng, axis, 38), 0.55 + 0.45 * Math.sqrt(rng()));
      notes.push({ folder: fi, pos, size: noteSize(rng) });
    }
  });
  while (notes.length < N_NOTES) {
    notes.push({ folder: rng() < 0.84 ? UNFILED_DARK : UNFILED_PALE, pos: shellPoint(rng, 0.16), size: noteSize(rng) });
  }
  // Shuffle so draw order does not stack one folder on top.
  for (let i = notes.length - 1; i > 0; i--) { const j = Math.floor(rng() * (i + 1)); const t = notes[i]; notes[i] = notes[j]; notes[j] = t; }
  // Every note gets a readable title and file. Repeated words get a number, so titles stay unique.
  const used = {};
  notes.forEach((n, i) => {
    n.id = i;
    const key = n.folder < FOLDERS.length ? FOLDERS[n.folder].id : 'inbox';
    const k = (used[key] = (used[key] ?? -1) + 1);
    n.title = noteTitle(key, k);
    n.file = `${key === 'inbox' ? 'Inbox' : FOLDERS[n.folder].name}/${n.title}.md`;
    n.summary = SUMMARY[key](n.title);
  });

  const positions = notes.map((n) => n.pos);
  const links = nearestLinks(positions, 4, 60, rng);

  // Named notes: four per folder, spread inside the folder's area, medium or large.
  const named = [];
  FOLDERS.forEach((f, fi) => {
    const axis = dirFromLonLat(f.lon, f.lat);
    const inArea = (n, minSize, deg) => {
      if (n.folder !== fi || n.size < minSize) return false;
      const r = Math.hypot(...n.pos);
      const cosA = (n.pos[0] * axis[0] + n.pos[1] * axis[1] + n.pos[2] * axis[2]) / r;
      if (f.spread) return n.pos[2] > 0.15 && r > 0.4 && r < 0.92 && cosA > Math.cos(((deg + 25) * Math.PI) / 180);
      return cosA > Math.cos((deg * Math.PI) / 180);
    };
    let pool = [];
    for (const [minSize, deg] of [[2.5, 30], [2, 36], [0, 60]]) {
      pool = notes.filter((n) => inArea(n, minSize, deg));
      if (pool.length >= 8) break;
    }
    for (let i = pool.length - 1; i > 0; i--) { const j = Math.floor(rng() * (i + 1)); const t = pool[i]; pool[i] = pool[j]; pool[j] = t; }
    const picks = [];
    for (const minSep of [0.42, 0.3, 0.2, 0]) {
      for (const n of pool) {
        if (picks.length >= 4) break;
        if (picks.includes(n)) continue;
        if (picks.every((p) => Math.hypot(p.pos[0] - n.pos[0], p.pos[1] - n.pos[1], p.pos[2] - n.pos[2]) >= minSep)) picks.push(n);
      }
    }
    picks.forEach((n, k) => {
      const [label, feed, file] = NAMED_CONTENT[f.id][k];
      Object.assign(n, { named: true, label, feed, file, title: label, summary: feed.charAt(0).toUpperCase() + feed.slice(1) + '.',
        size: Math.max(n.size, 4), words: tokens(label + ' ' + feed) });
      named.push(n.id);
    });
  });

  // Linked notes of every note, for the detail view.
  const adj = notes.map(() => []);
  for (let l = 0; l < links.length; l += 2) { adj[links[l]].push(links[l + 1]); adj[links[l + 1]].push(links[l]); }

  const regions = new Map();
  for (const id of named) regions.set(id, buildRegion(positions, links, id, REGION_TARGET));

  // Agents travel tilted circles around the ball, each in its own plane.
  const agents = AGENT_NAMES.map((name, i) => {
    const n = randomDir(rng);
    const helper = Math.abs(n[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0];
    let u = [n[1] * helper[2] - n[2] * helper[1], n[2] * helper[0] - n[0] * helper[2], n[0] * helper[1] - n[1] * helper[0]];
    const ul = Math.hypot(u[0], u[1], u[2]);
    u = u.map((v) => v / ul);
    const w = [n[1] * u[2] - n[2] * u[1], n[2] * u[0] - n[0] * u[2], n[0] * u[1] - n[1] * u[0]];
    return {
      id: i, name,
      orbit: {
        u, w, rho: ORBIT_RHO[0] + (ORBIT_RHO[1] - ORBIT_RHO[0]) * rng(),
        phase: rng() * 2 * Math.PI, period: (50 + 30 * rng()) * (rng() < 0.5 ? 1 : -1),
      },
    };
  });
  const agentId = (name) => AGENT_NAMES.indexOf(name);

  // The scripted loop.
  const script = [];
  const perFolder = {};
  let t = 0.6, oi = 0, lastAgent = -1, evId = 0;
  while (t <= LOOP - 1.5 - 2.4) {
    const ask = ASK_TIMES.find((a) => t >= a - 0.3 && t < a + 2.6);
    if (ask !== undefined) { t = ask + 2.6; continue; }
    const fid = SAVE_ORDER[oi++ % SAVE_ORDER.length];
    const fi = FOLDERS.findIndex((f) => f.id === fid);
    const k = (perFolder[fid] = (perFolder[fid] ?? -1) + 1);
    const noteId = named.filter((id) => notes[id].folder === fi)[k % 4];
    let agent;
    do { agent = Math.floor(rng() * agents.length); } while (agent === lastAgent);
    lastAgent = agent;
    // Each save also links its note to a few nearby notes it was not linked to before.
    const linksAdded = 3 + Math.floor(rng() * 6);
    const pool = regions.get(noteId).grow, off = (Math.floor(k / 4) * 8) % Math.max(1, pool.length);
    const grow = Array.from({ length: Math.min(linksAdded, pool.length) }, (_, j) => pool[(off + j) % pool.length]);
    script.push({ id: 's' + evId++, kind: 'save', t: +t.toFixed(3), agent, note: noteId, folder: fi, linksAdded: grow.length, grow });
    t += 1.2 + 0.4 * rng();
  }
  ASK_TIMES.forEach((at, qi) => {
    const before = script.filter((e) => e.kind === 'save' && e.t + 0.5 < at).sort((a, b) => b.t - a.t);
    const reads = [], folders = new Set();
    for (const e of before) {
      if (!folders.has(e.folder) && !reads.includes(e.note)) { reads.push(e.note); folders.add(e.folder); }
      if (reads.length === 3) break;
    }
    const q = QUESTIONS[qi % QUESTIONS.length];
    const cap = (s) => s.charAt(0).toUpperCase() + s.slice(1);
    const answer = `Opened 3 notes. ${reads.map((id) => cap(notes[id].feed)).join('. ')}. ${q.closer}`;
    script.push({ id: 'a' + evId++, kind: 'ask', t: at, agent: agentId(q.agent), question: q.q, answer, reads });
  });
  script.sort((a, b) => a.t - b.t);

  const saves = script.filter((e) => e.kind === 'save');
  const perLoopFolder = {};
  for (const e of saves) perLoopFolder[FOLDERS[e.folder].id] = (perLoopFolder[FOLDERS[e.folder].id] || 0) + 1;

  // Specks just outside the rim: [angle, radius factor, size].
  const dust = [];
  for (let i = 0; i < 40; i++) dust.push([rng() * 2 * Math.PI, 1.02 + 0.1 * rng(), 0.6 + rng()]);

  // Empty slots at the end: a typed update turns one into a new note (see makeUserEvent).
  for (let i = 0; i < SPARES; i++) {
    const pos = [0, 0, 0];
    notes.push({ id: N_NOTES + i, folder: UNFILED_DARK, pos, size: 4.6, spare: true, bornT: Infinity, title: '', file: '', summary: '' });
    positions.push(pos);
    adj.push([]);
  }

  return {
    seed, notes, positions, links, adj, named, regions, agents, script, saves, dust,
    perLoop: { saves: saves.length, links: saves.reduce((s, e) => s + e.linksAdded, 0), folder: perLoopFolder },
    base: { notes: 1240, links: 1190, noteRate: 0.9, linkRate: 38, day: 3 },
  };
}

// Pick the note an update belongs to. Words of a named note count most, then folder words.
export function matchNote(data, text) {
  const words = tokens(text);
  const folderScore = FOLDERS.map((f) => words.reduce((s, w) => s + (f.words.includes(w) ? 1 : 0), 0));
  let best = -1, bestScore = 0;
  for (const id of data.named) {
    const n = data.notes[id];
    const own = words.reduce((s, w) => s + (n.words.includes(w) && !GENERIC_WORDS.has(w) ? 2 : 0), 0);
    const score = own + folderScore[n.folder] * 1.5;
    if (score > bestScore) { bestScore = score; best = id; }
  }
  if (best < 0) {
    // Nothing matched: file it under Ideas, choosing the note from the text so the same text always lands in the same place.
    const fi = FOLDERS.findIndex((f) => f.id === 'ideas');
    const pool = data.named.filter((id) => data.notes[id].folder === fi);
    let h = 0;
    for (const ch of String(text)) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
    best = pool[h % pool.length];
  }
  return { note: best, folder: data.notes[best].folder, matched: bestScore > 0 };
}

// A save typed by the person at the keyboard. It becomes a NEW note: a spare slot is placed just beside the
// note it relates to (the hub) and linked to the hub and its three nearest notes. The event carries its
// absolute time, so render(t) stays a function of time.
export function makeUserEvent(data, text, tAbs, seq) {
  const clean = String(text).trim().replace(/\s+/g, ' ').slice(0, 80);
  const m = matchNote(data, clean);
  const short = clean.length > 30 ? clean.slice(0, 29) + '…' : clean;
  const slot = N_NOTES + ((seq - 1) % SPARES);
  const hub = data.positions[m.note];
  const hr = Math.hypot(hub[0], hub[1], hub[2]) || 1;
  const dir = [hub[0] / hr, hub[1] / hr, hub[2] / hr];
  // A point about 12 degrees away from the hub, in a direction taken from the text.
  const helper = Math.abs(dir[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0];
  let u = [dir[1] * helper[2] - dir[2] * helper[1], dir[2] * helper[0] - dir[0] * helper[2], dir[0] * helper[1] - dir[1] * helper[0]];
  const ul = Math.hypot(u[0], u[1], u[2]);
  u = u.map((v) => v / ul);
  const w = [dir[1] * u[2] - dir[2] * u[1], dir[2] * u[0] - dir[0] * u[2], dir[0] * u[1] - dir[1] * u[0]];
  const ang = 2 * Math.PI * hash01(clean.length * 131 + seq, clean.charCodeAt(0) | 0);
  let p = [0, 1, 2].map((k) => dir[k] + 0.21 * (u[k] * Math.cos(ang) + w[k] * Math.sin(ang)));
  const pl = Math.hypot(p[0], p[1], p[2]), r = Math.min(0.98, Math.max(0.8, hr + 0.03));
  p = p.map((v) => (v / pl) * r);
  const near = [];
  for (let i = 0; i < N_NOTES; i++) {
    if (i === m.note) continue;
    const q = data.positions[i];
    near.push([(q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2 + (q[2] - p[2]) ** 2, i]);
  }
  near.sort((a, b) => a[0] - b[0]);
  const links = [m.note, near[0][1], near[1][1], near[2][1]];
  // Fill the slot (clearing what an older update left there).
  for (const j of data.adj[slot]) data.adj[j] = data.adj[j].filter((x) => x !== slot);
  data.adj[slot] = links.slice();
  for (const j of links) data.adj[j].push(slot);
  const note = data.notes[slot];
  const pos = data.positions[slot];
  pos[0] = p[0]; pos[1] = p[1]; pos[2] = p[2];
  Object.assign(note, {
    folder: m.folder, bornT: tAbs + FLY, title: short, file: `${FOLDERS[m.folder].name}/${short.replace(/[\\/:*?"<>|]/g, ' ')}.md`,
    summary: 'A new note, created from an update typed on this page and linked to the notes nearest to it.',
  });
  return {
    id: 'u' + seq, kind: 'save', user: true, t: tAbs, agent: -1, note: slot, hub: m.note, folder: m.folder,
    text: clean, label: short, links, linksAdded: links.length, matched: m.matched,
  };
}
