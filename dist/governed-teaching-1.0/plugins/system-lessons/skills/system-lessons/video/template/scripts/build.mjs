#!/usr/bin/env node
/*
 * Writes index.html from the plan in assets/schedule.js: the diagram scene host, one <audio> per
 * narration scene and one per sound effect, all timed from the same plan the picture uses.
 * It refuses to write the file while any text overlaps (the lesson engine's own audit), and fails
 * when the project points at any http(s) address (scripts/check_offline.mjs): a render needs
 * nothing but the files in the project.
 * Re-run after changing the narration (scripts/make_voice.py), the lesson or assets/beats.js:
 *
 *     node scripts/build.mjs
 */
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { checkOffline } from './check_offline.mjs';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
// a lesson in the kit look also has the kit's drawings (engine/kit.js, between shapes and layout)
const SCRIPTS = [
  'assets/lesson/shapes.js',
  ...(existsSync(join(root, 'assets/lesson/kit.js')) ? ['assets/lesson/kit.js'] : []),
  'assets/lesson/layout.js',
  'assets/lesson/lesson.js',
  // the console output of the lesson's code steps (scripts/code_runs.py), when it has any
  ...(existsSync(join(root, 'assets/lesson/code-runs.js')) ? ['assets/lesson/code-runs.js'] : []),
  'assets/voice/timing.js',
  'assets/beats.js',
  'assets/schedule.js',
  'assets/film.js',
];

if (!existsSync(join(root, 'assets/voice/timing.js'))) {
  console.error('No narration yet: run "python scripts/make_voice.py" first (it writes assets/voice/timing.js).');
  process.exit(1);
}

// Load the page's scripts against a minimal window; none of them touches the DOM until the page builds.
const window = { matchMedia: () => ({ matches: false }) };
for (const f of SCRIPTS) {
  // a mistake in the lesson, the narration or beats.js stops here with its one-line message
  try { new Function('window', 'globalThis', 'document', readFileSync(join(root, f), 'utf8'))(window, window, {}); }
  catch (e) { console.error(`ERROR (${f}): ${e.message}`); process.exit(1); }
}
const PLAN = window.PLAN;
if (!PLAN) throw new Error('schedule.js did not produce a plan');

// Overlap audit: the lesson engine's own layout code, run on every step of the film.
const issues = window.Film.audit(PLAN, window.LESSON);
for (const i of issues) console.log(`${i.level === 'error' ? 'ERROR' : 'warning'} ${i.step ? 'step ' + i.step : 'layout'}: ${i.message}`);
const warned = issues.filter((i) => i.level !== 'error').length;
const overlapped = issues.filter((i) => i.level === 'error').length;   // only with --allow-overlaps
if (issues.some((i) => i.level === 'error') && !process.argv.includes('--allow-overlaps')) {
  console.error('Errors found (text that overlaps, or a part the frame cuts): fix each as its line says, in assets/beats.js or the lesson (--allow-overlaps builds anyway, for a draft).');
  process.exit(1);
}

const f3 = (n) => (Math.round(n * 1000) / 1000).toString();
const total = f3(PLAN.total);
// the kit look: the kit's tokens, drawings and fonts (kit.css, copied from the lesson) apply under html[data-art="kit"]
const kit = window.LESSON.theme === 'kit';
if (kit && !existsSync(join(root, 'assets/lesson/kit.css'))) {
  console.error('The lesson is in the kit look but assets/lesson/kit.css is missing: run new_video.py <lesson> <video> --refresh.');
  process.exit(1);
}
const voice = PLAN.scenes.filter((s) => s.voiceFile).map((s) =>
  `      <audio id="vo-${s.id}" class="clip" src="${s.voiceFile}" data-start="${f3(s.voiceStart)}" data-duration="${f3(s.voiceDur)}" data-track-index="2" data-volume="1"></audio>`);

// effect lengths from the files themselves (ffprobe), so each slot matches its sound
const probed = {};
const lengthOf = (file) => {
  if (probed[file] == null) {
    const r = spawnSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', join(root, file)], { encoding: 'utf8' });
    if (r.status !== 0) throw new Error('ffprobe failed for ' + file + ' (is FFmpeg on PATH?)');
    probed[file] = Math.floor(parseFloat(r.stdout) * 100) / 100;
  }
  return probed[file];
};

// effects share lane 3; one that overlaps the previous moves to lane 4
let laneEnd = { 3: -1, 4: -1 };
const missing = [...new Set(PLAN.sfx.map((x) => x.file).filter((f) => !existsSync(join(root, f))))];
if (missing.length) console.log(`warning: no sound for ${missing.join(', ')} (file not in the project); those effects are left out`);
const sfx = PLAN.sfx.filter((x) => !missing.includes(x.file)).map((x, i) => {
  const dur = lengthOf(x.file);
  const lane = x.at >= laneEnd[3] ? 3 : 4;
  laneEnd[lane] = x.at + dur;
  return `      <audio id="sfx-${String(i + 1).padStart(2, '0')}" class="clip" src="${x.file}" data-start="${f3(x.at)}" data-duration="${dur}" data-track-index="${lane}" data-volume="${x.volume}"></audio>`;
});

const html = `<!doctype html>
<!-- Generated by scripts/build.mjs from assets/schedule.js. Edit the lesson, beats or narration, then re-run it. -->
<html lang="en"${kit ? ' data-art="kit"' : ''}>
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <title>${String(window.LESSON.title).replace(/[<&]/g, '')}</title>
${kit ? '    <link rel="stylesheet" href="assets/lesson/kit.css" />\n' : ''}    <script src="assets/vendor/gsap.min.js"></script>
${SCRIPTS.map((s) => `    <script src="${s}"></script>`).join('\n')}
    <style>
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: ${kit ? '#f7f7f4' : '#e8edf1'}; }
      #root { position: relative; width: 100%; height: 100%; }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="${total}" data-width="1920" data-height="1080">
      <div id="diagram" data-composition-id="diagram" data-composition-src="compositions/diagram.html" data-start="0" data-duration="${total}" data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080"></div>

      <!-- narration, one clip per scene (scripts/make_voice.py) -->
${voice.join('\n')}

      <!-- sound effects on visible events -->
${sfx.join('\n')}
    </div>
    <script>
      window.__timelines = window.__timelines || {};
      // the root timeline runs the whole film: with no length of its own the HyperFrames runtime
      // keeps rebuilding a root around the film, and a check can then sample the film at time 0
      window.__timelines["main"] = gsap.timeline({ paused: true }).to({}, { duration: ${total} }, 0);
    </script>
  </body>
</html>
`;
writeFileSync(join(root, 'index.html'), html);
if (!checkOffline(root, { quiet: true })) process.exit(1);
// Film times: every scene, and with --times every cue, packet, note and shot in seconds
// (use them for `snapshot --at` and to see what a `cue` or `flow` time in beats.js resolves to).
const times = process.argv.includes('--times');
PLAN.steps.forEach((step, i) => {
  const s = step.scene;
  console.log(`  ${s.id} ${f3(s.start)}-${f3(s.end)}  ${step.title}`);
  if (!times) return;
  s.cues.forEach((c, k) => console.log(`      cue ${k}   ${f3(c.start)}-${f3(c.end)}  ${c.text}`));
  step.flows.forEach((f, k) => console.log(`      flow ${k}  ${f3(f.t0)}-${f3(f.t0 + (f.burst ? 0 : f.dur))}  ${f.burst ? 'burst on ' + f.burst : f.from + ' -> ' + f.to}${f.label ? '  "' + f.label + '"' : ''}`));
  step.notes.forEach((n) => console.log(`      note    ${f3(n.at)}-${f3(n.until)}  on ${n.node}: ${String(n.text).split('\n')[0]}`));
  if (step.key) console.log(`      key     ${f3(step.key.at)}  ${step.key.text}`);
  step.shots.forEach((x, k) => console.log(`      shot ${k + 1}  ${f3(x.at)}  ${x.focus.join(', ')}`));
  if (step.code) {
    // a code step: when each line lands, where the marked line goes, when each console row appears
    step.code.lineAt.forEach((t, k) => console.log(`      line ${k + 1}  ${f3(t)}  ${step.code.scene.lines[k].trim() ? step.code.scene.lines[k].trim() : '(blank: no mark here; still one code.lines time)'}`));
    step.code.marks.forEach((m) => console.log(`      mark    ${f3(m.at)}  ${m.line == null ? 'none' : 'line ' + m.line}`));
    step.code.conAt.forEach((t, k) => console.log(`      row ${k + 1}   ${f3(t)}`));
  }
  if (step.timeline) {
    // a timeline step: when each bar, event dot and history row lands, and the stop
    const c = step.timeline;
    c.barAt.forEach((t, k) => { if (t > s.start) console.log(`      bar ${k + 1}   ${f3(t)}  ${c.scene.bars[k].label}`); });
    c.dotAt.forEach((t, k) => { if (t > s.start) console.log(`      dot ${k + 1}   ${f3(t)}`); });
    c.rowAt.forEach((t, k) => { if (t > s.start) console.log(`      row ${k + 1}   ${f3(t)}  ${c.scene.history.rows[k].text}`); });
    if (c.stopAt != null && c.stopAt > s.start) console.log(`      stop    ${f3(c.stopAt)}`);
  }
  if (step.screen) {
    step.screen.rowAt.forEach((t, k) => { if (t > s.start) console.log(`      row ${k + 1}   ${f3(t)}`); });
    if (step.screen.tapAt != null) console.log(`      tap     ${f3(step.screen.tapAt)}`);
    if (step.screen.stateAt != null) console.log(`      state   ${f3(step.screen.stateAt)}  ${step.screen.scene.state}`);
  }
  if (step.transition && step.transition.zoom) console.log(`      zoom    ${f3(s.start)}  ${step.screen ? 'into' : 'out of'} ${step.transition.zoom}`);
});
// Advisories: a timing the film check (hf check) would flag, or a change before its cause, each with its fix
for (const a of PLAN.advice || []) console.log(`advisory ${a}`);
// Where the length comes from: the voice, and the picture before and after it in each scene (lead,
// tail and the last scene's tail; references/video.md, "Hitting a target length")
{
  const sc = PLAN.scenes, last = sc[sc.length - 1];
  const sum = (f) => sc.reduce((n, s, i) => n + f(s, i), 0);
  const voice = sum((s) => s.voiceDur), leads = sum((s) => s.voiceStart - s.start);
  const tails = sum((s, i) => (i < sc.length - 1 ? s.end - s.voiceStart - s.voiceDur : 0));
  const lastTail = last.end - last.voiceStart - last.voiceDur;
  console.log(`length: ${PLAN.total.toFixed(1)} s = voice ${voice.toFixed(1)} s + leads ${leads.toFixed(1)} s + tails ${tails.toFixed(1)} s + last tail ${lastTail.toFixed(1)} s (${sc.length} scenes)`);
}
console.log(`index.html: ${total} s, ${voice.length} voice clips, ${sfx.length} effects, ${overlapped ? `${overlapped} OVERLAP(S) ALLOWED` : 'no overlaps'}${warned ? `, ${warned} warning(s)` : ''}, no external addresses${voice.length ? '' : ' (silent: no voice)'}`);
