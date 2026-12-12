/*
 * Choreography: when each thing in the lesson happens, as a cue in that scene's narration.
 * One entry per lesson step (assets/lesson/lesson.js), in order. Every field is described in the
 * skill's references/video.md.
 */
(function () {
  window.BEATS = [
    { // 1 Someone asks: the booking screen fills in on "a meeting room", the tap lands on "tap Ask"
      screen: { rows: [{ cue: 0, edge: 'frac', f: 0.25 }, { cue: 0, edge: 'frac', f: 0.33 }, { cue: 0, edge: 'frac', f: 0.41 }], tap: { cue: 0, edge: 'frac', f: 0.72 } },
    },
    { // 2 The question goes to the agent: the camera pulls back out of the phone (the zoom), the
      //   phone is lit, the question leaves it as the sentence ends, the agent takes it on arrival
      enter: { phone: 'start', ours: 'start', agent: 'start', model: 'start' },
      status: { cue: -1 },
      statusBase: { model: 'dim', phone: 'active' },
      also: [
        { flow: 0, edge: 'end', status: { phone: null, agent: 'active' } },
      ],
      flows: [{ from: 0, at: { cue: 0, edge: 'end', d: -0.4 } }],
    },
    { // 3 The agent searches: the tool lands on "free rooms", the tick when the list arrives
      enter: { search: { cue: 0, edge: 'mid' } },
      focus: ['phone'],   // the region is framed whole, so the phone stays in rather than half off the edge
      statusBase: { agent: 'active', model: 'dim' },
      also: [{ flow: 1, edge: 'end', status: { search: 'ok' } }],
      flows: [{ from: 0, at: { cue: 0, edge: 'end', d: -0.3 } }],
    },
    { // 4 Booking times out: the booking tool lands with "books one", fails on "too long",
      //   the note says what the agent does next as the voice does
      enter: { book: { cue: 0, d: 0.3 } },
      focus: ['phone'],
      statusBase: { agent: 'active', model: 'dim', search: 'ok' },
      also: [{ flow: 1, edge: 'end', status: { book: 'error' } }],
      flows: [{ from: 1, at: { cue: 0, edge: 'mid' } }],
      notes: [{ at: { cue: 1 }, lines: [{ cue: 1 }, { cue: 1, edge: 'mid' }] }],
    },
    { // 5 The retry works: the booking goes through, then the answer goes back to the phone
      statusBase: { model: 'dim', search: 'ok', agent: 'active' },
      also: [
        { flow: 1, edge: 'end', status: { book: 'ok' } },
        { flow: 2, edge: 'end', status: { phone: 'active', agent: null } },
      ],
      flows: [{ from: 0, at: { cue: 0, d: 0.1 } }, { from: 2, at: { flow: 1, edge: 'end', d: 0.2 } }],
    },
    { // 6 The phone shows the booking: the camera goes into the phone (the zoom), the tick on "booked"
      screen: { state: { cue: 0, edge: 'mid' } },
    },
  ];
})();
