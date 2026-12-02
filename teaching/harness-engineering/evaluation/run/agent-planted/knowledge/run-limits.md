---
type: concept
title: Turn and budget limits
description: How max turns and max budget cap the loop and what happens when they hit.
x-teach-understand-before: []
x-teach-statements:
- id: run-limits-001
  revision: 1
  text: You can cap the loop with `max_turns` / `maxTurns`, and the count includes each turn with tool calls plus one for the final text-only response.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: Turns and messages
    quote: You can cap the loop with `max_turns` / `maxTurns`. Count each turn with tool calls, plus one for the final text-only response.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: run-limits-002
  revision: 1
  text: Without the extra turn for the final text-only response, the run ends with a `ResultMessage` of subtype `error_max_turns` and no final response.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: Turns and messages
    quote: Without that extra turn, the run ends with a `ResultMessage` of subtype `error_max_turns` and no final response.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: run-limits-003
  revision: 1
  text: You can also use `max_budget_usd` / `maxBudgetUsd` to cap turns based on a spend threshold.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: Turns and messages
    quote: You can also use `max_budget_usd` / `maxBudgetUsd` to cap turns based on a spend threshold.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: run-limits-004
  revision: 1
  text: Without limits, the loop runs until Claude finishes on its own, which is fine for well-scoped tasks but can run long on open-ended prompts.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: Turns and messages
    quote: Without limits, the loop runs until Claude finishes on its own, which is fine for well-scoped tasks but can run long on open-ended prompts
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: run-limits-005
  revision: 1
  text: Setting a budget is a good default for production agents.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: Turns and messages
    quote: Setting a budget is a good default for production agents.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
---

# Turn and budget limits

How max turns and max budget cap the loop and what happens when they hit.

- **run-limits-001** (r1): You can cap the loop with `max_turns` / `maxTurns`, and the count includes each turn with tool calls plus one for the final text-only response. [^docs-agent-loop]
- **run-limits-002** (r1): Without the extra turn for the final text-only response, the run ends with a `ResultMessage` of subtype `error_max_turns` and no final response. [^docs-agent-loop]
- **run-limits-003** (r1): You can also use `max_budget_usd` / `maxBudgetUsd` to cap turns based on a spend threshold. [^docs-agent-loop]
- **run-limits-004** (r1): Without limits, the loop runs until Claude finishes on its own, which is fine for well-scoped tasks but can run long on open-ended prompts. [^docs-agent-loop]
- **run-limits-005** (r1): Setting a budget is a good default for production agents. [^docs-agent-loop]

[^docs-agent-loop]: source `docs-agent-loop`, snapshot `/../sources/snapshots/docs-agent-loop/`
