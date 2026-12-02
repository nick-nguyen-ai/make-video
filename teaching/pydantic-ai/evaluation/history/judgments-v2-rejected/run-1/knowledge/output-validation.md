---
type: concept
title: Output validation and output retries
description: How the final answer is checked against the output type and extra validators, and how the model is asked to try again when the check fails.
x-teach-understand-before: []
x-teach-statements:
- id: output-validation-001
  revision: 1
  text: In the bank support example, the response from the agent is guaranteed to be a `SupportOutput`, the agent's output type.
  source_id: docs-index
  source_version: v2.77.0
  locator:
    heading: 'Putting it together: a bank support agent'
    quote: The response from the agent will be guaranteed to be a `SupportOutput`.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: output-validation-002
  revision: 1
  text: If validation of the output fails, the agent is prompted to try again.
  source_id: docs-index
  source_version: v2.77.0
  locator:
    heading: 'Putting it together: a bank support agent'
    quote: If validation fails, the agent is [prompted to try again](agent.md#reflection-and-self-correction).
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: output-validation-003
  revision: 1
  text: Validation functions can be added with the `agent.output_validator` decorator.
  source_id: docs-output
  source_version: v2.77.0
  locator:
    heading: Output validators {#output-validator-functions}
    quote: Pydantic AI provides a way to add validation functions via the [`agent.output_validator`][pydantic_ai.agent.Agent.output_validator] decorator.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: output-validation-004
  revision: 1
  text: Output validators are for validation that is inconvenient or impossible to do in Pydantic validators, in particular when the validation requires IO and is asynchronous.
  source_id: docs-output
  source_version: v2.77.0
  locator:
    heading: Output validators {#output-validator-functions}
    quote: Some validation is inconvenient or impossible to do in Pydantic validators, in particular when the validation requires IO and is asynchronous.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: output-validation-005
  revision: 1
  text: Each `ModelRetry` raised in an output validator consumes one unit of the run's output retry budget.
  source_id: docs-output
  source_version: v2.77.0
  locator:
    heading: Output validators {#output-validator-functions}
    quote: Each [`ModelRetry`][pydantic_ai.exceptions.ModelRetry] raised here consumes one unit of the run's output retry budget.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: output-validation-006
  revision: 1
  text: 'The output retry budget defaults to `1` and can be set on the agent via `Agent(retries={''output'': N})`.'
  source_id: docs-output
  source_version: v2.77.0
  locator:
    heading: Output validators {#output-validator-functions}
    quote: 'The budget defaults to `1` and can be set on the agent with [`AgentRetries`][pydantic_ai.agent.AgentRetries] via `Agent(retries={''output'': N})`'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: output-validation-007
  revision: 1
  text: On the text output path, when the output retry budget is exhausted the run raises `UnexpectedModelBehavior` with the message 'Exceeded maximum output retries (N)'.
  source_id: docs-agent
  source_version: v2.77.0
  locator:
    heading: How output retries are enforced
    quote: when it's exhausted, the run raises [`UnexpectedModelBehavior`][pydantic_ai.exceptions.UnexpectedModelBehavior] with message `'Exceeded maximum output retries (N)'`.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: output-validation-008
  revision: 1
  text: On the tool output path, used for structured outputs, the output retry budget is the default per-tool limit.
  source_id: docs-agent
  source_version: v2.77.0
  locator:
    heading: How output retries are enforced
    quote: 'structured outputs): the output retry budget is the *default per-tool limit*.'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
---

# Output validation and output retries

How the final answer is checked against the output type and extra validators, and how the model is asked to try again when the check fails.

- **output-validation-001** (r1): In the bank support example, the response from the agent is guaranteed to be a `SupportOutput`, the agent's output type. [^docs-index]
- **output-validation-002** (r1): If validation of the output fails, the agent is prompted to try again. [^docs-index]
- **output-validation-003** (r1): Validation functions can be added with the `agent.output_validator` decorator. [^docs-output]
- **output-validation-004** (r1): Output validators are for validation that is inconvenient or impossible to do in Pydantic validators, in particular when the validation requires IO and is asynchronous. [^docs-output]
- **output-validation-005** (r1): Each `ModelRetry` raised in an output validator consumes one unit of the run's output retry budget. [^docs-output]
- **output-validation-006** (r1): The output retry budget defaults to `1` and can be set on the agent via `Agent(retries={'output': N})`. [^docs-output]
- **output-validation-007** (r1): On the text output path, when the output retry budget is exhausted the run raises `UnexpectedModelBehavior` with the message 'Exceeded maximum output retries (N)'. [^docs-agent]
- **output-validation-008** (r1): On the tool output path, used for structured outputs, the output retry budget is the default per-tool limit. [^docs-agent]

[^docs-index]: source `docs-index`, snapshot `/../sources/snapshots/docs-index/`
[^docs-output]: source `docs-output`, snapshot `/../sources/snapshots/docs-output/`
[^docs-agent]: source `docs-agent`, snapshot `/../sources/snapshots/docs-agent/`
