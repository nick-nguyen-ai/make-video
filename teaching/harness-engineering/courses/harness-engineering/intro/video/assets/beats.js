/*
 * Choreography: when each thing in the lesson happens, as a cue in that scene's narration.
 * One entry per lesson step (assets/lesson/lesson.js), in order. Every field is described in the
 * skill's references/video.md. One framing for the whole film, as in the approved pilot intro:
 * nothing moves between steps.
 */
(function () {
  const all = ['developer', 'project', 'model', 'harness', 'bash'];
  window.BEATS = [
    { // 1 Fix the failing tests: the task, then the model's limit
      enter: { developer: 'start', project: 'start', model: 'start' },   // on screen from the first frame (the thumbnail)
      status: { cue: -1 },
      notes: [{ at: { cue: 0, d: 1.2 } }, { at: { cue: 1, edge: 'frac', f: 0.55 } }],
      focus: all,
    },
    { // 2 The harness around the model: it lands when the voice names it
      enter: { harness: { cue: 0, d: 0.2 } },
      status: { cue: 0, d: 0.2 },
      notes: [{ at: { cue: 0, edge: 'frac', f: 0.6 } }],
      focus: all,
    },
    { // 3 Tools: they land on "With tools"
      enter: { bash: { cue: 0, d: 0.2 } },
      status: { cue: 0, d: 0.2 },
      notes: [{ at: { cue: 0, edge: 'frac', f: 0.5 } }],
      focus: all,
    },
    { // 4 The simplest solution possible
      status: { cue: 0, d: 0.3 },
      notes: [{ at: { cue: 0, edge: 'frac', f: 0.55 } }],
      focus: all,
    },
    { // 5 Built from the sources
      notes: [{ at: { cue: 0, d: 0.5 } }],
      focus: all,
      tail: 1.2,
    },
  ];
})();
