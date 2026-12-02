---
type: concept
title: Usage limits
description: Caps on tokens, requests, tool calls and cost that stop a run from going on too long or costing too much.
x-teach-understand-before: []
x-teach-statements:
- id: usage-limits-001
  revision: 1
  text: Pydantic AI offers a `UsageLimits` structure to help you limit your usage (tokens, requests, tool calls, and cost) on model runs.
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: Usage Limits
    quote: 'Pydantic AI offers a [`UsageLimits`][pydantic_ai.usage.UsageLimits] structure to help you limit your

      usage (tokens, requests, tool calls, and cost) on model runs.'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: usage-limits-002
  revision: 1
  text: You apply usage limits by passing the `usage_limits` argument to the `run{_sync,_stream}` functions.
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: Usage Limits
    quote: You can apply these settings by passing the `usage_limits` argument to the `run{_sync,_stream}` functions.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: usage-limits-003
  revision: 1
  text: A run that hits a limit raises `UsageLimitExceeded` instead of returning a result.
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: Usage Limits
    quote: A run that hits a limit raises [`UsageLimitExceeded`][pydantic_ai.exceptions.UsageLimitExceeded] instead of returning a result.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: usage-limits-004
  revision: 1
  text: With no `usage_limits`, a run gets the default `UsageLimits`, whose `request_limit` is 50.
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: Wrapping up before the request limit {#wrapping-up-before-the-request-limit}
    quote: With no `usage_limits`, a run gets the default [`UsageLimits`][pydantic_ai.usage.UsageLimits], whose `request_limit` is 50.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: usage-limits-005
  revision: 1
  text: Restricting the number of requests can be useful in preventing infinite loops or excessive tool calling.
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: Usage Limits
    quote: Restricting the number of requests can be useful in preventing infinite loops or excessive tool calling.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: usage-limits-006
  revision: 1
  text: '`request_limit` bounds the number of model turns.'
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: Capping tool calls
    quote: Use `request_limit` to bound the number of model turns
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: usage-limits-007
  revision: 1
  text: '`tool_calls_limit` limits the number of successful tool invocations within a single run.'
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: Capping tool calls
    quote: 'If you need a limit on the number of successful tool invocations within a single run, use `tool_calls_limit`:'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: usage-limits-008
  revision: 1
  text: A run that reaches its `request_limit` raises instead of returning output, even when the model has already gathered what it needs.
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: Wrapping up before the request limit {#wrapping-up-before-the-request-limit}
    quote: A run that reaches its `request_limit` raises instead of returning output, even when the model has already gathered what it needs.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: usage-limits-009
  revision: 1
  text: The `tool_calls_limit` is checked before executing tool calls.
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: Capping tool calls
    quote: The `tool_calls_limit` is checked before executing tool calls.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent), round 2
- id: usage-limits-010
  revision: 1
  text: If the model returns parallel tool calls that would exceed the `tool_calls_limit`, no tools will be executed.
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: Capping tool calls
    quote: If the model returns parallel tool calls that would exceed the limit, no tools will be executed.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent), round 2
---

# Usage limits

Caps on tokens, requests, tool calls and cost that stop a run from going on too long or costing too much.

- **usage-limits-001** (r1): Pydantic AI offers a `UsageLimits` structure to help you limit your usage (tokens, requests, tool calls, and cost) on model runs. [^docs-agent]
- **usage-limits-002** (r1): You apply usage limits by passing the `usage_limits` argument to the `run{_sync,_stream}` functions. [^docs-agent]
- **usage-limits-003** (r1): A run that hits a limit raises `UsageLimitExceeded` instead of returning a result. [^docs-agent]
- **usage-limits-004** (r1): With no `usage_limits`, a run gets the default `UsageLimits`, whose `request_limit` is 50. [^docs-agent]
- **usage-limits-005** (r1): Restricting the number of requests can be useful in preventing infinite loops or excessive tool calling. [^docs-agent]
- **usage-limits-006** (r1): `request_limit` bounds the number of model turns. [^docs-agent]
- **usage-limits-007** (r1): `tool_calls_limit` limits the number of successful tool invocations within a single run. [^docs-agent]
- **usage-limits-008** (r1): A run that reaches its `request_limit` raises instead of returning output, even when the model has already gathered what it needs. [^docs-agent]
- **usage-limits-009** (r1): The `tool_calls_limit` is checked before executing tool calls. [^docs-agent]
- **usage-limits-010** (r1): If the model returns parallel tool calls that would exceed the `tool_calls_limit`, no tools will be executed. [^docs-agent]

[^docs-agent]: source `docs-agent`, snapshot `/../sources/snapshots/docs-agent/`
