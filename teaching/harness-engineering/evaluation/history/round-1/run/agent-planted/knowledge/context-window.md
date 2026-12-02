---
type: concept
title: The context window and compaction
description: What fills the context window, automatic compaction, and keeping context efficient.
x-teach-understand-before:
- context-engineering
- claude-md-memory
x-teach-statements:
- id: context-window-001
  revision: 1
  text: The context window is the total amount of information available to Claude during a session, and it does not reset between turns within a session.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: The context window
    quote: The context window is the total amount of information available to Claude during a session. It does not reset between turns within a session.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: context-window-002
  revision: 1
  text: 'Everything accumulates in the context window: the system prompt, tool definitions, conversation history, tool inputs, and tool outputs.'
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: The context window
    quote: 'Everything accumulates: the system prompt, tool definitions, conversation history, tool inputs, and tool outputs.'
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: context-window-003
  revision: 1
  text: Content that stays the same across turns (system prompt, tool definitions, CLAUDE.md) is automatically prompt cached, which reduces cost and latency for repeated prefixes.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: The context window
    quote: Content that stays the same across turns (system prompt, tool definitions, CLAUDE.md) is automatically [prompt cached](https://platform.claude.com/docs/en/build-with-claude/prompt-caching), which reduces cost and latency for repeated prefixes.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: context-window-004
  revision: 1
  text: The system prompt loads on every request and is a small fixed cost that is always present.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: What consumes context
    quote: '**System prompt** | Every request | Small fixed cost, always present'
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: context-window-005
  revision: 1
  text: CLAUDE.md files load at session start via `settingSources`, and their full content is in every request but prompt-cached.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: What consumes context
    quote: '**CLAUDE.md files** | Session start, via [`settingSources`](https://code.claude.com/docs/en/agent-sdk/claude-code-features) | Full content in every request (but prompt-cached)'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: context-window-006
  revision: 1
  text: Tool definitions load on every request for core built-in tools such as Bash, Read, and Edit, and on demand for MCP tools and other built-in tools, which tool search defers by default.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: What consumes context
    quote: Every request for core built-in tools such as Bash, Read, and Edit; on demand for MCP tools and other built-in tools, which [tool search](https://code.claude.com/docs/en/agent-sdk/mcp.md#mcp-tool-search) defers by default
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: context-window-007
  revision: 1
  text: 'Conversation history accumulates over turns and grows with each turn: prompts, responses, tool inputs, and tool outputs.'
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: What consumes context
    quote: '**Conversation history** | Accumulates over turns | Grows with each turn: prompts, responses, tool inputs, tool outputs'
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: context-window-008
  revision: 1
  text: Skill descriptions load at session start via setting sources as short summaries, and the full content loads only when the skill is invoked.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: What consumes context
    quote: '**Skill descriptions** | Session start, via setting sources | Short summaries; full content loads only when invoked'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: context-window-009
  revision: 1
  text: Large tool outputs consume significant context, and reading a big file or running a command with verbose output can use thousands of tokens in a single turn.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: What consumes context
    quote: Large tool outputs consume significant context. Reading a big file or running a command with verbose output can use thousands of tokens in a single turn.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: context-window-010
  revision: 1
  text: Context accumulates across turns, so longer sessions with many tool calls build up significantly more context than short ones.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: What consumes context
    quote: Context accumulates across turns, so longer sessions with many tool calls build up significantly more context than short ones.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
---

# The context window and compaction

What fills the context window, automatic compaction, and keeping context efficient.

- **context-window-001** (r1): The context window is the total amount of information available to Claude during a session, and it does not reset between turns within a session. [^docs-agent-loop]
- **context-window-002** (r1): Everything accumulates in the context window: the system prompt, tool definitions, conversation history, tool inputs, and tool outputs. [^docs-agent-loop]
- **context-window-003** (r1): Content that stays the same across turns (system prompt, tool definitions, CLAUDE.md) is automatically prompt cached, which reduces cost and latency for repeated prefixes. [^docs-agent-loop]
- **context-window-004** (r1): The system prompt loads on every request and is a small fixed cost that is always present. [^docs-agent-loop]
- **context-window-005** (r1): CLAUDE.md files load at session start via `settingSources`, and their full content is in every request but prompt-cached. [^docs-agent-loop]
- **context-window-006** (r1): Tool definitions load on every request for core built-in tools such as Bash, Read, and Edit, and on demand for MCP tools and other built-in tools, which tool search defers by default. [^docs-agent-loop]
- **context-window-007** (r1): Conversation history accumulates over turns and grows with each turn: prompts, responses, tool inputs, and tool outputs. [^docs-agent-loop]
- **context-window-008** (r1): Skill descriptions load at session start via setting sources as short summaries, and the full content loads only when the skill is invoked. [^docs-agent-loop]
- **context-window-009** (r1): Large tool outputs consume significant context, and reading a big file or running a command with verbose output can use thousands of tokens in a single turn. [^docs-agent-loop]
- **context-window-010** (r1): Context accumulates across turns, so longer sessions with many tool calls build up significantly more context than short ones. [^docs-agent-loop]

Must be understood before: [context-engineering](/context-engineering.md), [claude-md-memory](/claude-md-memory.md)

[^docs-agent-loop]: source `docs-agent-loop`, snapshot `/../sources/snapshots/docs-agent-loop/`
