---
type: concept
title: Tools and tool calling
description: Built-in tools, how tool calls run, and how denied calls come back to Claude.
x-teach-understand-before:
- tool-design
- permission-system
x-teach-statements:
- id: tool-calling-001
  revision: 1
  text: Tools give your agent the ability to take action, and without tools Claude can only respond with text.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: Tool execution
    quote: Tools give your agent the ability to take action. Without tools, Claude can only respond with text.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-calling-002
  revision: 1
  text: With tools, Claude can read files, run commands, search code, and interact with external services.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: Tool execution
    quote: With tools, Claude can read files, run commands, search code, and interact with external services.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-calling-003
  revision: 1
  text: The SDK includes the same built-in tools that power Claude Code.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: Built-in tools
    quote: 'The SDK includes the same tools that power Claude Code:'
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-calling-004
  revision: 1
  text: The file operation tools `Read`, `Edit`, and `Write` read, modify, and create files.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: Built-in tools
    quote: '`Read`, `Edit`, `Write` | Read, modify, and create files'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-calling-005
  revision: 1
  text: The search tools `Glob` and `Grep` find files by pattern and search content with regex.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: Built-in tools
    quote: '`Glob`, `Grep` | Find files by pattern, search content with regex'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-calling-006
  revision: 1
  text: The execution tool `Bash` runs shell commands, scripts, and git operations.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: Built-in tools
    quote: '`Bash` | Run shell commands, scripts, git operations'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-calling-007
  revision: 1
  text: The web tools `WebSearch` and `WebFetch` search the web and fetch and parse pages.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: Built-in tools
    quote: '`WebSearch`, `WebFetch` | Search the web, fetch and parse pages'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-calling-008
  revision: 1
  text: The discovery tool `ToolSearch` dynamically finds and loads tools on demand instead of preloading all of them.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: Built-in tools
    quote: '`ToolSearch` | Dynamically find and load tools on-demand instead of preloading all of them'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-calling-009
  revision: 1
  text: The orchestration tools `Agent`, `Skill`, `AskUserQuestion`, `TaskCreate`, and `TaskUpdate` spawn subagents, invoke skills, ask the user, and track tasks.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: Built-in tools
    quote: '`Agent`, `Skill`, `AskUserQuestion`, `TaskCreate`, `TaskUpdate` | Spawn subagents, invoke skills, ask the user, track tasks'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-calling-010
  revision: 1
  text: On models that do not get the task-tracking tools, Claude Code provides `TaskCreate` and `TaskUpdate` only when you opt in.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: Built-in tools
    quote: models that don't get the task-tracking tools](https://code.claude.com/docs/en/agent-sdk/todo-tracking.md#model-availability), Claude Code provides `TaskCreate` and `TaskUpdate` only when you opt in.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-calling-011
  revision: 1
  text: When Claude requests multiple tool calls in a single turn, both SDKs can run them concurrently or sequentially depending on the tool.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: Parallel tool execution
    quote: When Claude requests multiple tool calls in a single turn, both SDKs can run them concurrently or sequentially depending on the tool.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-calling-012
  revision: 1
  text: Read-only tools such as `Read`, `Glob`, `Grep`, and MCP tools marked as read-only can run concurrently, while tools that modify state such as `Edit`, `Write`, and `Bash` run sequentially to avoid conflicts.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: Parallel tool execution
    quote: Read-only tools (like `Read`, `Glob`, `Grep`, and MCP tools marked as read-only) can run concurrently. Tools that modify state (like `Edit`, `Write`, and `Bash`) run sequentially to avoid conflicts.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-calling-013
  revision: 1
  text: Custom tools default to sequential execution, and to enable parallel execution for a custom tool you set `readOnlyHint` in its annotations.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: Parallel tool execution
    quote: Custom tools default to sequential execution. To enable parallel execution for a custom tool, set `readOnlyHint` in its annotations.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-calling-014
  revision: 1
  text: Claude determines which tools to call based on the task, but you control whether those calls are allowed to execute.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: Tool permissions
    quote: Claude determines which tools to call based on the task, but you control whether those calls are allowed to execute.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-calling-015
  revision: 1
  text: When a tool is denied, Claude receives a rejection message as the tool result and typically attempts a different approach or reports that it could not proceed.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: Tool permissions
    quote: When a tool is denied, Claude receives a rejection message as the tool result and typically attempts a different approach or reports that it couldn't proceed.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-calling-017
  revision: 1
  text: You can scope individual tools with rules like `"Bash(npm *)"` to auto-approve specific commands.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: Tool permissions
    quote: You can also scope individual tools with rules like `"Bash(npm *)"` to auto-approve specific commands.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
---

# Tools and tool calling

Built-in tools, how tool calls run, and how denied calls come back to Claude.

- **tool-calling-001** (r1): Tools give your agent the ability to take action, and without tools Claude can only respond with text. [^docs-agent-loop]
- **tool-calling-002** (r1): With tools, Claude can read files, run commands, search code, and interact with external services. [^docs-agent-loop]
- **tool-calling-003** (r1): The SDK includes the same built-in tools that power Claude Code. [^docs-agent-loop]
- **tool-calling-004** (r1): The file operation tools `Read`, `Edit`, and `Write` read, modify, and create files. [^docs-agent-loop]
- **tool-calling-005** (r1): The search tools `Glob` and `Grep` find files by pattern and search content with regex. [^docs-agent-loop]
- **tool-calling-006** (r1): The execution tool `Bash` runs shell commands, scripts, and git operations. [^docs-agent-loop]
- **tool-calling-007** (r1): The web tools `WebSearch` and `WebFetch` search the web and fetch and parse pages. [^docs-agent-loop]
- **tool-calling-008** (r1): The discovery tool `ToolSearch` dynamically finds and loads tools on demand instead of preloading all of them. [^docs-agent-loop]
- **tool-calling-009** (r1): The orchestration tools `Agent`, `Skill`, `AskUserQuestion`, `TaskCreate`, and `TaskUpdate` spawn subagents, invoke skills, ask the user, and track tasks. [^docs-agent-loop]
- **tool-calling-010** (r1): On models that do not get the task-tracking tools, Claude Code provides `TaskCreate` and `TaskUpdate` only when you opt in. [^docs-agent-loop]
- **tool-calling-011** (r1): When Claude requests multiple tool calls in a single turn, both SDKs can run them concurrently or sequentially depending on the tool. [^docs-agent-loop]
- **tool-calling-012** (r1): Read-only tools such as `Read`, `Glob`, `Grep`, and MCP tools marked as read-only can run concurrently, while tools that modify state such as `Edit`, `Write`, and `Bash` run sequentially to avoid conflicts. [^docs-agent-loop]
- **tool-calling-013** (r1): Custom tools default to sequential execution, and to enable parallel execution for a custom tool you set `readOnlyHint` in its annotations. [^docs-agent-loop]
- **tool-calling-014** (r1): Claude determines which tools to call based on the task, but you control whether those calls are allowed to execute. [^docs-agent-loop]
- **tool-calling-015** (r1): When a tool is denied, Claude receives a rejection message as the tool result and typically attempts a different approach or reports that it could not proceed. [^docs-agent-loop]
- **tool-calling-017** (r1): You can scope individual tools with rules like `"Bash(npm *)"` to auto-approve specific commands. [^docs-agent-loop]

Must be understood before: [tool-design](/tool-design.md), [permission-system](/permission-system.md)

[^docs-agent-loop]: source `docs-agent-loop`, snapshot `/../sources/snapshots/docs-agent-loop/`
