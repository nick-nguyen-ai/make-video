---
type: concept
title: Instructions
description: The text the developer writes to tell the LLM how to behave, given to the agent as static, dynamic or per-run instructions.
x-teach-understand-before:
- agent-run
x-teach-statements:
- id: instructions-001
  revision: 1
  text: Instructions are a set of instructions for the LLM written by the developer.
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: Introduction
    quote: A set of instructions for the LLM written by the developer.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: instructions-002
  revision: 1
  text: Static instructions are known when writing the code and can be defined via the `instructions` parameter of the `Agent` constructor.
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: Instructions
    quote: These are known when writing the code and can be defined via the `instructions` parameter of the [`Agent` constructor][pydantic_ai.agent.Agent.__init__].
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: instructions-003
  revision: 1
  text: Dynamic instructions rely on context that is only available at runtime and should be defined using functions decorated with `@agent.instructions`.
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: Instructions
    quote: These rely on context that is only available at runtime and should be defined using functions decorated with [`@agent.instructions`][pydantic_ai.agent.Agent.instructions].
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: instructions-004
  revision: 1
  text: Runtime instructions are additional instructions for a specific run, passed to one of the run methods using the `instructions` argument.
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: Instructions
    quote: These are additional instructions for a specific run that can be passed to one of the [run methods](#running-agents) using the `instructions` argument.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: instructions-005
  revision: 1
  text: In general, the documentation recommends using `instructions` instead of `system_prompt` unless you have a specific reason to use `system_prompt`.
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: Instructions
    quote: In general, we recommend using `instructions` instead of `system_prompt` unless you have a specific reason to use `system_prompt`.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: instructions-006
  revision: 2
  text: In the example, the dynamic instructions function is called just after `run_sync`, not when the agent is created, so it can benefit from runtime information like the dependencies used on that run.
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: Instructions
    quote: Dynamic instructions defined via a decorator with [`RunContext`][pydantic_ai.tools.RunContext], this is called just after `run_sync`, not when the agent is created
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent), round 2
- id: instructions-007
  revision: 1
  text: Instructions are re-evaluated before every request, and only the current agent's instructions are sent.
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: Appending system prompt changes {#appending-system-prompt-changes}
    quote: Instructions are re-evaluated before every request, and only the current agent's are sent.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: instructions-008
  revision: 1
  text: All three types of instructions (static, dynamic and runtime) can be added to a single agent, and they are appended in the order they are defined at runtime.
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: Instructions
    quote: All three types of instructions can be added to a single agent, and they are appended in the order they are defined at runtime.
  critical: true
  verification: needs-verification
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent), round 2
- id: instructions-009
  revision: 1
  text: When an explicit `message_history` is provided in a call to `Agent.run` and similar methods, instructions from any existing messages in the history are not included in the request to the model; only the instructions of the current agent are included.
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: Instructions
    quote: 'when an explicit `message_history` is provided

      in a call to `Agent.run` and similar methods, _instructions_ from any existing messages in the history are not included

      in the request to the model — only the instructions of the _current_ agent are included.'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent), round 2
---

# Instructions

The text the developer writes to tell the LLM how to behave, given to the agent as static, dynamic or per-run instructions.

- **instructions-001** (r1): Instructions are a set of instructions for the LLM written by the developer. [^docs-agent]
- **instructions-002** (r1): Static instructions are known when writing the code and can be defined via the `instructions` parameter of the `Agent` constructor. [^docs-agent]
- **instructions-003** (r1): Dynamic instructions rely on context that is only available at runtime and should be defined using functions decorated with `@agent.instructions`. [^docs-agent]
- **instructions-004** (r1): Runtime instructions are additional instructions for a specific run, passed to one of the run methods using the `instructions` argument. [^docs-agent]
- **instructions-005** (r1): In general, the documentation recommends using `instructions` instead of `system_prompt` unless you have a specific reason to use `system_prompt`. [^docs-agent]
- **instructions-006** (r2): In the example, the dynamic instructions function is called just after `run_sync`, not when the agent is created, so it can benefit from runtime information like the dependencies used on that run. [^docs-agent]
- **instructions-007** (r1): Instructions are re-evaluated before every request, and only the current agent's instructions are sent. [^docs-agent]
- **instructions-008** (r1): All three types of instructions (static, dynamic and runtime) can be added to a single agent, and they are appended in the order they are defined at runtime. [^docs-agent]
- **instructions-009** (r1): When an explicit `message_history` is provided in a call to `Agent.run` and similar methods, instructions from any existing messages in the history are not included in the request to the model; only the instructions of the current agent are included. [^docs-agent]

Must be understood before: [agent-run](/agent-run.md)

[^docs-agent]: source `docs-agent`, snapshot `/../sources/snapshots/docs-agent/`
