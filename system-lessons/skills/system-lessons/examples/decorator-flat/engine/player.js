/*
 * Lesson player: step card, step rail, metrics (a strip above the diagram, or a table beside
 * it), the code panel, keyboard and #step-N links, and the optional voice (window.LESSON_VOICE).
 * Reads window.LESSON (see lesson.js) and drives Lessons.Scene.
 * How steps accumulate is in shapes.js (foldStates).
 */
(function () {
  'use strict';
  const NS = window.Lessons;
  const lesson = window.LESSON;
  const $ = (sel) => document.querySelector(sel);

  const states = NS.foldStates(lesson.steps);
  const total = lesson.steps.length;
  let current = -1;

  /* ---------- static parts ---------- */

  // the look: 'paper' (monospaced, ink outlines), 'coral' (sans, coral accent) or 'player'
  // (course steps left, diagram centre, explanation right; yellow and black). The player look is a
  // skin laid over coral's rules, so it sets both attributes.
  const root = document.documentElement;
  // 'kit' is the player page with the design-system kit's drawings, colours and fonts (kit.css)
  const skinned = lesson.theme === 'player' || lesson.theme === 'kit';
  const kitArt = lesson.theme === 'kit';
  root.dataset.look = lesson.theme === 'coral' || skinned ? 'coral' : 'paper';
  if (skinned) root.dataset.skin = 'player';
  if (lesson.theme === 'player') root.dataset.theme = 'light';   // the player look has one theme: light
  if (kitArt) root.dataset.art = 'kit';
  if (kitArt && lesson.view === 'flat') root.dataset.view = 'flat';   // the kit drawn face-on (kit.css, shapes.js)
  const esc = (t) => String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

  document.title = lesson.title;
  $('#eyebrow').textContent = lesson.eyebrow || '';
  $('#title').textContent = lesson.title;
  $('#summary').textContent = lesson.summary || '';
  const facts = [];
  if (lesson.minutes) facts.push(lesson.minutes + ' min');
  if (lesson.level) facts.push(lesson.level);
  facts.push(total + ' steps');
  $('#facts').innerHTML = facts.map((f) => `<span class="fact">${f}</span>`).join('');

  const legend = lesson.legend || [
    { kind: 'req', label: 'request' },
    { kind: 'res', label: 'response' },
    { kind: 'event', label: 'event' },
    { kind: 'error', label: 'failure' },
  ].concat(lesson.steps.some((s) => (s.flows || []).some((f) => f.kind === 'batch')) ? [{ kind: 'batch', label: 'batch' }] : []);
  $('#legend').hidden = !lesson.legend && !lesson.steps.some((s) => (s.flows || []).length);
  // a legend may name packets by their kit ids (request, response, failure), as seq() items may
  const KIND = { request: 'req', response: 'res', failure: 'error' };
  $('#legend').innerHTML = legend.map((l) => Object.assign({}, l, { kind: KIND[l.kind] || l.kind })).map((l) => `<span class="legend-item"><i class="swatch kind-${l.kind}${l.kind === 'event' || l.kind === 'dead' ? ' sq' : ''}"></i>${l.label}</span>`).join('');

  // metrics: chips above the diagram, or with `table` the rows of a table beside it
  const metricDefs = lesson.metrics || [];
  const table = lesson.table && metricDefs.length ? lesson.table : null;
  const metricsEl = table ? $('#table-rows') : $('#metrics');
  $('#metrics').hidden = !!table || metricDefs.length === 0;
  $('#table').hidden = !table;
  if (table) {
    $('#table-title').textContent = table.title || 'Numbers';
    metricsEl.innerHTML = metricDefs
      .map((m) => `<div class="row" data-id="${m.id}"><dt><span>${m.label}</span>${m.sub ? `<small>${m.sub}</small>` : ''}</dt><dd><b>-</b>${m.unit ? `<small>${m.unit}</small>` : ''}</dd></div>`)
      .join('');
  } else {
    metricsEl.innerHTML = metricDefs
      .map((m) => `<div class="metric" data-id="${m.id}"><span class="metric-label">${m.label}</span><span class="metric-value"><b>-</b><small>${m.unit || ''}</small></span></div>`)
      .join('');
  }
  // the table's footnote carries forward until a step replaces it
  const tableNotes = [];
  lesson.steps.forEach((s, i) => tableNotes.push(s.tableNote != null ? s.tableNote : i ? tableNotes[i - 1] : (table && table.note) || ''));

  // the code panel: every line numbered; a step lights the lines it is about
  const code = lesson.code && (lesson.code.lines || []).length ? lesson.code : null;
  $('#code').hidden = !code;
  if (code) {
    $('#code-title').textContent = code.title || 'Code';
    const words = (code.keywords || ['for each', 'for', 'while', 'repeat', 'if', 'else', 'return', 'function']).map((w) => w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'));
    const kw = new RegExp('\\b(' + words.join('|') + ')\\b', 'g');
    $('#code-lines').innerHTML = code.lines.map((line, i) => {
      const indent = /^ */.exec(line)[0].length, cut = line.indexOf('//');
      const src = cut < 0 ? line.slice(indent) : line.slice(indent, cut), note = cut < 0 ? '' : line.slice(cut);
      const html = esc(src).replace(kw, '<span class="kw">$1</span>') + (note ? `<span class="cm">${esc(note)}</span>` : '');
      return `<span class="code-line${/^\S.*:\s*$/.test(line) ? ' head' : ''}" data-line="${i + 1}"><i>${i + 1}</i><span style="padding-left:${indent}ch">${html || ' '}</span></span>`;
    }).join('');
  }

  // packets: with none in the whole lesson, replay, pause and the legend have nothing to do.
  // "Play all" stays: it walks the steps, with or without packets.
  // Beats (a step's changes timed to its sentences) count as motion too: Pause holds them and
  // Replay plays them again.
  const moving = lesson.steps.some((s) => (s.flows || []).length || (s.beats || []).length);
  $('#replay').hidden = !moving;
  $('#pause').hidden = !moving;
  document.querySelector('.keys-motion').hidden = !moving;

  const rail = $('#rail-steps');
  rail.innerHTML = lesson.steps
    .map((s, i) => `<li><button type="button" class="rail-step" data-step="${i}" aria-label="Step ${i + 1}: ${s.title.replace(/"/g, '&quot;')}"><span class="rail-dot">${i + 1}</span><span class="rail-label">${s.short || s.title}</span></button></li>`)
    .join('');
  $('#rail-inner').style.setProperty('--n', total);
  rail.addEventListener('click', (e) => {
    const b = e.target.closest('[data-step]');
    // the step already on screen: show its whole picture at once (every beat lands)
    if (b && +b.dataset.step === current) landAll();
    else if (b) go(+b.dataset.step);
  });

  const learn = lesson.learn || [];
  $('#learn').hidden = learn.length === 0;
  $('#learn-list').innerHTML = learn
    .map((l, i) => `<li><button type="button" class="learn-item" data-learn="${i}" data-step="${l.step - 1}"><span class="tick" aria-hidden="true"></span><span>${l.text}</span></button></li>`)
    .join('');
  $('#learn-list').addEventListener('click', (e) => {
    const b = e.target.closest('[data-step]');
    if (b) go(+b.dataset.step);
  });

  const scene = new NS.Scene($('#scene'), lesson);

  /* ---------- per step ---------- */

  function go(i, opts = {}) {
    i = Math.max(0, Math.min(total - 1, i));
    if (!opts.auto) stopAuto();   // any move the reader makes takes the wheel back
    if (i === current && !opts.force) return;
    const first = current < 0;
    const prev = first ? null : states[current];
    // jumping more than one step: treat everything as already on screen except this step's additions
    const from = prev && Math.abs(i - current) === 1 ? prev : i > 0 ? states[i - 1] : null;
    current = i;
    const s = lesson.steps[i];
    const st = states[i];

    fillCard(i);
    // The first render is static so the page reads complete even where animations never run (thumbnails, hidden tabs).
    const card = $('#step-card');
    card.classList.remove('swap');
    if (!first) {
      void card.offsetWidth;
      card.classList.add('swap');
    }

    $('#back').disabled = i === 0;
    const next = $('#next-label');
    next.textContent = i === total - 1 ? 'Start over' : 'Next: ' + (lesson.steps[i + 1].short || lesson.steps[i + 1].title);

    rail.querySelectorAll('.rail-step').forEach((b, j) => {
      b.classList.toggle('done', j < i);
      b.classList.toggle('current', j === i);
      if (j === i) b.setAttribute('aria-current', 'step');
      else b.removeAttribute('aria-current');
    });
    $('#rail-title').textContent = `Step ${i + 1} of ${total}`;
    $('#rail-inner').style.setProperty('--p', total > 1 ? i / (total - 1) : 1);

    document.querySelectorAll('.learn-item').forEach((b) => b.classList.toggle('checked', i >= +b.dataset.step));

    if (code) {
      const lit = new Set(s.code || []);
      const pre = $('#code-lines');
      pre.classList.toggle('lit', lit.size > 0);
      pre.querySelectorAll('.code-line').forEach((row) => row.classList.toggle('on', lit.has(+row.dataset.line)));
      scrollCode();
    }
    if (table) {
      const rows = [].concat(s.row || []);
      metricsEl.querySelectorAll('.row').forEach((row) => row.classList.toggle('on', rows.includes(row.dataset.id)));
      const note = $('#table-note');
      note.textContent = tableNotes[i];
      note.hidden = !tableNotes[i];
    }

    keepLitInView(first);

    for (const m of metricDefs) {
      const box = metricsEl.querySelector(`[data-id="${m.id}"]`);
      const v = st.metrics[m.id];
      const b = box.querySelector('b');
      const text = v == null ? '-' : String(v);
      const prevText = b.textContent;
      b.textContent = text;
      box.classList.toggle('empty', v == null);
      box.classList.toggle('changed', v != null && (i === 0 || states[i - 1].metrics[m.id] !== v));
      if (!first && prevText !== text && v != null) {
        box.classList.remove('flash');
        void box.offsetWidth;
        box.classList.add('flash');
      }
    }

    // A step with beats starts from its opening picture (none landed); opts.beat (a #step-N-beat-K
    // link) shows it after K beats and holds it there. Reduced motion shows the whole step at once.
    const beats = s.beats || [];
    const landed = opts.beat != null ? opts.beat : reduced() ? beats.length : 0;
    // a scene step (s.scene: code, a timeline, a screen) shows it in place of the diagram
    scene.show(st, first ? null : from, { beats, landed, before: i > 0 ? states[i - 1] : null, scene: s.scene, transition: s.transition, run: NS.codeRun(lesson.steps, i) });
    startBeats(i, landed, opts.beat != null);
    speak(i);
    setPlaying(true);
    try { history.replaceState(null, '', '#step-' + (i + 1) + (opts.beat != null && beats.length ? '-beat-' + landed : '')); } catch (e) { /* sandboxed frames may refuse */ }
  }

  // In the player layout the panels under the step card scroll in a box of their own (.side-more).
  // Each step scrolls it, as little as it takes, so the facts rows the step lights are in view, and
  // the lit code lines too when both fit. The page itself never scrolls (no scrollIntoView), and
  // where the box does not scroll (phones: the page holds everything) nothing moves.
  function keepLitInView(instant) {
    const box = $('.side-more');
    if (!box || box.scrollHeight <= box.clientHeight + 1 || getComputedStyle(box).overflowY === 'visible') return;
    const rows = [...document.querySelectorAll('#table-rows .row.on')];
    if (!rows.length) return;
    const top0 = box.getBoundingClientRect().top - box.scrollTop;
    const span = (els) => els.reduce((s, e) => { const r = e.getBoundingClientRect(); return [Math.min(s[0], r.top - top0), Math.max(s[1], r.bottom - top0)]; }, [Infinity, -Infinity]);
    const lines = [...document.querySelectorAll('#code-lines .code-line.on')];
    let [a, b] = span(rows.concat(lines.length ? [$('#code-lines')] : []));
    if (b - a > box.clientHeight - 16) [a, b] = span(rows);
    let to = box.scrollTop;
    if (b + 8 > to + box.clientHeight) to = b + 8 - box.clientHeight;
    if (a - 8 < to) to = Math.max(0, a - 8);
    if (Math.abs(to - box.scrollTop) > 0.5) box.scrollTo({ top: to, behavior: instant || reduced() ? 'auto' : 'smooth' });
  }
  const reduced = () => !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);

  // Keep the lit code lines in view inside the code panel (never scrolls the page). Run again once
  // the fonts are in (fitCard): the lines' heights change then, and the panel would sit off by a line.
  function scrollCode() {
    const pre = code && $('#code-lines');
    if (!pre) return;
    const firstOn = pre.querySelector('.code-line.on');
    pre.scrollTop = firstOn ? Math.max(0, firstOn.getBoundingClientRect().top - pre.getBoundingClientRect().top + pre.scrollTop - 8) : 0;
  }

  // The words of one step in the step card.
  function fillCard(i) {
    const s = lesson.steps[i];
    $('#step-count').textContent = `Step ${i + 1} / ${total}`;
    const tag = $('#step-tag');
    tag.textContent = s.tag || '';
    tag.hidden = !s.tag;
    tag.className = 'chapter tone-' + (s.tone || toneFor(s.tag));
    $('#step-title').textContent = s.title;
    $('#step-body').innerHTML = s.body || '';
    const key = $('#step-key');
    key.hidden = !s.key;
    if (s.key) {
      $('#step-key-label').textContent = s.key.label || 'Key idea';
      $('#step-key-text').innerHTML = s.key.text;
    }
    const changes = changesFor(i);
    $('#step-changes').hidden = changes.length === 0;
    $('#step-changes-list').innerHTML = changes.map((c) => `<li class="${c.sign === '+' ? 'plus' : c.sign === '-' ? 'minus' : ''}"><i aria-hidden="true">${c.sign || ''}</i><span>${c.text}</span></li>`).join('');
  }

  // The card is as tall as its longest step, so Back and Next stay where they are from step to step.
  function fitCard() {
    const card = $('#step-card');
    card.style.minHeight = '';
    let tallest = 0;
    for (let i = 0; i < total; i++) { fillCard(i); tallest = Math.max(tallest, card.offsetHeight); }
    if (current >= 0) fillCard(current);
    if (tallest) card.style.minHeight = tallest + 'px';
    scrollCode();
    keepLitInView(true);   // the card's height sets the room the panels under it have
  }
  let fitTimer = 0, fitWidth = window.innerWidth;
  window.addEventListener('resize', () => {
    if (window.innerWidth === fitWidth) return;
    fitWidth = window.innerWidth;
    clearTimeout(fitTimer);
    fitTimer = setTimeout(fitCard, 150);
  });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(fitCard);

  // "What changed": the step's own list (`changed`), or what the step added, removed and set.
  function changesFor(i) {
    const s = lesson.steps[i];
    if (s.changed) return s.changed.map((text) => ({ text }));
    if (lesson.changes === false) return [];
    const names = (ids) => ids.map((id) => lesson.nodes[id] && lesson.nodes[id].label).filter(Boolean).join(', ');
    const value = (m, v) => String(v) + (m.unit ? ' ' + m.unit : '');
    const out = [];
    if (i > 0 && (s.add || []).length) out.push({ sign: '+', text: 'New: ' + names(s.add) });
    if ((s.remove || []).length) out.push({ sign: '-', text: 'Gone: ' + names(s.remove) });
    for (const m of metricDefs) {
      const was = i > 0 ? states[i - 1].metrics[m.id] : undefined, now = states[i].metrics[m.id];
      if (now != null && was !== now) out.push({ text: `${m.label}: ${was == null ? '' : value(m, was) + ' → '}${value(m, now)}` });
    }
    return out.slice(0, 5);
  }

  function toneFor(tag) {
    const t = (tag || '').toLowerCase();
    if (/problem|failure|risk|bug/.test(t)) return 'bad';
    if (/fix|technique|how/.test(t)) return 'accent';
    if (/key|idea|concept/.test(t)) return 'event';
    if (/recap|summary/.test(t)) return 'ok';
    return 'plain';
  }

  /* ---------- controls ---------- */

  let playing = true;
  function setPlaying(on) {
    playing = on;
    scene.setPlaying(on);
    holdVoice(!on);
    const b = $('#pause');
    b.setAttribute('aria-label', on ? 'Pause animation' : 'Resume animation');
    b.classList.toggle('paused', !on);
    $('#pause-label').textContent = on ? 'Pause' : 'Resume';
  }

  // Replay brings the step in again: what it added re-enters and its packets start over. A step with
  // beats starts again from its opening picture, and its voice from its first word.
  function replay() {
    const beats = lesson.steps[current].beats || [];
    const landed = reduced() ? beats.length : 0;
    scene.show(states[current], current > 0 ? states[current - 1] : { visible: new Set() },
      { beats, landed, before: current > 0 ? states[current - 1] : null, scene: lesson.steps[current].scene, transition: lesson.steps[current].transition, run: NS.codeRun(lesson.steps, current) });
    startBeats(current, landed, false);
    setPlaying(true);
    if (beats.length && voiceOn) speak(current);
    if (auto) armAuto();
  }

  /* ---------- beats: the step's changes, each when its sentence begins ---------- */

  // A step's timeline. The clock is the voice's own (audio.currentTime) while the voice plays the
  // step; otherwise a reading clock that runs while the lesson plays (Pause holds it). Each frame
  // lands every beat whose time has come, in order; a beat never lands twice and never goes back.
  // Times: with the voice, the start of the beat's sentence in the step's sound (voice.json
  // `sentences`); without it, reading pace (Lessons.readTimes).
  let tl = null;
  function startBeats(i, landed, frozen) {
    const beats = lesson.steps[i].beats || [];
    tl = beats.length ? { step: i, beats, landed, frozen, clock: 0, read: NS.readTimes(lesson.steps[i]), voice: voiceTimes(i) } : null;
  }
  function voiceTimes(i) {
    const v = voiceData.find((x) => x && x.step === i + 1);
    const said = (v && Array.isArray(v.sentences)) ? v.sentences : null;
    if (!said) return null;
    const times = (lesson.steps[i].beats || []).map((b) => {
      const s = said.find((x) => x.part === 'body' && x.n === b.sentence);
      return s ? s.start * 1000 : null;
    });
    return times.every((t) => t != null) ? times : null;
  }
  // True while the step's sound sets the beats' clock.
  function voiceDrives() {
    return !!(tl && tl.voice && voiceOn && voiceAudio && voiceAudio.getAttribute('src') && !voiceBlocked);
  }
  function landTo(k) {
    if (!tl || k <= tl.landed) return;
    tl.landed = Math.min(k, tl.beats.length);
    scene.land(tl.landed);
  }
  // Show the step's whole picture now (the step already on screen clicked again on the rail, or End).
  function landAll() {
    if (!tl) return;
    tl.frozen = false;
    landTo(tl.beats.length);
  }
  let beatLast = null;
  function beatFrame(now) {
    const dt = beatLast == null ? 0 : Math.min(100, now - beatLast);
    beatLast = now;
    if (tl && !tl.frozen && tl.landed < tl.beats.length) {
      if (playing) tl.clock += dt;
      const byVoice = voiceDrives();
      const t = byVoice ? (voiceAudio.ended ? Infinity : voiceAudio.currentTime * 1000) : tl.clock;
      const times = byVoice ? tl.voice : tl.read;
      let k = tl.landed;
      while (k < tl.beats.length && t >= times[k]) k++;
      landTo(k);
    }
    requestAnimationFrame(beatFrame);
  }
  requestAnimationFrame(beatFrame);

  /* ---------- play all: walks the steps without a click ---------- */

  // A step stays up for one pass of its packets or the time it takes to read its card, whichever is longer.
  const AUTO_TICK = 100;
  let auto = false, autoLeft = 0, autoTotal = 1, autoTimer = 0;
  function dwell(i) {
    const s = lesson.steps[i];
    const text = [s.title, s.body, s.key && s.key.text].filter(Boolean).join(' ').replace(/<[^>]+>/g, ' ');
    const words = text.split(/\s+/).filter(Boolean).length;
    const read = Math.max(6000, Math.min(25000, 2000 + words * 240));
    // with beats, at least until the last one has landed and been seen (reading pace)
    const lastBeat = (s.beats || []).length ? Math.max(...NS.readTimes(s)) + 3000 : 0;
    return Math.max(read, lastBeat, scene.flows.length ? scene.period : 0);
  }
  function paintAuto() {
    const b = $('#auto');
    b.classList.toggle('on', auto);
    b.setAttribute('aria-pressed', auto ? 'true' : 'false');
    b.setAttribute('aria-label', auto ? 'Stop playing the lesson' : 'Play the whole lesson step by step');
    $('#auto-label').textContent = auto ? 'Stop' : 'Play all';
    b.style.setProperty('--auto-p', auto ? (1 - autoLeft / autoTotal).toFixed(3) : '0');
  }
  function armAuto() { autoTotal = autoLeft = dwell(current); paintAuto(); }
  function startAuto() {
    if (auto) return;
    auto = true;
    if (current === total - 1) go(0, { auto: true });   // at the end, play starts over
    setPlaying(true);
    armAuto();
    autoTimer = setInterval(tickAuto, AUTO_TICK);
  }
  function stopAuto() {
    if (!auto) return;
    auto = false;
    clearInterval(autoTimer);
    paintAuto();
  }
  // Pause holds the countdown too, and so does a tab nobody is looking at.
  function tickAuto() {
    if (!playing || document.hidden) return;
    autoLeft -= AUTO_TICK;
    if (autoLeft > 0) { paintAuto(); return; }
    if (voiceSpeaking()) return;   // with the voice on, a step stays until its sound has finished
    if (current === total - 1) { stopAuto(); return; }
    go(current + 1, { auto: true });
    armAuto();
  }

  $('#back').addEventListener('click', () => go(current - 1));
  $('#next').addEventListener('click', () => go(current === total - 1 ? 0 : current + 1));
  $('#auto').addEventListener('click', () => (auto ? stopAuto() : startAuto()));
  $('#replay').addEventListener('click', replay);
  $('#pause').addEventListener('click', () => setPlaying(!playing));

  /* ---------- voice: reads each step's card aloud, only when the lesson has voice ---------- */

  // window.LESSON_VOICE comes from voice/voice.js (the folder opened from disk) or is inlined by
  // build.py with the sound as data: URIs. A lesson without it gets no button and no audio element.
  // Off until the reader turns it on; the choice is remembered. Arriving at a step plays its sound,
  // leaving the step stops it, Pause holds it. Play all waits for it. A step's beats follow its
  // clock (see beats above); packets that loop keep their own timing.
  const voiceData = window.LESSON_VOICE && Array.isArray(window.LESSON_VOICE.steps) ? window.LESSON_VOICE.steps : [];
  const voiceSrc = lesson.steps.map((s, i) => {
    const v = voiceData.find((x) => x && x.step === i + 1);
    return (v && (v.src || v.file)) || null;
  });
  const voiceBtn = voiceSrc.some(Boolean) ? document.createElement('button') : null;
  let voiceOn = false, voiceHeld = false, voiceAudio = null, voiceBlocked = false, voiceTry = 0;
  if (voiceBtn) {
    voiceBtn.id = 'voice';
    voiceBtn.type = 'button';
    voiceBtn.className = 'pop tool tool-voice';
    voiceBtn.setAttribute('aria-label', 'Read each step aloud');
    voiceBtn.innerHTML = '<svg class="i-voice-on" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9.5h3.5L12 5.5v13l-4.5-4H4z" fill="currentColor"/><path d="M15.5 9a4 4 0 0 1 0 6M18 6.5a7.5 7.5 0 0 1 0 11" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>'
      + '<svg class="i-voice-off" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9.5h3.5L12 5.5v13l-4.5-4H4z" fill="currentColor"/><path d="M15.5 9.5l5 5M20.5 9.5l-5 5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>'
      + '<span id="voice-label">Voice</span>';
    $('.tools').appendChild(voiceBtn);
    $('.tools').classList.add('with-voice');   // four buttons: phones set them a little closer
    voiceAudio = document.createElement('audio');
    voiceAudio.id = 'voice-audio';
    voiceAudio.preload = 'none';
    document.body.appendChild(voiceAudio);
    try { voiceOn = localStorage.getItem('lesson-voice') === 'on'; } catch (e) { /* storage blocked */ }
    voiceBtn.addEventListener('click', () => setVoice(!voiceOn));
    paintVoice();
  }
  function paintVoice() {
    voiceBtn.classList.toggle('on', voiceOn);
    voiceBtn.setAttribute('aria-pressed', voiceOn ? 'true' : 'false');
  }
  function setVoice(on) {
    voiceOn = on;
    try { localStorage.setItem('lesson-voice', on ? 'on' : 'off'); } catch (e) { /* storage blocked */ }
    paintVoice();
    if (on) speak(current); else silence();
  }
  function silence() {
    voiceHeld = false;
    if (!voiceAudio) return;
    voiceAudio.pause();
    voiceAudio.removeAttribute('src');
    voiceAudio.load();
  }
  // The step's sound from its start, or silence when the voice is off or the step has none.
  function speak(i) {
    silence();
    voiceBlocked = false;
    if (!voiceOn || !voiceSrc[i]) return;
    voiceAudio.src = voiceSrc[i];
    if (!playing) { voiceHeld = true; return; }   // paused: Resume starts it
    // a remembered "on" at page load has no click behind it, and the browser may refuse to play;
    // then the step's beats keep reading pace
    playVoice();
  }
  // Play the step's sound. Only the browser refusing to play it (no click behind it yet) hands the
  // beats to reading pace; a play cut short because the learner moved on is not a refusal, and an
  // answer to an earlier request never touches the step now on screen.
  function playVoice() {
    const mine = ++voiceTry;
    const p = voiceAudio.play();
    if (p && p.catch) p.catch((e) => { if (mine === voiceTry && e && e.name === 'NotAllowedError') voiceBlocked = true; });
  }
  // True while the step's sound is still playing (a play the browser blocked counts as finished).
  function voiceSpeaking() {
    return !!(voiceOn && voiceAudio && voiceAudio.getAttribute('src') && !voiceAudio.paused && !voiceAudio.ended);
  }
  // Pause holds the voice where it is; Resume goes on from there.
  function holdVoice(hold) {
    if (!voiceAudio || !voiceOn || !voiceAudio.getAttribute('src')) return;
    if (hold && !voiceAudio.paused && !voiceAudio.ended) { voiceAudio.pause(); voiceHeld = true; }
    else if (!hold && voiceHeld) {
      voiceHeld = false;
      playVoice();
    }
  }

  document.addEventListener('keydown', (e) => {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    const tag = (e.target.tagName || '').toLowerCase();
    if (tag === 'input' || tag === 'textarea' || tag === 'select') return;
    if (e.key === 'ArrowRight') { e.preventDefault(); go(current + 1); }
    else if (e.key === 'ArrowLeft') { e.preventDefault(); go(current - 1); }
    else if (e.key === 'r' || e.key === 'R') replay();
    else if (e.key === 'p' || e.key === 'P') { if (auto) stopAuto(); else startAuto(); }
    else if (e.key === ' ' && tag !== 'button') { e.preventDefault(); setPlaying(!playing); }
    else if (e.key === 'End') { e.preventDefault(); landAll(); }
  });

  // #step-3 opens step 3; #step-3-beat-2 opens it after its first two beats and holds it there
  // (the pictures look.py takes at each beat use it).
  function fromHash() {
    const m = /^#step-(\d+)(?:-beat-(\d+))?$/.exec(location.hash || '');
    return m ? { i: +m[1] - 1, beat: m[2] != null ? +m[2] : null } : { i: 0, beat: null };
  }
  function goHash(force) {
    const h = fromHash();
    go(h.i, h.beat != null ? { force: true, beat: h.beat } : { force });
  }
  window.addEventListener('hashchange', () => goHash(false));

  /* ---------- theme ---------- */

  // The viewer's theme (prefers-color-scheme) until they pick one with the theme button. The kit
  // look keeps its dark tokens under data-theme="dark" (kit.css, shared with the video), so a kit
  // page always names its theme, and follows the system while nothing is picked.
  const system = window.matchMedia ? window.matchMedia('(prefers-color-scheme: dark)') : null;
  let saved = null;
  try {
    saved = localStorage.getItem('lesson-theme');
    if (saved !== 'dark' && saved !== 'light') saved = null;
  } catch (e) { /* storage blocked */ }
  if (lesson.theme !== 'player') {
    if (saved) root.dataset.theme = saved;
    else if (kitArt) root.dataset.theme = system && system.matches ? 'dark' : 'light';
    if (kitArt && system) {
      const follow = () => { if (!saved) root.dataset.theme = system.matches ? 'dark' : 'light'; };
      if (system.addEventListener) system.addEventListener('change', follow);
      else if (system.addListener) system.addListener(follow);
    }
  }
  $('#theme').addEventListener('click', () => {
    const dark = root.dataset.theme ? root.dataset.theme === 'dark' : !!(system && system.matches);
    root.dataset.theme = saved = dark ? 'light' : 'dark';
    try { localStorage.setItem('lesson-theme', saved); } catch (e) { /* storage blocked */ }
  });

  goHash(true);
  fitCard();
})();
