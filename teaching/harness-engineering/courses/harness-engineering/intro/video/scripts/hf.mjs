#!/usr/bin/env node
/*
 * Runs the HyperFrames CLI that is installed on this machine, offline, from the video folder:
 *
 *     node scripts/hf.mjs render -o renders/film.mp4 --quality delivery
 *     node scripts/hf.mjs check --json > check.json
 *     node scripts/hf.mjs snapshot --no-end --at 0,9.5,18
 *     node scripts/hf.mjs where          # which CLI and browser it would use, and stop
 *
 * What it does, so nothing is fetched at render time:
 *   1. runs scripts/check_offline.mjs: the project may not point at any http(s) address;
 *   2. starts the installed CLI with node (never npx, which asks the npm registry for a version);
 *   3. names the browser (a chrome-headless-shell already in the HyperFrames cache, or
 *      HYPERFRAMES_BROWSER_PATH), so the CLI never downloads one;
 *   4. turns off the update check, skills sync, auto install, optional installs and telemetry;
 *   5. sends every web request the CLI, its tools or the page could make through a guard on
 *      127.0.0.1 that refuses it and writes it to offline.log (page requests go through the CLI's
 *      capture proxy first, which refuses names that are not public itself; those are counted
 *      from its output). A run in which anything tried to reach the network fails, even if the
 *      video came out.
 *
 * The CLI is found in this order: HYPERFRAMES_CLI (its bin/hyperframes.mjs or package folder),
 * the global npm folder, the npx cache. Install it once from your package mirror with
 * `npm install -g hyperframes@<version>`; this script never installs anything.
 * The guard catches whatever honours a proxy setting (the CLI's Node code, Python, the page in
 * the browser). It is a tripwire and a record, not a firewall: on a machine that must never reach
 * the network, block it at the machine as well.
 */
import { spawn } from 'node:child_process';
import { appendFileSync, existsSync, readdirSync, readFileSync, statSync } from 'node:fs';
import { createServer } from 'node:http';
import { homedir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { checkOffline } from './check_offline.mjs';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const LOG = join(ROOT, 'offline.log');
const MIN_CLI = [0, 9, 80];
const NEEDS_BROWSER = new Set(['render', 'check', 'snapshot', 'preview', 'inspect', 'layout', 'validate', 'frames', 'contact-sheet']);

const parseVersion = (v) => String(v).split(/[-+]/)[0].split('.').map(Number);
const newer = (a, b) => { for (let i = 0; i < 3; i++) if ((a[i] || 0) !== (b[i] || 0)) return (a[i] || 0) > (b[i] || 0); return false; };
const subdirs = (dir) => { try { return readdirSync(dir).map((n) => join(dir, n)).filter((p) => statSync(p).isDirectory()); } catch { return []; } };

function cliCandidates() {
  const out = [];
  if (process.env.HYPERFRAMES_CLI) {
    const p = resolve(process.env.HYPERFRAMES_CLI);
    out.push(p.endsWith('.mjs') ? join(dirname(p), '..') : p);
  }
  const prefix = process.platform === 'win32' ? join(process.env.APPDATA || join(homedir(), 'AppData/Roaming'), 'npm') : join(dirname(process.execPath), '..', 'lib');
  out.push(join(prefix, 'node_modules', 'hyperframes'));
  const npmCache = process.env.npm_config_cache || (process.platform === 'win32' ? join(process.env.LOCALAPPDATA || join(homedir(), 'AppData/Local'), 'npm-cache') : join(homedir(), '.npm'));
  for (const d of subdirs(join(npmCache, '_npx'))) out.push(join(d, 'node_modules', 'hyperframes'));
  return out;
}

function findCli() {
  let best = null;
  for (const dir of cliCandidates()) {
    const bin = join(dir, 'bin', 'hyperframes.mjs');
    if (!existsSync(bin)) continue;
    let version;
    try { version = JSON.parse(readFileSync(join(dir, 'package.json'), 'utf8')).version; } catch { continue; }
    const v = parseVersion(version);
    if (newer(MIN_CLI, v)) continue;
    // HYPERFRAMES_CLI wins when it is usable; otherwise the newest install
    if (process.env.HYPERFRAMES_CLI && dir === cliCandidates()[0]) return { bin, version };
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

async function main() {
  const args = process.argv.slice(2);
  const cmd = args[0];
  if (!cmd) { console.log(readFileSync(fileURLToPath(import.meta.url), 'utf8').split('*/')[0]); return 2; }
  if (cmd !== 'where' && !checkOffline(ROOT, { quiet: true })) return 1;

  const cli = findCli();
  if (!cli) {
    console.error('No HyperFrames CLI installed on this machine (looked at HYPERFRAMES_CLI, the global npm folder and the npx cache).');
    console.error('Install it once from your package mirror (npm install -g hyperframes@<version>) or set HYPERFRAMES_CLI. Nothing was downloaded.');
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

main().then((c) => { process.exitCode = c; }, (e) => { console.error(e); process.exitCode = 1; });
