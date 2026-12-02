/*
 * Big-O: how the work of an algorithm grows with its input.
 * Four jobs run on a list of accounts. Each job has a tray; each cube on a tray is one step of
 * work. The list doubles twice (2, 4, 8 accounts) and the trays show how each job reacts.
 *
 * A tray is as large as its cells, so each list size has its own trays (log2, log4, log8 ...):
 * a step removes one set and adds the next. The trays line up on their right ends and step
 * down toward the viewer, so every name and every count stays in view.
 */
(function () {
  'use strict';

  const size = window.Lessons.traySize;   // half the width and depth of a tray with that many cells
  const GAP = 0.6;                        // floor between two trays: room for one count under the next
  const ROW = size(1, 1).hy;
  const yLog = -(ROW + GAP + ROW), yLin = yLog - (ROW + GAP + ROW);
  const yQuad = (n) => yLin - ROW - GAP - size(n, n).hy;
  // every tray ends at x = 0, so the row of right ends is clear for the counts
  const tray = (label, cols, rows, y, h) => ({ kind: 'tray', label, cols, rows, x: -size(cols, rows).hx, y, h });

  const nodes = { one: tray('O(1)', 1, 1, 0, 0.6) };
  const sizes = { 2: 1, 4: 2, 8: 3 };   // list size -> steps of the halving search
  for (const n of [2, 4, 8]) {
    nodes['log' + n] = tray('O(log n)', sizes[n], 1, yLog, 1.5);
    nodes['lin' + n] = tray('O(n)', n, 1, yLin, 2.4);
    nodes['quad' + n] = tray('O(n²)', n, n, yQuad(n), 3.3);
  }
  const set = (n) => ['log' + n, 'lin' + n, 'quad' + n];
  const steps = (k) => k + (k === 1 ? ' step' : ' steps');

  // The four counts and the list size, as tags. `focus` is the tray a step is about.
  function tags(n, focus) {
    const tone = (id) => (!focus ? 'plain' : id === focus ? 'accent' : 'quiet');
    return [
      { node: 'quad' + n, side: 'above', text: 'n = ' + n, tone: 'accent' },
      { node: 'quad' + n, text: steps(n * n), tone: tone('quad') },
      { node: 'lin' + n, text: steps(n), tone: tone('lin') },
      { node: 'log' + n, text: steps(sizes[n]), tone: tone('log') },
      { node: 'one', text: steps(1), tone: tone('one') },
    ];
  }
  const counts = (n) => ({ one: '1', log: String(sizes[n]), lin: String(n), quad: String(n * n) });
  const spotlight = (focus) => {
    const out = {};
    for (const id of ['one', 'log8', 'lin8', 'quad8']) out[id] = id.replace('8', '') === focus ? 'active' : 'dim';
    return out;
  };

  window.LESSON = {
    title: 'Big-O: how work grows',
    eyebrow: 'Algorithms · Foundations',
    summary: 'Four jobs on a list of accounts. Double the list twice and watch what each job has to do.',
    minutes: 4,
    level: 'Beginner',
    theme: 'coral',
    changes: false,

    nodes,

    code: {
      title: 'Pseudocode',
      lines: [
        'get(accounts, i):',
        '    return accounts[i]',
        '',
        'find(sorted, id):',
        '    repeat: check the middle one,',
        '            keep the half with id',
        '',
        'total(accounts):',
        '    for each account:',
        '        add its balance',
        '',
        'has_duplicate(accounts):',
        '    for each account a:',
        '        for each other account b:',
        '            compare a and b',
      ],
    },

    table: { title: 'Steps taken' },
    metrics: [
      { id: 'one', label: 'O(1)', sub: 'constant' },
      { id: 'log', label: 'O(log n)', sub: 'logarithmic' },
      { id: 'lin', label: 'O(n)', sub: 'linear' },
      { id: 'quad', label: 'O(n²)', sub: 'quadratic' },
    ],

    steps: [
      {
        title: 'Count the work, not the clock',
        short: 'Count the work',
        tag: 'Idea',
        add: ['one'].concat(set(2)),
        body: '<p>A fast laptop and a slow server give different timings for the same code. So we do not time an algorithm. We <b>count the steps</b> it takes, and ask how that count changes with the size of the input, <i>n</i>.</p><p>Here are four jobs on a list of 2 accounts. Every cube is one step of work.</p>',
        key: { label: 'Notice', text: 'With 2 accounts the four jobs cost almost the same. Small inputs hide the difference.' },
        metrics: counts(2),
        tableNote: 'Steps for a list of 2 accounts.',
        notes: tags(2),
      },
      {
        title: 'Double the list',
        tag: 'Grow',
        remove: set(2),
        add: set(4),
        body: '<p>Now the list holds 4 accounts. One tray did not change at all. One gained a single cube. One doubled. One is four times as large.</p><p>How a job reacts when its input grows is the thing Big-O describes.</p>',
        metrics: counts(4),
        tableNote: 'Steps for a list of 4 accounts.',
        notes: tags(4),
      },
      {
        title: 'Double it again',
        tag: 'Grow',
        remove: set(4),
        add: set(8),
        body: '<p>8 accounts. Each job repeats its own habit: no change, one more, twice as many, four times as many.</p><p>Big-O keeps only that habit. A job that takes 2n steps and one that takes n + 5 both grow in step with n, so both are written <b>O(n)</b>.</p>',
        key: { label: 'Say it as', text: 'O(n) reads as "the work grows in step with n".' },
        metrics: counts(8),
        tableNote: 'Steps for a list of 8 accounts.',
        notes: tags(8),
      },
      {
        title: 'O(1): the same every time',
        short: 'O(1): constant',
        tag: 'Constant',
        body: '<p>Reading an account by its position is one step, for 8 accounts or 8 million. The size of the list never enters into it.</p><p>Nothing grows more slowly than this.</p>',
        code: [1, 2],
        row: 'one',
        status: spotlight('one'),
        notes: tags(8, 'one'),
      },
      {
        title: 'O(log n): halve what is left',
        short: 'O(log n): halving',
        tag: 'Logarithmic',
        body: '<p>To find an id in a sorted list, check the middle account and throw away the half that cannot hold it. Each check halves what is left.</p><p>Doubling the list adds just <b>one</b> more check. A million accounts need about 20, a billion about 30.</p>',
        code: [4, 5, 6],
        row: 'log',
        status: spotlight('log'),
        notes: tags(8, 'log'),
      },
      {
        title: 'O(n): once per item',
        short: 'O(n): linear',
        tag: 'Linear',
        body: '<p>Adding up every balance means touching each account once. Twice the accounts, twice the work.</p><p>When every item has to be looked at, this is the best any algorithm can do.</p>',
        code: [8, 9, 10],
        row: 'lin',
        status: spotlight('lin'),
        notes: tags(8, 'lin'),
      },
      {
        title: 'O(n²): every pair',
        short: 'O(n²): quadratic',
        tag: 'Quadratic',
        body: '<p>Checking for duplicates by comparing every account with every other one is a loop inside a loop. Twice the accounts, <b>four times</b> the work.</p><p>8 accounts are no trouble. A million accounts mean a trillion comparisons.</p>',
        key: { label: 'Rule of thumb', text: 'A loop inside a loop over the same list is the first place to look when code is slow.' },
        code: [12, 13, 14, 15],
        row: 'quad',
        status: spotlight('quad'),
        notes: tags(8, 'quad'),
      },
      {
        title: 'Read the shape, not the number',
        short: 'Read the shape',
        tag: 'Recap',
        body: '<p>The four trays are four shapes of growth. To place an algorithm, ask one question: <b>what happens to the work when the input doubles?</b></p><p>Nothing: O(1). One more step: O(log n). Double: O(n). Four times: O(n²).</p>',
        key: { label: 'At a million accounts', text: '1 step, about 20 steps, a million steps, a trillion steps.' },
        tableNote: 'Steps for a list of 8 accounts. The gap widens with every doubling.',
        notes: tags(8),
      },
    ],
  };
})();
