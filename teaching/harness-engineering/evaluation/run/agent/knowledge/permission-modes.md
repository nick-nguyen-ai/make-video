---
type: concept
title: Permission modes
description: The modes that control how tool calls are approved, in Claude Code and in the SDK.
x-teach-understand-before: []
x-teach-statements:
- id: permission-modes-016
  revision: 1
  text: Claude Code supports several permission modes that control how it approves tool calls.
  source_id: docs-permissions
  source_version: '2026-12-01'
  locator:
    heading: Permission modes
    quote: Claude Code supports several permission modes that control how it approves tool calls.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: permission-modes-017
  revision: 1
  text: To change the default permission mode for new sessions, set `defaultMode` in your settings files.
  source_id: docs-permissions
  source_version: '2026-12-01'
  locator:
    heading: Permission modes
    quote: To change the default permission mode for new sessions, set `defaultMode` in your [settings files](https://code.claude.com/docs/en/settings.md#where-settings-live).
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: permission-modes-018
  revision: 1
  text: The `default` mode prompts before most edits, shell commands, and network requests, is labeled Manual in the CLI, the VS Code and JetBrains extensions, and the desktop app, and Claude Code accepts `manual` as an alias.
  source_id: docs-permissions
  source_version: '2026-12-01'
  locator:
    heading: Permission modes
    quote: '`default` | Prompts before most edits, shell commands, and network requests. Labeled Manual in the CLI, the VS Code and JetBrains extensions, and the desktop app, and Claude Code accepts `manual` as an alias'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: permission-modes-019
  revision: 1
  text: The `acceptEdits` mode automatically accepts file edits and common filesystem commands such as `mkdir`, `touch`, `mv`, and `cp` for paths in the working directory or `additionalDirectories`.
  source_id: docs-permissions
  source_version: '2026-12-01'
  locator:
    heading: Permission modes
    quote: '`acceptEdits` | Automatically accepts file edits and common filesystem commands such as `mkdir`, `touch`, `mv`, and `cp` for paths in the working directory or `additionalDirectories`'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: permission-modes-020
  revision: 1
  text: In the `plan` mode, Claude reads files and runs read-only shell commands to explore but does not edit your source files.
  source_id: docs-permissions
  source_version: '2026-12-01'
  locator:
    heading: Permission modes
    quote: '`plan` | Claude reads files and runs read-only shell commands to explore but doesn''t edit your source files'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: permission-modes-021
  revision: 1
  text: The `auto` mode runs without routine prompts, and before actions such as shell commands and network requests run, a background classifier checks that they align with your request.
  source_id: docs-permissions
  source_version: '2026-12-01'
  locator:
    heading: Permission modes
    quote: '`auto` | Runs without routine prompts; before actions such as shell commands and network requests run, a background [classifier](https://code.claude.com/docs/en/permission-modes.md#eliminate-prompts-with-auto-mode) checks that they align with your request'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: permission-modes-022
  revision: 2
  text: The `dontAsk` mode auto-denies every call that would otherwise prompt, though in some setups a mod you installed can still approve some of those calls.
  source_id: docs-permissions
  source_version: '2026-12-01'
  locator:
    heading: Permission modes
    quote: '`dontAsk` | Auto-denies every call that would otherwise prompt, though in [some setups](#precedence-among-rules-hooks-and-mods) a [mod](https://code.claude.com/docs/en/plugins/mods/overview.md) you installed can still approve some of those calls.'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: permission-modes-023
  revision: 1
  text: In the don't-ask mode, file reads in your working directories and other actions that need no approval still run, as do tools pre-approved via `/permissions` or `permissions.allow` rules.
  source_id: docs-permissions
  source_version: '2026-12-01'
  locator:
    heading: Permission modes
    quote: File reads in your working directories and other actions that need no approval still run, as do tools pre-approved via `/permissions` or `permissions.allow` rules.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: permission-modes-024
  revision: 1
  text: In the don't-ask mode, `AskUserQuestion` and some other calls are denied even if you have allowed them.
  source_id: docs-permissions
  source_version: '2026-12-01'
  locator:
    heading: Permission modes
    quote: '`AskUserQuestion` and [some other calls](https://code.claude.com/docs/en/permission-modes.md#allow-only-pre-approved-tools-with-dontask-mode) are denied even if you''ve allowed them'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: permission-modes-025
  revision: 1
  text: The `bypassPermissions` mode skips permission prompts, except for the actions no mode auto-approves.
  source_id: docs-permissions
  source_version: '2026-12-01'
  locator:
    heading: Permission modes
    quote: '`bypassPermissions` | Skips permission prompts, except for the [actions no mode auto-approves](https://code.claude.com/docs/en/permission-modes.md#actions-no-mode-auto-approves)'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: permission-modes-026
  revision: 1
  text: In `bypassPermissions` mode, Claude Code skips permission prompts, including for writes to protected paths such as `.git` and `.claude`.
  source_id: docs-permissions
  source_version: '2026-12-01'
  locator:
    heading: Permission modes
    quote: In `bypassPermissions` mode, Claude Code skips permission prompts, including for writes to [protected paths](https://code.claude.com/docs/en/permission-modes.md#protected-paths) such as `.git` and `.claude`.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: permission-modes-027
  revision: 1
  text: Only use the bypass-permissions mode in isolated environments like containers or VMs where Claude Code cannot cause damage.
  source_id: docs-permissions
  source_version: '2026-12-01'
  locator:
    heading: Permission modes
    quote: Only use this mode in isolated environments like containers or VMs where Claude Code can't cause damage.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: permission-modes-028
  revision: 1
  text: To prevent `bypassPermissions` or `auto` mode from being used, set `permissions.disableBypassPermissionsMode` or `permissions.disableAutoMode` to `"disable"`.
  source_id: docs-permissions
  source_version: '2026-12-01'
  locator:
    heading: Permission modes
    quote: To prevent `bypassPermissions` or `auto` mode from being used, set [`permissions.disableBypassPermissionsMode`](https://code.claude.com/docs/en/settings-reference#permissions-disablebypasspermissionsmode) or [`permissions.disableAutoMode`](https://code.claude.com/docs/en/settings-reference#disableautomode) to `"disable"`.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: permission-modes-029
  revision: 1
  text: To deny calls that would wait on a permission prompt so an unattended session keeps working, set `permissions.denyInsteadOfPrompting` to `true` in your user or managed settings.
  source_id: docs-permissions
  source_version: '2026-12-01'
  locator:
    heading: Permission modes
    quote: To deny calls that would wait on a permission prompt, so an unattended session keeps working, set [`permissions.denyInsteadOfPrompting`](https://code.claude.com/docs/en/settings-reference#permissions-denyinsteadofprompting) to `true` in your user or managed settings.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: permission-modes-030
  revision: 1
  text: '`dontAsk` is a permission mode of its own, while the key that denies calls instead of prompting works with whichever permission mode you are in.'
  source_id: docs-permissions
  source_version: '2026-12-01'
  locator:
    heading: Permission modes
    quote: '`dontAsk` is a permission mode of its own, while this key works with the permission mode you''re in.'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
---

# Permission modes

The modes that control how tool calls are approved, in Claude Code and in the SDK.

- **permission-modes-016** (r1): Claude Code supports several permission modes that control how it approves tool calls. [^docs-permissions]
- **permission-modes-017** (r1): To change the default permission mode for new sessions, set `defaultMode` in your settings files. [^docs-permissions]
- **permission-modes-018** (r1): The `default` mode prompts before most edits, shell commands, and network requests, is labeled Manual in the CLI, the VS Code and JetBrains extensions, and the desktop app, and Claude Code accepts `manual` as an alias. [^docs-permissions]
- **permission-modes-019** (r1): The `acceptEdits` mode automatically accepts file edits and common filesystem commands such as `mkdir`, `touch`, `mv`, and `cp` for paths in the working directory or `additionalDirectories`. [^docs-permissions]
- **permission-modes-020** (r1): In the `plan` mode, Claude reads files and runs read-only shell commands to explore but does not edit your source files. [^docs-permissions]
- **permission-modes-021** (r1): The `auto` mode runs without routine prompts, and before actions such as shell commands and network requests run, a background classifier checks that they align with your request. [^docs-permissions]
- **permission-modes-022** (r2): The `dontAsk` mode auto-denies every call that would otherwise prompt, though in some setups a mod you installed can still approve some of those calls. [^docs-permissions]
- **permission-modes-023** (r1): In the don't-ask mode, file reads in your working directories and other actions that need no approval still run, as do tools pre-approved via `/permissions` or `permissions.allow` rules. [^docs-permissions]
- **permission-modes-024** (r1): In the don't-ask mode, `AskUserQuestion` and some other calls are denied even if you have allowed them. [^docs-permissions]
- **permission-modes-025** (r1): The `bypassPermissions` mode skips permission prompts, except for the actions no mode auto-approves. [^docs-permissions]
- **permission-modes-026** (r1): In `bypassPermissions` mode, Claude Code skips permission prompts, including for writes to protected paths such as `.git` and `.claude`. [^docs-permissions]
- **permission-modes-027** (r1): Only use the bypass-permissions mode in isolated environments like containers or VMs where Claude Code cannot cause damage. [^docs-permissions]
- **permission-modes-028** (r1): To prevent `bypassPermissions` or `auto` mode from being used, set `permissions.disableBypassPermissionsMode` or `permissions.disableAutoMode` to `"disable"`. [^docs-permissions]
- **permission-modes-029** (r1): To deny calls that would wait on a permission prompt so an unattended session keeps working, set `permissions.denyInsteadOfPrompting` to `true` in your user or managed settings. [^docs-permissions]
- **permission-modes-030** (r1): `dontAsk` is a permission mode of its own, while the key that denies calls instead of prompting works with whichever permission mode you are in. [^docs-permissions]

[^docs-permissions]: source `docs-permissions`, snapshot `/../sources/snapshots/docs-permissions/`
