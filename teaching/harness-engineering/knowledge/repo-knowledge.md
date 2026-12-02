---
type: concept
title: Repository knowledge for agents
description: Giving agents a map in the repo instead of a giant instruction file.
x-teach-understand-before:
- architecture-enforcement
x-teach-statements:
- id: repo-knowledge-001
  revision: 1
  text: The team built and shipped an internal beta of a software product with 0 lines of manually-written code.
  source_id: docs-harness-engineering-openai
  source_version: '2026-12-01'
  locator:
    heading: 'Harness engineering: leveraging Codex in an agent-first world'
    quote: building and shipping an internal beta of a software product with 0 lines of manually-written code.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: repo-knowledge-002
  revision: 1
  text: The team estimates they built the product in about 1/10th the time it would have taken to write the code by hand.
  source_id: docs-harness-engineering-openai
  source_version: '2026-12-01'
  locator:
    heading: 'Harness engineering: leveraging Codex in an agent-first world'
    quote: We estimate that we built this in about 1/10th the time it would have taken to write the code by hand.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: repo-knowledge-003
  revision: 1
  text: In this experiment, humans steer and agents execute.
  source_id: docs-harness-engineering-openai
  source_version: '2026-12-01'
  locator:
    heading: 'Harness engineering: leveraging Codex in an agent-first world'
    quote: the code by hand. Humans steer. Agents execute.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: repo-knowledge-004
  revision: 1
  text: The team's primary job became designing environments, specifying intent, and building feedback loops that allow Codex agents to do reliable work.
  source_id: docs-harness-engineering-openai
  source_version: '2026-12-01'
  locator:
    heading: 'Harness engineering: leveraging Codex in an agent-first world'
    quote: to design environments, specify intent, and build feedback loops that allow Codex agents to do reliable work.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: repo-knowledge-005
  revision: 1
  text: The scarce resource the team aims to maximize is human time and attention.
  source_id: docs-harness-engineering-openai
  source_version: '2026-12-01'
  locator:
    heading: 'Harness engineering: leveraging Codex in an agent-first world'
    quote: 'how to maximize our one truly scarce resource: human time and attention.'
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: repo-knowledge-006
  revision: 1
  text: Context management is one of the biggest challenges in making agents effective at large and complex tasks.
  source_id: docs-harness-engineering-openai
  source_version: '2026-12-01'
  locator:
    heading: We made repository knowledge the system of record
    quote: Context management is one of the biggest challenges in making agents effective at large and complex tasks.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: repo-knowledge-007
  revision: 1
  text: The lesson was to give Codex a map, not a 1,000-page instruction manual.
  source_id: docs-harness-engineering-openai
  source_version: '2026-12-01'
  locator:
    heading: We made repository knowledge the system of record
    quote: give Codex a map, not a 1,000-page instruction manual.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: repo-knowledge-008
  revision: 1
  text: A giant instruction file crowds out the task, the code, and the relevant docs.
  source_id: docs-harness-engineering-openai
  source_version: '2026-12-01'
  locator:
    heading: We made repository knowledge the system of record
    quote: A giant instruction file crowds out the task, the code, and the relevant docs
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: repo-knowledge-009
  revision: 1
  text: Too much guidance becomes non-guidance, because when everything is important, nothing is.
  source_id: docs-harness-engineering-openai
  source_version: '2026-12-01'
  locator:
    heading: We made repository knowledge the system of record
    quote: Too much guidance becomes non-guidance. When everything is “important,” nothing is.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: repo-knowledge-010
  revision: 1
  text: A monolithic manual turns into a graveyard of stale rules, so agents cannot tell what is still true and humans stop maintaining it.
  source_id: docs-harness-engineering-openai
  source_version: '2026-12-01'
  locator:
    heading: We made repository knowledge the system of record
    quote: A monolithic manual turns into a graveyard of stale rules. Agents can’t tell what’s still true, humans stop maintaining it
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: repo-knowledge-011
  revision: 1
  text: A single instruction blob does not lend itself to mechanical checks such as coverage, freshness, ownership, and cross-links, so drift is inevitable.
  source_id: docs-harness-engineering-openai
  source_version: '2026-12-01'
  locator:
    heading: We made repository knowledge the system of record
    quote: A single blob doesn’t lend itself to mechanical checks (coverage, freshness, ownership, cross-links), so drift is inevitable.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: repo-knowledge-012
  revision: 1
  text: Instead of treating `AGENTS.md` as the encyclopedia, the team treats it as the table of contents.
  source_id: docs-harness-engineering-openai
  source_version: '2026-12-01'
  locator:
    heading: We made repository knowledge the system of record
    quote: So instead of treating `AGENTS.md` as the encyclopedia, we treat it as the table of contents.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: repo-knowledge-013
  revision: 1
  text: The repository's knowledge base lives in a structured `docs/` directory treated as the system of record.
  source_id: docs-harness-engineering-openai
  source_version: '2026-12-01'
  locator:
    heading: We made repository knowledge the system of record
    quote: The repository’s knowledge base lives in a structured `docs/` directory treated as the system of record.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: repo-knowledge-014
  revision: 1
  text: A short `AGENTS.md` of roughly 100 lines is injected into context and serves primarily as a map, with pointers to deeper sources of truth elsewhere.
  source_id: docs-harness-engineering-openai
  source_version: '2026-12-01'
  locator:
    heading: We made repository knowledge the system of record
    quote: A short `AGENTS.md` (roughly 100 lines) is injected into context and serves primarily as a map, with pointers to deeper sources of truth elsewhere.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: repo-knowledge-015
  revision: 1
  text: Plans are treated as first-class artifacts.
  source_id: docs-harness-engineering-openai
  source_version: '2026-12-01'
  locator:
    heading: We made repository knowledge the system of record
    quote: Plans are treated as first-class artifacts.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: repo-knowledge-016
  revision: 1
  text: Active plans, completed plans, and known technical debt are all versioned and co-located, allowing agents to operate without relying on external context.
  source_id: docs-harness-engineering-openai
  source_version: '2026-12-01'
  locator:
    heading: We made repository knowledge the system of record
    quote: Active plans, completed plans, and known technical debt are all versioned and co-located, allowing agents to operate without relying on external context.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: repo-knowledge-017
  revision: 1
  text: 'This enables progressive disclosure: agents start with a small, stable entry point and are taught where to look next, rather than being overwhelmed up front.'
  source_id: docs-harness-engineering-openai
  source_version: '2026-12-01'
  locator:
    heading: We made repository knowledge the system of record
    quote: 'This enables progressive disclosure: agents start with a small, stable entry point and are taught where to look next, rather than being overwhelmed up front.'
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: repo-knowledge-018
  revision: 1
  text: Dedicated linters and CI jobs validate that the knowledge base is up to date, cross-linked, and structured correctly.
  source_id: docs-harness-engineering-openai
  source_version: '2026-12-01'
  locator:
    heading: We made repository knowledge the system of record
    quote: Dedicated linters and CI jobs validate that the knowledge base is up to date, cross-linked, and structured correctly.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: repo-knowledge-019
  revision: 1
  text: A recurring doc-gardening agent scans for stale or obsolete documentation that does not reflect the real code behavior and opens fix-up pull requests.
  source_id: docs-harness-engineering-openai
  source_version: '2026-12-01'
  locator:
    heading: We made repository knowledge the system of record
    quote: A recurring “doc-gardening” agent scans for stale or obsolete documentation that does not reflect the real code behavior and opens fix-up pull requests.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
---

# Repository knowledge for agents

Giving agents a map in the repo instead of a giant instruction file.

- **repo-knowledge-001** (r1): The team built and shipped an internal beta of a software product with 0 lines of manually-written code. [^docs-harness-engineering-openai]
- **repo-knowledge-002** (r1): The team estimates they built the product in about 1/10th the time it would have taken to write the code by hand. [^docs-harness-engineering-openai]
- **repo-knowledge-003** (r1): In this experiment, humans steer and agents execute. [^docs-harness-engineering-openai]
- **repo-knowledge-004** (r1): The team's primary job became designing environments, specifying intent, and building feedback loops that allow Codex agents to do reliable work. [^docs-harness-engineering-openai]
- **repo-knowledge-005** (r1): The scarce resource the team aims to maximize is human time and attention. [^docs-harness-engineering-openai]
- **repo-knowledge-006** (r1): Context management is one of the biggest challenges in making agents effective at large and complex tasks. [^docs-harness-engineering-openai]
- **repo-knowledge-007** (r1): The lesson was to give Codex a map, not a 1,000-page instruction manual. [^docs-harness-engineering-openai]
- **repo-knowledge-008** (r1): A giant instruction file crowds out the task, the code, and the relevant docs. [^docs-harness-engineering-openai]
- **repo-knowledge-009** (r1): Too much guidance becomes non-guidance, because when everything is important, nothing is. [^docs-harness-engineering-openai]
- **repo-knowledge-010** (r1): A monolithic manual turns into a graveyard of stale rules, so agents cannot tell what is still true and humans stop maintaining it. [^docs-harness-engineering-openai]
- **repo-knowledge-011** (r1): A single instruction blob does not lend itself to mechanical checks such as coverage, freshness, ownership, and cross-links, so drift is inevitable. [^docs-harness-engineering-openai]
- **repo-knowledge-012** (r1): Instead of treating `AGENTS.md` as the encyclopedia, the team treats it as the table of contents. [^docs-harness-engineering-openai]
- **repo-knowledge-013** (r1): The repository's knowledge base lives in a structured `docs/` directory treated as the system of record. [^docs-harness-engineering-openai]
- **repo-knowledge-014** (r1): A short `AGENTS.md` of roughly 100 lines is injected into context and serves primarily as a map, with pointers to deeper sources of truth elsewhere. [^docs-harness-engineering-openai]
- **repo-knowledge-015** (r1): Plans are treated as first-class artifacts. [^docs-harness-engineering-openai]
- **repo-knowledge-016** (r1): Active plans, completed plans, and known technical debt are all versioned and co-located, allowing agents to operate without relying on external context. [^docs-harness-engineering-openai]
- **repo-knowledge-017** (r1): This enables progressive disclosure: agents start with a small, stable entry point and are taught where to look next, rather than being overwhelmed up front. [^docs-harness-engineering-openai]
- **repo-knowledge-018** (r1): Dedicated linters and CI jobs validate that the knowledge base is up to date, cross-linked, and structured correctly. [^docs-harness-engineering-openai]
- **repo-knowledge-019** (r1): A recurring doc-gardening agent scans for stale or obsolete documentation that does not reflect the real code behavior and opens fix-up pull requests. [^docs-harness-engineering-openai]

Must be understood before: [architecture-enforcement](/architecture-enforcement.md)

[^docs-harness-engineering-openai]: source `docs-harness-engineering-openai`, snapshot `/../sources/snapshots/docs-harness-engineering-openai/`
