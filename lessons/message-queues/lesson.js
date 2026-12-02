/*
 * Message Queues: answer now, do the slow work later, and lose nothing on the way.
 * Example: a customer exports a 12-month statement as a PDF.
 * Lesson format: see references/lesson-format.md in the system-lessons skill.
 * All numbers are illustrative.
 */
(function () {
  const seq = window.Lessons.seq;

  window.LESSON = {
    title: 'Message Queues',
    eyebrow: 'Messaging basics · Lesson 1',
    summary: 'Follow one statement export from a 9-second request to a queue with workers, and see how the queue gets through rushes, crashes and jobs that never succeed.',
    minutes: 10,
    level: 'Beginner',

    nodes: {
      app: { kind: 'client', x: -0.8, y: 4, label: 'Banking app' },
      customer: { kind: 'person', x: -0.8, y: 6.6, label: 'Customer' },
      api: { kind: 'service', x: 4.8, y: 4, label: 'Statements API' },
      queue: { kind: 'queue', x: 12.2, y: 4, hx: 3.6, hy: 0.62, label: 'Export queue' },
      dlq: { kind: 'dlq', x: 9.4, y: -1.0, hx: 1.55, hy: 0.62, label: 'Dead letters' },
      w1: { kind: 'worker', x: 9.0, y: 9.2, label: 'Worker 1' },
      w2: { kind: 'worker', x: 12.2, y: 9.2, label: 'Worker 2' },
      w3: { kind: 'worker', x: 15.4, y: 9.2, label: 'Worker 3' },
      store: { kind: 'db', x: 12.2, y: 14.6, label: 'Documents' },
    },

    links: [
      { from: 'customer', to: 'app' },
      { from: 'app', to: 'api' },
      { from: 'api', to: 'queue', style: 'async' },
      { from: 'queue', to: 'w1', style: 'async' },
      { from: 'queue', to: 'w2', style: 'async' },
      { from: 'queue', to: 'w3', style: 'async' },
      { from: 'w1', to: 'store' },
      { from: 'w2', to: 'store' },
      { from: 'w3', to: 'store' },
      { from: 'queue', to: 'dlq', style: 'dead' },
    ],

    metrics: [
      { id: 'wait', label: 'App waits' },
      { id: 'backlog', label: 'Jobs waiting' },
      { id: 'workers', label: 'Workers' },
      { id: 'lost', label: 'Jobs lost' },
      { id: 'dead', label: 'Dead letters' },
    ],

    learn: [
      { text: 'What goes wrong when slow work runs inside a request', step: 2 },
      { text: 'How a queue lets the API answer in milliseconds', step: 3 },
      { text: 'Why a rush becomes a backlog instead of errors', step: 5 },
      { text: 'Scaling by adding workers', step: 6 },
      { text: 'Acknowledgements: a crash never loses a job', step: 8 },
      { text: 'Why every job must be safe to run twice', step: 9 },
      { text: 'Dead-letter queues for jobs that always fail', step: 10 },
    ],

    steps: [
      {
        title: 'A statement takes 9 seconds to build',
        short: 'Slow request',
        tag: 'Problem',
        add: ['customer', 'app', 'api'],
        body: `<p>A customer taps <b>Download statement</b> for the last 12 months. The API reads a year of transactions, lays out 38 pages and returns the PDF.</p>
               <p>All of that happens inside one request, so the app shows a spinner for about <b>9 seconds</b>.</p>`,
        key: { label: 'Key idea', text: 'The customer is waiting on work that nobody needs to watch.' },
        status: { api: 'active' },
        metrics: { wait: '9.2 s' },
        notes: [{ node: 'api', text: 'read 12 months\nrender 38 pages\nabout 9 s' }],
        flows: seq(
          { from: 'customer', to: 'app', dur: 800 },
          { from: 'app', to: 'api', label: 'POST /statements' },
          { from: 'api', to: 'app', kind: 'res', label: '200 · PDF', dur: 2600, wait: 1200 },
        ),
      },
      {
        title: 'Tax week: every thread is stuck',
        short: 'Timeouts',
        tag: 'Failure',
        body: `<p>The API has 20 request threads. Each export holds one for 9 seconds, so it finishes about <b>2 exports a second</b>.</p>
               <p>In tax week far more arrive. New requests wait in line, the app gives up after 30 seconds, and even a quick balance check is stuck behind the exports.</p>`,
        key: { label: 'Key idea', text: 'Slow work inside a request does not only slow that request. It blocks everyone behind it.' },
        status: { api: 'error', app: 'error' },
        metrics: { wait: 'timeout' },
        notes: [{ node: 'api', text: '20 of 20 threads busy\n140 requests waiting', tone: 'bad' }],
        flows: seq(
          { from: 'app', to: 'api', label: 'POST /statements', dur: 700 },
          { from: 'app', to: 'api', dur: 700, wait: 60 },
          { from: 'app', to: 'api', dur: 700, wait: 60 },
          { from: 'api', to: 'app', kind: 'error', label: '504 timeout', dur: 1500, wait: 900 },
        ),
      },
      {
        title: 'Write the job down and answer at once',
        short: 'Add a queue',
        tag: 'Fix',
        add: ['queue'],
        body: `<p>The API stops building PDFs. It writes a small message, <code>job 71</code>, to a <b>queue</b> and answers <code>202 Accepted</code>.</p>
               <p>That takes about <b>45 ms</b>. The thread is free again straight away, and the app shows "Preparing your statement".</p>`,
        key: { label: 'Key idea', text: 'The request only records what has to be done. Doing it happens somewhere else.' },
        status: { api: 'active', queue: 'active', app: 'ok' },
        metrics: { wait: '45 ms', backlog: 1, lost: 0 },
        queues: { queue: 1 },
        notes: [{ node: 'queue', text: 'job 71\naccount ...4821\nJan to Dec' }],
        flows: seq(
          { from: 'app', to: 'api' },
          { from: 'api', to: 'queue', kind: 'event', label: 'job 71' },
          { from: 'api', to: 'app', kind: 'res', label: '202 · 45 ms' },
        ),
      },
      {
        title: 'A worker does the slow part',
        short: 'Worker',
        tag: 'How it works',
        add: ['w1', 'store'],
        body: `<p>A <b>worker</b> is a program with no customers waiting on it. It asks the queue for the next job, builds the PDF in its own 9 seconds and saves it to the document store.</p>
               <p>Then the app gets a notification: the statement is ready.</p>`,
        key: { label: 'Key idea', text: 'The API and the worker never talk to each other. Either one can be slow or restarted without the other noticing.' },
        status: { w1: 'active', store: 'active', api: 'dim' },
        metrics: { backlog: 0, workers: 1 },
        queues: { queue: 0 },
        notes: [
          { node: 'w1', text: 'build PDF: 9 s\nnobody is waiting' },
          { node: 'app', text: 'Statement ready ✓', tone: 'ok' },
        ],
        flows: seq(
          { from: 'queue', to: 'w1', kind: 'event', label: 'job 71' },
          { from: 'w1', to: 'store', label: 'save 71.pdf', dur: 2200, wait: 600 },
          { burst: 'store', kind: 'res' },
        ),
      },
      {
        title: 'A rush becomes a backlog, not an outage',
        short: 'Rush',
        tag: 'Key idea',
        body: `<p>Tax week again, with ten times the usual exports. The API still answers in 45 ms, because writing a message is cheap.</p>
               <p>The jobs line up in the queue and the worker keeps its steady pace. Statements arrive later than usual, but <b>nobody gets an error</b>.</p>`,
        key: { label: 'Key idea', text: 'A queue turns "too much right now" into "a little later".' },
        status: { queue: 'active', app: 'ok' },
        metrics: { backlog: '1,200' },
        queues: { queue: 1200 },
        notes: [
          { node: 'queue', text: '1,200 jobs waiting\nabout 3 h to clear', tone: 'event' },
          { node: 'w1', text: 'steady: 7 jobs / min' },
        ],
        flows: seq(
          { from: 'app', to: 'api', label: 'exports ×10', dur: 600 },
          { from: 'app', to: 'api', dur: 600, wait: 40 },
          { from: 'app', to: 'api', dur: 600, wait: 40 },
          { from: 'api', to: 'queue', kind: 'event', label: 'enqueue', dur: 600 },
          { from: 'api', to: 'queue', kind: 'event', dur: 600, wait: 40 },
          { from: 'api', to: 'queue', kind: 'event', dur: 600, wait: 40 },
          { from: 'api', to: 'app', kind: 'res', label: '202 · 45 ms', dur: 700 },
          { from: 'queue', to: 'w1', kind: 'event', label: 'one at a time', dur: 1900 },
        ),
      },
      {
        title: 'More workers drain it faster',
        short: 'More workers',
        tag: 'Technique',
        add: ['w2', 'w3'],
        body: `<p>Three hours is too long, so we start two more workers. They all pull from the same queue, and each job goes to <b>exactly one</b> of them.</p>
               <p>Three workers finish about 20 jobs a minute. The backlog is gone in one hour instead of three, and the API did not change at all.</p>`,
        key: { label: 'Rule of thumb', text: 'Watch the age of the oldest job. When it grows, add workers.' },
        status: { w1: 'active', w2: 'active', w3: 'active', api: 'dim' },
        metrics: { workers: 3, backlog: 400 },
        queues: { queue: 400 },
        notes: [{ node: 'queue', text: 'draining:\n20 jobs / min', tone: 'ok' }],
        flows: seq(
          { from: 'queue', to: 'w1', kind: 'event', label: 'one job each' },
          { from: 'queue', to: 'w2', kind: 'event', with: true },
          { from: 'queue', to: 'w3', kind: 'event', with: true },
          { from: 'w1', to: 'store', dur: 1500, wait: 400 },
          { from: 'w2', to: 'store', label: 'save PDF', dur: 1500, with: true },
          { from: 'w3', to: 'store', dur: 1500, with: true },
        ),
      },
      {
        title: 'A worker dies holding a job',
        short: 'Crash',
        tag: 'Failure',
        body: `<p>Worker 3 runs out of memory halfway through <code>job 84</code> and restarts.</p>
               <p>If the queue removed a job the moment it handed it over, job 84 is now gone. No error appears anywhere. One customer simply never gets a statement.</p>`,
        key: { label: 'Question', text: 'Who still knows about a job after the worker that took it has died?' },
        status: { w3: 'error', w1: 'dim', w2: 'dim', store: 'dim', api: 'dim' },
        metrics: { workers: 2, backlog: 3, lost: 1 },
        queues: { queue: 3 },
        notes: [{ node: 'w3', text: 'crashed on page 12\njob 84: gone?', tone: 'bad', side: 'below' }],
        flows: seq(
          { from: 'queue', to: 'w3', kind: 'event', label: 'job 84', dur: 1300 },
          { burst: 'w3', kind: 'error', wait: 500 },
        ),
      },
      {
        title: 'Hide the job, delete it only on "done"',
        short: 'Acks',
        tag: 'Fix',
        body: `<p>The queue does not delete a job when a worker takes it. It <b>hides</b> it for 60 seconds. The worker sends an <b>acknowledgement</b> (ack) when it has finished, and only then is the job deleted.</p>
               <p>Worker 3 never sent one, so job 84 becomes visible again and worker 1 picks it up.</p>`,
        key: { label: 'Key idea', text: 'A job leaves the queue when a worker says it is finished, not when a worker starts it.' },
        status: { w3: 'error', w1: 'ok', w2: 'dim', api: 'dim' },
        metrics: { lost: 0 },
        notes: [{ node: 'queue', text: 'job 84: hidden 60 s\nno ack: visible again' }],
        flows: seq(
          { from: 'queue', to: 'w3', kind: 'event' },
          { burst: 'w3', kind: 'error' },
          { from: 'queue', to: 'w1', kind: 'event', label: 'job 84, again', wait: 800 },
          { from: 'w1', to: 'store', label: 'save 84.pdf', dur: 1500, wait: 300 },
          { from: 'w1', to: 'queue', kind: 'res', label: 'ack' },
        ),
      },
      {
        title: 'The same job can arrive twice',
        short: 'Duplicates',
        tag: 'Concept',
        body: `<p>Worker 1 needs 70 seconds for a very large statement, <code>job 91</code>. The 60 seconds run out, the queue shows the job again, and worker 3 builds it too.</p>
               <p>That is fine, because the file name comes from the job: <code>statements/91.pdf</code>. The second save replaces the same file, and the "ready" notification is sent only once.</p>`,
        key: { label: 'Key idea', text: 'A queue delivers each job at least once. Make running it twice harmless.' },
        status: { w1: 'active', w3: 'active', store: 'ok', w2: 'dim', api: 'dim' },
        metrics: { workers: 3, backlog: 0 },
        queues: { queue: 0 },
        notes: [{ node: 'store', text: '91.pdf saved twice\nstill one file', tone: 'ok' }],
        flows: seq(
          { from: 'queue', to: 'w1', kind: 'event', label: 'job 91' },
          { from: 'queue', to: 'w3', kind: 'event', label: 'job 91, again', wait: 700 },
          { from: 'w1', to: 'store', label: 'save 91.pdf', dur: 1300, wait: 300 },
          { from: 'w3', to: 'store', dur: 1300, wait: 300 },
        ),
      },
      {
        title: 'A job that can never succeed',
        short: 'Poison job',
        tag: 'Failure',
        add: ['dlq'],
        body: `<p><code>Job 97</code> contains a currency code the PDF builder does not know. The worker crashes on it every time, the job comes back, and it crashes the next worker.</p>
               <p>The queue counts deliveries. After 3 tries it moves the job to a <b>dead-letter queue</b> and alerts the on-call engineer. Every other job keeps flowing.</p>`,
        key: { label: 'Key idea', text: 'Retries fix bad luck. They do not fix a bad job, so give bad jobs somewhere to go.' },
        status: { w1: 'error', dlq: 'active', w2: 'dim', w3: 'dim', store: 'dim', api: 'dim' },
        metrics: { dead: 1 },
        queues: { queue: 0, dlq: 1 },
        notes: [
          { node: 'w1', text: 'unknown currency "XBT"\nfails every time', tone: 'bad' },
          { node: 'dlq', text: 'job 97 parked\non-call alerted' },
        ],
        flows: seq(
          { from: 'queue', to: 'w1', kind: 'event', label: 'job 97' },
          { burst: 'w1', kind: 'error' },
          { from: 'queue', to: 'w1', kind: 'event', wait: 300 },
          { burst: 'w1', kind: 'error' },
          { from: 'queue', to: 'w1', kind: 'event', wait: 300 },
          { burst: 'w1', kind: 'error' },
          { from: 'queue', to: 'dlq', kind: 'dead', label: 'after 3 tries', dur: 1400, wait: 300 },
        ),
      },
      {
        title: 'Answer now, work later, lose nothing',
        short: 'Recap',
        tag: 'Recap',
        body: `<p>The app waits <b>45 ms</b> instead of 9 seconds, and a rush becomes a line of jobs instead of a wall of timeouts.</p>
               <p>Workers can be added, crash or run a job twice without losing or doubling anything: acks bring unfinished jobs back, job-named files make repeats harmless, and the dead-letter queue holds the one job that needs a person.</p>`,
        key: { label: 'Take away', text: 'Keep requests short, let a queue hold the work, and make every job safe to retry.' },
        status: { app: 'ok', w1: 'ok', w2: 'ok', w3: 'ok', store: 'ok' },
        notes: [
          { node: 'app', text: 'answered in 45 ms', tone: 'ok' },
          { node: 'dlq', text: '1 job needs a person' },
        ],
        flows: seq(
          { from: 'app', to: 'api', dur: 450 },
          { from: 'api', to: 'queue', kind: 'event', dur: 450, wait: 40 },
          { from: 'api', to: 'app', kind: 'res', dur: 450, wait: 40 },
          { from: 'queue', to: 'w1', kind: 'event', dur: 700, wait: 200 },
          { from: 'queue', to: 'w2', kind: 'event', dur: 700, with: true },
          { from: 'queue', to: 'w3', kind: 'event', dur: 700, with: true },
          { from: 'w1', to: 'store', dur: 800 },
          { from: 'w2', to: 'store', dur: 800, with: true },
          { from: 'w3', to: 'store', dur: 800, with: true },
        ),
      },
    ],
  };
})();
