/*
 * Choreography: when each thing in the lesson happens, as a cue in that scene's narration.
 * One entry per lesson step (assets/lesson/lesson.js), in order. An empty entry {} uses the
 * defaults: new nodes land on the first phrase, packets start 0.3 s into it, notes appear on the
 * second phrase, the key idea on the last. Every field is described in the skill's references/video.md.
 * Carried over from video-kit (the approved film); step 2 now opens on "Agents are ...", so the
 * agent lands on the first word and the run's packets start with "Running an agent ..." (cue 1).
 */
(function () {
  const all = ['program', 'agent', 'model', 'tool', 'shape'];   // one framing for the whole film: nothing moves between steps
  window.BEATS = [
    { // 1 A question for a model
      enter: { program: 'start', model: 'start' },   // on screen from the first frame (the thumbnail)
      status: { cue: -1 },
      focus: all,
    },
    { // 2 The agent holds the conversation
      enter: { agent: { cue: 0, d: 0.2 } },
      status: { cue: 0, d: 0.2 },
      flows: [{ from: 0, at: { cue: 1, d: 0.2 } }],
      focus: all,
    },
    { // 3 Tools let the model act
      enter: { tool: { cue: 0, d: 0.2 } },
      flows: [{ from: 0, at: { cue: 1, d: 0.1 } }, { from: 1, at: { cue: 2, d: 0.1 } }],
      focus: all,
    },
    { // 4 An answer you can rely on
      enter: { shape: { cue: 0, d: 1.2 } },
      statusBase: { shape: 'active', tool: 'dim' },
      status: { cue: 0, d: 1.2 },
      also: [{ flow: 1, edge: 'end', status: { shape: 'active', tool: 'dim', program: 'ok' } }],
      flows: [{ from: 0, at: { cue: 1, d: 0.3 } }],
      focus: all,
    },
    { // 5 Built from the documentation
      notes: [{ at: { cue: 0, d: 0.3 } }],
      focus: all,
      tail: 1.2,
    },
  ];
})();
