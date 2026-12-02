/*
 * Getting an answer you can rely on (Pydantic AI, lesson 3).
 * Text comes from script.json, the picture from scene-plan.json. Nothing here is invented.
 * Lesson format: see references/lesson-format.md in the system-lessons skill.
 */
(function () {
  'use strict';

  const seq = window.Lessons.seq;
  const size = window.Lessons.traySize;

  // Script paragraphs, word for word. Text in backticks becomes <code>.
  const body = (...paragraphs) => paragraphs
    .map((text) => '<p>' + text.replace(/`([^`]+)`/g, '<code>$1</code>') + '</p>')
    .join('');

  // The line of lessons 1 and 2: program, agent, model.
  const AX = 7.6;                                  // the agent's grid line
  const retry = size(1, 1), request = size(10, 5);
  const trayRight = AX + retry.hx;               // both trays end on the same line
  const retryY = 6.2;
  const requestY = retryY + retry.hy + 1.1 + request.hy;

  window.LESSON = {
    title: 'Getting an answer you can rely on',
    eyebrow: 'Pydantic AI',
    summary: 'How do you make an agent return data your program can trust, without letting a run go on forever?',
    level: 'Beginner',
    theme: 'kit',
    changes: false,

    nodes: {
      program: { kind: 'service', x: 0, y: 0, label: 'Support program' },
      agent: { kind: 'agent', x: AX, y: 0, label: 'Agent' },
      model: { kind: 'language-model', x: AX * 2, y: 0, label: 'Model (LLM)' },
      shape: { kind: 'schema', x: AX - 4.6, y: -5.4, label: 'SupportOutput' },
      validator: { kind: 'guardrail', x: AX, y: -6.6, label: 'Output validator' },
      retries: { kind: 'tray', label: 'Output retries', cols: 1, rows: 1, x: trayRight - retry.hx, y: retryY, h: 1.5 },
      requests: { kind: 'tray', label: 'request_limit', cols: 10, rows: 5, x: trayRight - request.hx, y: requestY, h: 0.6 },
    },

    links: [
      { from: 'program', to: 'agent', style: 'call-and-reply' },
      { from: 'agent', to: 'model', style: 'external-call' },
      { from: 'agent', to: 'validator', style: 'call-and-reply' },
    ],

    code: {
      title: 'Python',
      keywords: ['def', 'raise'],
      lines: [
        'agent = Agent(model, output_type=SupportOutput)',
        '@agent.output_validator',
        'def check(output):',
        "    raise ModelRetry('...')",
      ],
    },

    table: { title: 'Facts' },
    metrics: [
      { id: 'type', label: 'Output type' },
      { id: 'valid', label: 'Validation' },
      { id: 'own', label: 'Your validator' },
      { id: 'retry', label: 'Output retries' },
      { id: 'limit', label: 'Request limit' },
    ],

    learn: [
      { text: 'What the output retry budget defaults to', step: 6 },
      { text: 'The default <code>request_limit</code>', step: 7 },
      { text: 'What happens when a run hits a usage limit', step: 8 },
    ],

    steps: [
      {
        title: 'Text is hard to use',
        short: 'Plain text',
        tag: 'Problem',
        add: ['program', 'agent', 'model'],
        body: body(
          "A bank support agent answers a customer. Your program must then decide what to do next.",
          "So far the support agent has specified no type for its output. In that case any plain text response from the model will be used as the output data. The support program would have to guess what the text means.",
        ),
        status: { program: 'error' },
        metrics: { type: 'plain text' },
        row: 'type',
        notes: [{ node: 'program', text: 'has to guess\nthe meaning', tone: 'bad' }],
        flows: seq(
          { from: 'model', to: 'agent', kind: 'response', label: 'plain text', dur: 1300 },
          { from: 'agent', to: 'program', kind: 'response', label: 'plain text', dur: 1300 },
        ),
      },
      {
        title: 'Ask for a shape',
        short: 'A shape',
        tag: 'Fix',
        add: ['shape'],
        body: body(
          "So give the support agent a shape to fill, called an output type. The `Agent` class constructor takes an `output_type` argument.",
          "It supports simple scalar types, list and dict types, dataclasses and Pydantic models, as well as type unions. The support agent uses a Pydantic model named `SupportOutput`.",
          "<em>General background, not from the documentation:</em> In Pydantic, a model is a description of the fields a piece of data must have. It is not a language model.",
        ),
        code: [1],
        status: { shape: 'active', program: 'dim', model: 'dim' },
        metrics: { type: 'SupportOutput' },
        row: 'type',
        notes: [{ node: 'shape', text: 'the output type', tone: 'accent' }],
      },
      {
        title: 'The model must comply',
        short: 'Must comply',
        tag: 'How it works',
        body: body(
          "The support agent's output types do not include `str`. Then the model is forced to return structured data or call an output function, which this course leaves out.",
          "By default, Pydantic AI leverages the model's tool calling capability, seen last lesson: the output schema is provided to the model as the parameters schema of a special output tool.",
          "<em>General background, not from the documentation:</em> Structured data is data with named fields, as opposed to free text. A schema is a precise description of those fields.",
        ),
        status: { model: 'active', program: 'dim' },
        row: 'type',
        notes: [{ node: 'model', text: 'must return\nstructured data' }],
        flows: seq(
          { from: 'agent', to: 'model', kind: 'request', label: 'output tool schema', dur: 1400 },
          { from: 'model', to: 'agent', kind: 'response', label: 'structured data', dur: 1400, wait: 400 },
        ),
      },
      {
        title: 'Checked on arrival',
        short: 'Checked',
        tag: 'Key idea',
        body: body(
          "Pydantic validates the data returned by the model. In the bank support example, the response from the agent is guaranteed to be a `SupportOutput`.",
          "If validation of the output fails, the agent is prompted to try again. So the support program can rely on the shape.",
        ),
        key: { label: 'Key idea', text: 'In the bank support example, the response is guaranteed to be a <code>SupportOutput</code>.' },
        status: { agent: 'active', program: 'ok' },
        metrics: { valid: 'validates the data' },
        row: 'valid',
        notes: [
          { node: 'agent', text: 'validates the data' },
          { node: 'agent', text: 'validation failed', tone: 'bad' },
        ],
        flows: seq(
          { from: 'model', to: 'agent', kind: 'response' },
          { burst: 'agent', kind: 'failure' },
          { from: 'agent', to: 'model', kind: 'failure', label: 'try again', wait: 300 },
          { from: 'model', to: 'agent', kind: 'response', wait: 300 },
          { burst: 'agent', kind: 'response' },
          { from: 'agent', to: 'program', kind: 'response', label: 'SupportOutput', dur: 1300 },
        ),
      },
      {
        title: 'Add your own check',
        short: 'Your own check',
        tag: 'Technique',
        add: ['validator'],
        body: body(
          "Some checks are inconvenient or impossible in Pydantic validators, in particular when the validation requires IO and is asynchronous. For the support agent, validation functions can be added with the `agent.output_validator` decorator.",
          "A validator can raise `ModelRetry`. Each `ModelRetry` raised in an output validator consumes a unit of the run's output retry budget.",
          "<em>General background, not from the documentation:</em> To raise an exception is how Python code signals a problem to the code that called it.",
        ),
        code: [2, 3, 4],
        status: { validator: 'active', program: 'dim', model: 'dim' },
        metrics: { own: 'ModelRetry' },
        row: 'own',
        notes: [{ node: 'validator', text: 'raises ModelRetry', tone: 'accent' }],
        flows: seq(
          { from: 'agent', to: 'validator', dur: 1300 },
          { from: 'validator', to: 'agent', kind: 'failure', label: 'ModelRetry', dur: 1300, wait: 400 },
        ),
      },
      {
        title: 'Retries are a budget',
        short: 'Retry budget',
        tag: 'Limit',
        tone: 'event',
        add: ['retries'],
        body: body(
          "For the support agent, each `ModelRetry` raised in an output validator consumes a unit of the run's output retry budget, which defaults to `1` and can be set on the agent.",
          "So with the default, a single retry uses up the budget. How an exhausted budget is handled differs by kind of output; this course leaves that to the documentation.",
        ),
        counts: { retries: 1 },
        status: { retries: 'active', program: 'dim', shape: 'dim' },
        metrics: { retry: '1' },
        row: 'retry',
        notes: [
          { node: 'retries', text: 'defaults to 1', tone: 'accent' },
        ],
        flows: seq(
          { from: 'validator', to: 'agent', kind: 'failure', label: 'ModelRetry', dur: 1300 },
          { from: 'agent', to: 'model', kind: 'failure', label: 'try again', dur: 1300, wait: 400 },
        ),
      },
      {
        title: 'A ceiling on the run',
        short: 'A ceiling',
        tag: 'Limit',
        tone: 'event',
        add: ['requests'],
        body: body(
          "A second guard covers the support agent's whole run. `request_limit` bounds the number of model turns. With no `usage_limits`, a run gets the default, whose `request_limit` is 50.",
          "A run that hits a limit raises `UsageLimitExceeded` instead of returning a result. Restricting requests can be useful in preventing infinite loops or excessive tool calling.",
        ),
        counts: { retries: 0, requests: 50 },
        status: { requests: 'active', validator: 'dim', retries: 'dim', program: 'dim', shape: 'dim' },
        metrics: { retry: 0, limit: '50' },
        row: 'limit',
        tableNote: 'Each model turn uses one.',
        notes: [{ node: 'requests', text: 'default request_limit: 50', tone: 'accent' }],
        flows: seq(
          { from: 'agent', to: 'model', dur: 600 },
          { from: 'model', to: 'agent', kind: 'response', dur: 600 },
          { from: 'agent', to: 'model', dur: 600, wait: 200 },
          { from: 'model', to: 'agent', kind: 'response', dur: 600 },
          { from: 'agent', to: 'model', dur: 600, wait: 200 },
          { from: 'model', to: 'agent', kind: 'response', dur: 600 },
        ),
      },
      {
        title: 'What reliability costs',
        short: 'The cost',
        tag: 'Recap',
        body: body(
          "The support program now gets a `SupportOutput`, not text it must guess at. A run that hits a limit raises `UsageLimitExceeded` instead of returning a result.",
          "The cost: a run that reaches its `request_limit` raises instead of returning output, even when the model has already gathered what it needs. A limit can cut a good run short.",
        ),
        counts: { requests: 0 },
        status: { program: 'error', validator: 'dim', retries: 'dim', shape: 'dim', model: 'dim' },
        metrics: { limit: 0 },
        row: 'limit',
        tableNote: 'A limit can cut a good run short.',
        notes: [{ node: 'program', text: 'gets an error,\nnot a guess', tone: 'bad', side: 'left' }],
        flows: seq(
          { burst: 'agent', kind: 'failure' },
          { from: 'agent', to: 'program', kind: 'failure', label: 'UsageLimitExceeded', dur: 1500, wait: 300 },
        ),
      },
    ],
  };
})();
