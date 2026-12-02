---
type: concept
title: Function tools
description: Python functions registered with an agent that the model can ask to have called, to take actions or fetch extra information.
x-teach-understand-before:
- tool-call-loop
- dependencies
x-teach-statements:
- id: function-tools-001
  revision: 1
  text: Function tools provide a mechanism for models to perform actions and retrieve extra information to help them generate a response.
  source_id: docs-tools
  source_version: v2.70.0
  locator:
    heading: Function Tools
    quote: Function tools provide a mechanism for models to perform actions and retrieve extra information to help them generate a response.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: function-tools-002
  revision: 1
  text: The `@agent.tool` decorator registers tools that need access to the agent context.
  source_id: docs-tools
  source_version: v2.70.0
  locator:
    heading: Function Tools
    quote: via the [`@agent.tool`][pydantic_ai.agent.Agent.tool] decorator — for tools that need access to the agent [context][pydantic_ai.tools.RunContext]
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: function-tools-003
  revision: 1
  text: The `@agent.tool_plain` decorator registers tools that do not need access to the agent context.
  source_id: docs-tools
  source_version: v2.70.0
  locator:
    heading: Function Tools
    quote: via the [`@agent.tool_plain`][pydantic_ai.agent.Agent.tool_plain] decorator — for tools that do not need access to the agent [context][pydantic_ai.tools.RunContext]
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: function-tools-004
  revision: 1
  text: Tools can also be registered via the `tools` keyword argument to `Agent`, which can take either plain functions or instances of `Tool`.
  source_id: docs-tools
  source_version: v2.70.0
  locator:
    heading: Function Tools
    quote: via the [`tools`][pydantic_ai.agent.Agent.__init__] keyword argument to `Agent` which can take either plain functions, or instances of [`Tool`][pydantic_ai.tools.Tool]
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: function-tools-005
  revision: 1
  text: Tools can return anything that Pydantic can serialize to JSON.
  source_id: docs-tools
  source_version: v2.70.0
  locator:
    heading: Tool Output {#function-tool-output}
    quote: Tools can return anything that Pydantic can serialize to JSON.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: function-tools-006
  revision: 1
  text: Function parameters are extracted from the function signature, and all parameters except `RunContext` are used to build the schema for that tool call.
  source_id: docs-tools
  source_version: v2.70.0
  locator:
    heading: Tool Schema {#function-tools-and-schema}
    quote: Function parameters are extracted from the function signature, and all parameters except `RunContext` are used to build the schema for that tool call.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: function-tools-007
  revision: 1
  text: The docstring of a tool is passed to the LLM as the description of the tool.
  source_id: docs-index
  source_version: v2.70.0
  locator:
    heading: 'Putting it together: a bank support agent'
    quote: The docstring of a tool is also passed to the LLM as the description of the tool.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: function-tools-008
  revision: 1
  text: Pydantic is used to validate the tool arguments, and errors are passed back to the LLM so it can retry.
  source_id: docs-index
  source_version: v2.70.0
  locator:
    heading: 'Putting it together: a bank support agent'
    quote: Pydantic is used to validate these arguments, and errors are passed back to the LLM so it can retry.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: function-tools-009
  revision: 1
  text: Griffe supports extracting tool parameter descriptions from `google`, `numpy`, and `sphinx` style docstrings.
  source_id: docs-tools
  source_version: v2.70.0
  locator:
    heading: Tool Schema {#function-tools-and-schema}
    quote: extracting parameter descriptions from `google`, `numpy`, and `sphinx` style docstrings.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent), round 2
- id: function-tools-010
  revision: 1
  text: '`@agent.tool` is considered the default decorator, since in the majority of cases tools will need access to the agent context.'
  source_id: docs-tools
  source_version: v2.70.0
  locator:
    heading: Registering via Decorator {#registering-function-tools-via-decorator}
    quote: '`@agent.tool` is considered the default decorator since in the majority of cases tools will need access to the agent [context][pydantic_ai.tools.RunContext].'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent), round 2
---

# Function tools

Python functions registered with an agent that the model can ask to have called, to take actions or fetch extra information.

- **function-tools-001** (r1): Function tools provide a mechanism for models to perform actions and retrieve extra information to help them generate a response. [^docs-tools]
- **function-tools-002** (r1): The `@agent.tool` decorator registers tools that need access to the agent context. [^docs-tools]
- **function-tools-003** (r1): The `@agent.tool_plain` decorator registers tools that do not need access to the agent context. [^docs-tools]
- **function-tools-004** (r1): Tools can also be registered via the `tools` keyword argument to `Agent`, which can take either plain functions or instances of `Tool`. [^docs-tools]
- **function-tools-005** (r1): Tools can return anything that Pydantic can serialize to JSON. [^docs-tools]
- **function-tools-006** (r1): Function parameters are extracted from the function signature, and all parameters except `RunContext` are used to build the schema for that tool call. [^docs-tools]
- **function-tools-007** (r1): The docstring of a tool is passed to the LLM as the description of the tool. [^docs-index]
- **function-tools-008** (r1): Pydantic is used to validate the tool arguments, and errors are passed back to the LLM so it can retry. [^docs-index]
- **function-tools-009** (r1): Griffe supports extracting tool parameter descriptions from `google`, `numpy`, and `sphinx` style docstrings. [^docs-tools]
- **function-tools-010** (r1): `@agent.tool` is considered the default decorator, since in the majority of cases tools will need access to the agent context. [^docs-tools]

Must be understood before: [tool-call-loop](/tool-call-loop.md), [dependencies](/dependencies.md)

[^docs-tools]: source `docs-tools`, snapshot `/../sources/snapshots/docs-tools/`
[^docs-index]: source `docs-index`, snapshot `/../sources/snapshots/docs-index/`
