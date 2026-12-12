/*
 * A user journey in the flat view, for leaders: the phone's screen at both ends, zoomed into and out
 * of the phone part, and an agent flow in between (two tools, one times out and is tried again).
 * Screen steps, a region, the zoom. Film: video/examples/journey-flat (narration and beats).
 * Lesson format: see references/lesson-format.md in the system-lessons skill.
 */
(function () {
  const seq = window.Lessons.seq;

  window.LESSON = {
    title: 'A room booked from a phone',
    eyebrow: 'Example · User journey',
    summary: 'A user asks for a room, the agent calls two tools, one times out and is tried again.',
    minutes: 1,
    level: 'Leaders',
    theme: 'kit',
    view: 'flat',

    nodes: {
      phone: { kind: 'mobile-app', x: 0, y: 0, label: 'phone' },
      ours: { kind: 'boundary-area', label: 'our system', holds: ['agent', 'model', 'search', 'book'] },
      agent: { kind: 'agent', x: 6, y: 0, label: 'agent' },
      model: { kind: 'language-model', x: 6, y: -2, label: 'language model', labelAt: 'right' },
      search: { kind: 'tool', x: 10.5, y: -1, label: 'search rooms' },
      book: { kind: 'tool', x: 10.5, y: 1, label: 'book room' },
    },
    links: [
      { from: 'phone', to: 'agent', style: 'call-and-reply' },
      { from: 'agent', to: 'model', style: 'external-call' },
      { from: 'agent', to: 'search', style: 'call-and-reply' },
      { from: 'agent', to: 'book', style: 'call-and-reply' },
    ],

    steps: [
      {
        title: 'Someone asks for a room',
        short: 'Phone',
        tag: 'Start',
        body: '<p>Someone wants a meeting room at 3 pm. They open the booking screen on their phone and tap Ask.</p>',
        scene: { kind: 'screen', device: 'phone', title: 'Book a room', rows: 3, button: 'Ask', tap: true },
      },
      {
        title: 'The question goes to the agent',
        transition: { zoom: 'phone' },
        short: 'Ask',
        tag: 'Start',
        add: ['phone', 'ours', 'agent', 'model'],
        body: '<p>The question travels from the phone to our agent.</p>',
        status: { agent: 'active', model: 'dim' },
        flows: seq({ from: 'phone', to: 'agent', kind: 'request', label: '"3 pm?"' }),
      },
      {
        title: 'The agent searches',
        short: 'Search',
        tag: 'How it works',
        add: ['search'],
        body: '<p>The agent calls the search tool. The tool answers with the free rooms.</p>',
        status: { agent: 'active', model: 'dim', search: 'ok' },
        flows: seq(
          { from: 'agent', to: 'search', kind: 'request' },
          { from: 'search', to: 'agent', kind: 'response' },
        ),
      },
      {
        title: 'Booking times out',
        short: 'Timeout',
        tag: 'Failure',
        tone: 'bad',
        add: ['book'],
        body: '<p>Booking the room times out, so the agent waits and tries again.</p>',
        status: { agent: 'active', model: 'dim', search: 'ok', book: 'error' },
        notes: [{ node: 'book', side: 'right', text: 'try 2 of 3\nwaits 1s first' }],
        flows: seq(
          { from: 'search', to: 'agent', kind: 'response' },
          { from: 'agent', to: 'book', kind: 'failure', label: 'timeout' },
        ),
      },
      {
        title: 'The retry works',
        short: 'Answer',
        tag: 'Result',
        tone: 'ok',
        body: '<p>The second try books the room. The agent sends the answer back to the phone.</p>',
        status: { phone: 'active', model: 'dim', search: 'ok', book: 'ok' },
        flows: seq(
          { from: 'agent', to: 'book', kind: 'request' },
          { from: 'book', to: 'agent', kind: 'response' },
          { from: 'agent', to: 'phone', kind: 'response', label: 'booked 3 pm' },
        ),
      },
      {
        title: 'The phone shows the booking',
        short: 'Booked',
        tag: 'Result',
        tone: 'ok',
        transition: { zoom: 'phone' },
        body: '<p>Back on the phone, the room is booked for 3 pm.</p>',
        scene: { kind: 'screen', device: 'phone', title: 'Booked, 3 pm', rows: 2, state: 'done' },
      },
    ],
  };
})();
