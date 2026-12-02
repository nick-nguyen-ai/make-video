// Drive a built lesson page in headless Chrome or Edge and check what a script can check, so no
// checker has to open a browser (run-log problems 37, 39 and 41). Called by look.py:
//
//   node page_checks.mjs <browser executable> <built page .html>
//
// Prints one JSON object: {"checks": [{"name", "passed", "detail"}], "error": null}.
// Checks: Next, Back, Replay and Play all each give a visible result (a real mouse click on the
// button, which must not be covered); the theme toggle changes the page colours; at 375 px in a
// mobile viewport the page has no sideways scroll; every part of every step can be reached (inside
// the diagram frame, and inside its scroll area) at 1280x720 and at 375 px; at 1280x720 every step's
// smallest diagram text (part names, notes, packet labels) is at least MIN_LABEL_PX on screen.
// LABEL_SIZES=1 in the environment adds each step's smallest text to the output.
// The browser runs with a temporary profile and no server; it is always stopped, and the profile
// removed, before this script exits.
import { spawn } from 'node:child_process';
import { existsSync, mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const [browserPath, pagePath] = process.argv.slice(2);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const out = { checks: [], error: null };
const add = (name, passed, detail) => out.checks.push({ name, passed: !!passed, detail: String(detail || '') });

let chrome = null;
let ws = null;
const profile = mkdtempSync(join(tmpdir(), 'lesson-look-'));

function stop() {
  try { if (ws) ws.close(); } catch (e) { /* closed */ }
  try { if (chrome && chrome.exitCode === null) chrome.kill(); } catch (e) { /* gone */ }
}

async function cleanup() {
  stop();
  for (let i = 0; i < 20; i++) {   // the browser may hold the profile a moment after it is told to stop
    try { rmSync(profile, { recursive: true, force: true }); return; } catch (e) { await sleep(150); }
  }
}

const guard = setTimeout(async () => {
  out.error = 'page checks timed out after 180 s';
  await cleanup();
  process.stdout.write(JSON.stringify(out) + '\n');
  process.exit(2);
}, 180000);

let nextId = 0;
const pending = new Map();
const waiters = [];
function send(method, params = {}) {
  const id = ++nextId;
  ws.send(JSON.stringify({ id, method, params }));
  return new Promise((res, rej) => pending.set(id, { res, rej, method }));
}
function waitEvent(method, ms) {
  return new Promise((res) => {
    const w = { method, res };
    waiters.push(w);
    setTimeout(() => { const i = waiters.indexOf(w); if (i >= 0) { waiters.splice(i, 1); res(null); } }, ms);
  });
}
async function js(expression) {
  const r = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
  if (r.exceptionDetails) throw new Error('page script failed: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text));
  return r.result.value;
}

async function open(url, width, height, mobile) {
  await send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: mobile ? 2 : 1, mobile });
  await send('Emulation.setTouchEmulationEnabled', { enabled: mobile, maxTouchPoints: mobile ? 5 : 1 });
  const loaded = waitEvent('Page.loadEventFired', 20000);
  await send('Page.navigate', { url });
  await loaded;
  await sleep(600);
}

const step = () => js(`(() => { const m = /Step (\\d+) of (\\d+)/.exec((document.querySelector('#rail-title') || {}).textContent || '');
  return m ? { i: +m[1], n: +m[2], card: ((document.querySelector('#step-card') || {}).innerText || '').slice(0, 120) } : null; })()`);

// A real click in the middle of the button; fails when the button is missing, hidden or covered.
async function click(sel) {
  const at = await js(`(() => { const b = document.querySelector(${JSON.stringify(sel)}); if (!b) return { why: 'no ${sel} on the page' };
    b.scrollIntoView({ block: 'nearest', inline: 'nearest' });
    const r = b.getBoundingClientRect(); if (!r.width || !r.height) return { why: '${sel} is not shown' };
    const x = r.left + r.width / 2, y = r.top + r.height / 2, top = document.elementFromPoint(x, y);
    if (!top || !(top === b || b.contains(top))) return { why: '${sel} is covered by ' + (top ? top.tagName.toLowerCase() + (top.id ? '#' + top.id : '') + (top.className && top.className.baseVal === undefined ? '.' + String(top.className).split(' ')[0] : '') : 'nothing') };
    return { x, y }; })()`);
  if (at.why) return at.why;
  for (const type of ['mouseMoved', 'mousePressed', 'mouseReleased']) {
    await send('Input.dispatchMouseEvent', { type, x: at.x, y: at.y, button: 'left', clickCount: 1 });
  }
  return '';
}

// Every node of every step lies inside the diagram frame and inside the area its scroll box can show.
const REACH = `(async () => {
  const bad = [], wait = (ms) => new Promise((r) => setTimeout(r, ms));
  const n = +((/of (\\d+)/.exec((document.querySelector('#rail-title') || {}).textContent || '') || [0, 0])[1]);
  for (let i = 1; i <= n; i++) {
    location.hash = '#step-' + i;
    await wait(350);
    const svg = document.querySelector('#scene');
    if (!svg) return ['no #scene diagram on the page'];
    let box = svg.parentElement;
    while (box && box !== document.body) { const cs = getComputedStyle(box); if (/(auto|scroll)/.test(cs.overflowX + ' ' + cs.overflowY)) break; box = box.parentElement; }
    if (box === document.body) box = null;
    // the frame that clips the drawing: the diagram itself, unless it lets its drawing overflow
    let clip = svg;
    while (clip && clip !== document.body && getComputedStyle(clip).overflow.startsWith('visible')) clip = clip.parentElement;
    if (!clip || clip === document.body) clip = document.documentElement;
    const s = clip === document.documentElement ? { left: 0, top: 0, right: document.documentElement.scrollWidth, bottom: document.documentElement.scrollHeight }
      : clip.getBoundingClientRect(), b = box ? box.getBoundingClientRect() : null;
    for (const g of svg.querySelectorAll('g.node')) {
      const r = g.getBoundingClientRect();
      if (!r.width && !r.height) continue;
      // a few pixels of edge (a shadow, an outline) past the frame is not a cut part
      const t = Math.max(6, 0.08 * Math.min(r.width, r.height));
      const inFrame = r.left >= s.left - t && r.right <= s.right + t && r.top >= s.top - t && r.bottom <= s.bottom + t;
      let inScroll = true;
      if (b) {
        const x0 = r.left - b.left + box.scrollLeft, x1 = r.right - b.left + box.scrollLeft;
        const y0 = r.top - b.top + box.scrollTop, y1 = r.bottom - b.top + box.scrollTop;
        inScroll = x0 >= -3 && y0 >= -3 && x1 <= box.scrollWidth + 3 && y1 <= box.scrollHeight + 3;
      } else {
        inScroll = r.left + scrollX >= -3 && r.right + scrollX <= document.documentElement.scrollWidth + 3 && r.top + scrollY >= -3;
      }
      const at = (q) => Math.round(q.left) + '-' + Math.round(q.right) + ' x ' + Math.round(q.top) + '-' + Math.round(q.bottom);
      if (!inFrame || !inScroll) bad.push('step ' + i + ' "' + (g.getAttribute('data-id') || '?') + '" ' + (inFrame ? 'cannot be scrolled to' : 'is cut by the diagram frame')
        + ' (part ' + at(r) + ', frame ' + at(inFrame ? (b || s) : s) + ')');
    }
  }
  location.hash = '#step-1';
  await wait(200);
  return bad;
})()`;

// The smallest text of each step in the diagram at its rendered size: part names, notes, packet
// labels. A step whose parts stand far apart is zoomed out until its words are too small to read.
const MIN_LABEL_PX = 9;
const LABELS = `(async () => {
  const rows = [], wait = (ms) => new Promise((r) => setTimeout(r, ms));
  // Why a step's text is the size it is: the canvas fits the box round the step's parts, names and
  // notes (the engine's own layout), so the text shrinks as that box grows. Screen left-right is
  // x - y on the plan's grid, up-down is x + y. Returns the box, the most the canvas holds at
  // ${MIN_LABEL_PX} px text, and the spread of the parts' places on each axis.
  const NS = window.Lessons, L = window.LESSON, svg = document.querySelector('#scene');
  const layout = NS && NS.Layout && L ? NS.Layout.create(L, NS.Layout.metrics(11, L)) : null;
  const states = layout ? NS.foldStates(L.steps) : [];
  const fit = (i) => {
    const st = states[i - 1];
    if (!st || !svg) return {};
    const ids = [...st.visible], box = layout.bounds(ids, layout.step(st));
    const z = ${MIN_LABEL_PX} / 11, at = ids.map((id) => (L.nodes || {})[id] || {}).filter((n) => 'x' in n);
    const span = (f) => { const v = at.map(f); return v.length ? [Math.min(...v), Math.max(...v)] : [0, 0]; };
    return { box: [Math.round(box.w), Math.round(box.h)], room: [Math.round(svg.clientWidth / z), Math.round(svg.clientHeight / z)],
      across: span((n) => n.x - n.y), updown: span((n) => n.x + n.y), unit: [Math.round(NS.KX * 10) / 10, Math.round(NS.KY * 10) / 10],
      parts: at.length };
  };
  const n = +((/of (\\d+)/.exec((document.querySelector('#rail-title') || {}).textContent || '') || [0, 0])[1]);
  for (let i = 1; i <= n; i++) {
    location.hash = '#step-' + i;
    await wait(350);
    let least = null;
    for (const t of document.querySelectorAll('#scene text')) {
      const r = t.getBoundingClientRect();
      if (!r.width || !r.height || !(t.textContent || '').trim()) continue;
      const m = t.getScreenCTM();
      if (!m) continue;
      // the height a letter gets on screen: the text's own vertical axis, also on a slanted face
      const px = parseFloat(getComputedStyle(t).fontSize) * Math.hypot(m.c, m.d);
      if (!least || px < least.px) least = { px, text: t.textContent.trim().slice(0, 30) };
    }
    if (least) rows.push(Object.assign({ step: i, px: Math.round(least.px * 10) / 10, text: least.text }, fit(i)));
  }
  location.hash = '#step-1';
  await wait(200);
  return rows;
})()`;

// Why a step's text came out small, in the plan's terms: the drawing (parts, names and notes) is
// wider or taller than the canvas holds at MIN_LABEL_PX, and on which screen axis, with the spread of
// the parts' places on it and how far to bring it in.
function smallTextWhy(s) {
  if (!s.box || !s.room) return ': stand the parts closer together or show fewer at once';
  const wide = s.box[0] / s.room[0] >= s.box[1] / s.room[1];
  const k = wide ? 0 : 1, [lo, hi] = wide ? s.across : s.updown;
  const over = s.box[k] - s.room[k], cut = Math.ceil(over / s.unit[k]);
  if (over <= 0) return `: the step's drawing fits the canvas (${s.box[0]} x ${s.box[1]} drawing units, room for ${s.room[0]} x ${s.room[1]}), so the text itself is drawn small; the page's styles or the engine set it under the kit's size`;
  const axis = wide ? 'left to right on screen, which is x - y' : 'top to bottom on screen, which is x + y';
  return `: the canvas fits the box round the step's parts, names and notes, and that box is ${s.box[k]} drawing units`
    + ` ${wide ? 'wide' : 'tall'} where ${s.room[k]} keeps text at ${MIN_LABEL_PX} px. Its ${s.parts} parts spread ${hi - lo} grid units`
    + ` ${axis} (${lo} to ${hi}), about ${s.unit[k]} drawing units each: bring that spread to ${Math.max(0, hi - lo - cut)} or less`
    + ` (place a lesson-only part inside the spread the others already use), shorten the notes on the outermost parts, or`
    + ` leave out a part this step's story does not use`;
}

const COLOURS =`(() => { const c = (el) => el ? getComputedStyle(el).backgroundColor + '/' + getComputedStyle(el).color : '';
  return [c(document.body), c(document.querySelector('.sheet')), c(document.querySelector('#step-card'))].join(' | '); })()`;

async function main() {
  if (!browserPath || !existsSync(browserPath)) throw new Error('no browser at ' + browserPath);
  if (!pagePath || !existsSync(pagePath)) throw new Error('no built page at ' + pagePath);
  const url = pathToFileURL(resolve(pagePath)).href;
  chrome = spawn(browserPath, ['--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--disable-extensions', '--remote-debugging-port=0', '--user-data-dir=' + profile, 'about:blank'], { stdio: 'ignore' });
  let port = null;
  const portFile = join(profile, 'DevToolsActivePort');
  for (let i = 0; i < 300 && !port; i++) {
    if (existsSync(portFile)) port = readFileSync(portFile, 'utf8').split(/\r?\n/)[0].trim() || null;
    if (!port) await sleep(100);
  }
  if (!port) throw new Error('the browser did not open its debugging port');
  const targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
  const page = targets.find((t) => t.type === 'page');
  if (!page) throw new Error('the browser opened no page');
  ws = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = () => rej(new Error('cannot reach the browser')); });
  ws.onmessage = (ev) => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) {
      const p = pending.get(m.id); pending.delete(m.id);
      if (m.error) p.rej(new Error(p.method + ': ' + m.error.message)); else p.res(m.result);
    } else if (m.method) {
      for (const w of waiters.filter((x) => x.method === m.method)) { waiters.splice(waiters.indexOf(w), 1); w.res(m.params || {}); }
    }
  };
  await send('Page.enable');
  await send('Runtime.enable');

  // ---- every part reachable, motion reduced so the camera stands still (as the pictures are taken) ----
  await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'reduce' }] });
  await open(url + '#step-1', 1280, 720, false);
  const deskBad = await js(REACH);
  add('every part reachable at 1280x720', !deskBad.length, deskBad.length ? deskBad.slice(0, 6).join('; ') : 'every part of every step is inside the diagram frame');
  const sizes = await js(LABELS);
  const small = sizes.filter((s) => s.px < MIN_LABEL_PX);
  const least = sizes.reduce((a, s) => (!a || s.px < a.px ? s : a), null);
  add('labels readable at 1280x720', sizes.length && !small.length, !sizes.length ? 'no text found in the diagram'
    : small.length ? `text under ${MIN_LABEL_PX} px: ` + small.slice(0, 6).map((s) => `step ${s.step} "${s.text}" ${s.px} px`).join('; ')
      + '. Why, in step ' + small.reduce((a, s) => (s.px < a.px ? s : a)).step + smallTextWhy(small.reduce((a, s) => (s.px < a.px ? s : a)))
    : `smallest text ${least.px} px (step ${least.step}), at least ${MIN_LABEL_PX} px everywhere`);
  if (process.env.LABEL_SIZES) out.label_sizes = sizes;

  await open(url + '#step-1', 375, 812, true);
  const widths = await js(`({ inner: innerWidth, doc: document.documentElement.scrollWidth, body: document.body.scrollWidth })`);
  const noSide = widths.inner === 375 && widths.doc <= widths.inner + 1 && widths.body <= widths.inner + 1;
  add('no sideways scroll at 375 px', noSide, widths.inner !== 375 ? `the mobile viewport is ${widths.inner} px wide, not 375`
    : `page ${widths.doc} px and body ${widths.body} px wide in a ${widths.inner} px viewport`);
  const phoneBad = await js(REACH);
  add('every part reachable at 375 px', !phoneBad.length, phoneBad.length ? phoneBad.slice(0, 6).join('; ') : 'every part of every step can be scrolled to in the frame');

  // ---- the controls, with motion, at 1280x720 ----
  await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'no-preference' }] });
  await open(url + '#step-1', 1280, 720, false);
  const first = await step();
  if (!first) throw new Error('no "Step i of n" line (#rail-title) on the page');
  const n = first.n;
  if (n < 2) {
    add('next', true, 'one step only: nothing to move to');
    add('back', true, 'one step only: nothing to move to');
  } else {
    let why = await click('#next');
    const afterNext = await (sleep(500).then(step));
    add('next', !why && afterNext && afterNext.i === 2 && afterNext.card !== first.card,
      why || `step ${first.i} to step ${afterNext && afterNext.i}`);
    why = await click('#back');
    const afterBack = await (sleep(500).then(step));
    add('back', !why && afterBack && afterBack.i === 1 && afterBack.card === first.card,
      why || `step 2 to step ${afterBack && afterBack.i}`);
  }
  await js(`location.hash = '#step-${Math.min(2, n)}'`);
  await sleep(500);
  await js(`(() => { window.__lookAdded = 0; new MutationObserver((l) => { for (const r of l) window.__lookAdded += r.addedNodes.length; })
    .observe(document.querySelector('#scene'), { childList: true, subtree: true }); return true; })()`);
  // a lesson with no packets has nothing to replay, and the engine hides Replay on purpose (player.js)
  const noReplay = await js(`(() => { const b = document.querySelector('#replay'); return !!(b && b.hidden); })()`);
  let why = '';
  if (noReplay) {
    add('replay', true, 'no packets in this lesson: the engine hides Replay');
  } else {
    const beforeReplay = await step();
    why = await click('#replay');
    await sleep(600);
    const added = await js('window.__lookAdded');
    const afterReplay = await step();
    add('replay', !why && added > 0 && afterReplay.i === beforeReplay.i,
      why || (added > 0 ? `step ${afterReplay.i} drawn again (${added} parts re-entered)` : 'nothing in the diagram was drawn again'));
  }

  const colours = await js(COLOURS);
  why = await click('#theme');
  await sleep(400);
  const toggled = await js(COLOURS);
  add('theme toggle', !why && toggled !== colours, why || (toggled !== colours ? 'the page colours changed' : 'the page colours stayed the same'));
  if (!why) { await click('#theme'); await sleep(200); }

  // ---- Play all, last: from the step before the last it must walk on by itself and stop at the end ----
  if (n >= 2) {
    await js(`location.hash = '#step-${n - 1}'`);
    await sleep(500);
    why = await click('#auto');
    const pressed = await js(`(document.querySelector('#auto') || {}).getAttribute ? document.querySelector('#auto').getAttribute('aria-pressed') : null`);
    let end = null;
    if (!why) {
      // virtual time: the step dwell (6 to 25 s each) passes at once, timers fire in order
      const expired = waitEvent('Emulation.virtualTimeBudgetExpired', 30000);
      await send('Emulation.setVirtualTimePolicy', { policy: 'advance', budget: 65000 });
      await expired;
      end = await step();
      const stopped = await js(`document.querySelector('#auto').getAttribute('aria-pressed')`);
      add('play all', pressed === 'true' && end && end.i === n && stopped === 'false',
        `pressed: ${pressed}; walked to step ${end && end.i} of ${n}; stopped at the end: ${stopped === 'false'}`);
    } else {
      add('play all', false, why);
    }
  } else {
    add('play all', true, 'one step only');
  }
}

try {
  await main();
} catch (e) {
  out.error = String(e && e.message ? e.message : e);
} finally {
  clearTimeout(guard);
  await cleanup();
}
process.stdout.write(JSON.stringify(out) + '\n');
process.exit(0);
