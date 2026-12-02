// "Beats follow the voice": play a built lesson page with its voice in headless Chrome or Edge and
// measure, for every beat of every step, when its change appears on screen against the audio clock.
// Called by look.py on a lesson whose steps have beats:
//
//   node beat_sync.mjs <browser executable> <built page .html>
//
// Prints one JSON object: {"voice": bool, "beats": [{"step", "beat", "sentence", "expected",
// "measured", "offset"}], "error": null}. Times are seconds on the step's sound: `expected` is the start
// of the beat's sentence (voice.json `sentences`, inlined in the page), `measured` is audio.currentTime
// in the first frame the beat's change is on screen, `offset` the difference (null: never landed).
// How a change is seen on screen (scene.js marks what a beat holds back): a part with data-beat="k"
// is shown (display is no longer none); a packet with data-beat="k" has its dot visible; a part whose
// status a beat holds (data-beat-status="k") has been drawn again in its new state (data-landed).
// The Voice is turned on with a real click, the first step with beats is started with a real click
// on Replay, and every later one by arriving at it (#step-N) straight after the step before it, as a
// learner who clicks Next twice would. Real time, never
// virtual time: the audio clock must run. The browser runs muted, with a temporary profile and no
// server; it is always stopped, and the profile removed, before this script exits.
import { spawn } from 'node:child_process';
import { existsSync, mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const [browserPath, pagePath] = process.argv.slice(2);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const out = { voice: false, beats: [], error: null };
const AFTER = 4;            // seconds to wait past a step's last expected beat before giving up on it

let chrome = null;
let ws = null;
const profile = mkdtempSync(join(tmpdir(), 'lesson-sync-'));

function stop() {
  try { if (ws) ws.close(); } catch (e) { /* closed */ }
  try { if (chrome && chrome.exitCode === null) chrome.kill(); } catch (e) { /* gone */ }
}
async function cleanup() {
  stop();
  for (let i = 0; i < 20; i++) {
    try { rmSync(profile, { recursive: true, force: true }); return; } catch (e) { await sleep(150); }
  }
}
const guard = setTimeout(async () => {
  out.error = 'the beat sync check timed out after 840 s';
  await cleanup();
  process.stdout.write(JSON.stringify(out) + '\n');
  process.exit(2);
}, 840000);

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
async function click(sel) {
  const at = await js(`(() => { const b = document.querySelector(${JSON.stringify(sel)}); if (!b) return { why: 'no ${sel} on the page' };
    b.scrollIntoView({ block: 'nearest', inline: 'nearest' });
    const r = b.getBoundingClientRect(); if (!r.width || !r.height) return { why: '${sel} is not shown' };
    const x = r.left + r.width / 2, y = r.top + r.height / 2, top = document.elementFromPoint(x, y);
    if (!top || !(top === b || b.contains(top))) return { why: '${sel} is covered' };
    return { x, y }; })()`);
  if (at.why) throw new Error(at.why);
  for (const type of ['mouseMoved', 'mousePressed', 'mouseReleased']) {
    await send('Input.dispatchMouseEvent', { type, x: at.x, y: at.y, button: 'left', clickCount: 1 });
  }
}

// In the page: every frame, for the step on screen, which beats are on screen; a beat that turns from
// not shown to shown is logged with the audio clock at that frame (the last such turn counts).
const WATCH = `(() => {
  window.__beatLog = {};
  const shown = (k) => {
    const svg = document.querySelector('#scene');
    const parts = [...svg.querySelectorAll('[data-beat="' + k + '"]')];
    const status = [...svg.querySelectorAll('[data-beat-status="' + k + '"]')];
    if (!parts.length && !status.length) return false;
    for (const g of parts) {
      if (g.style.display === 'none') return false;
      if (g.classList.contains('packet')) { const m = g.querySelector('.mover'); if (!m || !(+getComputedStyle(m).opacity > 0)) return false; }
    }
    return status.every((g) => g.hasAttribute('data-landed'));
  };
  let last = {}, lastStep = null;
  const frame = () => {
    const m = /Step (\\d+) of/.exec((document.querySelector('#rail-title') || {}).textContent || '');
    const step = m ? +m[1] : null;
    if (step !== lastStep) { last = {}; lastStep = step; }
    const beats = step ? (window.LESSON.steps[step - 1].beats || []) : [];
    const a = document.querySelector('#voice-audio');
    for (let k = 1; k <= beats.length; k++) {
      const on = shown(k);
      if (on && last[k] === false) (window.__beatLog[step] = window.__beatLog[step] || {})[k] = { t: a ? a.currentTime : null, paused: a ? a.paused : true };
      last[k] = on;
    }
    requestAnimationFrame(frame);
  };
  requestAnimationFrame(frame);
  return true;
})()`;

async function main() {
  if (!browserPath || !existsSync(browserPath)) throw new Error('no browser at ' + browserPath);
  if (!pagePath || !existsSync(pagePath)) throw new Error('no built page at ' + pagePath);
  const url = pathToFileURL(resolve(pagePath)).href;
  chrome = spawn(browserPath, ['--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
    '--disable-extensions', '--mute-audio', '--autoplay-policy=no-user-gesture-required',
    '--disable-background-timer-throttling', '--disable-renderer-backgrounding',
    '--remote-debugging-port=0', '--user-data-dir=' + profile, 'about:blank'], { stdio: 'ignore' });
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
  await send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 720, deviceScaleFactor: 1, mobile: false });
  await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'no-preference' }] });

  const info = await (async () => {
    const loaded = waitEvent('Page.loadEventFired', 20000);
    await send('Page.navigate', { url });
    await loaded;
    await sleep(800);
    return js(`({ beats: window.LESSON.steps.map((s) => (s.beats || []).map((b) => b.sentence)),
      voice: window.LESSON_VOICE && Array.isArray(window.LESSON_VOICE.steps) ? window.LESSON_VOICE.steps.map((v) => ({ step: v.step, sentences: v.sentences || null })) : null,
      button: !!document.querySelector('#voice') })`);
  })();
  const steps = info.beats.map((b, i) => ({ n: i + 1, sentences: b })).filter((s) => s.sentences.length);
  if (!info.voice || !info.button) { out.voice = false; return; }
  out.voice = true;
  const startOf = (n, sentence) => {
    const v = info.voice.find((x) => x.step === n);
    const row = v && v.sentences ? v.sentences.find((x) => x.part === 'body' && x.n === sentence) : null;
    return row ? row.start : null;
  };

  // the first step with beats, the Voice on (a real click), then Replay (a real click) starts it from its
  // opening picture with its sound from the start
  const first = steps[0];
  await js(`location.hash = '#step-${first.n}'`);
  await sleep(400);
  const pressed = await js(`document.querySelector('#voice').getAttribute('aria-pressed')`);
  if (pressed !== 'true') await click('#voice');
  await js(WATCH);
  await sleep(300);
  for (const s of steps) {
    const expected = s.sentences.map((x) => startOf(s.n, x));
    await js(`(delete (window.__beatLog || {})[${s.n}], true)`);
    if (s === first) await click('#replay');
    // arrive as a learner who moves on quickly does: through the step before, whose sound is cut off
    // before it starts (a cut-off play must not hand the next step's beats to reading pace)
    else await js(`(location.hash = '#step-${s.n - 1}', setTimeout(() => { location.hash = '#step-${s.n}'; }, 60), true)`);
    const limit = Date.now() + ((Math.max(0, ...expected.filter((x) => x != null)) + AFTER) * 1000);
    let log = {};
    while (Date.now() < limit) {
      await sleep(250);
      log = (await js(`(window.__beatLog || {})[${s.n}] || {}`)) || {};
      if (s.sentences.every((_, k) => log[k + 1])) break;
    }
    s.sentences.forEach((sentence, k) => {
      const hit = log[k + 1], want = expected[k];
      const measured = hit && hit.t != null ? +hit.t.toFixed(3) : null;
      out.beats.push({ step: s.n, beat: k + 1, sentence, expected: want, measured,
        offset: measured != null && want != null ? +(measured - want).toFixed(3) : null,
        ...(hit && hit.paused ? { note: 'the sound was not playing when the beat landed' } : {}) });
    });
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
