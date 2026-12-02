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

  function plan(VO, LESSON, BEATS) {
    const sc = scenes(VO, BEATS);
    const steps = LESSON.steps;
    if (steps.length !== sc.length || BEATS.length !== sc.length) throw new Error(`the lesson has ${steps.length} steps, narration.json ${sc.length} scenes and beats.js ${BEATS.length} entries; they must match`);

    const nodeEnter = {};          // node id -> time it first lands (each step's `enter` has every landing)
    const visible = new Set();
    const out = { total: sc[sc.length - 1].end, scenes: sc, nodeEnter, steps: [], sfx: [] };
    const sfx = (file, t, volume) => out.sfx.push({ file, at: r3(t), volume });

    steps.forEach((step, i) => {
      const s = sc[i];
      const b = BEATS[i] || {};

      // nodes entering this step (a node the lesson removes and adds again enters again)
      const enter = {};
      (step.add || []).forEach((id, k) => {
        const spec = b.enter && b.enter[id];
        const t = spec === 'start' ? 0 : at(s, spec, 0) + (spec ? 0 : k * 0.12);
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
        const t = at(s, g.at, 0, flows) + (f.rel - timed[g.from].rel);
        flows.push(Object.assign({}, f, { key: s.id + '-f' + k, t0: r3(t), dur: r3(f.dur) }));
      });
      const when = (spec, fallbackCue) => at(s, spec, fallbackCue, flows);

      // status: the step's map lands on its time; extra changes follow
      const status = [{ at: when(b.status, 0), map: Object.assign({}, b.statusBase || step.status || {}) }];
      for (const x of b.also || []) status.push({ at: when(x), map: Object.assign({}, status[status.length - 1].map, x.status || {}) });

      // notes: the lesson's plus the film's own, each on a time, optionally line by line
      const notes = (step.notes || []).concat(b.addNotes || []).map((n, k) => {
        const nb = (b.notes && b.notes[k]) || {};
        return Object.assign({}, n, nb.override || {}, {
          key: s.id + '-n' + k,
          at: when(nb.at, NOTE_DEFAULT_CUE),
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
        key: step.key ? { text: b.keyText || step.key.text, at: when(b.key, s.cues.length - 1) } : null,
        visible: [...visible], focus: b.camera === 'full' ? [...visible] : [...focus].filter((id) => visible.has(id)), status, notes, flows,
        camera: b.camera || null,
        shots: (b.shots || []).map((x) => ({ at: when(x.at), focus: x.focus, notes: x.notes !== false })),
      });
    });
    out.sfx.sort((a, c) => a.at - c.at);
    return out;
  }

  root.FilmSchedule = { scenes, plan, at };
  if (root.VO && root.LESSON && root.BEATS) root.PLAN = plan(root.VO, root.LESSON, root.BEATS);
})(typeof window !== 'undefined' ? window : globalThis);
