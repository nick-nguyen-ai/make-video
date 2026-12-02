---
type: concept
title: Agent
description: 'The central object of Pydantic AI: a container that holds the instructions, tools, output type and model used to talk to an LLM.'
x-teach-understand-before:
- instructions
- agent-run
x-teach-statements:
- id: agent-001
  revision: 1
  text: Agents are Pydantic AI's primary interface for interacting with LLMs.
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: Introduction
    quote: Agents are Pydantic AI's primary interface for interacting with LLMs.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: agent-002
  revision: 1
  text: Conceptually, you can think of an agent, the `Agent` class, as a container for a set of components.
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: Introduction
    quote: 'The [`Agent`][pydantic_ai.Agent] class has full API documentation, but conceptually you can think of an agent as a container for:'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: agent-003
  revision: 1
  text: 'One component of an agent is its function tools: functions that the LLM may call to get information while generating a response.'
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: Introduction
    quote: Functions that the LLM may call to get information while generating a response.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: agent-004
  revision: 1
  text: 'One component of an agent is its structured output type: the structured datatype the LLM must return at the end of a run, if one is specified.'
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: Introduction
    quote: The structured datatype the LLM must return at the end of a run, if specified.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: agent-005
  revision: 1
  text: An agent can have an optional default LLM model, and the model can also be specified when running the agent.
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: Introduction
    quote: Optional default LLM model associated with the agent. Can also be specified when running the agent.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: agent-006
  revision: 1
  text: Virtually every model and provider can be used, and they are swappable with a string.
  source_id: docs-index
  source_version: v2.70.0
  locator:
    heading: Why Pydantic AI
    quote: '[Virtually every model and provider](models/overview.md) (OpenAI, Anthropic, Google, Bedrock, Azure AI Foundry, Groq, Mistral, xAI, Ollama, and dozens more), swappable with a string'
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: agent-007
  revision: 1
  text: The built-in `'test'` model, used as `Agent('test')`, runs entirely offline without calling an LLM.
  source_id: docs-index
  source_version: v2.70.0
  locator:
    heading: What are you building?
    quote: Pass the built-in [`'test'` model](testing.md#unit-testing-with-testmodel) (`Agent('test')`), which runs entirely offline without calling an LLM
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: agent-008
  revision: 1
  text: 'Pydantic AI is the Python AI SDK: a typed, extensible agent loop with every model a string swap away.'
  source_id: docs-index
  source_version: v2.70.0
  locator:
    heading: (page introduction)
    quote: '**Pydantic AI** is the Python AI SDK: a typed, [extensible](extensibility.md) agent loop with [every model](models/overview.md) a string swap away'
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
---

# Agent

The central object of Pydantic AI: a container that holds the instructions, tools, output type and model used to talk to an LLM.

- **agent-001** (r1): Agents are Pydantic AI's primary interface for interacting with LLMs. [^docs-agent]
- **agent-002** (r1): Conceptually, you can think of an agent, the `Agent` class, as a container for a set of components. [^docs-agent]
- **agent-003** (r1): One component of an agent is its function tools: functions that the LLM may call to get information while generating a response. [^docs-agent]
- **agent-004** (r1): One component of an agent is its structured output type: the structured datatype the LLM must return at the end of a run, if one is specified. [^docs-agent]
- **agent-005** (r1): An agent can have an optional default LLM model, and the model can also be specified when running the agent. [^docs-agent]
- **agent-006** (r1): Virtually every model and provider can be used, and they are swappable with a string. [^docs-index]
- **agent-007** (r1): The built-in `'test'` model, used as `Agent('test')`, runs entirely offline without calling an LLM. [^docs-index]
- **agent-008** (r1): Pydantic AI is the Python AI SDK: a typed, extensible agent loop with every model a string swap away. [^docs-index]

Must be understood before: [instructions](/instructions.md), [agent-run](/agent-run.md)

[^docs-agent]: source `docs-agent`, snapshot `/../sources/snapshots/docs-agent/`
[^docs-index]: source `docs-index`, snapshot `/../sources/snapshots/docs-index/`
