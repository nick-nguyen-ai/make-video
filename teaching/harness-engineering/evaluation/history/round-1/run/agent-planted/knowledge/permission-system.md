---
type: concept
title: The permission system
description: Tiered approval by tool type, allow and deny options, and prompts.
x-teach-understand-before:
- permission-modes
- hooks
x-teach-statements:
- id: permission-system-001
  revision: 1
  text: '`allowed_tools` / `allowedTools` auto-approves listed tools, so an agent with `["Read", "Glob", "Grep"]` in its allowed tools list runs those tools without prompting, with exceptions such as reads from network paths.'
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: Tool permissions
    quote: '`allowed_tools` / `allowedTools`** auto-approves listed tools. An agent with `["Read", "Glob", "Grep"]` in its allowed tools list runs those tools without prompting, with exceptions such as reads from'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: permission-system-002
  revision: 1
  text: Tools not listed in the allow list are still available, and calls to them that need approval fall through to the permission mode and `canUseTool`.
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: Tool permissions
    quote: Tools not listed are still available, and calls to them that need approval fall through to the permission mode and `canUseTool`.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: permission-system-003
  revision: 1
  text: '`disallowed_tools` / `disallowedTools` blocks listed tools, regardless of other settings.'
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: Tool permissions
    quote: '`disallowed_tools` / `disallowedTools`** blocks listed tools, regardless of other settings.'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: permission-system-004
  revision: 1
  text: '`permission_mode` / `permissionMode` controls how much human oversight you want.'
  source_id: docs-agent-loop
  source_version: '2026-12-01'
  locator:
    heading: Tool permissions
    quote: '`permission_mode` / `permissionMode`** controls how much human oversight you want.'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: permission-system-005
  revision: 1
  text: Claude Code supports fine-grained permissions so that you can specify exactly what the agent is allowed to do and what it can't.
  source_id: docs-permissions
  source_version: '2026-12-01'
  locator:
    heading: Configure permissions
    quote: Claude Code supports fine-grained permissions so that you can specify exactly what the agent is allowed to do and what it can't.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: permission-system-006
  revision: 1
  text: Permission settings can be checked into version control to share with every developer in an organization, and each developer can customize their own.
  source_id: docs-permissions
  source_version: '2026-12-01'
  locator:
    heading: Configure permissions
    quote: You can check permission settings into version control to share them with every developer in your organization, and each developer can customize their own.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: permission-system-007
  revision: 1
  text: Claude Code uses a tiered permission system to balance power and safety.
  source_id: docs-permissions
  source_version: '2026-12-01'
  locator:
    heading: Permission system
    quote: Claude Code uses a tiered permission system to balance power and safety.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: permission-system-008
  revision: 1
  text: Read-only tools such as file reads and Grep need no approval within the working directory and additional directories.
  source_id: docs-permissions
  source_version: '2026-12-01'
  locator:
    heading: Permission system
    quote: Read-only | File reads, Grep | No, within the [working directory and additional directories](#working-directories) | N/A
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: permission-system-009
  revision: 1
  text: Bash commands need approval except a built-in set of read-only commands, and "Yes, and don't ask again" lasts permanently per repository and command.
  source_id: docs-permissions
  source_version: '2026-12-01'
  locator:
    heading: Permission system
    quote: Bash commands | Shell execution | Yes, except a built-in set of [read-only commands](#read-only-commands) | Permanently per repository and command
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: permission-system-010
  revision: 1
  text: File modification needs approval except files such as Claude Code's own plan and auto memory files, and "Yes, and don't ask again" lasts until session end.
  source_id: docs-permissions
  source_version: '2026-12-01'
  locator:
    heading: Permission system
    quote: File modification | Edit/write files | Yes, except files such as Claude Code's own plan and [auto memory](https://code.claude.com/docs/en/memory.md#auto-memory) files | Until session end
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: permission-system-011
  revision: 1
  text: '`WebFetch` needs approval except a built-in set of preapproved documentation domains, and "Yes, and don''t ask again" lasts permanently per repository and domain.'
  source_id: docs-permissions
  source_version: '2026-12-01'
  locator:
    heading: Permission system
    quote: Web fetch | WebFetch | Yes, except a built-in set of [preapproved documentation domains](https://code.claude.com/docs/en/tools-reference.md#webfetch-tool-behavior) | Permanently per repository and domain
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: permission-system-012
  revision: 1
  text: '`WebSearch` needs approval, and "Yes, and don''t ask again" lasts permanently per repository.'
  source_id: docs-permissions
  source_version: '2026-12-01'
  locator:
    heading: Permission system
    quote: Web search | WebSearch | Yes | Permanently per repository
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: permission-system-013
  revision: 1
  text: The table of tool types shows whether Manual mode asks before the action runs.
  source_id: docs-permissions
  source_version: '2026-12-01'
  locator:
    heading: Permission system
    quote: The table shows, for each tool type, whether Manual mode asks before the action runs.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: permission-system-014
  revision: 1
  text: In auto mode a classifier reviews actions instead of the user.
  source_id: docs-permissions
  source_version: '2026-12-01'
  locator:
    heading: Permission system
    quote: in auto mode a classifier reviews actions instead of you
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: permission-system-016
  revision: 1
  text: A file-modification approval is not saved to the settings file and lasts until the session ends.
  source_id: docs-permissions
  source_version: '2026-12-01'
  locator:
    heading: Permission system
    quote: 'A file-modification approval isn''t saved to the file: as the table shows, it lasts until the session ends.'
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: permission-system-017
  revision: 1
  text: Claude Code offers the "don't ask again" and rest-of-session options only when the prompt can show everything they would allow, so a saved rule covers only what its option named.
  source_id: docs-permissions
  source_version: '2026-12-01'
  locator:
    heading: Permission system
    quote: Claude Code offers those options only when the prompt can show you everything they would allow, so a rule you save from a prompt covers only what its option named.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
---

# The permission system

Tiered approval by tool type, allow and deny options, and prompts.

- **permission-system-001** (r1): `allowed_tools` / `allowedTools` auto-approves listed tools, so an agent with `["Read", "Glob", "Grep"]` in its allowed tools list runs those tools without prompting, with exceptions such as reads from network paths. [^docs-agent-loop]
- **permission-system-002** (r1): Tools not listed in the allow list are still available, and calls to them that need approval fall through to the permission mode and `canUseTool`. [^docs-agent-loop]
- **permission-system-003** (r1): `disallowed_tools` / `disallowedTools` blocks listed tools, regardless of other settings. [^docs-agent-loop]
- **permission-system-004** (r1): `permission_mode` / `permissionMode` controls how much human oversight you want. [^docs-agent-loop]
- **permission-system-005** (r1): Claude Code supports fine-grained permissions so that you can specify exactly what the agent is allowed to do and what it can't. [^docs-permissions]
- **permission-system-006** (r1): Permission settings can be checked into version control to share with every developer in an organization, and each developer can customize their own. [^docs-permissions]
- **permission-system-007** (r1): Claude Code uses a tiered permission system to balance power and safety. [^docs-permissions]
- **permission-system-008** (r1): Read-only tools such as file reads and Grep need no approval within the working directory and additional directories. [^docs-permissions]
- **permission-system-009** (r1): Bash commands need approval except a built-in set of read-only commands, and "Yes, and don't ask again" lasts permanently per repository and command. [^docs-permissions]
- **permission-system-010** (r1): File modification needs approval except files such as Claude Code's own plan and auto memory files, and "Yes, and don't ask again" lasts until session end. [^docs-permissions]
- **permission-system-011** (r1): `WebFetch` needs approval except a built-in set of preapproved documentation domains, and "Yes, and don't ask again" lasts permanently per repository and domain. [^docs-permissions]
- **permission-system-012** (r1): `WebSearch` needs approval, and "Yes, and don't ask again" lasts permanently per repository. [^docs-permissions]
- **permission-system-013** (r1): The table of tool types shows whether Manual mode asks before the action runs. [^docs-permissions]
- **permission-system-014** (r1): In auto mode a classifier reviews actions instead of the user. [^docs-permissions]
- **permission-system-016** (r1): A file-modification approval is not saved to the settings file and lasts until the session ends. [^docs-permissions]
- **permission-system-017** (r1): Claude Code offers the "don't ask again" and rest-of-session options only when the prompt can show everything they would allow, so a saved rule covers only what its option named. [^docs-permissions]

Must be understood before: [permission-modes](/permission-modes.md), [hooks](/hooks.md)

[^docs-agent-loop]: source `docs-agent-loop`, snapshot `/../sources/snapshots/docs-agent-loop/`
[^docs-permissions]: source `docs-permissions`, snapshot `/../sources/snapshots/docs-permissions/`
