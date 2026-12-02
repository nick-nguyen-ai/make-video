---
type: concept
title: Running an agent
description: 'What happens when you call a run method on an agent: it converses with the LLM until a final response is reached and returns a result.'
x-teach-understand-before:
- function-tools
- structured-output
- usage-limits
x-teach-statements:
- id: agent-run-001
  revision: 1
  text: There are five ways to run an agent.
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: Running Agents
    quote: 'There are five ways to run an agent:


      1. [`agent.run()`][pydantic_ai.agent.AbstractAgent.run]'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: agent-run-002
  revision: 1
  text: '`agent.run()` is an async function which returns a `RunResult` containing a completed response.'
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: Running Agents
    quote: '[`agent.run()`][pydantic_ai.agent.AbstractAgent.run] — an async function which returns a [`RunResult`][pydantic_ai.agent.AgentRunResult] containing a completed response.'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: agent-run-003
  revision: 1
  text: '`agent.run_sync()` is a plain, synchronous function which returns a `RunResult` containing a completed response.'
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: Running Agents
    quote: '[`agent.run_sync()`][pydantic_ai.agent.AbstractAgent.run_sync] — a plain, synchronous function which returns a [`RunResult`][pydantic_ai.agent.AgentRunResult] containing a completed response'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: agent-run-004
  revision: 1
  text: The final answer of a run is read from the result's `output` attribute, for example `result_sync.output`.
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: Running Agents
    quote: 'result_sync = agent.run_sync(''What is the capital of Italy?'')

      print(result_sync.output)

      #> The capital of Italy is Rome.'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: agent-run-005
  revision: 1
  text: Running the agent means conducting a conversation with the LLM until a final response is reached.
  source_id: docs-index
  source_version: v2.70.0
  locator:
    heading: 'Putting it together: a bank support agent'
    quote: '[Run the agent](agent.md#running-agents) asynchronously, conducting a conversation with the LLM until a final response is reached.'
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: agent-run-006
  revision: 1
  text: An agent run might represent an entire conversation, and there is no limit to how many messages can be exchanged in a single run.
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: Runs vs. Conversations
    quote: there's no limit to how many messages can be exchanged in a single run.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: agent-run-007
  revision: 1
  text: A conversation might also be composed of multiple runs, especially if you need to maintain state between separate interactions or API calls.
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: Runs vs. Conversations
    quote: a **conversation** might also be composed of multiple runs, especially if you need to maintain state between separate interactions or API calls.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: agent-run-008
  revision: 1
  text: In the example, a second run continues the first run's conversation by passing `conversation=result1.conversation`.
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: Runs vs. Conversations
    quote: "result2 = agent.run_sync(\n    'What was his most famous equation?',\n    conversation=result1.conversation,  # (1)!"
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: agent-run-009
  revision: 1
  text: '"Output" refers to the final value returned from running an agent.'
  source_id: docs-output
  source_version: v2.70.0
  locator:
    heading: (page introduction)
    quote: '"Output" refers to the final value returned from [running an agent](agent.md#running-agents).'
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: agent-run-010
  revision: 1
  text: A run ends when the model responds with one of the output types, or, if no output type is specified or `str` is one of the allowed options, when a plain text response is received.
  source_id: docs-output
  source_version: v2.70.0
  locator:
    heading: (page introduction)
    quote: A run ends when the model responds with one of the output types, or, if no output type is specified or `str` is one of the allowed options, when a plain text response is received.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: agent-run-011
  revision: 1
  text: The output is wrapped in `AgentRunResult` or `StreamedRunResult` so that you can access other data, like the usage of the run.
  source_id: docs-output
  source_version: v2.70.0
  locator:
    heading: (page introduction)
    quote: The output is wrapped in [`AgentRunResult`][pydantic_ai.agent.AgentRunResult] or [`StreamedRunResult`][pydantic_ai.result.StreamedRunResult] so that you can access other data, like [usage][pydantic_ai.usage.RunUsage] of the run
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: agent-run-012
  revision: 1
  text: '`run_sync` is just a wrapper around `run`, and agents are always run in an async context.'
  source_id: docs-dependencies
  source_version: v2.70.0
  locator:
    heading: Asynchronous vs. Synchronous dependencies
    quote: '`run_sync` is just a wrapper around `run` and agents are always run in an async context.'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent), round 2
---

# Running an agent

What happens when you call a run method on an agent: it converses with the LLM until a final response is reached and returns a result.

- **agent-run-001** (r1): There are five ways to run an agent. [^docs-agent]
- **agent-run-002** (r1): `agent.run()` is an async function which returns a `RunResult` containing a completed response. [^docs-agent]
- **agent-run-003** (r1): `agent.run_sync()` is a plain, synchronous function which returns a `RunResult` containing a completed response. [^docs-agent]
- **agent-run-004** (r1): The final answer of a run is read from the result's `output` attribute, for example `result_sync.output`. [^docs-agent]
- **agent-run-005** (r1): Running the agent means conducting a conversation with the LLM until a final response is reached. [^docs-index]
- **agent-run-006** (r1): An agent run might represent an entire conversation, and there is no limit to how many messages can be exchanged in a single run. [^docs-agent]
- **agent-run-007** (r1): A conversation might also be composed of multiple runs, especially if you need to maintain state between separate interactions or API calls. [^docs-agent]
- **agent-run-008** (r1): In the example, a second run continues the first run's conversation by passing `conversation=result1.conversation`. [^docs-agent]
- **agent-run-009** (r1): "Output" refers to the final value returned from running an agent. [^docs-output]
- **agent-run-010** (r1): A run ends when the model responds with one of the output types, or, if no output type is specified or `str` is one of the allowed options, when a plain text response is received. [^docs-output]
- **agent-run-011** (r1): The output is wrapped in `AgentRunResult` or `StreamedRunResult` so that you can access other data, like the usage of the run. [^docs-output]
- **agent-run-012** (r1): `run_sync` is just a wrapper around `run`, and agents are always run in an async context. [^docs-dependencies]

Must be understood before: [function-tools](/function-tools.md), [structured-output](/structured-output.md), [usage-limits](/usage-limits.md)

[^docs-agent]: source `docs-agent`, snapshot `/../sources/snapshots/docs-agent/`
[^docs-index]: source `docs-index`, snapshot `/../sources/snapshots/docs-index/`
[^docs-output]: source `docs-output`, snapshot `/../sources/snapshots/docs-output/`
[^docs-dependencies]: source `docs-dependencies`, snapshot `/../sources/snapshots/docs-dependencies/`
