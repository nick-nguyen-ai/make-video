#!/usr/bin/env node
/*
 * Runs the HyperFrames CLI that is installed on this machine, offline, from the video folder:
 *
 *     node scripts/hf.mjs render -o renders/film.mp4 --quality delivery
 *     node scripts/hf.mjs check --json > check.json
 *     node scripts/hf.mjs snapshot --no-end --at 0,9.5,18
 *     node scripts/hf.mjs where          # which CLI and browser it would use, and stop
 *     node scripts/hf.mjs pin            # once per machine: keep the CLI found in the npx cache
 *
 * What it does, so nothing is fetched at render time:
 *   1. runs scripts/check_offline.mjs: the project may not point at any http(s) address;
 *   2. starts the installed CLI with node (never npx, which asks the npm registry for a version);
 *   3. names the browser (a chrome-headless-shell already in the HyperFrames cache, or
 *      HYPERFRAMES_BROWSER_PATH), so the CLI never downloads one;
 *   4. turns off the update check, skills sync, auto install, optional installs and telemetry;
 *   5. after a render, sets the film's loudness: the voice is levelled scene by scene before the
 *      CLI mixes in the effects, so the mix can land off target (more effects, a changed voice
 *      level in narration.json). Two ffmpeg passes (measure, then
 *      loudnorm with the measured values, the picture copied untouched) bring it to LOUDNESS
 *      LUFS integrated with a true peak under PEAK dB, and the result is measured and printed;
 *   6. sends every web request the CLI, its tools or the page could make through a guard on
 *      127.0.0.1 that refuses it and writes it to offline.log (page requests go through the CLI's
 *      capture proxy first, which refuses names that are not public itself; those are counted
 *      from its output). A run in which anything tried to reach the network fails, even if the
 *      video came out.
 *
 * The CLI is, in this order: the copy named by HYPERFRAMES_CLI (its bin/hyperframes.mjs or package
 * folder); the machine's pinned copy, named in the pin file PIN_FILE (below; `pin` writes it); a
 * global install (`npm install -g hyperframes@<version>` from your package mirror). A copy that is
 * only in the npx cache is not used on its own: npm may delete it at any time. `pin` keeps it, with
 * no download: it copies that npx folder to PIN_HOME/hyperframes-<version> (one copy per machine,
 * outside every video folder) and writes its bin/hyperframes.mjs to the pin file, so every shell and
 * every video folder finds it. doctor.py says the same. This script never installs anything.
 * The guard catches whatever honours a proxy setting (the CLI's Node code, Python, the page in
 * the browser). It is a tripwire and a record, not a firewall: on a machine that must never reach
 * the network, block it at the machine as well.
 */
import { spawn, spawnSync } from 'node:child_process';
import { appendFileSync, cpSync, existsSync, mkdirSync, readdirSync, readFileSync, renameSync, statSync, unlinkSync, writeFileSync } from 'node:fs';
import { createServer } from 'node:http';
import { homedir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { checkOffline } from './check_offline.mjs';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const LOG = join(ROOT, 'offline.log');
const MIN_CLI = [0, 9, 80];
// the film's sound: integrated loudness and true-peak ceiling (references/video.md, "Render and measure")
const LOUDNESS = -15, PEAK = -1.5, LRA = 11;
const NEEDS_BROWSER = new Set(['render', 'check', 'snapshot', 'preview', 'inspect', 'layout', 'validate', 'frames', 'contact-sheet']);

const parseVersion = (v) => String(v).split(/[-+]/)[0].split('.').map(Number);
const newer = (a, b) => { for (let i = 0; i < 3; i++) if ((a[i] || 0) !== (b[i] || 0)) return (a[i] || 0) > (b[i] || 0); return false; };
// the machine's pinned CLI: one folder per user, outside every video folder (doctor.py reads the same file)
const PIN_HOME = process.platform === 'win32'
  ? join(process.env.LOCALAPPDATA || join(homedir(), 'AppData/Local'), 'system-lessons')
  : join(process.env.XDG_DATA_HOME || join(homedir(), '.local/share'), 'system-lessons');
const PIN_FILE = join(PIN_HOME, 'hf-cli.txt');
const pinned = () => { try { return readFileSync(PIN_FILE, 'utf8').replace(/^\uFEFF/, '').trim() || null; } catch { return null; } };
const subdirs = (dir) => { try { return readdirSync(dir).map((n) => join(dir, n)).filter((p) => statSync(p).isDirectory()); } catch { return []; } };

function cliCandidates() {
  const out = [];
  if (process.env.HYPERFRAMES_CLI) {
    const p = resolve(process.env.HYPERFRAMES_CLI);
    out.push(p.endsWith('.mjs') ? join(dirname(p), '..') : p);
  }
  const pin = pinned();
  if (pin) out.push(pin.endsWith('.mjs') ? join(dirname(resolve(pin)), '..') : resolve(pin));
  const prefix = process.platform === 'win32' ? join(process.env.APPDATA || join(homedir(), 'AppData/Roaming'), 'npm') : join(dirname(process.execPath), '..', 'lib');
  out.push(join(prefix, 'node_modules', 'hyperframes'));
  return out;
}
// copies in the npx cache: never used on their own, only named so they can be pinned
function npxCopies() {
  const npmCache = process.env.npm_config_cache || (process.platform === 'win32' ? join(process.env.LOCALAPPDATA || join(homedir(), 'AppData/Local'), 'npm-cache') : join(homedir(), '.npm'));
  return subdirs(join(npmCache, '_npx')).map((d) => join(d, 'node_modules', 'hyperframes'));
}

function findCli(dirs = cliCandidates(), first = !!(process.env.HYPERFRAMES_CLI || pinned())) {
  let best = null;
  for (const dir of dirs) {
    const bin = join(dir, 'bin', 'hyperframes.mjs');
    if (!existsSync(bin)) continue;
    let version;
    try { version = JSON.parse(readFileSync(join(dir, 'package.json'), 'utf8')).version; } catch { continue; }
    const v = parseVersion(version);
    if (newer(MIN_CLI, v)) continue;
    // HYPERFRAMES_CLI, then the pin file, wins when it is usable; otherwise the newest install
    if (first && dir === dirs[0]) return { bin, version };
    if (!best || newer(v, best.v)) best = { bin, version, v };
  }
  return best;
}

function findBrowser() {
  for (const key of ['HYPERFRAMES_BROWSER_PATH', 'PRODUCER_HEADLESS_SHELL_PATH', 'PUPPETEER_EXECUTABLE_PATH']) {
    if (process.env[key]) return existsSync(process.env[key]) ? process.env[key] : null;
  }
  const exe = process.platform === 'win32' ? 'chrome-headless-shell.exe' : 'chrome-headless-shell';
  let best = null;
  for (const build of subdirs(join(homedir(), '.cache', 'hyperframes', 'chrome', 'chrome-headless-shell'))) {
    for (const inner of subdirs(build)) {
      const path = join(inner, exe);
      const v = parseVersion((build.match(/(\d+\.\d+\.\d+(?:\.\d+)?)$/) || [])[1] || '0');
      if (existsSync(path) && (!best || newer(v, best.v))) best = { path, v };
    }
  }
  return best && best.path;
}

// Refuses every request it is asked to forward and keeps a list of them.
function startGuard() {
  const seen = [];
  const note = (what) => { seen.push(what); appendFileSync(LOG, `  refused ${what}\n`); };
  const server = createServer((req, res) => { note(`${req.method} ${req.url}`); res.writeHead(403); res.end('offline'); });
  server.on('connect', (req, socket) => { note(`CONNECT ${req.url}`); socket.end('HTTP/1.1 403 Forbidden\r\n\r\n'); });
  return new Promise((ok) => server.listen(0, '127.0.0.1', () => ok({ server, seen, note, url: `http://127.0.0.1:${server.address().port}` })));
}

// Keeps the CLI found in the npx cache: its whole npx folder (the CLI and what it needs) copied to
// PIN_HOME/hyperframes-<version>, and that copy named in PIN_FILE. A local copy, nothing downloaded.
function pin() {
  const cached = findCli(npxCopies(), false);
  if (!cached) {
    const have = findCli();
    console.error(have ? `Nothing to pin: the npx cache has no HyperFrames CLI. This script already uses ${have.bin} (${have.version}).`
      : 'Nothing to pin: the npx cache has no HyperFrames CLI. Install it once from your package mirror (npm install -g hyperframes@<version>). Nothing was downloaded.');
    return have ? 0 : 1;
  }
  const from = resolve(dirname(cached.bin), '..', '..', '..');
  const to = join(PIN_HOME, 'hyperframes-' + cached.version);
  const bin = join(to, 'node_modules', 'hyperframes', 'bin', 'hyperframes.mjs');
  if (!existsSync(bin)) { mkdirSync(PIN_HOME, { recursive: true }); cpSync(from, to, { recursive: true }); }
  writeFileSync(PIN_FILE, bin + '\n');
  console.log(`pinned: the HyperFrames CLI ${cached.version} at ${bin}\n        named in ${PIN_FILE}; every video folder and shell on this machine uses it.`);
  return 0;
}

async function main() {
  const args = process.argv.slice(2);
  const cmd = args[0];
  if (!cmd) { console.log(readFileSync(fileURLToPath(import.meta.url), 'utf8').split('*/')[0]); return 2; }
  if (cmd === 'pin') return pin();
  if (cmd !== 'where' && !checkOffline(ROOT, { quiet: true })) return 1;

  const cli = findCli();
  if (!cli) {
    const cached = findCli(npxCopies(), false);
    if (cached) {
      console.error(`The HyperFrames CLI ${cached.version} is only in the npx cache (${cached.bin}), which npm may clean at any time, so it is not used on its own.`);
      console.error(`Keep it, once per machine and with no download: node scripts/hf.mjs pin   (copies it to ${join(PIN_HOME, 'hyperframes-' + cached.version)} and names it in ${PIN_FILE}).`);
      return 1;
    }
    console.error(`No HyperFrames CLI on this machine (looked at HYPERFRAMES_CLI, ${PIN_FILE}, the global npm folder and the npx cache).`);
    console.error('Install it once from your package mirror (npm install -g hyperframes@<version>), or set HYPERFRAMES_CLI to a pinned copy\'s bin/hyperframes.mjs. Nothing was downloaded.');
    return 1;
  }
  const browser = findBrowser();
  if (cmd === 'where') {
    console.log(`CLI:     ${cli.bin} (${cli.version})\nbrowser: ${browser || 'none found: set HYPERFRAMES_BROWSER_PATH'}`);
    return 0;
  }
  if (!browser && NEEDS_BROWSER.has(cmd)) {
    console.error('No browser for frame capture: the HyperFrames cache has no chrome-headless-shell and HYPERFRAMES_BROWSER_PATH is not set.');
    console.error('The CLI would download one, so this stops here. Point HYPERFRAMES_BROWSER_PATH at an installed Chrome or chrome-headless-shell.');
    return 1;
  }

  const guard = await startGuard();
  appendFileSync(LOG, `${new Date().toISOString()} hf ${args.join(' ')}  (cli ${cli.version}${browser ? ', browser ' + browser : ''}, guard ${guard.url})\n`);
  const env = {
    ...process.env,
    HYPERFRAMES_NO_UPDATE_CHECK: '1', HYPERFRAMES_SKIP_SKILLS: '1', HYPERFRAMES_NO_AUTO_INSTALL: '1',
    HYPERFRAMES_NO_OPTIONAL_INSTALL: '1', HYPERFRAMES_NO_TELEMETRY: '1', DO_NOT_TRACK: '1',
    // every web request through the guard: Node's own fetch and http, Python, ffmpeg
    NODE_USE_ENV_PROXY: '1', HTTPS_PROXY: guard.url, HTTP_PROXY: guard.url, https_proxy: guard.url, http_proxy: guard.url,
    NO_PROXY: 'localhost,127.0.0.1,::1', no_proxy: 'localhost,127.0.0.1,::1',
    // and the page in the browser: the CLI's capture proxy, chained to the guard
    PRODUCER_RESTRICT_PAGE_NETWORK: 'true', HYPERFRAMES_CAPTURE_PROXY: guard.url,
  };
  if (browser) env.HYPERFRAMES_BROWSER_PATH = browser;
  delete env.HYPERFRAMES_PLUGIN_CWD;

  const code = await new Promise((done) => {
    const child = spawn(process.execPath, [cli.bin, ...args], { cwd: ROOT, env, stdio: ['inherit', 'pipe', 'pipe'], windowsHide: true });
    // passed through as it is; the CLI's capture proxy refuses some page requests itself (names that
    // are not public), and says so in its output: those count as attempts too
    for (const [from, to] of [[child.stdout, process.stdout], [child.stderr, process.stderr]]) {
      let rest = '';
      from.on('data', (chunk) => {
        to.write(chunk);
        const lines = (rest + chunk.toString('utf8')).split('\n');
        rest = lines.pop();
        for (const l of lines) if (l.includes('[CaptureProxy:REFUSED]')) guard.note(`page request ${l.trim()}`);
      });
    }
    child.on('close', (c) => done(c ?? 1));
    child.on('error', (e) => { console.error(e.message); done(1); });
  });
  guard.server.close();
  const n = guard.seen.length;
  appendFileSync(LOG, `  ${n} network request(s); exit ${code}\n`);
  if (n) {
    console.error(`\noffline: ${n} request(s) tried to reach the network and were refused (listed in offline.log):`);
    for (const s of guard.seen.slice(0, 12)) console.error('  ' + s);
    return code || 3;
  }
  console.error('offline: no network requests');
  return code;
}

/*
 * The film's loudness, set on the rendered file: loudnorm's first pass measures it, the second
 * applies those measurements (linear: one gain for the whole film, so nothing pumps), the picture is
 * copied as it is. Offline and repeatable: the same file always gets the same gain. A file without
 * sound, or a silent one, is left as it is. Returns a line for the log.
 */
const ffmpeg = (args) => spawnSync('ffmpeg', ['-hide_banner', '-nostdin', ...args], { encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
function measure(file) {
  const r = ffmpeg(['-i', file, '-af', 'ebur128=peak=true', '-f', 'null', '-']);
  const tail = (r.stderr || '').split('Summary:').pop();
  const num = (re) => { const m = tail.match(re); return m ? parseFloat(m[1]) : null; };
  return { i: num(/I:\s+(-?[\d.]+) LUFS/), peak: num(/Peak:\s+(-?[\d.]+) dBFS/) };
}
function setLoudness(file) {
  const probe = spawnSync('ffprobe', ['-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=index', '-of', 'csv=p=0', file], { encoding: 'utf8' });
  if (probe.status !== 0) return `loudness: not set (ffprobe could not read ${file}; is FFmpeg on PATH?)`;
  if (!probe.stdout.trim()) return 'loudness: not set (the film has no sound)';
  const target = `I=${LOUDNESS}:TP=${PEAK}:LRA=${LRA}`;
  const first = ffmpeg(['-i', file, '-af', `loudnorm=${target}:print_format=json`, '-f', 'null', '-']);
  const json = (first.stderr || '').match(/\{[^{}]*"input_i"[^{}]*\}/);
  if (first.status !== 0 || !json) return 'loudness: not set (ffmpeg could not measure it)';
  const m = JSON.parse(json[0]);
  if (!Number.isFinite(parseFloat(m.input_i))) return 'loudness: not set (the film is silent)';
  const tmp = file.replace(/(\.[^.\\/]+)?$/, (ext) => '.loudness' + ext);
  const second = ffmpeg(['-y', '-i', file, '-map', '0', '-c:v', 'copy', '-af',
    `loudnorm=${target}:measured_I=${m.input_i}:measured_TP=${m.input_tp}:measured_LRA=${m.input_lra}:measured_thresh=${m.input_thresh}:offset=${m.target_offset}:linear=true`,
    '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', tmp]);
  if (second.status !== 0 || !existsSync(tmp)) {
    if (existsSync(tmp)) unlinkSync(tmp);
    return `loudness: not set (ffmpeg failed: ${(second.stderr || '').trim().split('\n').pop()})`;
  }
  renameSync(tmp, file);
  const after = measure(file);
  const ok = after.i != null && Math.abs(after.i - LOUDNESS) <= 1 && after.peak != null && after.peak <= -1;
  return `loudness: ${after.i} LUFS integrated, true peak ${after.peak} dB (target ${LOUDNESS} LUFS, peak under -1 dB; the mix was ${parseFloat(m.input_i)} LUFS)`
    + (ok ? '' : ' - OUT OF TARGET: check the voice level and the effects');
}
function renderOutput(args) {
  const k = args.findIndex((a) => a === '-o' || a === '--output');
  if (k >= 0 && args[k + 1]) return resolve(ROOT, args[k + 1]);
  const eq = args.find((a) => a.startsWith('--output='));
  return eq ? resolve(ROOT, eq.slice(9)) : null;
}

main().then((c) => {
  // a render that came out offline: set its loudness and print it (render.log keeps the line)
  const args = process.argv.slice(2), out = args[0] === 'render' && !c ? renderOutput(args) : null;
  if (out && existsSync(out)) console.log(setLoudness(out));
  else if (args[0] === 'render' && !c) console.log('loudness: not set (name the output with -o so it can be found)');
  process.exitCode = c;
}, (e) => { console.error(e); process.exitCode = 1; });
