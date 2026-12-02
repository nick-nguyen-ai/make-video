/*
 * Course introduction: how Pydantic AI agents work.
 * Text comes from ../script.json, word for word. Nothing here is invented.
 * Lesson format: see references/lesson-format.md in the system-lessons skill.
 */
(function () {
  'use strict';

  const seq = window.Lessons.seq;

  // Script paragraphs, word for word. Text in backticks becomes <code>.
  const body = (...paragraphs) => paragraphs
    .map((text) => '<p>' + text.replace(/`([^`]+)`/g, '<code>$1</code>') + '</p>')
    .join('');

  // The line of the three lessons: program, agent, model. Nothing moves between steps.
  const AX = 7.6;

  window.LESSON = {
    title: 'How Pydantic AI agents work',
    eyebrow: 'Pydantic AI',
    summary: 'What will this course teach you?',
    level: 'Beginner',
    theme: 'coral',
    changes: false,

    nodes: {
      program: { kind: 'client', x: 0, y: 0, label: 'Your program' },
      agent: { kind: 'service', x: AX, y: 0, label: 'Agent' },
      model: { kind: 'external', x: AX * 2, y: 0, label: 'Model (LLM)' },
      tool: { kind: 'worker', x: AX, y: -6.6, label: 'A tool' },
      shape: { kind: 'cube', x: AX - 2.6, y: -4.6, label: 'Output type' },
    },

    links: [
      { from: 'program', to: 'agent' },
      { from: 'agent', to: 'model', style: 'external' },
      { from: 'agent', to: 'tool' },
    ],

    steps: [
      {
        title: 'A question for a model',
        short: 'A question',
        tag: 'Problem',
        add: ['program', 'model'],
        body: body('Your program has a question for a language model. Something has to carry it there and bring an answer back. This course shows how an agent does that, how it uses tools, and how it returns an answer your program can rely on.'),
        status: { program: 'active' },
      },
      {
        title: 'The agent holds the conversation',
        short: 'The agent',
        tag: 'Concept',
        add: ['agent'],
        body: body('In Pydantic AI that is an agent. Agents are the primary interface for interacting with LLMs. Running the agent means conducting a conversation with the LLM until a final response is reached.'),
        status: { agent: 'active' },
        flows: seq(
          { from: 'program', to: 'agent', dur: 1100 },
          { from: 'agent', to: 'model', dur: 1400 },
          { from: 'model', to: 'agent', kind: 'res', dur: 1400, wait: 400 },
          { from: 'agent', to: 'program', kind: 'res', dur: 1100 },
        ),
      },
      {
        title: 'Tools do the real work',
        short: 'Tools',
        tag: 'How it works',
        add: ['tool'],
        body: body('Function tools provide a mechanism for models to perform actions and retrieve extra information. The LLM decides to use a tool and asks the agent to call it. The agent runs the tool and sends the result back.'),
        status: { tool: 'active', program: 'dim' },
        flows: seq(
          { from: 'model', to: 'agent', kind: 'event', label: 'asks for a tool', dur: 1400 },
          { from: 'agent', to: 'tool', dur: 1100 },
          { from: 'tool', to: 'agent', kind: 'res', dur: 1100, wait: 400 },
          { from: 'agent', to: 'model', kind: 'res', label: 'result', dur: 1400 },
        ),
      },
      {
        title: 'An answer you can rely on',
        short: 'Reliable answer',
        tag: 'How it works',
        add: ['shape'],
        body: body('The `Agent` class constructor takes an `output_type` argument. If validation of the output fails, the agent is prompted to try again. A run that hits a limit raises `UsageLimitExceeded` instead of returning a result.'),
        status: { shape: 'active', program: 'ok', tool: 'dim' },
        flows: seq(
          { from: 'model', to: 'agent', kind: 'res', dur: 1400 },
          { from: 'agent', to: 'program', kind: 'res', label: 'validated output', dur: 1200 },
        ),
      },
      {
        title: 'Built from the documentation',
        short: 'Sources',
        tag: 'Recap',
        body: body('Every fact in this course is tied to an exact passage of the Pydantic AI documentation. Each lesson shows the version it was built from, and lists its sources.'),
        notes: [{ node: 'agent', text: 'every fact has a source', tone: 'accent' }],
      },
    ],
  };
})();
