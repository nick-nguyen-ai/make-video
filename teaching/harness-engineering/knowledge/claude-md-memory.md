---
type: concept
title: CLAUDE.md memory files
description: Instruction files that carry knowledge across sessions, and how they differ from auto memory.
x-teach-understand-before:
- auto-memory
x-teach-statements:
- id: claude-md-memory-001
  revision: 1
  text: Each Claude Code session begins with a fresh context window, and CLAUDE.md files and auto memory carry knowledge across sessions.
  source_id: docs-memory
  source_version: '2026-12-01'
  locator:
    heading: How Claude remembers your project
    quote: 'Each Claude Code session begins with a fresh context window. CLAUDE.md files and auto memory carry knowledge across sessions:'
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: claude-md-memory-002
  revision: 1
  text: CLAUDE.md files are instructions you write to give Claude persistent context.
  source_id: docs-memory
  source_version: '2026-12-01'
  locator:
    heading: How Claude remembers your project
    quote: instructions you write to give Claude persistent context.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: claude-md-memory-003
  revision: 1
  text: Auto memory is notes Claude writes itself based on your corrections and preferences.
  source_id: docs-memory
  source_version: '2026-12-01'
  locator:
    heading: How Claude remembers your project
    quote: notes Claude writes itself based on your corrections and preferences
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: claude-md-memory-004
  revision: 1
  text: Use CLAUDE.md files when you want to guide Claude's behavior, and auto memory lets Claude learn from your corrections without manual effort.
  source_id: docs-memory
  source_version: '2026-12-01'
  locator:
    heading: CLAUDE.md vs auto memory
    quote: Use CLAUDE.md files when you want to guide Claude's behavior. Auto memory lets Claude learn from your corrections without manual effort.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: claude-md-memory-005
  revision: 1
  text: CLAUDE.md files contain instructions and rules, while auto memory contains learnings and patterns.
  source_id: docs-memory
  source_version: '2026-12-01'
  locator:
    heading: CLAUDE.md vs auto memory
    quote: '**What it contains** | Instructions and rules | Learnings and patterns'
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: claude-md-memory-006
  revision: 1
  text: CLAUDE.md files have project, user, or org scope, while auto memory is per repository and shared across worktrees.
  source_id: docs-memory
  source_version: '2026-12-01'
  locator:
    heading: CLAUDE.md vs auto memory
    quote: '**Scope** | Project, user, or org | Per repository, shared across worktrees'
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: claude-md-memory-007
  revision: 1
  text: CLAUDE.md files are loaded into every session, while auto memory is loaded into sessions with auto memory on, up to the first 200 lines or 25KB of `MEMORY.md`.
  source_id: docs-memory
  source_version: '2026-12-01'
  locator:
    heading: CLAUDE.md vs auto memory
    quote: '**Loaded into** | Every session | Sessions with [auto memory on](#enable-or-disable-auto-memory), up to the first 200 lines or 25KB of [`MEMORY.md`](#how-it-works)'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: claude-md-memory-008
  revision: 1
  text: CLAUDE.md files are for coding standards, workflows, and project architecture, while auto memory is for your preferences, corrections you give Claude, and project context Claude cannot derive from the code.
  source_id: docs-memory
  source_version: '2026-12-01'
  locator:
    heading: CLAUDE.md vs auto memory
    quote: '**Use for** | Coding standards, workflows, project architecture | Your preferences, corrections you give Claude, project context Claude can''t derive from the code'
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: claude-md-memory-009
  revision: 1
  text: Subagents can also maintain their own auto memory.
  source_id: docs-memory
  source_version: '2026-12-01'
  locator:
    heading: CLAUDE.md vs auto memory
    quote: Subagents can also maintain their own auto memory.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: claude-md-memory-010
  revision: 1
  text: Claude treats CLAUDE.md files and auto memory as context, and they are not enforced configuration.
  source_id: docs-memory
  source_version: '2026-12-01'
  locator:
    heading: CLAUDE.md vs auto memory
    quote: Claude treats CLAUDE.md files and auto memory as context. They aren't enforced configuration.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: claude-md-memory-011
  revision: 1
  text: To block an action regardless of what Claude decides, use a PreToolUse hook instead of CLAUDE.md or auto memory.
  source_id: docs-memory
  source_version: '2026-12-01'
  locator:
    heading: CLAUDE.md vs auto memory
    quote: To block an action regardless of what Claude decides, use a [PreToolUse hook](https://code.claude.com/docs/en/hooks-guide.md) instead.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: claude-md-memory-012
  revision: 1
  text: The more specific and concise your instructions are, the more consistently Claude follows them.
  source_id: docs-memory
  source_version: '2026-12-01'
  locator:
    heading: CLAUDE.md vs auto memory
    quote: The more specific and concise your instructions, the more consistently Claude follows them.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
---

# CLAUDE.md memory files

Instruction files that carry knowledge across sessions, and how they differ from auto memory.

- **claude-md-memory-001** (r1): Each Claude Code session begins with a fresh context window, and CLAUDE.md files and auto memory carry knowledge across sessions. [^docs-memory]
- **claude-md-memory-002** (r1): CLAUDE.md files are instructions you write to give Claude persistent context. [^docs-memory]
- **claude-md-memory-003** (r1): Auto memory is notes Claude writes itself based on your corrections and preferences. [^docs-memory]
- **claude-md-memory-004** (r1): Use CLAUDE.md files when you want to guide Claude's behavior, and auto memory lets Claude learn from your corrections without manual effort. [^docs-memory]
- **claude-md-memory-005** (r1): CLAUDE.md files contain instructions and rules, while auto memory contains learnings and patterns. [^docs-memory]
- **claude-md-memory-006** (r1): CLAUDE.md files have project, user, or org scope, while auto memory is per repository and shared across worktrees. [^docs-memory]
- **claude-md-memory-007** (r1): CLAUDE.md files are loaded into every session, while auto memory is loaded into sessions with auto memory on, up to the first 200 lines or 25KB of `MEMORY.md`. [^docs-memory]
- **claude-md-memory-008** (r1): CLAUDE.md files are for coding standards, workflows, and project architecture, while auto memory is for your preferences, corrections you give Claude, and project context Claude cannot derive from the code. [^docs-memory]
- **claude-md-memory-009** (r1): Subagents can also maintain their own auto memory. [^docs-memory]
- **claude-md-memory-010** (r1): Claude treats CLAUDE.md files and auto memory as context, and they are not enforced configuration. [^docs-memory]
- **claude-md-memory-011** (r1): To block an action regardless of what Claude decides, use a PreToolUse hook instead of CLAUDE.md or auto memory. [^docs-memory]
- **claude-md-memory-012** (r1): The more specific and concise your instructions are, the more consistently Claude follows them. [^docs-memory]

Must be understood before: [auto-memory](/auto-memory.md)

[^docs-memory]: source `docs-memory`, snapshot `/../sources/snapshots/docs-memory/`
