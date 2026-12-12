/*
 * Choreography: when each thing in the lesson happens, as a cue in that scene's narration.
 * One entry per lesson step (assets/lesson/lesson.js), in order. Every field is described in the
 * skill's references/video.md.
 */
(function () {
  window.BEATS = [
    { // 1 A plain function (code): the def line is marked as the voice names greet, the return line
      //   as it says "returns"; the call and its value appear on "Call it" and "returns a greeting"
      code: {
        mark: [{ at: { cue: 0, edge: 'frac', f: 0.6 }, line: 1 }, { at: { cue: 1, edge: 'frac', f: 0.55 }, line: 2 }],
        console: [{ cue: 1 }, { cue: 1, edge: 'frac', f: 0.6 }],
      },
    },
    { // 2 Wrap it, do not edit it: the caller and greet land, the region lands on "we wrap it", the
      //   call passes through it and greet answers on "returns another function"
      enter: { caller: { cue: 0, d: 0.1 }, greet: { cue: 0, d: 0.4 }, wrap: { cue: 0, edge: 'frac', f: 0.75 } },
      status: { cue: -1 },
      statusBase: {},
      also: [{ flow: 1, edge: 'end', status: { greet: 'ok' } }],
      flows: [{ from: 0, at: { cue: 1, d: 0.1 } }],
      notes: [{ at: { cue: 0, edge: 'frac', f: 0.5 } }],
    },
    { // 3 @log goes on top (code): log's lines land with "Our decorator, log", the mark follows the
      //   voice down wrapper, and @log lands and is marked on its own phrase,
      //   then greet's own line as the voice says the name is bound to log(greet)
      code: {
        lines: [{ cue: 0 }, { cue: 0, d: 0.08 }, { cue: 0, d: 0.16 }, { cue: 0, d: 0.24 }, { cue: 0, d: 0.32 }, { cue: 0, d: 0.32 }, { cue: 2 }, null, null],   // one per line, blank line 6 too; null: the default
        mark: [
          { at: { cue: -1 }, line: null },
          { at: { cue: 0, d: 0.3 }, line: 1 },
          { at: { cue: 0, edge: 'frac', f: 0.7 }, line: 5 },
          { at: { cue: 1 }, line: 3 },
          { at: { cue: 1, edge: 'frac', f: 0.6 }, line: 4 },
          { at: { cue: 2 }, line: 7 },
          { at: { cue: 2, edge: 'frac', f: 0.5 }, line: 8 },
        ],
      },
    },
    { // 4 Every call is logged (code, a cut: the same editor, the console runs): the call on "call
      //   greet again", the printed line and the mark on "prints the line", the value on "returns"
      code: {
        mark: [{ at: { cue: -1 }, line: null }, { at: { cue: 1 }, line: 3 }, { at: { cue: 1, edge: 'frac', f: 0.5 }, line: 4 }],
        console: [{ cue: 0, d: 0.2 }, { cue: 1, d: 0.2 }, { cue: 1, edge: 'frac', f: 0.6 }],
      },
      tail: 2.4,
    },
  ];
})();
