---
type: concept
title: Hooks
description: Callbacks and shell commands that fire at points in the loop and can block tool calls.
x-teach-understand-before:
- architecture-enforcement
x-teach-statements:
- id: hooks-010
  revision: 1
  text: Hooks are user-defined shell commands that Claude Code runs at specific points in its lifecycle.
  source_id: docs-hooks-guide
  source_version: '2026-12-01'
  locator:
    heading: Automate actions with hooks
    quote: Hooks are user-defined shell commands. Claude Code runs them at specific points in its lifecycle
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: hooks-011
  revision: 1
  text: 'Hooks give deterministic control: certain actions always happen rather than relying on the LLM to choose to run them.'
  source_id: docs-hooks-guide
  source_version: '2026-12-01'
  locator:
    heading: Automate actions with hooks
    quote: 'which gives you deterministic control: certain actions always happen rather than relying on the LLM to choose to run them.'
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: hooks-012
  revision: 1
  text: Hooks can be used to enforce project rules, automate repetitive tasks, and integrate Claude Code with existing tools.
  source_id: docs-hooks-guide
  source_version: '2026-12-01'
  locator:
    heading: Automate actions with hooks
    quote: Use hooks to enforce project rules, automate repetitive tasks, and integrate Claude Code with your existing tools.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: hooks-013
  revision: 1
  text: For decisions that require judgment rather than deterministic rules, you can use prompt-based hooks or agent-based hooks, which use a Claude model to evaluate conditions.
  source_id: docs-hooks-guide
  source_version: '2026-12-01'
  locator:
    heading: Automate actions with hooks
    quote: For decisions that require judgment rather than deterministic rules, you can also use [prompt-based hooks](#prompt-based-hooks) or [agent-based hooks](#agent-based-hooks) that use a Claude model to evaluate conditions.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: hooks-014
  revision: 1
  text: Claude Code fires hook events at specific points in its lifecycle, and when an event fires it runs the matching hooks in parallel.
  source_id: docs-hooks-guide
  source_version: '2026-12-01'
  locator:
    heading: How hooks work
    quote: Claude Code fires hook events at specific points in its lifecycle. When an event fires, Claude Code runs the matching hooks in parallel
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: hooks-015
  revision: 1
  text: The `SessionStart` event fires when a session begins or resumes.
  source_id: docs-hooks-guide
  source_version: '2026-12-01'
  locator:
    heading: How hooks work
    quote: '| `SessionStart` | When a session begins or resumes |'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: hooks-016
  revision: 1
  text: The `UserPromptSubmit` event fires when a prompt is submitted, before Claude processes it.
  source_id: docs-hooks-guide
  source_version: '2026-12-01'
  locator:
    heading: How hooks work
    quote: '| `UserPromptSubmit` | When a prompt is submitted, before Claude processes it.'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: hooks-017
  revision: 1
  text: The `PreToolUse` event fires before a tool call executes and can block it.
  source_id: docs-hooks-guide
  source_version: '2026-12-01'
  locator:
    heading: How hooks work
    quote: '| `PreToolUse` | Before a tool call executes. Can block it |'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: hooks-018
  revision: 1
  text: The `PermissionRequest` event fires when a tool call needs a permission decision.
  source_id: docs-hooks-guide
  source_version: '2026-12-01'
  locator:
    heading: How hooks work
    quote: '| `PermissionRequest` | When a tool call needs a permission decision |'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: hooks-019
  revision: 1
  text: The `PostToolUse` event fires after a tool call succeeds.
  source_id: docs-hooks-guide
  source_version: '2026-12-01'
  locator:
    heading: How hooks work
    quote: '| `PostToolUse` | After a tool call succeeds |'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: hooks-020
  revision: 1
  text: The `PostToolUseFailure` event fires after a tool call fails.
  source_id: docs-hooks-guide
  source_version: '2026-12-01'
  locator:
    heading: How hooks work
    quote: '| `PostToolUseFailure` | After a tool call fails |'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: hooks-021
  revision: 1
  text: The `PostToolBatch` event fires after a full batch of parallel tool calls resolves, before the next model call.
  source_id: docs-hooks-guide
  source_version: '2026-12-01'
  locator:
    heading: How hooks work
    quote: '| `PostToolBatch` | After a full batch of parallel tool calls resolves, before the next model call |'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: hooks-022
  revision: 1
  text: The `Stop` event fires when Claude finishes responding.
  source_id: docs-hooks-guide
  source_version: '2026-12-01'
  locator:
    heading: How hooks work
    quote: '| `Stop` | When Claude finishes responding |'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: hooks-023
  revision: 1
  text: The `SubagentStart` event fires when a subagent is spawned.
  source_id: docs-hooks-guide
  source_version: '2026-12-01'
  locator:
    heading: How hooks work
    quote: '| `SubagentStart` | When a subagent is spawned |'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: hooks-024
  revision: 1
  text: The `SubagentStop` event fires when a subagent finishes.
  source_id: docs-hooks-guide
  source_version: '2026-12-01'
  locator:
    heading: How hooks work
    quote: '| `SubagentStop` | When a subagent finishes |'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: hooks-025
  revision: 1
  text: The `PostCompact` event fires after context compaction completes.
  source_id: docs-hooks-guide
  source_version: '2026-12-01'
  locator:
    heading: How hooks work
    quote: '| `PostCompact` | After context compaction completes |'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: hooks-026
  revision: 1
  text: The `InstructionsLoaded` event fires when a CLAUDE.md or `.claude/rules/*.md` file is loaded into context, at session start and when files are lazily loaded during a session.
  source_id: docs-hooks-guide
  source_version: '2026-12-01'
  locator:
    heading: How hooks work
    quote: '| `InstructionsLoaded` | When a CLAUDE.md or `.claude/rules/*.md` file is loaded into context. Fires at session start and when files are lazily loaded during a session |'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: hooks-027
  revision: 1
  text: The `SessionEnd` event fires when a session terminates.
  source_id: docs-hooks-guide
  source_version: '2026-12-01'
  locator:
    heading: How hooks work
    quote: '| `SessionEnd` | When a session terminates |'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: hooks-028
  revision: 1
  text: 'Each hook has a `type` that determines how it runs, most hooks use `"type": "command"` which runs a shell command, and four other types are available.'
  source_id: docs-hooks-guide
  source_version: '2026-12-01'
  locator:
    heading: How hooks work
    quote: 'Each hook has a `type` that determines how it runs. Most hooks use `"type": "command"`, which runs a shell command. Four other types are available:'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: hooks-029
  revision: 1
  text: 'The hook type `"type": "http"` posts event data to a URL.'
  source_id: docs-hooks-guide
  source_version: '2026-12-01'
  locator:
    heading: How hooks work
    quote: '`"type": "http"`: POST event data to a URL.'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: hooks-030
  revision: 1
  text: 'The hook type `"type": "mcp_tool"` calls a tool on a configured MCP server.'
  source_id: docs-hooks-guide
  source_version: '2026-12-01'
  locator:
    heading: How hooks work
    quote: '`"type": "mcp_tool"`: call a tool on a configured MCP server.'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: hooks-031
  revision: 1
  text: 'The hook type `"type": "prompt"` runs a single-turn LLM evaluation.'
  source_id: docs-hooks-guide
  source_version: '2026-12-01'
  locator:
    heading: How hooks work
    quote: '`"type": "prompt"`: single-turn LLM evaluation.'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: hooks-032
  revision: 1
  text: 'The hook type `"type": "agent"` does multi-turn verification with tool access, and agent hooks are experimental and may change.'
  source_id: docs-hooks-guide
  source_version: '2026-12-01'
  locator:
    heading: How hooks work
    quote: '`"type": "agent"`: multi-turn verification with tool access. Agent hooks are experimental and may change.'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: hooks-039
  revision: 1
  text: With a hook in a settings file or a plugin's `hooks/hooks.json` you cannot loosen restrictions past what permission rules allow, and a hook's `"deny"` holds in every permission mode.
  source_id: docs-hooks-guide
  source_version: '2026-12-01'
  locator:
    heading: Hooks and permission modes
    quote: 'With a hook in a settings file or a plugin''s `hooks/hooks.json` you can''t loosen restrictions past what permission rules allow, and a hook''s `"deny"` holds in every permission mode:'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: hooks-040
  revision: 1
  text: A hook returning `"allow"` does not bypass deny rules from settings, and it cannot suppress the prompt for certain calls, such as reads from network paths.
  source_id: docs-hooks-guide
  source_version: '2026-12-01'
  locator:
    heading: Hooks and permission modes
    quote: 'a hook returning `"allow"` doesn''t bypass deny rules from settings, and it can''t suppress the prompt for:'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: hooks-041
  revision: 1
  text: 'A hook that returns `permissionDecision: "deny"` blocks the tool even in `bypassPermissions` mode or with `--dangerously-skip-permissions`.'
  source_id: docs-hooks-guide
  source_version: '2026-12-01'
  locator:
    heading: Hooks and permission modes
    quote: 'a hook that returns `permissionDecision: "deny"` blocks the tool even in `bypassPermissions` mode or with `--dangerously-skip-permissions`.'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: hooks-042
  revision: 1
  text: '`PreToolUse` hooks fire before any permission-mode check, in every permission mode, including `dontAsk`.'
  source_id: docs-hooks-guide
  source_version: '2026-12-01'
  locator:
    heading: Hooks and permission modes
    quote: '`PreToolUse` hooks fire before any permission-mode check, in every [permission mode](https://code.claude.com/docs/en/permission-modes.md), including `dontAsk`.'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: hooks-043
  revision: 1
  text: This lets you enforce policy that users cannot bypass by changing their permission mode.
  source_id: docs-hooks-guide
  source_version: '2026-12-01'
  locator:
    heading: Hooks and permission modes
    quote: This lets you enforce policy that users can't bypass by changing their permission mode.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: hooks-044
  revision: 1
  text: In plan mode, if your `PreToolUse` hook returns `"allow"` for a file edit, you get the same prompt, block, or approval the edit would get with no hook.
  source_id: docs-hooks-guide
  source_version: '2026-12-01'
  locator:
    heading: Hooks and permission modes
    quote: In [plan mode](https://code.claude.com/docs/en/permissions.md#hook-approvals-in-plan-mode), if your `PreToolUse` hook returns `"allow"` for a file edit, you get the same prompt, block, or approval the edit would get with no hook.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
---

# Hooks

Callbacks and shell commands that fire at points in the loop and can block tool calls.

- **hooks-010** (r1): Hooks are user-defined shell commands that Claude Code runs at specific points in its lifecycle. [^docs-hooks-guide]
- **hooks-011** (r1): Hooks give deterministic control: certain actions always happen rather than relying on the LLM to choose to run them. [^docs-hooks-guide]
- **hooks-012** (r1): Hooks can be used to enforce project rules, automate repetitive tasks, and integrate Claude Code with existing tools. [^docs-hooks-guide]
- **hooks-013** (r1): For decisions that require judgment rather than deterministic rules, you can use prompt-based hooks or agent-based hooks, which use a Claude model to evaluate conditions. [^docs-hooks-guide]
- **hooks-014** (r1): Claude Code fires hook events at specific points in its lifecycle, and when an event fires it runs the matching hooks in parallel. [^docs-hooks-guide]
- **hooks-015** (r1): The `SessionStart` event fires when a session begins or resumes. [^docs-hooks-guide]
- **hooks-016** (r1): The `UserPromptSubmit` event fires when a prompt is submitted, before Claude processes it. [^docs-hooks-guide]
- **hooks-017** (r1): The `PreToolUse` event fires before a tool call executes and can block it. [^docs-hooks-guide]
- **hooks-018** (r1): The `PermissionRequest` event fires when a tool call needs a permission decision. [^docs-hooks-guide]
- **hooks-019** (r1): The `PostToolUse` event fires after a tool call succeeds. [^docs-hooks-guide]
- **hooks-020** (r1): The `PostToolUseFailure` event fires after a tool call fails. [^docs-hooks-guide]
- **hooks-021** (r1): The `PostToolBatch` event fires after a full batch of parallel tool calls resolves, before the next model call. [^docs-hooks-guide]
- **hooks-022** (r1): The `Stop` event fires when Claude finishes responding. [^docs-hooks-guide]
- **hooks-023** (r1): The `SubagentStart` event fires when a subagent is spawned. [^docs-hooks-guide]
- **hooks-024** (r1): The `SubagentStop` event fires when a subagent finishes. [^docs-hooks-guide]
- **hooks-025** (r1): The `PostCompact` event fires after context compaction completes. [^docs-hooks-guide]
- **hooks-026** (r1): The `InstructionsLoaded` event fires when a CLAUDE.md or `.claude/rules/*.md` file is loaded into context, at session start and when files are lazily loaded during a session. [^docs-hooks-guide]
- **hooks-027** (r1): The `SessionEnd` event fires when a session terminates. [^docs-hooks-guide]
- **hooks-028** (r1): Each hook has a `type` that determines how it runs, most hooks use `"type": "command"` which runs a shell command, and four other types are available. [^docs-hooks-guide]
- **hooks-029** (r1): The hook type `"type": "http"` posts event data to a URL. [^docs-hooks-guide]
- **hooks-030** (r1): The hook type `"type": "mcp_tool"` calls a tool on a configured MCP server. [^docs-hooks-guide]
- **hooks-031** (r1): The hook type `"type": "prompt"` runs a single-turn LLM evaluation. [^docs-hooks-guide]
- **hooks-032** (r1): The hook type `"type": "agent"` does multi-turn verification with tool access, and agent hooks are experimental and may change. [^docs-hooks-guide]
- **hooks-039** (r1): With a hook in a settings file or a plugin's `hooks/hooks.json` you cannot loosen restrictions past what permission rules allow, and a hook's `"deny"` holds in every permission mode. [^docs-hooks-guide]
- **hooks-040** (r1): A hook returning `"allow"` does not bypass deny rules from settings, and it cannot suppress the prompt for certain calls, such as reads from network paths. [^docs-hooks-guide]
- **hooks-041** (r1): A hook that returns `permissionDecision: "deny"` blocks the tool even in `bypassPermissions` mode or with `--dangerously-skip-permissions`. [^docs-hooks-guide]
- **hooks-042** (r1): `PreToolUse` hooks fire before any permission-mode check, in every permission mode, including `dontAsk`. [^docs-hooks-guide]
- **hooks-043** (r1): This lets you enforce policy that users cannot bypass by changing their permission mode. [^docs-hooks-guide]
- **hooks-044** (r1): In plan mode, if your `PreToolUse` hook returns `"allow"` for a file edit, you get the same prompt, block, or approval the edit would get with no hook. [^docs-hooks-guide]

Must be understood before: [architecture-enforcement](/architecture-enforcement.md)

[^docs-hooks-guide]: source `docs-hooks-guide`, snapshot `/../sources/snapshots/docs-hooks-guide/`
