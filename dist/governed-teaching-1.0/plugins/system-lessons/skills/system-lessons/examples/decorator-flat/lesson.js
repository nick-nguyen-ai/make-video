/*
 * A code film in the flat view, for engineers: real Python on screen, its console the real output
 * (code-runs.js, written by scripts/code_runs.py), a diagram step between the code steps. Its spoken
 * claims are grounded in the local Python documentation (grounding.md, scripts/grounding_check.py).
 * Film: video/examples/decorator-flat (narration and beats).
 * Lesson format: see references/lesson-format.md in the system-lessons skill.
 */
(function () {
  const seq = window.Lessons.seq;
  const LOG = [
    'def log(func):',
    '    def wrapper(*args, **kwargs):',
    '        print("calling", func.__name__)',
    '        return func(*args, **kwargs)',
    '    return wrapper',
    '',
    '@log',
    'def greet(name):',
    '    return f"Hello, {name}!"',
  ];

  window.LESSON = {
    title: 'A decorator wraps a function',
    eyebrow: 'Python',
    summary: 'How @log logs every call of greet without changing greet.',
    minutes: 1,
    level: 'Engineers',
    theme: 'kit',
    view: 'flat',

    nodes: {
      caller: { kind: 'function', x: 0, y: 0, label: 'caller' },
      wrap: { kind: 'boundary-area', label: 'log', holds: ['greet'] },
      greet: { kind: 'function', x: 6, y: 0, label: 'greet' },
    },
    links: [
      { from: 'caller', to: 'greet', style: 'call-and-reply' },
    ],

    steps: [
      {
        title: 'A plain function',
        short: 'greet',
        tag: 'Start',
        scene: {
          kind: 'code',
          file: 'greet.py',
          lines: ['def greet(name):', '    return f"Hello, {name}!"'],
          console: { run: ['greet("Ana")'] },
        },
        body: '<p>Here is a plain Python function, <code>greet</code>. Called with a name, it returns a greeting.</p>',
      },
      {
        title: 'Wrap it, do not edit it',
        short: 'Wrap',
        tag: 'Concept',
        add: ['caller', 'wrap', 'greet'],
        body: '<p>To log every call without editing <code>greet</code>, we wrap it. A decorator is a function that returns another function.</p>',
        status: { greet: 'ok' },
        notes: [{ node: 'greet', text: 'not edited' }],
        flows: seq(
          { from: 'caller', to: 'greet', kind: 'request' },
          { from: 'greet', to: 'caller', kind: 'response' },
        ),
      },
      {
        title: '@log goes on top',
        short: '@log',
        tag: 'How it works',
        scene: { kind: 'code', file: 'greet.py', lines: LOG, mark: 7 },
        body: '<p>Our decorator, <code>log</code>, returns <code>wrapper</code>. The wrapper prints a line, then calls the original function. Writing <code>@log</code> above <code>greet</code> is the same as <code>greet = log(greet)</code>.</p>',
      },
      {
        title: 'Every call is logged',
        short: 'Run it',
        tag: 'Result',
        tone: 'ok',
        transition: 'cut',
        scene: { kind: 'code', file: 'greet.py', lines: LOG, mark: 3, console: { run: ['greet("Ana")'] } },
        body: '<p>Call <code>greet</code> again. It prints the line first, then returns the same greeting.</p>',
      },
    ],
  };
})();
