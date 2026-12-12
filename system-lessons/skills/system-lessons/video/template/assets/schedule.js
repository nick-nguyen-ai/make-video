/*
 * The film's clock. Turns the narration timing (window.VO), the lesson (window.LESSON) and the
 * choreography (window.BEATS) into absolute times for everything: scenes, node entrances, notes,
 * packets, status changes and sound effects. The composition animates from this plan, and
 * scripts/build.mjs writes the <audio> clips in index.html from the same plan, so picture and
 * sound can never drift apart.
 */
(function (root) {
  'use strict';

  const LEAD = 0.55, FIRST_LEAD = 0.9;   // picture before the voice starts
  const TAIL = 0.75, LAST_TAIL = 3.2;    // picture after the voice ends
  const NOTE_DEFAULT_CUE = 1;
  const GAP = 0.14;                      // the lesson's default gap between packets (s)

  const r3 = (n) => Math.round(n * 1000) / 1000;

  function scenes(VO, BEATS) {
    let t = 0;
    const ids = Object.keys(VO).sort();   // s01, s02, ... one per lesson step
    return ids.map((id, i) => {
      const v = VO[id];
      if (!v) throw new Error('no narration for ' + id);
      const b = (BEATS && BEATS[i]) || {};
      const lead = b.lead != null ? b.lead : i === 0 ? FIRST_LEAD : LEAD;
      const tail = b.tail != null ? b.tail : i === ids.length - 1 ? LAST_TAIL : TAIL;
      const start = t;
      const voiceStart = start + lead;
      const dur = lead + v.duration + tail;
      t += dur;
      return {
        id, index: i, start: r3(start), end: r3(start + dur), dur: r3(dur), voiceStart: r3(voiceStart),
        voiceFile: v.file, voiceDur: v.duration,
        cues: v.cues.map((c) => ({ text: c.text, start: r3(voiceStart + c.start), end: r3(voiceStart + c.end) })),
      };
    });
  }

  /*
   * A time inside a scene, in seconds:
   *   { cue, d, edge }   phrase `cue` (-1 = scene start); edge start | end | mid | frac (with f)
   *   { flow, d, edge }  packet `flow` of this step; edge start | end (arrival; a burst's own time)
   */
  function at(scene, spec, fallbackCue, flows) {
    if (typeof spec === 'number') spec = { cue: spec };
    spec = spec || { cue: fallbackCue || 0 };
    let t;
    if (spec.flow != null) {
      const f = flows && flows[spec.flow];
      if (!f) throw new Error(`${scene.id}: no packet ${spec.flow}`);
      t = spec.edge === 'end' && !f.burst ? f.t0 + f.dur : f.t0;
    } else {
      const cue = spec.cue == null ? fallbackCue || 0 : spec.cue;
      if (cue < 0) t = scene.start;
      else {
        const c = scene.cues[Math.min(cue, scene.cues.length - 1)];
        const edge = spec.edge || 'start';
        t = edge === 'end' ? c.end : edge === 'mid' ? (c.start + c.end) / 2 : edge === 'frac' ? c.start + (c.end - c.start) * spec.f : c.start;
      }
    }
    return r3(Math.max(scene.start, Math.min(scene.end, t + (spec.d || 0))));
  }

  // Re-time a step's packets with the film's durations, using the lesson's own seq() rules
  // (`with` starts beside the previous packet, `wait` replaces the default gap). Seconds.
  function retime(items, b) {
    let cursor = 0, prevStart = 0;
    return items.map((it, k) => {
      const label = b.noLabels || (b.labelOff || []).includes(k) ? null : it.label;
      const dur = (b.dur && b.dur[k] != null ? b.dur[k] * 1000 : it.dur) / 1000;
      const start = it.with ? prevStart : cursor + (it.wait != null ? it.wait / 1000 : GAP);
      cursor = Math.max(cursor, start + dur + (it.kind === 'error' || it.kind === 'dead' ? 0.45 : 0));
      prevStart = start;
      return Object.assign({}, it, { label, rel: start, dur });
    });
  }

  /*
   * The lesson's own beats (lesson.js `beats`, the page's timeline: "Beats" in
   * references/lesson-format.md). The film plays them as the page does with the voice on: what a
   * beat holds back lands when the voice starts its sentence. Body sentence n is narration phrase
   * n - 1, so a step with beats must be narrated sentence by sentence, word for word (checked
   * here). What is held comes from the engine's own Lessons.beatHold and Lessons.bodySentences
   * (assets/lesson/shapes.js), never a second copy of those rules. Returns null without beats.
   */
  const words = (t) => String(t).replace(/`/g, '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
  function lessonBeats(step, s, b) {
    const beats = step.beats || [];
    if (!beats.length) return null;
    const NS = root.Lessons;
    if (!NS || !NS.beatHold || !NS.bodySentences) throw new Error(`${s.id}: the step has beats, and the lesson engine (assets/lesson/shapes.js) has no beatHold: run new_video.py --refresh`);
    const said = NS.bodySentences(step.body);
    if (said.length !== s.cues.length || said.some((x, k) => words(x) !== words(s.cues[k].text))) {
      throw new Error(`${s.id}: the step has beats, so narration.json must say its ${said.length} body sentence(s) word for word, one phrase each (it has ${s.cues.length} phrase(s))`);
    }
    for (const key of ['enter', 'status', 'statusBase', 'also', 'flows']) {
      if (b[key] != null) throw new Error(`${s.id}: the step has beats, which time it; remove "${key}" from its beats.js entry`);
    }
    const times = beats.map((x) => {
      if (!(x.sentence >= 1 && x.sentence <= said.length)) throw new Error(`${s.id}: a beat names sentence ${x.sentence}; the card has ${said.length}`);
      return at(s, { cue: x.sentence - 1 });
    });
    // when the k-th beat lands, everything it held is shown: a thing's time is the beat that holds it
    const held = (kind, id) => {
      for (let k = 0; k < beats.length; k++) if (NS.beatHold(beats, k)[kind].has(id) && !NS.beatHold(beats, k + 1)[kind].has(id)) return times[k];
      return null;
    };
    return { beats, held, opening: NS.beatHold(beats, 0) };
  }

  /*
   * A code step (lesson step.scene, kind 'code'): the editor and console in place of the diagram.
   * Its beats.js entry may time the code: `code: { lines: [time], mark: [{ at: time, line }],
   * console: [time] }`. A time given wins; without one:
   *   - a line the previous code step showed (same file, same line, same place) is there at the start;
   *   - the first new line lands with the editor, and the other new lines are spread over the voice,
   *     from its first phrase to the console (or the voice's end), one after another (a blank line
   *     lands with the line after it), so the editor fills as the voice speaks;
   *     a `lines` list has one time per line, blank lines too (null keeps that line's default);
   *   - a mark never sits on a blank line;
   *   - the step's `mark` shows once its line is there (a `mark` move at cue -1 replaces it), and
   *     moves (line: null hides it) at each `mark` time;
   *   - the console's rows appear one after another over the last phrase (from the middle of the
   *     only one), the first as it starts; a row without a time after one with a time follows it
   *     CONSOLE_GAP s later.
   */
  const CONSOLE_GAP = 0.35;
  // a default spread: n times from a, evenly, the last one (b - a) / n before b
  const spread = (a, b, n) => Array.from({ length: n }, (_, k) => r3(a + (k * Math.max(0, b - a)) / Math.max(1, n)));
  // where the last phrase starts (the middle of the only phrase): a console prints, a tap lands
  const lastPhrase = (s) => (s.cues.length > 1 ? s.cues[s.cues.length - 1].start : r3((s.cues[0].start + s.cues[0].end) / 2));
  // what a scene step's beats.js entry takes: its own timing field (named as its kind) and these
  const SCENE_BEATS = ['title', 'keyText', 'key', 'lead', 'tail', 'sfx'];
  function codePlan(step, s, b, before) {
    const NS = root.Lessons, scene = step.scene, c = b.code || {};
    for (const k of Object.keys(c)) if (!['lines', 'mark', 'console'].includes(k)) throw new Error(`${s.id}: beats code: unknown field "${k}" (lines, mark, console)`);
    const rows = NS && NS.codeConsole ? NS.codeConsole(scene).rows : null;
    const conStart = lastPhrase(s);
    // the default: lines the previous code step showed stay; the new ones fill in as the voice speaks
    const same = before && before.kind === 'code' && before.file === scene.file ? before.lines : [];
    const fresh = scene.lines.map((l, k) => !(same[k] === l));
    const spoken = fresh.map((f, k) => (f && scene.lines[k].trim() !== '' ? k : -1)).filter((k) => k >= 0);
    // an editor that keeps no line opens with its first line, never empty
    if (!fresh.includes(false)) spoken.shift();
    const later = spread(s.cues[0].start, rows ? conStart : s.cues[s.cues.length - 1].end, spoken.length);
    const auto = scene.lines.map(() => s.start);
    spoken.forEach((k, j) => { auto[k] = later[j]; });
    for (let k = scene.lines.length - 1, next = null; k >= 0; k--) {   // a blank new line lands with the line after it
      if (fresh[k] && scene.lines[k].trim() === '') auto[k] = next != null ? next : k ? auto[k - 1] : s.start;
      else next = auto[k];
    }
    // code.lines has one time per line of the code, blank lines too (null keeps a line's default)
    if (c.lines && c.lines.length !== scene.lines.length) throw new Error(`${s.id}: beats code.lines has ${c.lines.length} time(s) for ${scene.lines.length} lines; give one per line of the code, blank lines too (null keeps a line's default; build.mjs --times lists the lines)`);
    const lineAt = scene.lines.map((_, k) => (c.lines && c.lines[k] != null ? at(s, c.lines[k]) : auto[k]));
    const moves = (c.mark || []).map((m) => {
      if (m.line != null && !(Number.isInteger(m.line) && m.line >= 1 && m.line <= scene.lines.length)) throw new Error(`${s.id}: beats code mark line ${m.line} is not a line of the code (1 to ${scene.lines.length})`);
      if (m.line != null && scene.lines[m.line - 1].trim() === '') throw new Error(`${s.id}: beats code mark line ${m.line} is a blank line; mark a line with code on it (build.mjs --times lists the lines)`);
      return { at: at(s, m.at), line: m.line == null ? null : m.line };
    }).sort((x, y) => x.at - y.at);
    // a move at the scene start (cue -1) replaces the step's own mark, which shows once its line is there
    let marks = moves;
    if (!(moves.length && moves[0].at <= s.start)) {
      const own = scene.mark || null, shown = own ? lineAt[own - 1] : s.start;
      marks = (shown > s.start ? [{ at: s.start, line: null }, { at: shown, line: own }] : [{ at: s.start, line: own }])
        .concat(moves).sort((x, y) => x.at - y.at);
    }
    const conAuto = spread(conStart, s.cues[s.cues.length - 1].end, (rows || []).length);
    let t = null, timed = false;
    const conAt = (rows || []).map((_, k) => {
      if (c.console && c.console[k] != null) { t = at(s, c.console[k]); timed = true; }
      else t = timed ? r3(Math.min(s.end, t + CONSOLE_GAP)) : conAuto[k];
      return t;
    });
    return { scene, transition: step.transition || 'fade', lineAt, marks, conAt };
  }

  /*
   * A timeline step: its beats.js entry may time the parts, `timeline: { bars: [time], dots:
   * [time], rows: [time], stop: time }`, one time a bar, event dot or history row, in the lesson's
   * order. A part without a time is there when the scene starts. The history's newest row is
   * marked: the mark moves to each row as it lands.
   */
  function timelinePlan(step, s, b) {
    const scene = step.scene, c = b.timeline || {};
    for (const k of Object.keys(c)) if (!['bars', 'dots', 'rows', 'stop'].includes(k)) throw new Error(`${s.id}: beats timeline: unknown field "${k}" (bars, dots, rows, stop)`);
    const when = (list, k) => (list && list[k] != null ? at(s, list[k]) : s.start);
    return {
      scene,
      barAt: (scene.bars || []).map((_, k) => when(c.bars, k)),
      dotAt: (scene.dots || []).map((_, k) => when(c.dots, k)),
      rowAt: ((scene.history || {}).rows || []).map((_, k) => when(c.rows, k)),
      stopAt: scene.stop ? (c.stop != null ? at(s, c.stop) : s.start) : null,
    };
  }

  /*
   * A screen step: its beats.js entry may time the rows, the tap and the state, `screen: { rows:
   * [time], tap: time, state: time }`. A time given wins. Without one, the rows, then the tap, then a
   * done or error state land one after another over the voice, from its first phrase (after a zoom
   * into the screen has ended) to the start of the last phrase (the middle of the only one), where
   * the last of them lands. A loading state (a spinner) is there from the start.
   */
  const ZOOM_IN = 1.4;   // film.js ZOOM: the screen is at its own size only after the zoom into it
  function screenPlan(step, s, b) {
    const scene = step.scene, c = b.screen || {};
    for (const k of Object.keys(c)) if (!['rows', 'tap', 'state'].includes(k)) throw new Error(`${s.id}: beats screen: unknown field "${k}" (rows, tap, state)`);
    if (c.rows != null && !(Array.isArray(c.rows) && c.rows.length <= (scene.rows || 0))) throw new Error(`${s.id}: beats screen: rows is a list of times, one a row of the screen's ${scene.rows || 0}`);
    if (c.tap != null && !scene.tap) throw new Error(`${s.id}: beats screen: tap times the tap, and the lesson's screen has none (tap: true)`);
    if (c.state != null && !scene.state) throw new Error(`${s.id}: beats screen: state times the state, and the lesson's screen has none`);
    const n = scene.rows || 0, lands = scene.state === 'done' || scene.state === 'error';
    const zoomed = step.transition && typeof step.transition === 'object' && step.transition.zoom;
    const a = Math.max(s.cues[0].start, zoomed ? r3(s.start + ZOOM_IN) : s.start);
    const count = n + (scene.tap ? 1 : 0) + (lands ? 1 : 0);
    const b1 = Math.max(a, lastPhrase(s));
    const auto = count > 1 ? Array.from({ length: count }, (_, k) => r3(a + (k * (b1 - a)) / (count - 1))) : [r3(a)];
    return {
      scene,
      rowAt: Array.from({ length: n }, (_, k) => (c.rows && c.rows[k] != null ? at(s, c.rows[k]) : auto[k])),
      tapAt: scene.tap ? (c.tap != null ? at(s, c.tap) : auto[n]) : null,
      stateAt: scene.state ? (c.state != null ? at(s, c.state) : lands ? auto[count - 1] : s.start) : null,
    };
  }

  // A scene step's plan: what its beats.js entry may hold, then the timing of its kind.
  function scenePlan(step, s, b, before) {
    const kind = step.scene.kind, own = SCENE_BEATS.concat([kind]);
    for (const k of Object.keys(b)) if (!own.includes(k)) throw new Error(`${s.id}: a ${kind} step shows its ${kind} in place of the diagram; its beats.js entry takes ${own.join(', ')} (remove "${k}")`);
    return {
      code: kind === 'code' ? codePlan(step, s, b, before) : null,
      timeline: kind === 'timeline' ? timelinePlan(step, s, b) : null,
      screen: kind === 'screen' ? screenPlan(step, s, b) : null,
    };
  }

  /*
   * The key line. Its default time is the start of the last phrase; in the flat view it is moved
   * earlier, when the scene is long enough, so the line is on screen for its read time (0.5 s +
   * 0.3 s a word) before the scene ends. keyAdvice says when the line is on screen for less than
   * the film check's floor (three quarters of that, at least 2 s for the film's last line; 0.4 s
   * for two words or fewer), and what to change.
   */
  const READ = (n) => 0.5 + 0.3 * n;
  const readWords = (t) => (String(t).match(/[\p{L}\p{M}\p{N}%$]+(?:['\u2019][\p{L}\p{M}\p{N}]+)*/gu) || []).length;
  const KEY_OUT = 0.3;   // film.js: the title and key line leave this long before the scene ends
  function keyTime(s, given, text, flat, last) {
    if (given != null) return given;
    const t = s.cues[s.cues.length - 1].start;
    if (!flat) return t;
    const end = last ? s.end : s.end - KEY_OUT;
    return r3(Math.max(s.start + 0.5, Math.min(t, end - READ(readWords(text)) - 0.1)));
  }
  function keyAdvice(step, last, total) {
    if (!step.key) return null;
    const s = step.scene, n = readWords(step.key.text);
    const end = last ? total : s.end - KEY_OUT;
    const shown = end - step.key.at - 0.1;
    const floor = Math.max(n <= 2 ? 0.4 : 0.75 * READ(n), last ? 2 : 0);
    if (shown >= floor - 1 / 30) return null;
    const more = Math.ceil((floor - shown) * 10 + 0.5) / 10;
    return `step ${step.index + 1}: the key line "${step.key.text}" (${n} words) is on screen ${shown.toFixed(2)} s, under the ${floor.toFixed(2)} s it needs: `
      + `set "tail: ${r3(s.end - s.voiceStart - s.voiceDur + more)}" in its beats.js entry (${more.toFixed(1)} s more), show it earlier with "key", or shorten it with "keyText"`;
  }

  /*
   * Where nothing on screen changes for longer than STILL s inside a step (the film check's
   * dead_stretch; the last END_CARD s of the film are its end card, where stillness is fine). Each
   * change counts for as long as it moves. One sentence with the fix, or null.
   */
  const STILL = 3, END_CARD = 3;
  function stillAdvice(step, last, total) {
    const s = step.scene, moves = [];
    const add = (t, d) => { if (t != null) moves.push([t, t + d]); };
    add(s.start, Math.max(1.2, 0.25 + 0.067 * String(step.title).split(' ').length));   // title, camera, fade
    if (!last) add(s.end - 0.3, 0.3);
    if (step.key) add(step.key.at, 0.2);
    let how;
    if (step.code) {
      step.code.lineAt.forEach((t) => add(t, 0.25)); step.code.marks.forEach((m) => add(m.at, 0.35)); step.code.conAt.forEach((t) => add(t, 0.15));
      how = 'time a line, a mark move or a console row onto a phrase in its beats.js entry (code.lines, code.mark, code.console)';
    } else if (step.timeline) {
      const c = step.timeline;
      [...c.barAt, ...c.dotAt, ...c.rowAt, c.stopAt].forEach((t) => add(t, 0.35));
      how = 'time a bar, dot, row or the stop onto a phrase (timeline.bars, dots, rows, stop)';
    } else if (step.screen) {
      const c = step.screen;
      if (c.scene.state === 'loading') add(s.start, s.dur);   // the spinner turns all step
      [...c.rowAt, c.tapAt, c.stateAt].forEach((t) => add(t, 0.45));
      how = 'time a row, the tap or the state onto a phrase (screen.rows, tap, state)';
    } else {
      Object.values(step.enter).forEach((t) => add(t, 0.85));
      step.flows.forEach((f) => add(f.t0, f.dur + (f.kind === 'error' || f.kind === 'dead' || f.burst ? 0.8 : 0)));
      step.notes.forEach((n) => { add(n.at, 0.35); (n.lineAt || []).forEach((t) => add(t, 0.2)); if (n.until < s.end) add(n.until - 0.3, 0.25); });
      step.status.forEach((x) => add(x.at, 0.45));
      step.shots.forEach((x) => add(x.at, 1.1));
      how = 'move a note, packet or status change onto a later phrase (notes[k].at or lines, flows, also), or add a shot';
    }
    const end = Math.min(s.end, last ? total - END_CARD : s.end);
    moves.sort((a, b) => a[0] - b[0]);
    let reach = s.start, worst = null;
    for (const [a, b] of moves.concat([[end, end]])) {
      if (a > end) break;
      if (a - reach > STILL && (!worst || a - reach > worst[1] - worst[0])) worst = [reach, a];
      reach = Math.max(reach, b);
    }
    return worst ? `step ${step.index + 1}: nothing on screen changes from ${worst[0].toFixed(2)} s to ${worst[1].toFixed(2)} s (${(worst[1] - worst[0]).toFixed(1)} s; the film check flags over ${STILL} s): ${how}` : null;
  }

  function plan(VO, LESSON, BEATS) {
    const sc = scenes(VO, BEATS);
    const steps = LESSON.steps;
    if (steps.length !== sc.length || BEATS.length !== sc.length) throw new Error(`the lesson has ${steps.length} steps, narration.json ${sc.length} scenes and beats.js ${BEATS.length} entries; they must match`);

    const nodeEnter = {};          // node id -> time it first lands (each step's `enter` has every landing)
    const visible = new Set();
    const out = { total: sc[sc.length - 1].end, scenes: sc, nodeEnter, steps: [], sfx: [], advice: [] };
    const flat = LESSON.view === 'flat';
    const sfx = (file, t, volume) => out.sfx.push({ file, at: r3(t), volume });

    steps.forEach((step, i) => {
      const s = sc[i];
      const b = BEATS[i] || {};
      if (step.scene) {
        // a scene step (code, timeline, screen): the diagram stays as it was, out of sight; nothing
        // of it changes. sceneKind marks the step as one that is not the diagram.
        out.steps.push(Object.assign({
          index: i, scene: s, title: b.title || step.title, enter: {},
          key: step.key ? { text: b.keyText || step.key.text, at: keyTime(s, b.key != null ? at(s, b.key, s.cues.length - 1) : null, b.keyText || step.key.text, flat, i === sc.length - 1) } : null,
          visible: [...visible], focus: [], status: [{ at: s.start, map: {} }], notes: [], flows: [], camera: null, shots: [],
          sceneKind: step.scene.kind, transition: step.transition || 'fade',
        }, scenePlan(step, s, b, i ? steps[i - 1].scene : null)));
        for (const x of b.sfx || []) sfx(x.file, at(s, x.at), x.volume == null ? 0.45 : x.volume);
        return;
      }
      const lb = lessonBeats(step, s, b);

      // nodes entering this step (a node the lesson removes and adds again enters again); with
      // beats, a node a beat reveals lands with it and the others are there when the step starts
      const enter = {};
      (step.add || []).forEach((id, k) => {
        const spec = b.enter && b.enter[id];
        const t = lb ? (lb.held('nodes', id) ?? s.start)
          : spec === 'start' ? 0 : at(s, spec, 0) + (spec ? 0 : k * 0.12);
        enter[id] = t;
        if (!(id in nodeEnter)) nodeEnter[id] = t;
        visible.add(id);
        if (t > 0) sfx('assets/sfx/pop.mp3', t + 0.12, 0.32);
      });
      (step.remove || []).forEach((id) => visible.delete(id));

      // packets: groups of the step's flows, each group starting at its time, keeping the spacing inside it
      const timed = retime(step.flows || [], b);
      const groups = (b.flows || [{ from: 0, at: { cue: 0, d: 0.3 } }]).slice().sort((a, c) => a.from - c.from);
      const flows = [];
      timed.forEach((f, k) => {
        let g = groups[0];
        for (const x of groups) if (x.from <= k) g = x;
        // a packet a beat sends travels when its beat lands
        const sent = lb && lb.held('flows', k);
        const t = sent != null ? sent : at(s, g.at, 0, flows) + (f.rel - timed[g.from].rel);
        flows.push(Object.assign({}, f, { key: s.id + '-f' + k, t0: r3(t), dur: r3(f.dur) }));
      });
      const when = (spec, fallbackCue) => at(s, spec, fallbackCue, flows);

      // status: the step's map lands on its time; extra changes follow. With beats, the step opens
      // without the statuses its beats hold, and each lands with its beat (focus, state).
      let status;
      if (lb) {
        const full = Object.assign({}, step.status || {});
        const open = Object.assign({}, full);
        for (const id of lb.opening.status) delete open[id];
        status = [{ at: s.start, map: open }];
        const landings = [...lb.opening.status].map((id) => ({ id, t: lb.held('status', id) })).sort((x, y) => x.t - y.t);
        for (const x of landings) status.push({ at: x.t, map: Object.assign({}, status[status.length - 1].map, { [x.id]: full[x.id] }) });
      } else {
        status = [{ at: when(b.status, 0), map: Object.assign({}, b.statusBase || step.status || {}) }];
        for (const x of b.also || []) status.push({ at: when(x), map: Object.assign({}, status[status.length - 1].map, x.status || {}) });
        // the default time puts a tick or a cross on the first phrase, which can be before the packet
        // that causes it: say so, with the time that fixes it (the default itself stays, so films
        // already made do not change)
        if (b.status == null) {
          for (const [id, st] of Object.entries(status[0].map)) {
            if (st !== 'ok' && st !== 'error') continue;
            let k = flows.findIndex((f) => f.to === id), edge = 'end';
            if (k < 0) { k = flows.findIndex((f) => f.from === id); edge = 'start'; }
            if (k < 0) continue;
            const f = flows[k], cause = edge === 'end' ? f.t0 + f.dur : f.t0;
            if (cause > status[0].at + 0.35) out.advice.push(`step ${i + 1}: "${id}" shows ${st} at ${status[0].at.toFixed(2)} s, before packet ${k} (${f.from} -> ${f.to}) ${edge === 'end' ? 'arrives' : 'leaves'} at ${cause.toFixed(2)} s: `
              + `add "status: { flow: ${k}, edge: '${edge}' }" to its beats.js entry (with also: [...] for a part that should change earlier)`);
          }
        }
      }

      // notes: the lesson's plus the film's own, each on a time, optionally line by line. With
      // beats, a note a beat holds lands with it, a note on a part a beat reveals lands with the
      // part, and the others are there when the step starts.
      const notes = (step.notes || []).concat(b.addNotes || []).map((n, k) => {
        const nb = (b.notes && b.notes[k]) || {};
        let noteAt = when(nb.at, NOTE_DEFAULT_CUE);
        if (lb && k < (step.notes || []).length) {
          if (nb.at != null) throw new Error(`${s.id}: the step has beats, which time its notes; remove notes[${k}].at from its beats.js entry`);
          noteAt = Math.max(lb.held('notes', k) ?? s.start, lb.held('nodes', n.node) ?? s.start);
        }
        return Object.assign({}, n, nb.override || {}, {
          key: s.id + '-n' + k,
          at: noteAt,
          lineAt: nb.lines ? nb.lines.map((l) => when(l)) : null,
          until: nb.until ? when(nb.until) : s.end,
        });
      });

      for (const f of flows) {
        if (f.kind === 'error' || (f.burst && f.kind === 'error')) {
          const hit = f.burst ? f.t0 : f.t0 + f.dur;
          if (!out.sfx.some((x) => x.file.includes('error') && Math.abs(x.at - hit) < 3)) sfx('assets/sfx/error.mp3', hit, 0.5);
        }
      }
      for (const x of b.sfx || []) sfx(x.file, when(x.at), x.volume == null ? 0.45 : x.volume);

      // what the camera frames: the parts this step is about
      const focus = new Set(step.add || []);
      for (const f of flows) { if (f.from) { focus.add(f.from); focus.add(f.to); } if (f.burst) focus.add(f.burst); }
      for (const n of notes) focus.add(n.node);
      for (const st of status) for (const id in st.map) if (st.map[id] !== 'dim') focus.add(id);
      for (const id of b.focus || []) focus.add(id);

      out.steps.push({
        index: i, scene: s, title: b.title || step.title, enter,
        key: step.key ? { text: b.keyText || step.key.text, at: keyTime(s, b.key != null ? when(b.key, s.cues.length - 1) : null, b.keyText || step.key.text, flat, i === sc.length - 1) } : null,
        visible: [...visible], focus: b.camera === 'full' ? [...visible] : [...focus].filter((id) => visible.has(id)), status, notes, flows,
        camera: b.camera || null,
        shots: (b.shots || []).map((x) => ({ at: when(x.at), focus: x.focus, notes: x.notes !== false })),
        sceneKind: null, code: null, timeline: null, screen: null, transition: step.transition || 'fade',
      });
    });
    out.sfx.sort((a, c) => a.at - c.at);
    out.steps.forEach((step, i) => {
      for (const m of [keyAdvice(step, i === out.steps.length - 1, out.total), stillAdvice(step, i === out.steps.length - 1, out.total)]) if (m) out.advice.push(m);
    });
    return out;
  }

  root.FilmSchedule = { scenes, plan, at };
  if (root.VO && root.LESSON && root.BEATS) root.PLAN = plan(root.VO, root.LESSON, root.BEATS);
})(typeof window !== 'undefined' ? window : globalThis);
