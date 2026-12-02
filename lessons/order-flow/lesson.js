/*
 * Life of an Order: what happens after a customer taps "Place order".
 * Lesson format: see references/lesson-format.md in the system-lessons skill.
 */
(function () {
  const seq = window.Lessons.seq;

  window.LESSON = {
    title: 'Life of an Order',
    eyebrow: 'Checkout platform · Lesson 1',
    summary: 'Follow order #4821 from the Place order button to the payment provider, and see what keeps checkout fast and every charge safe.',
    minutes: 8,
    level: 'Onboarding',

    nodes: {
      browser: { kind: 'client', x: 0, y: 0, label: 'Browser' },
      gateway: { kind: 'service', x: 5.4, y: 0, label: 'API gateway' },
      orders: { kind: 'service', x: 5.4, y: 5.8, label: 'Order service' },
      db: { kind: 'db', x: 12.2, y: 5.8, label: 'Orders DB' },
      bus: { kind: 'queue', x: 12.2, y: 0, hx: 3.3, hy: 0.62, label: 'Event bus' },
      dlq: { kind: 'dlq', x: 19.5, y: -4.8, label: 'Dead letters' },
      payment: { kind: 'worker', x: 9.9, y: -4.8, label: 'Payment worker' },
      inventory: { kind: 'worker', x: 14.9, y: -4.8, label: 'Inventory worker' },
      email: { kind: 'worker', x: 19.3, y: 0, label: 'Email worker' },
      psp: { kind: 'external', x: 9.9, y: -14.1, label: 'Payment provider' },
    },

    links: [
      { from: 'browser', to: 'gateway' },
      { from: 'gateway', to: 'orders' },
      { from: 'orders', to: 'db' },
      { from: 'db', to: 'bus', style: 'async' },
      { from: 'bus', to: 'payment', style: 'async' },
      { from: 'bus', to: 'inventory', style: 'async' },
      { from: 'bus', to: 'email', style: 'async' },
      { from: 'payment', to: 'psp', style: 'external' },
      { from: 'inventory', to: 'dlq', style: 'dead' },
    ],

    metrics: [
      { id: 'wait', label: 'Customer waits', unit: 'ms' },
      { id: 'events', label: 'Events published' },
      { id: 'retries', label: 'Payment retries' },
      { id: 'charged', label: 'Times charged' },
      { id: 'dead', label: 'Dead letters' },
    ],

    learn: [
      { text: 'Why the customer only waits for the fast part', step: 4 },
      { text: 'The outbox pattern: save and publish without gaps', step: 5 },
      { text: 'Fan-out: one event, many independent workers', step: 6 },
      { text: 'Retries with backoff for flaky dependencies', step: 8 },
      { text: 'Idempotency: a duplicate never charges twice', step: 9 },
      { text: 'Dead-letter queues for messages that never succeed', step: 10 },
    ],

    steps: [
      {
        title: 'The customer taps Place order',
        short: 'Place order',
        tag: 'Problem',
        add: ['browser', 'gateway'],
        body: `<p>Customers say checkout sometimes feels slow, and once in a while a card gets charged twice.</p>
               <p>Let's follow one order, <code>#4821</code>, through the system and see where the time goes and where things can break.</p>`,
        key: { label: 'Key idea', text: 'Every checkout is one HTTP request that starts a lot of work behind the scenes.' },
        status: { browser: 'active' },
        notes: [{ node: 'browser', text: 'cart: 2 items\ntotal: $42.00' }],
        flows: seq({ from: 'browser', to: 'gateway', label: 'POST /orders', dur: 1300 }),
      },
      {
        title: 'The gateway checks who is asking',
        short: 'Gateway',
        tag: 'How it works',
        add: ['orders'],
        body: `<p>The API gateway is the front door. It verifies the session token, applies a rate limit, and routes the request to the order service.</p>
               <p>This takes about <b>8 ms</b>. Nothing slow happens here.</p>`,
        status: { gateway: 'active' },
        metrics: { wait: 8 },
        notes: [{ node: 'gateway', text: '✓ token valid\n✓ under rate limit\n→ route to orders' }],
        flows: seq(
          { from: 'browser', to: 'gateway', label: 'POST /orders' },
          { from: 'gateway', to: 'orders', label: 'POST /orders' },
        ),
      },
      {
        title: 'Save the order and the event together',
        short: 'Save + outbox',
        tag: 'Technique',
        add: ['db'],
        body: `<p>The order service writes two rows in <b>one database transaction</b>: the order itself with status <code>PENDING</code>, and an <code>OrderPlaced</code> row in an <b>outbox</b> table.</p>
               <p>If the service published to the event bus directly and crashed halfway, we could end up with an order nobody processes, or an event for an order that does not exist.</p>`,
        key: { label: 'Key idea', text: 'One transaction means both rows exist or neither does. There is no gap to fall into.' },
        status: { orders: 'active', db: 'active' },
        metrics: { wait: 23 },
        notes: [{ node: 'db', text: 'orders   #4821  PENDING\noutbox   OrderPlaced' }],
        flows: seq(
          { from: 'orders', to: 'db', label: 'BEGIN · INSERT ×2', dur: 1200 },
          { from: 'db', to: 'orders', kind: 'res', label: 'COMMIT', dur: 1000 },
        ),
      },
      {
        title: 'Answer right away: 202 Accepted',
        short: 'Respond fast',
        tag: 'Key idea',
        body: `<p>The order is safely stored, so the service answers now with <code>202 Accepted</code>. It does <b>not</b> wait for payment, stock or email.</p>
               <p>The customer sees a confirmation after about <b>31 ms</b>, no matter how slow the payment provider is today.</p>`,
        key: { label: 'Rule of thumb', text: 'Keep only the work that must succeed before you answer on the request path. Everything else happens afterwards.' },
        status: { browser: 'ok', orders: 'active' },
        metrics: { wait: 31 },
        notes: [{ node: 'browser', text: 'Order #4821 received\nWe\'ll email you shortly', tone: 'ok' }],
        flows: seq(
          { from: 'orders', to: 'gateway', kind: 'res', label: '202 Accepted' },
          { from: 'gateway', to: 'browser', kind: 'res', label: '202 Accepted' },
        ),
      },
      {
        title: 'A relay publishes the event',
        short: 'Publish event',
        tag: 'How it works',
        add: ['bus'],
        body: `<p>A small relay process reads new rows from the outbox about every 100 ms and publishes them to the event bus. Once the bus confirms, the relay marks the row as sent.</p>
               <p>If the relay crashes, it just reads the same rows again on restart. Nothing is lost.</p>`,
        status: { bus: 'active' },
        metrics: { events: 1 },
        queues: { bus: 1 },
        notes: [{ node: 'db', text: 'relay: poll outbox\nevery 100 ms' }],
        flows: seq({ from: 'db', to: 'bus', kind: 'event', label: 'OrderPlaced #4821', dur: 1500 }),
      },
      {
        title: 'One event, three teams',
        short: 'Fan-out',
        tag: 'Concept',
        add: ['payment', 'inventory', 'email'],
        body: `<p>Three workers subscribe to <code>OrderPlaced</code>, each with its own consumer group. They each get their own copy and work in parallel.</p>
               <p>The order service doesn't know they exist. A team can add a new consumer, such as fraud checks, without changing checkout.</p>`,
        key: { label: 'Key idea', text: 'The producer says what happened. Consumers decide what to do about it.' },
        status: { payment: 'active', inventory: 'active', email: 'active' },
        queues: { bus: 0 },
        notes: [
          { node: 'inventory', text: 'reserve 2 items ✓', side: 'above', tone: 'ok' },
          { node: 'email', text: 'confirmation sent ✓', side: 'above', dx: 24, tone: 'ok' },
        ],
        flows: seq(
          { from: 'bus', to: 'payment', kind: 'event', label: 'OrderPlaced' },
          { from: 'bus', to: 'inventory', kind: 'event', with: true },
          { from: 'bus', to: 'email', kind: 'event', with: true },
        ),
      },
      {
        title: 'The payment provider times out',
        short: 'Timeout',
        tag: 'Failure',
        add: ['psp'],
        body: `<p>The payment worker asks the provider to charge $42.00. No answer comes back within 3 seconds.</p>
               <p>Now we have a hard question: <b>did the charge go through or not?</b> Retrying blindly is how customers get charged twice.</p>`,
        status: { payment: 'error', inventory: 'dim', email: 'dim' },
        metrics: { retries: 0, charged: 0 },
        notes: [{ node: 'payment', text: 'no answer after 3 s\ncharged? unknown', side: 'above', tone: 'bad' }],
        flows: seq(
          { from: 'payment', to: 'psp', label: 'charge $42 · key ord-4821', dur: 1500 },
          { from: 'psp', to: 'payment', kind: 'error', label: 'timeout', dur: 1300, wait: 500 },
        ),
      },
      {
        title: 'Retry with backoff, using the same key',
        short: 'Retry',
        tag: 'Fix',
        body: `<p>The worker retries after 1 s, then 2 s, adding a little random jitter so thousands of workers don't retry at the same moment.</p>
               <p>Every attempt sends the same <b>idempotency key</b>, <code>ord-4821</code>. The provider remembers the key, so even if the first attempt did go through, the card is charged once.</p>`,
        key: { label: 'Key idea', text: 'Retries are safe only when the receiver can recognise a repeat.' },
        status: { payment: 'ok', psp: 'active', inventory: 'dim', email: 'dim' },
        metrics: { retries: 2, charged: 1 },
        notes: [{ node: 'psp', text: 'key ord-4821\nseen? charge once', side: 'below' }],
        flows: seq(
          { from: 'payment', to: 'psp', label: 'retry 1 · after 1 s', dur: 1000 },
          { from: 'psp', to: 'payment', kind: 'error', label: '503', dur: 900 },
          { from: 'payment', to: 'psp', label: 'retry 2 · after 2 s', dur: 1000, wait: 700 },
          { from: 'psp', to: 'payment', kind: 'res', label: '200 charged', dur: 1000 },
        ),
      },
      {
        title: 'The same event arrives twice',
        short: 'Duplicate',
        tag: 'Concept',
        body: `<p>Event buses deliver <b>at least once</b>. After a rebalance, the payment worker receives <code>OrderPlaced #4821</code> again.</p>
               <p>Before doing anything, the worker checks its table of processed events. It has already handled this one, so it acknowledges the message and skips it. Times charged stays at 1.</p>`,
        key: { label: 'Key idea', text: 'Assume every message can arrive twice, and make handling it twice harmless.' },
        status: { payment: 'ok', inventory: 'dim', email: 'dim', psp: 'dim' },
        queues: { bus: 1 },
        notes: [{ node: 'payment', text: 'seen #4821 before\n→ ack and skip', side: 'above', tone: 'ok' }],
        flows: seq({ from: 'bus', to: 'payment', kind: 'event', label: '#4821 (again)', dur: 1500 }),
      },
      {
        title: 'When retries run out: dead letters',
        short: 'Dead letters',
        tag: 'Failure',
        add: ['dlq'],
        body: `<p>Another order, <code>#4833</code>, carries a product code the inventory worker can't read. It fails every time, no matter how often we retry.</p>
               <p>After 5 attempts the worker moves the message to a <b>dead-letter queue</b> and alerts the on-call engineer. The other messages keep flowing.</p>`,
        status: { inventory: 'error', dlq: 'active', payment: 'dim', email: 'dim', psp: 'dim' },
        queues: { bus: 0, dlq: 1 },
        metrics: { dead: 1 },
        notes: [
          { node: 'inventory', text: 'unknown SKU "X-0\'9"\nattempt 5 of 5', side: 'above', tone: 'bad' },
          { node: 'dlq', text: '1 message parked\non-call alerted', side: 'above' },
        ],
        flows: seq(
          { from: 'bus', to: 'inventory', kind: 'event', label: '#4833' },
          { burst: 'inventory', kind: 'error' },
          { from: 'bus', to: 'inventory', kind: 'event', wait: 300 },
          { burst: 'inventory', kind: 'error' },
          { from: 'inventory', to: 'dlq', kind: 'dead', dur: 1400, wait: 300 },
        ),
      },
      {
        title: 'Where the time really goes',
        short: 'Recap',
        tag: 'Recap',
        body: `<p>The customer waited <b>31 ms</b>: gateway, one transaction, one response. Payment took over 3 seconds and a retry, but that happened after the customer already had a confirmation.</p>
               <p>The outbox makes sure no order is forgotten, idempotency keys make retries and duplicates safe, and the dead-letter queue catches the messages that can never succeed.</p>`,
        key: { label: 'Take away', text: 'Do the minimum on the request path, publish reliably, and make every consumer safe to run twice.' },
        status: { browser: 'ok', payment: 'ok', inventory: 'ok', email: 'ok' },
        queues: { dlq: 1 },
        notes: [
          { node: 'browser', text: 'waited 31 ms', tone: 'ok' },
          { node: 'psp', text: 'charged once,\n3.4 s later', side: 'below' },
        ],
        flows: seq(
          { from: 'browser', to: 'gateway', dur: 450 },
          { from: 'gateway', to: 'orders', dur: 450, wait: 40 },
          { from: 'orders', to: 'db', dur: 450, wait: 40 },
          { from: 'db', to: 'orders', kind: 'res', dur: 450, wait: 40 },
          { from: 'orders', to: 'gateway', kind: 'res', dur: 450, wait: 40 },
          { from: 'gateway', to: 'browser', kind: 'res', dur: 450, wait: 40 },
          { from: 'db', to: 'bus', kind: 'event', dur: 800, wait: 200 },
          { from: 'bus', to: 'payment', kind: 'event', dur: 700 },
          { from: 'bus', to: 'inventory', kind: 'event', dur: 700, with: true },
          { from: 'bus', to: 'email', kind: 'event', dur: 700, with: true },
          { from: 'payment', to: 'psp', dur: 800 },
          { from: 'psp', to: 'payment', kind: 'res', dur: 800 },
        ),
      },
    ],
  };
})();
