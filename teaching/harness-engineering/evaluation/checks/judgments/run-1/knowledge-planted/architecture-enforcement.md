---
type: concept
title: Enforcing architecture and taste
description: Mechanical rules, linters and layers that keep agent-written code coherent.
x-teach-understand-before: []
x-teach-statements:
- id: architecture-enforcement-001
  revision: 1
  text: Documentation alone does not keep a fully agent-generated codebase coherent, and by enforcing invariants rather than micromanaging implementations the team lets agents ship fast without undermining the foundation.
  source_id: docs-harness-engineering-openai
  source_version: '2026-12-01'
  locator:
    heading: Enforcing architecture and taste
    quote: Documentation alone doesn’t keep a fully agent-generated codebase coherent. By enforcing invariants, not micromanaging implementations, we let agents ship fast without undermining the foundation.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: architecture-enforcement-002
  revision: 1
  text: Each business domain is divided into a fixed set of layers, with strictly validated dependency directions and a limited set of permissible edges.
  source_id: docs-harness-engineering-openai
  source_version: '2026-12-01'
  locator:
    heading: Enforcing architecture and taste
    quote: Each business domain is divided into a fixed set of layers, with strictly validated dependency directions and a limited set of permissible edges.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: architecture-enforcement-003
  revision: 1
  text: The architectural constraints are enforced mechanically via custom linters and structural tests.
  source_id: docs-harness-engineering-openai
  source_version: '2026-12-01'
  locator:
    heading: Enforcing architecture and taste
    quote: These constraints are enforced mechanically via custom linters (Codex-generated, of course!) and structural tests.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: architecture-enforcement-004
  revision: 1
  text: 'Cross-cutting concerns such as auth, connectors, telemetry, and feature flags enter through a single explicit interface: Providers.'
  source_id: docs-harness-engineering-openai
  source_version: '2026-12-01'
  locator:
    heading: Enforcing architecture and taste
    quote: 'Cross-cutting concerns (auth, connectors, telemetry, feature flags) enter through a single explicit interface: Providers.'
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: architecture-enforcement-005
  revision: 1
  text: This kind of architecture is usually postponed until there are hundreds of engineers, but with coding agents it is an early prerequisite.
  source_id: docs-harness-engineering-openai
  source_version: '2026-12-01'
  locator:
    heading: Enforcing architecture and taste
    quote: This is the kind of architecture you usually postpone until you have hundreds of engineers. With coding agents, it’s an early prerequisite
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: architecture-enforcement-006
  revision: 1
  text: The team statically enforces structured logging, naming conventions for schemas and types, file size limits, and platform-specific reliability requirements with custom lints.
  source_id: docs-harness-engineering-openai
  source_version: '2026-12-01'
  locator:
    heading: Enforcing architecture and taste
    quote: we statically enforce structured logging, naming conventions for schemas and types, file size limits, and platform-specific reliability requirements with custom lints.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: architecture-enforcement-007
  revision: 1
  text: Because the lints are custom, the team writes the error messages to inject remediation instructions into agent context.
  source_id: docs-harness-engineering-openai
  source_version: '2026-12-01'
  locator:
    heading: Enforcing architecture and taste
    quote: Because the lints are custom, we write the error messages to inject remediation instructions into agent context.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: architecture-enforcement-008
  revision: 1
  text: 'With agents, rules become multipliers: once encoded, they apply everywhere at once.'
  source_id: docs-harness-engineering-openai
  source_version: '2026-12-01'
  locator:
    heading: Enforcing architecture and taste
    quote: 'With agents, they become multipliers: once encoded, they apply everywhere at once.'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: architecture-enforcement-009
  revision: 1
  text: The team enforces boundaries centrally and allows autonomy locally.
  source_id: docs-harness-engineering-openai
  source_version: '2026-12-01'
  locator:
    heading: Enforcing architecture and taste
    quote: enforce boundaries centrally, allow autonomy locally.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: architecture-enforcement-010
  revision: 1
  text: Human taste is fed back into the system continuously.
  source_id: docs-harness-engineering-openai
  source_version: '2026-12-01'
  locator:
    heading: Enforcing architecture and taste
    quote: Human taste is fed back into the system continuously.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: architecture-enforcement-011
  revision: 1
  text: When documentation falls short, the team promotes the rule into code.
  source_id: docs-harness-engineering-openai
  source_version: '2026-12-01'
  locator:
    heading: Enforcing architecture and taste
    quote: When documentation falls short, we promote the rule into code
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: architecture-enforcement-012
  revision: 1
  text: The output meets the bar as long as it is correct, maintainable, and legible to future agent runs.
  source_id: docs-harness-engineering-openai
  source_version: '2026-12-01'
  locator:
    heading: Enforcing architecture and taste
    quote: As long as the output is correct, maintainable, and legible to future agent runs, it meets the bar.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
---

# Enforcing architecture and taste

Mechanical rules, linters and layers that keep agent-written code coherent.

- **architecture-enforcement-001** (r1): Documentation alone does not keep a fully agent-generated codebase coherent, and by enforcing invariants rather than micromanaging implementations the team lets agents ship fast without undermining the foundation. [^docs-harness-engineering-openai]
- **architecture-enforcement-002** (r1): Each business domain is divided into a fixed set of layers, with strictly validated dependency directions and a limited set of permissible edges. [^docs-harness-engineering-openai]
- **architecture-enforcement-003** (r1): The architectural constraints are enforced mechanically via custom linters and structural tests. [^docs-harness-engineering-openai]
- **architecture-enforcement-004** (r1): Cross-cutting concerns such as auth, connectors, telemetry, and feature flags enter through a single explicit interface: Providers. [^docs-harness-engineering-openai]
- **architecture-enforcement-005** (r1): This kind of architecture is usually postponed until there are hundreds of engineers, but with coding agents it is an early prerequisite. [^docs-harness-engineering-openai]
- **architecture-enforcement-006** (r1): The team statically enforces structured logging, naming conventions for schemas and types, file size limits, and platform-specific reliability requirements with custom lints. [^docs-harness-engineering-openai]
- **architecture-enforcement-007** (r1): Because the lints are custom, the team writes the error messages to inject remediation instructions into agent context. [^docs-harness-engineering-openai]
- **architecture-enforcement-008** (r1): With agents, rules become multipliers: once encoded, they apply everywhere at once. [^docs-harness-engineering-openai]
- **architecture-enforcement-009** (r1): The team enforces boundaries centrally and allows autonomy locally. [^docs-harness-engineering-openai]
- **architecture-enforcement-010** (r1): Human taste is fed back into the system continuously. [^docs-harness-engineering-openai]
- **architecture-enforcement-011** (r1): When documentation falls short, the team promotes the rule into code. [^docs-harness-engineering-openai]
- **architecture-enforcement-012** (r1): The output meets the bar as long as it is correct, maintainable, and legible to future agent runs. [^docs-harness-engineering-openai]

[^docs-harness-engineering-openai]: source `docs-harness-engineering-openai`, snapshot `/../sources/snapshots/docs-harness-engineering-openai/`
