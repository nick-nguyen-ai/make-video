---
type: concept
title: What an agent is
description: Agents versus workflows, the augmented LLM, and when to use agents.
x-teach-understand-before:
- agent-loop
- evals-and-harness
x-teach-statements:
- id: what-is-an-agent-001
  revision: 1
  text: Workflows are systems where LLMs and tools are orchestrated through predefined code paths.
  source_id: docs-building-effective-agents
  source_version: '2026-12-01'
  locator:
    heading: What are agents?
    quote: Workflows are systems where LLMs and tools are orchestrated through predefined code paths.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: what-is-an-agent-002
  revision: 1
  text: Agents are systems where LLMs dynamically direct their own processes and tool usage, and keep control over how they accomplish tasks.
  source_id: docs-building-effective-agents
  source_version: '2026-12-01'
  locator:
    heading: What are agents?
    quote: Agents, on the other hand, are systems where LLMs dynamically direct their own processes and tool usage, maintaining control over how they accomplish tasks.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: what-is-an-agent-003
  revision: 1
  text: Anthropic calls all these variations agentic systems, but draws an architectural distinction between workflows and agents.
  source_id: docs-building-effective-agents
  source_version: '2026-12-01'
  locator:
    heading: What are agents?
    quote: 'At Anthropic, we categorize all these variations as agentic systems, but draw an important architectural distinction between workflows and agents:'
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: what-is-an-agent-004
  revision: 1
  text: For applications built with LLMs, the source recommends finding the simplest solution possible and only increasing complexity when needed.
  source_id: docs-building-effective-agents
  source_version: '2026-12-01'
  locator:
    heading: When (and when not) to use agents
    quote: we recommend finding the simplest solution possible, and only increasing complexity when needed.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: what-is-an-agent-005
  revision: 1
  text: Agentic systems often trade latency and cost for better task performance.
  source_id: docs-building-effective-agents
  source_version: '2026-12-01'
  locator:
    heading: When (and when not) to use agents
    quote: Agentic systems often trade latency and cost for better task performance, and you should consider when this tradeoff makes sense.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: what-is-an-agent-006
  revision: 1
  text: Workflows offer predictability and consistency for well-defined tasks, whereas agents are the better option when flexibility and model-driven decision-making are needed at scale.
  source_id: docs-building-effective-agents
  source_version: '2026-12-01'
  locator:
    heading: When (and when not) to use agents
    quote: workflows offer predictability and consistency for well-defined tasks, whereas agents are the better option when flexibility and model-driven decision-making are needed at scale.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: what-is-an-agent-007
  revision: 1
  text: For many applications, optimizing single LLM calls with retrieval and in-context examples is usually enough.
  source_id: docs-building-effective-agents
  source_version: '2026-12-01'
  locator:
    heading: When (and when not) to use agents
    quote: For many applications, however, optimizing single LLM calls with retrieval and in-context examples is usually enough.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: what-is-an-agent-008
  revision: 1
  text: The basic building block of agentic systems is an LLM enhanced with augmentations such as retrieval, tools, and memory.
  source_id: docs-building-effective-agents
  source_version: '2026-12-01'
  locator:
    heading: 'Building block: The augmented LLM'
    quote: The basic building block of agentic systems is an LLM enhanced with augmentations such as retrieval, tools, and memory.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: what-is-an-agent-009
  revision: 1
  text: Current models can actively use these augmentations by generating their own search queries, selecting appropriate tools, and determining what information to retain.
  source_id: docs-building-effective-agents
  source_version: '2026-12-01'
  locator:
    heading: 'Building block: The augmented LLM'
    quote: generating their own search queries, selecting appropriate tools, and determining what information to retain.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: what-is-an-agent-010
  revision: 1
  text: The source recommends tailoring the augmentations to your use case and giving the LLM an easy, well-documented interface to them.
  source_id: docs-building-effective-agents
  source_version: '2026-12-01'
  locator:
    heading: 'Building block: The augmented LLM'
    quote: tailoring these capabilities to your specific use case and ensuring they provide an easy, well-documented interface for your LLM
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: what-is-an-agent-011
  revision: 1
  text: One way to implement these augmentations is the Model Context Protocol, which lets developers integrate with a growing ecosystem of third-party tools with a simple client implementation.
  source_id: docs-building-effective-agents
  source_version: '2026-12-01'
  locator:
    heading: 'Building block: The augmented LLM'
    quote: one approach is through our recently released Model Context Protocol, which allows developers to integrate with a growing ecosystem of third-party tools with a simple client implementation.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: what-is-an-agent-012
  revision: 1
  text: Agents begin with a command from, or discussion with, the human user, and once the task is clear they plan and operate independently.
  source_id: docs-building-effective-agents
  source_version: '2026-12-01'
  locator:
    heading: Agents
    quote: Agents begin their work with either a command from, or interactive discussion with, the human user. Once the task is clear, agents plan and operate independently
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: what-is-an-agent-013
  revision: 1
  text: Agents can pause for human feedback at checkpoints or when they encounter blockers.
  source_id: docs-building-effective-agents
  source_version: '2026-12-01'
  locator:
    heading: Agents
    quote: Agents can then pause for human feedback at checkpoints or when encountering blockers.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: what-is-an-agent-014
  revision: 1
  text: It is common to include stopping conditions, such as a maximum number of iterations, to maintain control.
  source_id: docs-building-effective-agents
  source_version: '2026-12-01'
  locator:
    heading: Agents
    quote: include stopping conditions (such as a maximum number of iterations) to maintain control.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: what-is-an-agent-015
  revision: 1
  text: Agents are typically just LLMs using tools based on environmental feedback in a loop.
  source_id: docs-building-effective-agents
  source_version: '2026-12-01'
  locator:
    heading: Agents
    quote: They are typically just LLMs using tools based on environmental feedback in a loop.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: what-is-an-agent-016
  revision: 1
  text: Because agents are typically LLMs using tools in a loop, it is crucial to design toolsets and their documentation clearly and thoughtfully.
  source_id: docs-building-effective-agents
  source_version: '2026-12-01'
  locator:
    heading: Agents
    quote: It is therefore crucial to design toolsets and their documentation clearly and thoughtfully.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: what-is-an-agent-017
  revision: 1
  text: An agent will potentially operate for many turns, and you must have some level of trust in its decision-making.
  source_id: docs-building-effective-agents
  source_version: '2026-12-01'
  locator:
    heading: Agents
    quote: The LLM will potentially operate for many turns, and you must have some level of trust in its decision-making.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: what-is-an-agent-018
  revision: 1
  text: The autonomous nature of agents means higher costs and the potential for compounding errors, so the source recommends extensive testing in sandboxed environments along with the appropriate guardrails.
  source_id: docs-building-effective-agents
  source_version: '2026-12-01'
  locator:
    heading: Agents
    quote: The autonomous nature of agents means higher costs, and the potential for compounding errors. We recommend extensive testing in sandboxed environments, along with the appropriate guardrails.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: what-is-an-agent-019
  revision: 1
  text: Start with simple prompts, optimize them with comprehensive evaluation, and add multi-step agentic systems only when simpler solutions fall short.
  source_id: docs-building-effective-agents
  source_version: '2026-12-01'
  locator:
    heading: Summary
    quote: Start with simple prompts, optimize them with comprehensive evaluation, and add multi-step agentic systems only when simpler solutions fall short.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: what-is-an-agent-020
  revision: 1
  text: The source lists three core principles for implementing agents.
  source_id: docs-building-effective-agents
  source_version: '2026-12-01'
  locator:
    heading: Summary
    quote: 'When implementing agents, we try to follow three core principles:'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: what-is-an-agent-021
  revision: 1
  text: A principle is to prioritize transparency by explicitly showing the agent's planning steps.
  source_id: docs-building-effective-agents
  source_version: '2026-12-01'
  locator:
    heading: Summary
    quote: Prioritize transparency by explicitly showing the agent’s planning steps.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: what-is-an-agent-022
  revision: 1
  text: A principle is to carefully craft your agent-computer interface (ACI) through thorough tool documentation and testing.
  source_id: docs-building-effective-agents
  source_version: '2026-12-01'
  locator:
    heading: Summary
    quote: Carefully craft your agent-computer interface (ACI) through thorough tool documentation and testing.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: what-is-an-agent-023
  revision: 1
  text: Frameworks can help you get started quickly, but the source says not to hesitate to reduce abstraction layers and build with basic components as you move to production.
  source_id: docs-building-effective-agents
  source_version: '2026-12-01'
  locator:
    heading: Summary
    quote: Frameworks can help you get started quickly, but don't hesitate to reduce abstraction layers and build with basic components as you move to production.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
---

# What an agent is

Agents versus workflows, the augmented LLM, and when to use agents.

- **what-is-an-agent-001** (r1): Workflows are systems where LLMs and tools are orchestrated through predefined code paths. [^docs-building-effective-agents]
- **what-is-an-agent-002** (r1): Agents are systems where LLMs dynamically direct their own processes and tool usage, and keep control over how they accomplish tasks. [^docs-building-effective-agents]
- **what-is-an-agent-003** (r1): Anthropic calls all these variations agentic systems, but draws an architectural distinction between workflows and agents. [^docs-building-effective-agents]
- **what-is-an-agent-004** (r1): For applications built with LLMs, the source recommends finding the simplest solution possible and only increasing complexity when needed. [^docs-building-effective-agents]
- **what-is-an-agent-005** (r1): Agentic systems often trade latency and cost for better task performance. [^docs-building-effective-agents]
- **what-is-an-agent-006** (r1): Workflows offer predictability and consistency for well-defined tasks, whereas agents are the better option when flexibility and model-driven decision-making are needed at scale. [^docs-building-effective-agents]
- **what-is-an-agent-007** (r1): For many applications, optimizing single LLM calls with retrieval and in-context examples is usually enough. [^docs-building-effective-agents]
- **what-is-an-agent-008** (r1): The basic building block of agentic systems is an LLM enhanced with augmentations such as retrieval, tools, and memory. [^docs-building-effective-agents]
- **what-is-an-agent-009** (r1): Current models can actively use these augmentations by generating their own search queries, selecting appropriate tools, and determining what information to retain. [^docs-building-effective-agents]
- **what-is-an-agent-010** (r1): The source recommends tailoring the augmentations to your use case and giving the LLM an easy, well-documented interface to them. [^docs-building-effective-agents]
- **what-is-an-agent-011** (r1): One way to implement these augmentations is the Model Context Protocol, which lets developers integrate with a growing ecosystem of third-party tools with a simple client implementation. [^docs-building-effective-agents]
- **what-is-an-agent-012** (r1): Agents begin with a command from, or discussion with, the human user, and once the task is clear they plan and operate independently. [^docs-building-effective-agents]
- **what-is-an-agent-013** (r1): Agents can pause for human feedback at checkpoints or when they encounter blockers. [^docs-building-effective-agents]
- **what-is-an-agent-014** (r1): It is common to include stopping conditions, such as a maximum number of iterations, to maintain control. [^docs-building-effective-agents]
- **what-is-an-agent-015** (r1): Agents are typically just LLMs using tools based on environmental feedback in a loop. [^docs-building-effective-agents]
- **what-is-an-agent-016** (r1): Because agents are typically LLMs using tools in a loop, it is crucial to design toolsets and their documentation clearly and thoughtfully. [^docs-building-effective-agents]
- **what-is-an-agent-017** (r1): An agent will potentially operate for many turns, and you must have some level of trust in its decision-making. [^docs-building-effective-agents]
- **what-is-an-agent-018** (r1): The autonomous nature of agents means higher costs and the potential for compounding errors, so the source recommends extensive testing in sandboxed environments along with the appropriate guardrails. [^docs-building-effective-agents]
- **what-is-an-agent-019** (r1): Start with simple prompts, optimize them with comprehensive evaluation, and add multi-step agentic systems only when simpler solutions fall short. [^docs-building-effective-agents]
- **what-is-an-agent-020** (r1): The source lists three core principles for implementing agents. [^docs-building-effective-agents]
- **what-is-an-agent-021** (r1): A principle is to prioritize transparency by explicitly showing the agent's planning steps. [^docs-building-effective-agents]
- **what-is-an-agent-022** (r1): A principle is to carefully craft your agent-computer interface (ACI) through thorough tool documentation and testing. [^docs-building-effective-agents]
- **what-is-an-agent-023** (r1): Frameworks can help you get started quickly, but the source says not to hesitate to reduce abstraction layers and build with basic components as you move to production. [^docs-building-effective-agents]

Must be understood before: [agent-loop](/agent-loop.md), [evals-and-harness](/evals-and-harness.md)

[^docs-building-effective-agents]: source `docs-building-effective-agents`, snapshot `/../sources/snapshots/docs-building-effective-agents/`
