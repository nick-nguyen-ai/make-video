/*
 * How an agent uses a tool. Text from script.json, pictures from scene-plan.json.
 * Lesson format: see references/lesson-format.md in the system-lessons skill.
 */
(function () {
  'use strict';
  const seq = window.Lessons.seq;

  const BACK = -5.6;    // the row of tools behind the agent
  const FRONT = 5;      // the row in front: the retries tray and the messages lane

  window.LESSON = {
    title: 'How an agent uses a tool',
    eyebrow: 'Pydantic AI - How agents work',
    summary: 'How does an agent get something done that a model cannot do by itself?',
    level: 'Beginner',
    theme: 'coral',
    changes: false,

    nodes: {
      program: { kind: 'client', x: 0, y: 0, label: 'Dice game' },
      agent: { kind: 'service', x: 6, y: 0, label: 'Agent' },
      model: { kind: 'external', x: 14.4, y: 0, label: 'Model (LLM)' },
      roll: { kind: 'worker', x: 6, y: BACK, label: 'roll_dice()' },
      name: { kind: 'worker', x: 11.2, y: BACK, label: 'get_player_name()' },
      messages: { kind: 'queue', x: 10.2, y: FRONT, hx: 2.5, hy: 0.62, label: 'Messages of this run' },
      retries: { kind: 'tray', x: 4.4, y: FRONT, cols: 1, rows: 1, h: 0.6, label: 'Retries' },
    },

    links: [
      { from: 'program', to: 'agent' },
      { from: 'agent', to: 'model', style: 'external' },
      { from: 'agent', to: 'roll' },
      { from: 'agent', to: 'name', bend: 'none' },
    ],

    code: {
      title: 'The dice tool',
      keywords: ['def'],
      lines: [
        '@agent.tool_plain',
        'def roll_dice():',
        '    """Roll a die and return the result."""',
        '    ...',
      ],
    },

    table: { title: 'Facts so far' },
    metrics: [
      { id: 'tool', label: 'Tool' },
      { id: 'registered', label: 'Registered with' },
      { id: 'model', label: 'Model' },
      { id: 'agent', label: 'Agent' },
      { id: 'toolreturn', label: 'Tool return' },
      { id: 'retries', label: 'Retries' },
    ],

    learn: [
      { text: 'Which decorator registers a tool that does not need the agent context', step: 3 },
      { text: 'Who runs a tool: the model or the agent', step: 5 },
      { text: 'The default retry count', step: 8 },
    ],

    steps: [
      {
        title: 'The model has no dice',
        short: 'No dice',
        tag: 'Problem',
        add: ['program', 'agent', 'model'],
        body: '<p>The dice game from the last lesson has a problem. The player guessed a number, and now a die must be rolled.</p>'
          + '<p>The model can only write a reply. If it wrote a roll itself, nothing would really have been rolled.</p>'
          + '<p><em>General background, not from the documentation:</em> A language model produces text. It cannot run your code or look anything up unless something does that for it.</p>',
        status: { program: 'active', model: 'error' },
        notes: [{ node: 'model', text: 'can only write a reply', tone: 'bad' }],
      },
      {
        title: 'A tool is a function',
        short: 'A tool',
        tag: 'Concept',
        add: ['roll'],
        body: '<p>Function tools are the answer. They provide a mechanism for models to perform actions and retrieve extra information to help them generate a response.</p>'
          + '<p>They are functions that the LLM may call. For the dice game, a small Python function rolls the die.</p>',
        metrics: { tool: 'a function the LLM may call' },
        row: 'tool',
        status: { roll: 'active' },
        notes: [{ node: 'roll', text: 'a Python function', tone: 'accent' }],
      },
      {
        title: 'Register the tool',
        short: 'Register',
        tag: 'How it works',
        body: '<p>The dice function does not need access to the agent context, so it is registered with the <code>@agent.tool_plain</code> decorator.</p>'
          + '<p>The docstring of a tool is passed to the LLM as the description of the tool. That is how the model learns what the dice function is for.</p>'
          + '<p><em>General background, not from the documentation:</em> A docstring is the short description written as text at the top of a Python function.</p>',
        code: [1, 3],
        metrics: { registered: '@agent.tool_plain' },
        row: 'registered',
        status: { roll: 'active', program: 'dim' },
        notes: [{ node: 'roll', text: 'docstring = description', tone: 'accent' }],
        flows: seq(
          { from: 'roll', to: 'agent', kind: 'event', label: 'description', dur: 1300 },
          { from: 'agent', to: 'model', kind: 'event', label: 'description', dur: 1500 },
        ),
      },
      {
        title: 'The model asks',
        short: 'Model asks',
        tag: 'How it works',
        add: ['messages'],
        body: '<p>The run starts as before: the agent sends the prompts to the LLM, including the user\'s message.</p>'
          + '<p>This time the LLM decides to use a tool. It does not answer yet. It asks the agent to call <code>roll_dice()</code>.</p>',
        key: { label: 'Key idea', text: 'The model decides. The agent does the work.' },
        metrics: { model: 'decides to use a tool' },
        row: 'model',
        queues: { messages: 2 },
        status: { model: 'active' },
        notes: [{ node: 'model', text: 'decides to use a tool', tone: 'accent' }],
        flows: seq(
          { from: 'program', to: 'agent', dur: 1000 },
          { from: 'agent', to: 'model', label: 'prompts + user message', dur: 1400 },
          { from: 'model', to: 'agent', kind: 'event', label: 'call roll_dice()', dur: 1400, wait: 500 },
        ),
      },
      {
        title: 'The agent rolls',
        short: 'Agent rolls',
        tag: 'How it works',
        body: '<p>The agent runs the tool. The dice function returns its roll, and the agent sends that result back to the LLM as a tool return.</p>'
          + '<p>In the dice game the tool return is "4". Now the model knows a real roll.</p>',
        metrics: { agent: 'runs the tool', toolreturn: '4' },
        row: ['agent', 'toolreturn'],
        queues: { messages: 3 },
        status: { agent: 'active', program: 'dim' },
        notes: [{ node: 'agent', text: 'runs the tool', tone: 'accent' }],
        flows: seq(
          { from: 'agent', to: 'roll', dur: 1100 },
          { from: 'roll', to: 'agent', kind: 'res', label: '4', dur: 1100, wait: 400 },
          { from: 'agent', to: 'model', kind: 'res', label: 'tool return: 4', dur: 1400 },
        ),
      },
      {
        title: 'Round again',
        short: 'Round again',
        tag: 'Concept',
        add: ['name'],
        body: '<p>After receiving a tool result, the LLM may decide to use another tool. In the dice game it asks for a second tool the game has, <code>get_player_name()</code>.</p>'
          + '<p>The agent runs that tool as well and returns its result. The same loop turns again: the model asks, the agent runs, the result goes back.</p>',
        queues: { messages: 5 },
        status: { name: 'active', roll: 'dim', program: 'dim' },
        notes: [{ node: 'model', text: 'may use another tool', tone: 'accent' }],
        flows: seq(
          { from: 'model', to: 'agent', kind: 'event', label: 'call get_player_name()', dur: 1300 },
          { from: 'agent', to: 'name', dur: 1200 },
          { from: 'name', to: 'agent', kind: 'res', dur: 1200, wait: 400 },
          { from: 'agent', to: 'model', kind: 'res', label: 'tool return', dur: 1300 },
        ),
      },
      {
        title: 'The final response',
        short: 'Final response',
        tag: 'How it works',
        body: '<p>In the dice game, after the tool results are returned, the LLM constructs the final response and sends it to the agent.</p>'
          + '<p>The dice game reads it as the output of the run, as in the last lesson. The player sees a reply built on a real roll.</p>',
        queues: { messages: 6 },
        status: { program: 'ok', roll: 'dim', name: 'dim' },
        notes: [{ node: 'program', text: 'reads the output', tone: 'ok' }],
        flows: seq(
          { from: 'model', to: 'agent', kind: 'res', label: 'final response', dur: 1400 },
          { from: 'agent', to: 'program', kind: 'res', label: 'output', dur: 1200 },
        ),
      },
      {
        title: 'When a call goes wrong',
        short: 'A bad call',
        tag: 'Failure',
        add: ['retries'],
        body: '<p>The model can ask with bad arguments. Pydantic is used to validate the tool arguments, and errors are passed back to the LLM so it can retry. The default retry count is 1.</p>'
          + '<p>So the dice game gets a real roll: the model asks, the agent runs the tool. The model\'s decisions are stochastic, which compounds through the loop.</p>'
          + '<p><em>General background, not from the documentation:</em> To validate data is to check that it has the expected form before it is used. Stochastic means involving chance.</p>',
        metrics: { retries: '1' },
        row: 'retries',
        status: { agent: 'active', retries: 'active', program: 'dim', name: 'dim' },
        notes: [
          { node: 'agent', text: 'validates the arguments', tone: 'accent' },
          { node: 'agent', text: 'arguments invalid', tone: 'bad' },
        ],
        flows: seq(
          { from: 'model', to: 'agent', kind: 'event', label: 'call roll_dice()', dur: 1300 },
          { burst: 'agent', kind: 'error' },
          { from: 'agent', to: 'model', kind: 'error', label: 'retry', dur: 1300, wait: 300 },
          { from: 'model', to: 'agent', kind: 'event', label: 'call roll_dice()', dur: 1300, wait: 300 },
          { from: 'agent', to: 'roll', dur: 1000 },
          { burst: 'roll', kind: 'res' },
        ),
      },
    ],
  };
})();
