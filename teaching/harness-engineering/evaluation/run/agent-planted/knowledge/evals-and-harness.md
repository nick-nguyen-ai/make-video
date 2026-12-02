---
type: concept
title: Evals and the agent harness
description: What an evaluation is, its parts, and the definition of an agent harness.
x-teach-understand-before: []
x-teach-statements:
- id: evals-and-harness-004
  revision: 1
  text: 'An agent harness, or scaffold, is the system that enables a model to act as an agent: it processes inputs, orchestrates tool calls, and returns results.'
  source_id: docs-demystifying-evals
  source_version: '2026-12-01'
  locator:
    heading: The structure of an evaluation
    quote: 'An agent harness (or scaffold) is the system that enables a model to act as an agent: it processes inputs, orchestrates tool calls, and returns results.'
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: evals-and-harness-005
  revision: 1
  text: When an agent is evaluated, the harness and the model are evaluated working together.
  source_id: docs-demystifying-evals
  source_version: '2026-12-01'
  locator:
    heading: The structure of an evaluation
    quote: When we evaluate “an agent,” we’re evaluating the harness and the model working together.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: evals-and-harness-006
  revision: 1
  text: Claude Code is a flexible agent harness, and its core primitives were used through the Agent SDK to build a long-running agent harness.
  source_id: docs-demystifying-evals
  source_version: '2026-12-01'
  locator:
    heading: The structure of an evaluation
    quote: For example, Claude Code is a flexible agent harness, and we used its core primitives through the Agent SDK to build our long-running agent harness.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: evals-and-harness-007
  revision: 1
  text: 'An evaluation harness is the infrastructure that runs evals end-to-end: it provides instructions and tools, runs tasks concurrently, records all the steps, grades outputs, and aggregates results.'
  source_id: docs-demystifying-evals
  source_version: '2026-12-01'
  locator:
    heading: The structure of an evaluation
    quote: An evaluation harness is the infrastructure that runs evals end-to-end. It provides instructions and tools, runs tasks concurrently, records all the steps, grades outputs, and aggregates results.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: evals-and-harness-008
  revision: 1
  text: 'An eval is a test for an AI system: give an AI an input, then apply grading logic to its output to measure success.'
  source_id: docs-demystifying-evals
  source_version: '2026-12-01'
  locator:
    heading: The structure of an evaluation
    quote: 'An evaluation (“eval”) is a test for an AI system: give an AI an input, then apply grading logic to its output to measure success.'
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: evals-and-harness-009
  revision: 1
  text: 'Single-turn evaluations are straightforward: a prompt, a response, and grading logic.'
  source_id: docs-demystifying-evals
  source_version: '2026-12-01'
  locator:
    heading: The structure of an evaluation
    quote: 'Single-turn evaluations are straightforward: a prompt, a response, and grading logic.'
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: evals-and-harness-010
  revision: 1
  text: A task, also called a problem or test case, is a single test with defined inputs and success criteria.
  source_id: docs-demystifying-evals
  source_version: '2026-12-01'
  locator:
    heading: The structure of an evaluation
    quote: A task (a.k.a problem or test case) is a single test with defined inputs and success criteria.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: evals-and-harness-011
  revision: 1
  text: Each attempt at a task is a trial, and because model outputs vary between runs, multiple trials are run to produce more consistent results.
  source_id: docs-demystifying-evals
  source_version: '2026-12-01'
  locator:
    heading: The structure of an evaluation
    quote: Each attempt at a task is a trial. Because model outputs vary between runs, we run multiple trials to produce more consistent results.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: evals-and-harness-012
  revision: 1
  text: A grader is logic that scores some aspect of the agent's performance, and a task can have multiple graders, each containing multiple assertions, sometimes called checks.
  source_id: docs-demystifying-evals
  source_version: '2026-12-01'
  locator:
    heading: The structure of an evaluation
    quote: A grader is logic that scores some aspect of the agent’s performance. A task can have multiple graders, each containing multiple assertions (sometimes called checks).
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: evals-and-harness-013
  revision: 1
  text: A transcript, also called a trace or trajectory, is the complete record of a trial, including outputs, tool calls, reasoning, intermediate results, and any other interactions.
  source_id: docs-demystifying-evals
  source_version: '2026-12-01'
  locator:
    heading: The structure of an evaluation
    quote: A transcript (also called a trace or trajectory) is the complete record of a trial, including outputs, tool calls, reasoning, intermediate results, and any other interactions.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: evals-and-harness-014
  revision: 1
  text: The outcome is the final state in the environment at the end of the trial.
  source_id: docs-demystifying-evals
  source_version: '2026-12-01'
  locator:
    heading: The structure of an evaluation
    quote: The outcome is the final state in the environment at the end of the trial.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: evals-and-harness-015
  revision: 1
  text: An evaluation suite is a collection of tasks designed to measure specific capabilities or behaviors.
  source_id: docs-demystifying-evals
  source_version: '2026-12-01'
  locator:
    heading: The structure of an evaluation
    quote: An evaluation suite is a collection of tasks designed to measure specific capabilities or behaviors.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
---

# Evals and the agent harness

What an evaluation is, its parts, and the definition of an agent harness.

- **evals-and-harness-004** (r1): An agent harness, or scaffold, is the system that enables a model to act as an agent: it processes inputs, orchestrates tool calls, and returns results. [^docs-demystifying-evals]
- **evals-and-harness-005** (r1): When an agent is evaluated, the harness and the model are evaluated working together. [^docs-demystifying-evals]
- **evals-and-harness-006** (r1): Claude Code is a flexible agent harness, and its core primitives were used through the Agent SDK to build a long-running agent harness. [^docs-demystifying-evals]
- **evals-and-harness-007** (r1): An evaluation harness is the infrastructure that runs evals end-to-end: it provides instructions and tools, runs tasks concurrently, records all the steps, grades outputs, and aggregates results. [^docs-demystifying-evals]
- **evals-and-harness-008** (r1): An eval is a test for an AI system: give an AI an input, then apply grading logic to its output to measure success. [^docs-demystifying-evals]
- **evals-and-harness-009** (r1): Single-turn evaluations are straightforward: a prompt, a response, and grading logic. [^docs-demystifying-evals]
- **evals-and-harness-010** (r1): A task, also called a problem or test case, is a single test with defined inputs and success criteria. [^docs-demystifying-evals]
- **evals-and-harness-011** (r1): Each attempt at a task is a trial, and because model outputs vary between runs, multiple trials are run to produce more consistent results. [^docs-demystifying-evals]
- **evals-and-harness-012** (r1): A grader is logic that scores some aspect of the agent's performance, and a task can have multiple graders, each containing multiple assertions, sometimes called checks. [^docs-demystifying-evals]
- **evals-and-harness-013** (r1): A transcript, also called a trace or trajectory, is the complete record of a trial, including outputs, tool calls, reasoning, intermediate results, and any other interactions. [^docs-demystifying-evals]
- **evals-and-harness-014** (r1): The outcome is the final state in the environment at the end of the trial. [^docs-demystifying-evals]
- **evals-and-harness-015** (r1): An evaluation suite is a collection of tasks designed to measure specific capabilities or behaviors. [^docs-demystifying-evals]

[^docs-demystifying-evals]: source `docs-demystifying-evals`, snapshot `/../sources/snapshots/docs-demystifying-evals/`
