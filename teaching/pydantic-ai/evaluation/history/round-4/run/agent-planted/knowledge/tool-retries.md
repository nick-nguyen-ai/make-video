---
type: concept
title: Tool retries
description: How a failed tool call is handed back to the model so it can try again, and how many times that is allowed.
x-teach-understand-before:
- output-validation
x-teach-statements:
- id: tool-retries-001
  revision: 1
  text: Validation errors from function tool parameter validation and from structured output validation can be passed back to the model with a request to retry.
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: Reflection and self-correction
    quote: Validation errors from both function tool parameter validation and [structured output validation](output.md#structured-output) can be passed back to the model with a request to retry.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: tool-retries-002
  revision: 1
  text: You can raise `ModelRetry` from within a tool or output function to tell the model it should retry generating a response.
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: Reflection and self-correction
    quote: You can also raise [`ModelRetry`][pydantic_ai.exceptions.ModelRetry] from within a [tool](tools.md) or [output function](output.md#output-functions) to tell the model it should retry generating a response.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: tool-retries-003
  revision: 1
  text: The default retry count is 1.
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: Reflection and self-correction
    quote: The default retry count is **1** but can be altered for the [entire agent]
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: tool-retries-004
  revision: 1
  text: The retry count can be altered for the entire agent with `retries` or `AgentRetries`, for a specific tool, or for outputs.
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: Reflection and self-correction
    quote: can be altered for the [entire agent][pydantic_ai.agent.Agent.__init__] with `retries` or [`AgentRetries`][pydantic_ai.agent.AgentRetries], a [specific tool][pydantic_ai.agent.Agent.tool], or [outputs][pydantic_ai.agent.Agent.__init__].
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: tool-retries-005
  revision: 1
  text: In the example, a single tool is given its own retry count with `@agent.tool(retries=2)`.
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: How output retries are enforced
    quote: '@agent.tool(retries=2)

      def get_user_by_name(ctx: RunContext[DatabaseConn], name: str) -> int:'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: tool-retries-006
  revision: 1
  text: Tool retries are tracked per tool.
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: How output retries are enforced
    quote: Tool retries are tracked per tool — see [Tool Execution, Retries, and Failures](tools-advanced.md#tool-retries)
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: tool-retries-007
  revision: 1
  text: You can access the current retry count from within a tool, output validator, or output function via `ctx.retry`.
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: Reflection and self-correction
    quote: You can access the current retry count from within a tool, output validator, or output function via [`ctx.retry`][pydantic_ai.tools.RunContext.retry].
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
---

# Tool retries

How a failed tool call is handed back to the model so it can try again, and how many times that is allowed.

- **tool-retries-001** (r1): Validation errors from function tool parameter validation and from structured output validation can be passed back to the model with a request to retry. [^docs-agent]
- **tool-retries-002** (r1): You can raise `ModelRetry` from within a tool or output function to tell the model it should retry generating a response. [^docs-agent]
- **tool-retries-003** (r1): The default retry count is 1. [^docs-agent]
- **tool-retries-004** (r1): The retry count can be altered for the entire agent with `retries` or `AgentRetries`, for a specific tool, or for outputs. [^docs-agent]
- **tool-retries-005** (r1): In the example, a single tool is given its own retry count with `@agent.tool(retries=2)`. [^docs-agent]
- **tool-retries-006** (r1): Tool retries are tracked per tool. [^docs-agent]
- **tool-retries-007** (r1): You can access the current retry count from within a tool, output validator, or output function via `ctx.retry`. [^docs-agent]

Must be understood before: [output-validation](/output-validation.md)

[^docs-agent]: source `docs-agent`, snapshot `/../sources/snapshots/docs-agent/`
