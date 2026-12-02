/*
 * What happens when you run an agent.
 * Built from script.json (the words) and scene-plan.json (the pictures) of this lesson.
 * Lesson format: see references/lesson-format.md in the system-lessons skill.
 */
(function () {
  'use strict';
  const seq = window.Lessons.seq;

  // Program, agent and model stand on one line. The instructions cube sits just behind the agent,
  // the messages lane lies in front, between agent and model. Nothing moves between steps.
  const LINE = 0, STEP = 6.6;
  const nodes = {
    program: { kind: 'client', x: 0, y: LINE, label: 'Dice game' },
    agent: { kind: 'service', x: STEP, y: LINE, label: 'Agent' },
    model: { kind: 'external', x: 2 * STEP, y: LINE, label: 'Model (LLM)' },
    instructions: { kind: 'cube', x: STEP, y: LINE - 3.6, label: 'Instructions' },
    // long enough for its name, too short for a count after it: the plan gives no counts
    messages: { kind: 'queue', x: 1.5 * STEP, y: LINE + 6.0, hx: 2.5, hy: 0.62, label: 'Messages of this run' },
  };

  // the back and forth of the last step: a conversation with no fixed length
  const exchange = [];
  for (let i = 0; i < 3; i++) {
    exchange.push({ from: 'agent', to: 'model', dur: 520 });
    exchange.push({ from: 'model', to: 'agent', kind: 'res', dur: 520 });
  }

  window.LESSON = {
    title: 'What happens when you run an agent',
    eyebrow: 'Pydantic AI',
    summary: 'What happens between asking an agent a question and reading its answer?',
    level: 'Beginner',
    theme: 'player',
    changes: false,
    legend: [{ kind: 'req', label: 'request' }, { kind: 'res', label: 'response' }],

    nodes,

    links: [
      { from: 'program', to: 'agent' },
      { from: 'agent', to: 'model', style: 'external' },
    ],

    code: {
      title: 'Dice game',
      lines: [
        "agent = Agent(model, instructions='...')",
        "result = agent.run_sync('...')",
        'print(result.output)',
      ],
    },

    table: { title: 'Parts of a run' },
    metrics: [
      { id: 'agent', label: 'Agent' },
      { id: 'instructions', label: 'Instructions' },
      { id: 'model', label: 'Model' },
      { id: 'run', label: 'Run' },
      { id: 'output', label: 'Output' },
    ],

    learn: [
      { text: 'Where static instructions go', step: 3 },
      { text: 'What is used as the output', step: 6 },
      { text: 'Where to read the final answer', step: 7 },
    ],

    steps: [
      {
        title: 'A question for a model',
        short: 'A question',
        tag: 'Problem',
        add: ['program', 'model'],
        body: "<p>Your Python program is running a dice game. A player has made a guess, and you want a language model to tell them how it went.</p>"
          + "<p>Something has to carry that question to the model and bring an answer back.</p>"
          + "<p class=\"background\"><em>General background, not from the documentation:</em> A language model, often shortened to LLM, is a program that reads text and writes text in reply.</p>",
        status: { program: 'active' },
        notes: [{ node: 'program', text: 'has a question' }],
      },
      {
        title: 'Meet the agent',
        short: 'The agent',
        tag: 'Concept',
        add: ['agent'],
        body: "<p>Pydantic AI is the Python AI SDK this course is about. In it, agents are the primary interface for interacting with LLMs.</p>"
          + "<p>You can think of an agent, the <code>Agent</code> class, as a container for a set of components. The dice game will fill that container in the next steps.</p>"
          + "<p class=\"background\"><em>General background, not from the documentation:</em> An SDK is a library: code written by others that your program can use.</p>",
        row: 'agent',
        metrics: { agent: 'a container' },
        status: { agent: 'active' },
        notes: [{ node: 'agent', text: 'a container\nfor components', tone: 'accent' }],
      },
      {
        title: 'Instructions set the rules',
        short: 'Instructions',
        tag: 'How it works',
        add: ['instructions'],
        body: "<p>Instructions are a set of instructions for the LLM, written by the developer. For the dice game they explain how to judge a guess.</p>"
          + "<p>Instructions you already know when writing the code are static. They can be defined via the <code>instructions</code> parameter of the <code>Agent</code> constructor.</p>",
        code: [1],
        row: 'instructions',
        metrics: { instructions: 'set the rules' },
        status: { instructions: 'active', program: 'dim', model: 'dim' },
        notes: [{ node: 'instructions', text: 'written by\nthe developer', tone: 'accent' }],
      },
      {
        title: 'Choose a model',
        short: 'The model',
        tag: 'How it works',
        body: "<p>An agent can have an optional default LLM model. The model can also be specified when running the agent.</p>"
          + "<p>Virtually every model and provider can be used, and they are swappable with a string. The dice game names its model with such a string.</p>"
          + "<p class=\"background\"><em>General background, not from the documentation:</em> A provider is a company or service that runs language models.</p>",
        code: [1],
        row: 'model',
        metrics: { model: 'swappable' },
        status: { model: 'active', program: 'dim' },
        notes: [{ node: 'model', text: 'swappable\nwith a string', tone: 'accent' }],
      },
      {
        title: 'Run the agent',
        short: 'Run',
        tag: 'How it works',
        add: ['messages'],
        body: "<p>Now the dice game calls <code>agent.run_sync()</code>, a plain, synchronous function, and passes the player's message.</p>"
          + "<p>The agent sends the prompts to the LLM, including the user's message. Running the agent means conducting a conversation with the LLM until a final response is reached.</p>"
          + "<p class=\"background\"><em>General background, not from the documentation:</em> A synchronous function finishes its work before your program moves on to the next line.</p>",
        key: { label: 'Key idea', text: 'Running an agent means conducting a conversation with the LLM until a final response is reached.' },
        code: [2],
        row: 'run',
        metrics: { run: 'a conversation' },
        queues: { messages: 2 },
        status: { agent: 'active' },
        notes: [{ node: 'messages', text: 'a run is\na conversation', tone: 'event' }],
        flows: seq(
          { from: 'program', to: 'agent', label: "player's message", dur: 1200 },
          { from: 'agent', to: 'model', label: 'prompts + user message', dur: 1400 },
        ),
      },
      {
        title: 'The run ends',
        short: 'The run ends',
        tag: 'How it works',
        body: "<p>Output is the final value returned from running an agent. An agent can have a structured output type: the datatype the LLM must return at the end of a run, if one is specified.</p>"
          + "<p>The dice game agent specifies none. Any plain text response from the model is then used as the output, and the run ends when it arrives.</p>"
          + "<p class=\"background\"><em>General background, not from the documentation:</em> A datatype is the kind of a value, such as text, a number or a list. Structured data is data with named fields, as opposed to free text.</p>",
        row: 'output',
        metrics: { output: 'final value' },
        queues: { messages: 3 },
        status: { model: 'active', program: 'dim' },
        notes: [{ node: 'agent', text: 'run ends', tone: 'ok' }],
        flows: seq({ from: 'model', to: 'agent', kind: 'res', label: 'plain text', dur: 1400 }),
      },
      {
        title: 'Read the answer',
        short: 'Read the answer',
        tag: 'How it works',
        body: "<p>The run hands back a result. The dice game reads the final answer from the result's <code>output</code> attribute and shows it to the player.</p>"
          + "<p>The output is wrapped in a result so that you can access other data about the run as well.</p>",
        code: [3],
        row: 'output',
        status: { program: 'ok', model: 'dim' },
        notes: [{ node: 'program', text: 'reads result.output', tone: 'ok' }],
        flows: seq({ from: 'agent', to: 'program', kind: 'res', label: 'result', dur: 1400 }),
      },
      {
        title: 'How long can a run be?',
        short: 'How long?',
        tag: 'Recap',
        body: "<p>The dice game's run was a conversation the agent held for it, from message to output.</p>"
          + "<p>An agent run might represent an entire conversation, and there is no limit to how many messages can be exchanged in a single run. A separate guard does exist by default: a limit on requests to the model. The last lesson shows it.</p>",
        row: 'run',
        queues: { messages: 99 },
        status: { messages: 'active', program: 'dim' },
        notes: [{ node: 'messages', text: 'no limit on messages\nin a run', tone: 'bad' }],
        flows: seq.apply(null, exchange),
      },
    ],
  };
})();
