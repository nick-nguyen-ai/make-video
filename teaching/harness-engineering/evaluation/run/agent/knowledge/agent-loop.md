---
type: concept
title: The agent loop
description: Prompt, evaluate, call tools, feed results back, repeat until no tool calls remain.
x-teach-understand-before:
- run-limits
- tool-calling
- context-window
- hooks
x-teach-statements:
- id: agent-loop-001
  revision: 1
  text: In the SDK's execution loop, Claude evaluates the prompt, calls tools to take action, receives the results, and repeats until the task is complete.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: How the agent loop works
    quote: Claude evaluates your prompt, calls tools to take action, receives the results, and repeats until the task is complete.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: agent-loop-002
  revision: 1
  text: The Agent SDK lets you embed Claude Code's autonomous agent loop in your own applications.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: How the agent loop works
    quote: The Agent SDK lets you embed Claude Code's autonomous agent loop in your own applications.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: agent-loop-003
  revision: 1
  text: At the start of the loop, Claude receives the prompt along with the system prompt, tool definitions, and conversation history.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: The loop at a glance
    quote: Claude receives your prompt, along with the system prompt, tool definitions, and conversation history.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: agent-loop-004
  revision: 1
  text: Claude evaluates the current state and may respond with text, request one or more tool calls, or both.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: The loop at a glance
    quote: Claude evaluates the current state and determines how to proceed. It may respond with text, request one or more tool calls, or both.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: agent-loop-005
  revision: 1
  text: The SDK runs each requested tool and collects the results, and each set of tool results feeds back to Claude for the next decision.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: The loop at a glance
    quote: The SDK runs each requested tool and collects the results. Each set of tool results feeds back to Claude for the next decision.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: agent-loop-006
  revision: 1
  text: Claude continues calling tools and processing results until it produces a response with no tool calls.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: The loop at a glance
    quote: Claude continues calling tools and processing results until it produces a response with no tool calls.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: agent-loop-007
  revision: 1
  text: 'A turn is one pass through the loop: Claude produces output, and if it includes tool calls, the SDK executes them and the results feed back to Claude automatically.'
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: Turns and messages
    quote: 'A turn is one pass through the loop: Claude produces output, and if it includes tool calls, the SDK executes them and the results feed back to Claude automatically.'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: agent-loop-008
  revision: 1
  text: Turns happen without yielding control back to your code, and they continue until Claude produces output with no tool calls, at which point the loop ends and the final result is delivered.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: Turns and messages
    quote: This happens without yielding control back to your code. Turns continue until Claude produces output with no tool calls, at which point the loop ends and the final result is delivered.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: agent-loop-009
  revision: 1
  text: In the example, in turn 1 Claude calls `Bash` to run `npm test`.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: Turns and messages
    quote: Turn 1:** Claude calls `Bash` to run `npm test`. The SDK yields an
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: agent-loop-010
  revision: 1
  text: In the example, the final turn is a text-only response from Claude with no tool calls.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: Turns and messages
    quote: Claude produces a text-only response with no tool calls
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: agent-loop-011
  revision: 1
  text: 'In the example, the session took four turns: three with tool calls and one final text-only response.'
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: Turns and messages
    quote: 'That was four turns: three with tool calls, one final text-only response.'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: agent-loop-012
  revision: 1
  text: In the Return result step of the loop, the SDK yields a final `AssistantMessage` with the text response (no tool calls), followed by a `ResultMessage` with the final text, token usage, cost, and session ID.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: The loop at a glance
    quote: '**Return result.** The SDK yields a final [`AssistantMessage`](#message-types) with the text response (no tool calls), followed by a [`ResultMessage`](#message-types) with the final text, token usage, cost, and session ID.'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
---

# The agent loop

Prompt, evaluate, call tools, feed results back, repeat until no tool calls remain.

- **agent-loop-001** (r1): In the SDK's execution loop, Claude evaluates the prompt, calls tools to take action, receives the results, and repeats until the task is complete. [^docs-agent-loop]
- **agent-loop-002** (r1): The Agent SDK lets you embed Claude Code's autonomous agent loop in your own applications. [^docs-agent-loop]
- **agent-loop-003** (r1): At the start of the loop, Claude receives the prompt along with the system prompt, tool definitions, and conversation history. [^docs-agent-loop]
- **agent-loop-004** (r1): Claude evaluates the current state and may respond with text, request one or more tool calls, or both. [^docs-agent-loop]
- **agent-loop-005** (r1): The SDK runs each requested tool and collects the results, and each set of tool results feeds back to Claude for the next decision. [^docs-agent-loop]
- **agent-loop-006** (r1): Claude continues calling tools and processing results until it produces a response with no tool calls. [^docs-agent-loop]
- **agent-loop-007** (r1): A turn is one pass through the loop: Claude produces output, and if it includes tool calls, the SDK executes them and the results feed back to Claude automatically. [^docs-agent-loop]
- **agent-loop-008** (r1): Turns happen without yielding control back to your code, and they continue until Claude produces output with no tool calls, at which point the loop ends and the final result is delivered. [^docs-agent-loop]
- **agent-loop-009** (r1): In the example, in turn 1 Claude calls `Bash` to run `npm test`. [^docs-agent-loop]
- **agent-loop-010** (r1): In the example, the final turn is a text-only response from Claude with no tool calls. [^docs-agent-loop]
- **agent-loop-011** (r1): In the example, the session took four turns: three with tool calls and one final text-only response. [^docs-agent-loop]
- **agent-loop-012** (r1): In the Return result step of the loop, the SDK yields a final `AssistantMessage` with the text response (no tool calls), followed by a `ResultMessage` with the final text, token usage, cost, and session ID. [^docs-agent-loop]

Must be understood before: [run-limits](/run-limits.md), [tool-calling](/tool-calling.md), [context-window](/context-window.md), [hooks](/hooks.md)

[^docs-agent-loop]: source `docs-agent-loop`, snapshot `/../sources/snapshots/docs-agent-loop/`
