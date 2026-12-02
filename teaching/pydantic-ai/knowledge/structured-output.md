---
type: concept
title: Structured output
description: Making the agent return data of a declared type, set with output_type, instead of free text.
x-teach-understand-before:
- output-validation
x-teach-statements:
- id: structured-output-001
  revision: 1
  text: The `Agent` class constructor takes an `output_type` argument that takes one or more types or output functions.
  source_id: docs-output
  source_version: v2.77.0
  locator:
    heading: Structured output data {#structured-output}
    quote: The [`Agent`][pydantic_ai.Agent] class constructor takes an `output_type` argument that takes one or more types or [output functions](#output-functions).
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: structured-output-002
  revision: 2
  text: '`output_type` supports simple scalar types, list and dict types, dataclasses and Pydantic models, as well as type unions.'
  source_id: docs-output
  source_version: v2.77.0
  locator:
    heading: Structured output data {#structured-output}
    quote: The [`Agent`][pydantic_ai.Agent] class constructor takes an `output_type` argument that takes one or more types or [output functions](#output-functions). It supports simple scalar types, list and dict types (including `TypedDict`s and [`StructuredDict`s](#structured-dict)), dataclasses and Pydantic models, as well as type unions
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: structured-output-003
  revision: 1
  text: When no output type is specified, or when `str` is among the output types, any plain text response from the model will be used as the output data.
  source_id: docs-output
  source_version: v2.77.0
  locator:
    heading: Structured output data {#structured-output}
    quote: When no output type is specified, or when `str` is among the output types, any plain text response from the model will be used as the output data.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: structured-output-004
  revision: 1
  text: If `str` is not among the output types, the model is forced to return structured data or call an output function.
  source_id: docs-output
  source_version: v2.77.0
  locator:
    heading: Structured output data {#structured-output}
    quote: If `str` is not among the output types, the model is forced to return structured data or call an output function.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: structured-output-005
  revision: 1
  text: By default, Pydantic AI leverages the model's tool calling capability to make it return structured data.
  source_id: docs-output
  source_version: v2.77.0
  locator:
    heading: Structured output data {#structured-output}
    quote: By default, Pydantic AI leverages the model's tool calling capability to make it return structured data.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: structured-output-006
  revision: 1
  text: Pydantic AI implements three different methods to get a model to output structured data.
  source_id: docs-output
  source_version: v2.77.0
  locator:
    heading: Output modes
    quote: 'Pydantic AI implements three different methods to get a model to output structured data:'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: structured-output-007
  revision: 1
  text: In the default Tool Output mode, the output JSON schema of each output type (or function) is provided to the model as the parameters schema of a special output tool.
  source_id: docs-output
  source_version: v2.77.0
  locator:
    heading: Tool Output
    quote: In the default Tool Output mode, the output JSON schema of each output type (or function) is provided to the model as the parameters schema of a special output tool.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: structured-output-008
  revision: 1
  text: Structured outputs, like tools, use Pydantic to build the JSON schema used for the tool, and to validate the data returned by the model.
  source_id: docs-output
  source_version: v2.77.0
  locator:
    heading: Structured output data {#structured-output}
    quote: Structured outputs (like tools) use Pydantic to build the JSON schema used for the tool, and to validate the data returned by the model.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
---

# Structured output

Making the agent return data of a declared type, set with output_type, instead of free text.

- **structured-output-001** (r1): The `Agent` class constructor takes an `output_type` argument that takes one or more types or output functions. [^docs-output]
- **structured-output-002** (r2): `output_type` supports simple scalar types, list and dict types, dataclasses and Pydantic models, as well as type unions. [^docs-output]
- **structured-output-003** (r1): When no output type is specified, or when `str` is among the output types, any plain text response from the model will be used as the output data. [^docs-output]
- **structured-output-004** (r1): If `str` is not among the output types, the model is forced to return structured data or call an output function. [^docs-output]
- **structured-output-005** (r1): By default, Pydantic AI leverages the model's tool calling capability to make it return structured data. [^docs-output]
- **structured-output-006** (r1): Pydantic AI implements three different methods to get a model to output structured data. [^docs-output]
- **structured-output-007** (r1): In the default Tool Output mode, the output JSON schema of each output type (or function) is provided to the model as the parameters schema of a special output tool. [^docs-output]
- **structured-output-008** (r1): Structured outputs, like tools, use Pydantic to build the JSON schema used for the tool, and to validate the data returned by the model. [^docs-output]

Must be understood before: [output-validation](/output-validation.md)

[^docs-output]: source `docs-output`, snapshot `/../sources/snapshots/docs-output/`
