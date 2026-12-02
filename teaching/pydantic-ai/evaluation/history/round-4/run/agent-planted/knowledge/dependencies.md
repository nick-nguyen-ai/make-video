---
type: concept
title: Dependencies
description: Data and services (such as a database connection) that you pass into a run so instructions, tools and output validators can use them.
x-teach-understand-before:
- output-validation
x-teach-statements:
- id: dependencies-001
  revision: 1
  text: Pydantic AI uses a dependency injection system to provide data and services to your agent's instructions, tools and output validators.
  source_id: docs-dependencies
  source_version: v2.70.0
  locator:
    heading: Dependencies
    quote: Pydantic AI uses a dependency injection system to provide data and services to your agent's [instructions](agent.md#instructions), [tools](tools.md) and [output validators](output.md#output-validator-functions).
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: dependencies-002
  revision: 1
  text: Dependencies can be any python type.
  source_id: docs-dependencies
  source_version: v2.70.0
  locator:
    heading: Defining Dependencies
    quote: Dependencies can be any python type. While in simple cases you might be able to pass a single object as a dependency
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: dependencies-003
  revision: 1
  text: You pass the dependency type, not an instance, to the `dependency_type` argument of the `Agent` constructor.
  source_id: docs-dependencies
  source_version: v2.70.0
  locator:
    heading: Defining Dependencies
    quote: 'Pass the dataclass type to the `dependency_type` argument of the [`Agent` constructor][pydantic_ai.agent.Agent.__init__]. **Note**: we''re passing the type here, NOT an instance'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: dependencies-004
  revision: 1
  text: When running the agent, you pass an instance of the dependencies to the `deps` parameter.
  source_id: docs-dependencies
  source_version: v2.70.0
  locator:
    heading: Defining Dependencies
    quote: When running the agent, pass an instance of the dataclass to the `deps` parameter.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: dependencies-005
  revision: 1
  text: Dependencies are accessed through the `RunContext` type, which should be the first parameter of instructions functions etc.
  source_id: docs-dependencies
  source_version: v2.70.0
  locator:
    heading: Accessing Dependencies
    quote: Dependencies are accessed through the [`RunContext`][pydantic_ai.tools.RunContext] type, this should be the first parameter of instructions functions etc.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: dependencies-006
  revision: 1
  text: Inside a function, the dependencies are read through the `.deps` attribute of `RunContext`.
  source_id: docs-dependencies
  source_version: v2.70.0
  locator:
    heading: Accessing Dependencies
    quote: Access the HTTP client through the [`.deps`][pydantic_ai.tools.RunContext.deps] attribute.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: dependencies-007
  revision: 1
  text: To pass `RunContext` to a tool, use the `tool` decorator.
  source_id: docs-dependencies
  source_version: v2.70.0
  locator:
    heading: Full Example
    quote: To pass `RunContext` to a tool, use the [`tool`][pydantic_ai.agent.Agent.tool] decorator.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: dependencies-008
  revision: 1
  text: The `dependency_type` parameter is not actually used at runtime; it is there so you can get full type checking of the agent.
  source_id: docs-dependencies
  source_version: v2.70.0
  locator:
    heading: Defining Dependencies
    quote: we're passing the type here, NOT an instance, this parameter is not actually used at runtime, it's here so we can get full type checking of the agent.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent), round 2
---

# Dependencies

Data and services (such as a database connection) that you pass into a run so instructions, tools and output validators can use them.

- **dependencies-001** (r1): Pydantic AI uses a dependency injection system to provide data and services to your agent's instructions, tools and output validators. [^docs-dependencies]
- **dependencies-002** (r1): Dependencies can be any python type. [^docs-dependencies]
- **dependencies-003** (r1): You pass the dependency type, not an instance, to the `dependency_type` argument of the `Agent` constructor. [^docs-dependencies]
- **dependencies-004** (r1): When running the agent, you pass an instance of the dependencies to the `deps` parameter. [^docs-dependencies]
- **dependencies-005** (r1): Dependencies are accessed through the `RunContext` type, which should be the first parameter of instructions functions etc. [^docs-dependencies]
- **dependencies-006** (r1): Inside a function, the dependencies are read through the `.deps` attribute of `RunContext`. [^docs-dependencies]
- **dependencies-007** (r1): To pass `RunContext` to a tool, use the `tool` decorator. [^docs-dependencies]
- **dependencies-008** (r1): The `dependency_type` parameter is not actually used at runtime; it is there so you can get full type checking of the agent. [^docs-dependencies]

Must be understood before: [output-validation](/output-validation.md)

[^docs-dependencies]: source `docs-dependencies`, snapshot `/../sources/snapshots/docs-dependencies/`
