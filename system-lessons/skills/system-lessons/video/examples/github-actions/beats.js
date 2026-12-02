/*
 * Choreography: when each thing in the lesson happens, as a cue in that scene's narration.
 * One entry per lesson step (assets/lesson/lesson.js), in order.
 *
 * A time is { cue, d, edge }: phrase number `cue` of the scene (0-based, see narration.json),
 * shifted by `d` seconds, at the phrase's start (default), `end`, `mid`, or `frac` with `f`.
 * cue -1 is the scene start. Or { flow, d, edge }: packet `flow` of this step leaving (start)
 * or arriving (end), so a change can land exactly when the packet that causes it does.
 *
 *   enter:   { nodeId: time | 'start' }   when a node the step adds lands ('start' = already there at 0 s)
 *   status:  time                         when the lesson's status map applies (statusBase replaces the map)
 *   also:    [{ ...time, status: {} }]    later status changes in the same step
 *   notes:   [{ at, lines: [time...], until, override }]  per note, lesson notes first, then addNotes;
 *                                         the layout picks each note's side unless override names one
 *   addNotes: [note]                      notes only the film has (same shape as the lesson's); notes that
 *                                         replace each other over time share a `slot` and so one spot
 *   flows:   [{ from: index, at: time }]  packet groups: flow `from` onward starts at `at`, lesson spacing kept
 *   key:     time                         when the step's key idea line appears
 *   sfx:     [{ file, at: time, volume }] sounds beyond the automatic ones (pop on land, error on failure)
 *   camera:  'full'                       frame the whole diagram instead of this step's parts
 *   focus:   [nodeId]                     extra parts the camera keeps in frame
 *   shots:   [{ at, focus, notes }]       camera moves inside the step (the first is the step's framing;
 *                                         notes: false frames the parts without their notes)
 *   noLabels: true / labelOff: [index]    drop packet labels (each label is a fixed pill beside its path)
 *   dur:     { index: seconds }           packet travel time, when the lesson's own is too slow or fast
 *   keyText: 'text'                       a shorter key line than the lesson's, sized for reading in a video
 *   lead / tail: seconds                  picture before / after this scene's narration
 */
(function () {
  const PING = 'assets/sfx/ping.mp3';
  const frac = (cue, f) => ({ cue, edge: 'frac', f });

  window.BEATS = [
    { // 1 Push
      enter: { laptop: 'start', you: 'start', github: 'start' },
      status: { cue: -1 },
      notes: [
        { at: { cue: 0, d: 0.15 } },
        { at: frac(1, 0.22), lines: [frac(1, 0.22), frac(1, 0.52), frac(1, 0.8)] },
      ],
      addNotes: [{ node: 'github', text: 'test?\nbuild?\nship?' }],
      flows: [{ from: 0, at: { cue: 0, edge: 'end', d: -1.25 } }],
      key: { cue: 2 },
      keyText: 'Same checks, every change, every time.',
      tail: 1.6,
      shots: [
        { at: { cue: -1 }, focus: ['laptop', 'you', 'github'], notes: false },
        { at: { cue: 0, d: -0.2 }, focus: ['laptop', 'you', 'github'] },
      ],
    },
    { // 2 Event
      enter: { actions: { cue: 0, d: 0.05 } },
      notes: [{ at: { cue: 1, d: 0.35 }, lines: [{ cue: 1, d: 0.35 }, frac(1, 0.8)] }],
      flows: [{ from: 0, at: { cue: 0, d: 0.15 } }],
      labelOff: [0],   // "git push" was shown in scene 1; here its pill would be cut by the second shot
      key: frac(1, 0.4),
      keyText: 'A workflow says when to run, and what to run.',
      shots: [
        { at: { cue: -1 }, focus: ['laptop', 'github', 'actions'], notes: false },
        { at: { flow: 1, d: 0.5 }, focus: ['github', 'actions'] },
      ],
    },
    { // 3 Runners
      enter: { runner1: { cue: 0, d: 0.25 }, runner2: { cue: 0, d: 0.45 } },
      notes: [{ at: { cue: 2, d: 0.05 } }, { at: { cue: 2, d: 0.25 } }],
      flows: [{ from: 0, at: { cue: 1, d: 0.15 } }],
      key: { cue: 1, d: 1.6 },
    },
    { // 4 Steps
      status: { cue: 0, d: 0.2 },
      notes: [{ at: { cue: 1, d: -0.1 }, lines: [{ cue: 1, d: -0.1 }, { cue: 2 }, { cue: 3 }, { cue: 4 }] }],
      flows: [{ from: 0, at: { cue: 1, d: 0.05 } }],
    },
    { // 5 Cache
      enter: { cache: { cue: 1, d: 0 } },
      notes: [
        { at: { cue: 1, d: 0.65 } },
        { at: { cue: 0, d: 0.5 }, until: { flow: 1, edge: 'end', d: -0.05 } },
        { at: { flow: 1, edge: 'end' } },
      ],
      addNotes: [
        { node: 'actions', text: 'pipeline 4m 10s', tone: 'bad', slot: 'time' },
        { node: 'actions', text: 'pipeline 1m 05s', tone: 'ok', slot: 'time' },
      ],
      flows: [{ from: 0, at: { cue: 1, d: 0.9 } }],
      key: { cue: 2, d: 0.3 },
      tail: 1.5,
    },
    { // 6 Red X
      status: { cue: 0, d: 0.3 },
      notes: [
        { at: { cue: 1, d: 0.1 } },
        { at: { flow: 3, edge: 'end', d: 0.1 }, lines: [{ flow: 3, edge: 'end', d: 0.1 }, { cue: 3, d: 0.15 }] },
      ],
      flows: [{ from: 0, at: { cue: 0, d: 0.25 } }],
      shots: [
        { at: { cue: -1 }, focus: ['actions', 'runner1', 'runner2'] },
        { at: { flow: 2, d: -0.5 }, focus: ['laptop', 'github', 'actions'] },
      ],
    },
    { // 7 Green
      statusBase: {},
      also: [
        { flow: 4, edge: 'end', status: { runner1: 'ok', runner2: 'ok', cache: 'dim' } },
        { flow: 6, edge: 'end', status: { runner1: 'ok', runner2: 'ok', github: 'ok', cache: 'dim' } },
      ],
      notes: [{ at: { flow: 7, edge: 'end' } }],
      flows: [{ from: 0, at: { cue: 0, d: 0.1 } }],
      dur: { 1: 0.6, 2: 0.6, 3: 0.6, 4: 0.7, 5: 0.7, 7: 0.6 },
      key: { cue: 3, d: 0.1 },
      keyText: 'CI: every push gets checked, automatically.',
      shots: [
        { at: { cue: -1 }, focus: ['laptop', 'github', 'actions'], notes: false },
        { at: { flow: 2, d: -0.45 }, focus: ['actions', 'runner1', 'runner2'] },
        { at: { flow: 6, d: -0.1 }, focus: ['laptop', 'github', 'actions'] },
      ],
      tail: 1.4,
      sfx: [{ file: PING, at: { flow: 6, edge: 'end' }, volume: 0.4 }],
    },
    { // 8 Build
      enter: { registry: { cue: 1, d: 0 } },
      notes: [{ at: { flow: 2, edge: 'end' } }],
      flows: [{ from: 0, at: { cue: 0, d: 0.2 } }, { from: 1, at: { cue: 1, d: 0.2 } }],
      key: { cue: 2, d: 0.1 },
      keyText: 'Build once, deploy that same image everywhere.',
      tail: 1.2,
    },
    { // 9 Staging
      enter: { staging: { cue: 0, d: 0 } },
      notes: [{ at: { cue: 1, d: 0.1 }, lines: [{ cue: 1, d: 0.1 }, { cue: 2, d: 0.35 }] }],
      flows: [{ from: 0, at: { cue: 0, d: 0.45 } }, { from: 1, at: { cue: 2, d: 0.15 } }],
      sfx: [{ file: PING, at: { cue: 2, d: 0.2 }, volume: 0.35 }],
    },
    { // 10 Production
      labelOff: [1],   // "approved" would be cut when the camera moves to the deploy
      enter: { prod: { cue: 0, d: 0.2 } },
      statusBase: { you: 'active', staging: 'ok', runner1: 'dim', runner2: 'dim', cache: 'dim' },
      also: [
        { flow: 3, d: 0.05, status: { prod: 'ok' } },
        { cue: 3, d: 0.5, status: { you: 'dim' } },
      ],
      notes: [
        { at: { cue: 0, d: 0.35 }, until: { cue: 3, d: 0.5 } },
        { at: { flow: 3, d: 0.2 } },
      ],
      flows: [{ from: 0, at: { cue: 0, d: 0.55 } }, { from: 2, at: { cue: 1, d: 0.1 } }],
      key: { cue: 1, d: 0.25 },
      shots: [
        { at: { cue: -1 }, focus: ['you', 'laptop', 'github', 'actions'] },
        { at: { cue: 1, d: -0.6 }, focus: ['actions', 'registry', 'staging', 'prod'] },
        { at: { cue: 2, d: 1.2 }, focus: ['you', 'laptop', 'github', 'actions'] },
      ],
      sfx: [{ file: PING, at: { flow: 3 }, volume: 0.4 }],
    },
    { // 11 Recap
      camera: 'full',
      shots: [
        { at: { cue: -1 }, focus: ['laptop', 'you', 'github', 'actions'] },
        { at: { flow: 2, d: -0.2 }, focus: ['actions', 'runner1', 'runner2', 'cache', 'registry'] },
        { at: { flow: 7, d: -0.3 }, focus: ['registry', 'staging', 'prod'] },
        { at: { flow: 8, edge: 'end', d: 0.5 }, focus: ['laptop', 'you', 'github', 'actions', 'runner1', 'runner2', 'cache', 'registry', 'staging', 'prod'] },
      ],
      dur: { 0: 0.9, 1: 0.8, 2: 0.9, 3: 0.9, 4: 0.6, 5: 0.6, 6: 0.9, 7: 0.9, 8: 0.9 },
      status: { cue: -1 },
      statusBase: {},
      also: [{ flow: 9, d: 0.05, status: { github: 'ok', runner1: 'ok', runner2: 'ok', staging: 'ok', prod: 'ok' } }],
      notes: [{ at: { cue: 0, d: 0.05 }, until: { flow: 2, d: -0.2 } }, { at: { cue: 1, edge: 'end', d: 0.1 } }],
      flows: [{ from: 0, at: { cue: 0, d: 0.15 } }],
      key: { cue: 2, d: 0.15 },
      sfx: [{ file: 'assets/sfx/whoosh-short.mp3', at: { cue: -1, d: 0.1 }, volume: 0.25 }],
    },
  ];
})();
