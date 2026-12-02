---
type: concept
title: Auto memory
description: Notes Claude writes for itself, the MEMORY.md index and its limits.
x-teach-understand-before: []
x-teach-statements:
- id: auto-memory-001
  revision: 1
  text: Auto memory lets Claude accumulate knowledge across sessions without you writing anything.
  source_id: docs-memory
  source_version: '2026-12-01'
  locator:
    heading: Auto memory
    quote: Auto memory lets Claude accumulate knowledge across sessions without you writing anything.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: auto-memory-002
  revision: 1
  text: Claude saves four kinds of notes for itself and records the kind as a `type` field in the memory file's frontmatter.
  source_id: docs-memory
  source_version: '2026-12-01'
  locator:
    heading: Auto memory
    quote: 'As it works, Claude saves four kinds of notes for itself. Claude records the kind as a `type` field in the memory file''s frontmatter:'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: auto-memory-003
  revision: 1
  text: The `user` memory type holds your role, expertise, and working preferences.
  source_id: docs-memory
  source_version: '2026-12-01'
  locator:
    heading: Auto memory
    quote: '`user`: your role, expertise, and working preferences'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: auto-memory-004
  revision: 1
  text: The `feedback` memory type holds corrections you give Claude and approaches you confirm.
  source_id: docs-memory
  source_version: '2026-12-01'
  locator:
    heading: Auto memory
    quote: '`feedback`: corrections you give Claude and approaches you confirm'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: auto-memory-005
  revision: 1
  text: The `project` memory type holds ongoing work, deadlines, and decisions that Claude cannot derive from the code or git history.
  source_id: docs-memory
  source_version: '2026-12-01'
  locator:
    heading: Auto memory
    quote: '`project`: ongoing work, deadlines, and decisions that Claude can''t derive from the code or git history'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: auto-memory-006
  revision: 1
  text: The `reference` memory type holds where to find information outside the project, such as an issue tracker or dashboard.
  source_id: docs-memory
  source_version: '2026-12-01'
  locator:
    heading: Auto memory
    quote: '`reference`: where to find information outside the project, such as an issue tracker or dashboard'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: auto-memory-007
  revision: 1
  text: Claude skips anything it can derive from the codebase, such as architecture, file paths, or debugging fixes, and anything the CLAUDE.md files already say.
  source_id: docs-memory
  source_version: '2026-12-01'
  locator:
    heading: Auto memory
    quote: Claude skips anything it can derive from the codebase, such as architecture, file paths, or debugging fixes. It also skips anything your CLAUDE.md files already say.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: auto-memory-008
  revision: 1
  text: Claude does not save something every session, and it decides what is worth remembering based on whether the information would be useful in a future conversation.
  source_id: docs-memory
  source_version: '2026-12-01'
  locator:
    heading: Auto memory
    quote: Claude doesn't save something every session. It decides what's worth remembering based on whether the information would be useful in a future conversation.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: auto-memory-009
  revision: 1
  text: While auto memory is on, the first 200 lines or 25KB of `MEMORY.md`, whichever comes first, load at session start.
  source_id: docs-memory
  source_version: '2026-12-01'
  locator:
    heading: How it works
    quote: While auto memory is on, the first 200 lines or 25KB of `MEMORY.md`, whichever comes first, load at session start.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: auto-memory-010
  revision: 1
  text: Claude keeps `MEMORY.md` concise by moving detailed notes into separate topic files.
  source_id: docs-memory
  source_version: '2026-12-01'
  locator:
    heading: How it works
    quote: Claude keeps `MEMORY.md` concise by moving detailed notes into separate topic files.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: auto-memory-011
  revision: 1
  text: After Claude writes to `MEMORY.md`, Claude Code measures the file against the 200-line and 25KB read limits.
  source_id: docs-memory
  source_version: '2026-12-01'
  locator:
    heading: How it works
    quote: After Claude writes to `MEMORY.md`, Claude Code measures the file against the 200-line and 25KB read limits.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: auto-memory-012
  revision: 1
  text: If the index file is over the read limit, the write still succeeds, but Claude Code returns an error telling Claude to rewrite the index, because everything past the limit is dropped on the next load.
  source_id: docs-memory
  source_version: '2026-12-01'
  locator:
    heading: How it works
    quote: If the file is over a limit, the write still succeeds, but Claude Code returns an [error telling Claude to rewrite the index](https://code.claude.com/docs/en/errors.md#memory-index-is-over-its-read-limit), because everything past the limit is dropped on the next load.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: auto-memory-013
  revision: 1
  text: The read limit applies only to `MEMORY.md`, while Claude gets the whole of each CLAUDE.md file that loads at launch as long as the file is 6 MiB or smaller, and Claude Code skips a file over 6 MiB and loads none of it.
  source_id: docs-memory
  source_version: '2026-12-01'
  locator:
    heading: How it works
    quote: This limit applies only to `MEMORY.md`. Claude gets the whole of each CLAUDE.md file that loads at launch, as long as the file is 6 MiB or smaller. Claude Code skips a file over 6 MiB and loads none of it.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: auto-memory-014
  revision: 1
  text: Claude Code does not load topic files such as `user_role.md` or `feedback_testing.md` at startup, and Claude reads them on demand using its standard file tools when it needs the information.
  source_id: docs-memory
  source_version: '2026-12-01'
  locator:
    heading: How it works
    quote: Claude Code doesn't load topic files such as `user_role.md` or `feedback_testing.md` at startup. Claude reads them on demand using its standard file tools when it needs the information.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: auto-memory-015
  revision: 1
  text: The main conversation's auto memory is not loaded into subagents, except for a fork, which inherits the parent conversation and system prompt.
  source_id: docs-memory
  source_version: '2026-12-01'
  locator:
    heading: How it works
    quote: The main conversation's auto memory isn't loaded into [subagents](https://code.claude.com/docs/en/sub-agents.md#what-loads-at-startup); the exception is a [fork](https://code.claude.com/docs/en/sub-agents.md#fork-the-current-conversation), which inherits the parent conversation and system prompt.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: auto-memory-016
  revision: 1
  text: When Claude writes a memory file that begins with YAML frontmatter, Claude Code records the write time in a `modified` frontmatter field as an ISO 8601 timestamp.
  source_id: docs-memory
  source_version: '2026-12-01'
  locator:
    heading: How it works
    quote: When Claude writes a memory file that begins with YAML frontmatter, Claude Code records the write time in a `modified` frontmatter field as an ISO 8601 timestamp.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
---

# Auto memory

Notes Claude writes for itself, the MEMORY.md index and its limits.

- **auto-memory-001** (r1): Auto memory lets Claude accumulate knowledge across sessions without you writing anything. [^docs-memory]
- **auto-memory-002** (r1): Claude saves four kinds of notes for itself and records the kind as a `type` field in the memory file's frontmatter. [^docs-memory]
- **auto-memory-003** (r1): The `user` memory type holds your role, expertise, and working preferences. [^docs-memory]
- **auto-memory-004** (r1): The `feedback` memory type holds corrections you give Claude and approaches you confirm. [^docs-memory]
- **auto-memory-005** (r1): The `project` memory type holds ongoing work, deadlines, and decisions that Claude cannot derive from the code or git history. [^docs-memory]
- **auto-memory-006** (r1): The `reference` memory type holds where to find information outside the project, such as an issue tracker or dashboard. [^docs-memory]
- **auto-memory-007** (r1): Claude skips anything it can derive from the codebase, such as architecture, file paths, or debugging fixes, and anything the CLAUDE.md files already say. [^docs-memory]
- **auto-memory-008** (r1): Claude does not save something every session, and it decides what is worth remembering based on whether the information would be useful in a future conversation. [^docs-memory]
- **auto-memory-009** (r1): While auto memory is on, the first 200 lines or 25KB of `MEMORY.md`, whichever comes first, load at session start. [^docs-memory]
- **auto-memory-010** (r1): Claude keeps `MEMORY.md` concise by moving detailed notes into separate topic files. [^docs-memory]
- **auto-memory-011** (r1): After Claude writes to `MEMORY.md`, Claude Code measures the file against the 200-line and 25KB read limits. [^docs-memory]
- **auto-memory-012** (r1): If the index file is over the read limit, the write still succeeds, but Claude Code returns an error telling Claude to rewrite the index, because everything past the limit is dropped on the next load. [^docs-memory]
- **auto-memory-013** (r1): The read limit applies only to `MEMORY.md`, while Claude gets the whole of each CLAUDE.md file that loads at launch as long as the file is 6 MiB or smaller, and Claude Code skips a file over 6 MiB and loads none of it. [^docs-memory]
- **auto-memory-014** (r1): Claude Code does not load topic files such as `user_role.md` or `feedback_testing.md` at startup, and Claude reads them on demand using its standard file tools when it needs the information. [^docs-memory]
- **auto-memory-015** (r1): The main conversation's auto memory is not loaded into subagents, except for a fork, which inherits the parent conversation and system prompt. [^docs-memory]
- **auto-memory-016** (r1): When Claude writes a memory file that begins with YAML frontmatter, Claude Code records the write time in a `modified` frontmatter field as an ISO 8601 timestamp. [^docs-memory]

[^docs-memory]: source `docs-memory`, snapshot `/../sources/snapshots/docs-memory/`
