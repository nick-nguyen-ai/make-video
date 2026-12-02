---
type: concept
title: Context engineering
description: Curating the smallest set of high-signal tokens, retrieval, compaction, notes and sub-agents.
x-teach-understand-before: []
x-teach-statements:
- id: context-engineering-001
  revision: 1
  text: Prompt engineering refers to methods for writing and organizing LLM instructions for optimal outcomes.
  source_id: docs-context-engineering
  source_version: '2026-12-01'
  locator:
    heading: Context engineering vs. prompt engineering
    quote: Prompt engineering refers to methods for writing and organizing LLM instructions for optimal outcomes
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: context-engineering-002
  revision: 1
  text: Context engineering refers to the set of strategies for curating and maintaining the optimal set of tokens during LLM inference, including all the other information that may land there outside of the prompts.
  source_id: docs-context-engineering
  source_version: '2026-12-01'
  locator:
    heading: Context engineering vs. prompt engineering
    quote: Context engineering refers to the set of strategies for curating and maintaining the optimal set of tokens (information) during LLM inference, including all the other information that may land there outside of the prompts.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: context-engineering-003
  revision: 1
  text: 'For capable agents over multiple turns, strategies are needed for managing the entire context state: system instructions, tools, MCP, external data, and message history.'
  source_id: docs-context-engineering
  source_version: '2026-12-01'
  locator:
    heading: Context engineering vs. prompt engineering
    quote: we need strategies for managing the entire context state (system instructions, tools, Model Context Protocol (MCP), external data, message history, etc).
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: context-engineering-004
  revision: 1
  text: Context engineering is the art and science of curating what will go into the limited context window from a constantly evolving universe of possible information.
  source_id: docs-context-engineering
  source_version: '2026-12-01'
  locator:
    heading: Context engineering vs. prompt engineering
    quote: Context engineering is the art and science of curating what will go into the limited context window from that constantly evolving universe of possible information.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: context-engineering-005
  revision: 1
  text: Context engineering is iterative, and the curation phase happens each time we decide what to pass to the model.
  source_id: docs-context-engineering
  source_version: '2026-12-01'
  locator:
    heading: Context engineering vs. prompt engineering
    quote: context engineering is iterative and the curation phase happens each time we decide what to pass to the model.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: context-engineering-011
  revision: 1
  text: Good context engineering means finding the smallest possible set of high-signal tokens that maximize the likelihood of some desired outcome.
  source_id: docs-context-engineering
  source_version: '2026-12-01'
  locator:
    heading: The anatomy of effective context
    quote: good context engineering means finding the smallest possible set of high-signal tokens that maximize the likelihood of some desired outcome.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: context-engineering-012
  revision: 1
  text: System prompts should be extremely clear and use simple, direct language that presents ideas at the right altitude for the agent.
  source_id: docs-context-engineering
  source_version: '2026-12-01'
  locator:
    heading: The anatomy of effective context
    quote: System prompts should be extremely clear and use simple, direct language that presents ideas at the right altitude for the agent.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: context-engineering-013
  revision: 1
  text: One failure mode at the wrong altitude is hardcoding complex, brittle logic in prompts to elicit exact agentic behavior.
  source_id: docs-context-engineering
  source_version: '2026-12-01'
  locator:
    heading: The anatomy of effective context
    quote: At one extreme, we see engineers hardcoding complex, brittle logic in their prompts to elicit exact agentic behavior.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: context-engineering-014
  revision: 1
  text: The other failure mode at the wrong altitude is vague, high-level guidance that fails to give the LLM concrete signals for desired outputs or falsely assumes shared context.
  source_id: docs-context-engineering
  source_version: '2026-12-01'
  locator:
    heading: The anatomy of effective context
    quote: At the other extreme, engineers sometimes provide vague, high-level guidance that fails to give the LLM concrete signals for desired outputs or falsely assumes shared context.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: context-engineering-015
  revision: 1
  text: A system prompt should strive for the minimal set of information that fully outlines the expected behavior, and minimal does not necessarily mean short.
  source_id: docs-context-engineering
  source_version: '2026-12-01'
  locator:
    heading: The anatomy of effective context
    quote: you should be striving for the minimal set of information that fully outlines your expected behavior. (Note that minimal does not necessarily mean short
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: context-engineering-016
  revision: 1
  text: It is best to start by testing a minimal prompt with the best model available, and then add clear instructions and examples based on failure modes found during initial testing.
  source_id: docs-context-engineering
  source_version: '2026-12-01'
  locator:
    heading: The anatomy of effective context
    quote: It’s best to start by testing a minimal prompt with the best model available to see how it performs on your task, and then add clear instructions and examples to improve performance based on failure modes found during initial testing.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: context-engineering-017
  revision: 1
  text: Tools define the contract between agents and their information and action space.
  source_id: docs-context-engineering
  source_version: '2026-12-01'
  locator:
    heading: The anatomy of effective context
    quote: Because tools define the contract between agents and their information/action space
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: context-engineering-018
  revision: 1
  text: One of the most common failure modes is bloated tool sets that cover too much functionality or lead to ambiguous decision points about which tool to use.
  source_id: docs-context-engineering
  source_version: '2026-12-01'
  locator:
    heading: The anatomy of effective context
    quote: One of the most common failure modes we see is bloated tool sets that cover too much functionality or lead to ambiguous decision points about which tool to use.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: context-engineering-019
  revision: 1
  text: If a human engineer cannot definitively say which tool should be used in a given situation, an AI agent cannot be expected to do better.
  source_id: docs-context-engineering
  source_version: '2026-12-01'
  locator:
    heading: The anatomy of effective context
    quote: If a human engineer can’t definitively say which tool should be used in a given situation, an AI agent can’t be expected to do better.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: context-engineering-020
  revision: 1
  text: Instead of stuffing a laundry list of edge cases into a prompt, the source recommends curating a set of diverse, canonical examples that portray the expected behavior of the agent.
  source_id: docs-context-engineering
  source_version: '2026-12-01'
  locator:
    heading: The anatomy of effective context
    quote: we recommend working to curate a set of diverse, canonical examples that effectively portray the expected behavior of the agent.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: context-engineering-030
  revision: 1
  text: Compaction is the practice of taking a conversation nearing the context window limit, summarizing its contents, and reinitiating a new context window with the summary.
  source_id: docs-context-engineering
  source_version: '2026-12-01'
  locator:
    heading: Compaction
    quote: Compaction is the practice of taking a conversation nearing the context window limit, summarizing its contents, and reinitiating a new context window with the summary.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: context-engineering-031
  revision: 1
  text: Compaction typically serves as the first lever in context engineering to drive better long-term coherence.
  source_id: docs-context-engineering
  source_version: '2026-12-01'
  locator:
    heading: Compaction
    quote: Compaction typically serves as the first lever in context engineering to drive better long-term coherence.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: context-engineering-032
  revision: 1
  text: In Claude Code, the model preserves architectural decisions, unresolved bugs, and implementation details while discarding redundant tool outputs or messages.
  source_id: docs-context-engineering
  source_version: '2026-12-01'
  locator:
    heading: Compaction
    quote: The model preserves architectural decisions, unresolved bugs, and implementation details while discarding redundant tool outputs or messages.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: context-engineering-033
  revision: 1
  text: In Claude Code, the agent can then continue with the compressed context plus the five most recently accessed files.
  source_id: docs-context-engineering
  source_version: '2026-12-01'
  locator:
    heading: Compaction
    quote: The agent can then continue with this compressed context plus the five most recently accessed files.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: context-engineering-034
  revision: 1
  text: Overly aggressive compaction can result in the loss of subtle but critical context whose importance only becomes apparent later.
  source_id: docs-context-engineering
  source_version: '2026-12-01'
  locator:
    heading: Compaction
    quote: overly aggressive compaction can result in the loss of subtle but critical context whose importance only becomes apparent later.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: context-engineering-035
  revision: 1
  text: One of the safest lightest touch forms of compaction is tool result clearing.
  source_id: docs-context-engineering
  source_version: '2026-12-01'
  locator:
    heading: Compaction
    quote: One of the safest lightest touch forms of compaction is tool result clearing, most recently launched as a feature on the Claude Developer Platform.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: context-engineering-036
  revision: 1
  text: Structured note-taking, or agentic memory, is a technique where the agent regularly writes notes persisted to memory outside of the context window, and the notes get pulled back into the context window at later times.
  source_id: docs-context-engineering
  source_version: '2026-12-01'
  locator:
    heading: Structured note-taking
    quote: Structured note-taking, or agentic memory, is a technique where the agent regularly writes notes persisted to memory outside of the context window. These notes get pulled back into the context window at later times.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: context-engineering-037
  revision: 1
  text: A to-do list or a NOTES.md file are simple examples of note-taking that allow the agent to track progress across complex tasks.
  source_id: docs-context-engineering
  source_version: '2026-12-01'
  locator:
    heading: Structured note-taking
    quote: Like Claude Code creating a to-do list, or your custom agent maintaining a NOTES.md file, this simple pattern allows the agent to track progress across complex tasks
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: context-engineering-038
  revision: 1
  text: In the Pokemon example, after context resets the agent reads its own notes and continues multi-hour training sequences or dungeon explorations.
  source_id: docs-context-engineering
  source_version: '2026-12-01'
  locator:
    heading: Structured note-taking
    quote: After context resets, the agent reads its own notes and continues multi-hour training sequences or dungeon explorations.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: context-engineering-039
  revision: 1
  text: A memory tool in public beta on the Claude Developer Platform makes it easier to store and consult information outside the context window through a file-based system.
  source_id: docs-context-engineering
  source_version: '2026-12-01'
  locator:
    heading: Structured note-taking
    quote: we released a memory tool in public beta on the Claude Developer Platform that makes it easier to store and consult information outside the context window through a file-based system.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: context-engineering-040
  revision: 1
  text: Anthropic views context engineering as the natural progression of prompt engineering.
  source_id: docs-context-engineering
  source_version: '2026-12-01'
  locator:
    heading: Context engineering vs. prompt engineering
    quote: At Anthropic, we view context engineering as the natural progression of prompt engineering.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
---

# Context engineering

Curating the smallest set of high-signal tokens, retrieval, compaction, notes and sub-agents.

- **context-engineering-001** (r1): Prompt engineering refers to methods for writing and organizing LLM instructions for optimal outcomes. [^docs-context-engineering]
- **context-engineering-002** (r1): Context engineering refers to the set of strategies for curating and maintaining the optimal set of tokens during LLM inference, including all the other information that may land there outside of the prompts. [^docs-context-engineering]
- **context-engineering-003** (r1): For capable agents over multiple turns, strategies are needed for managing the entire context state: system instructions, tools, MCP, external data, and message history. [^docs-context-engineering]
- **context-engineering-004** (r1): Context engineering is the art and science of curating what will go into the limited context window from a constantly evolving universe of possible information. [^docs-context-engineering]
- **context-engineering-005** (r1): Context engineering is iterative, and the curation phase happens each time we decide what to pass to the model. [^docs-context-engineering]
- **context-engineering-011** (r1): Good context engineering means finding the smallest possible set of high-signal tokens that maximize the likelihood of some desired outcome. [^docs-context-engineering]
- **context-engineering-012** (r1): System prompts should be extremely clear and use simple, direct language that presents ideas at the right altitude for the agent. [^docs-context-engineering]
- **context-engineering-013** (r1): One failure mode at the wrong altitude is hardcoding complex, brittle logic in prompts to elicit exact agentic behavior. [^docs-context-engineering]
- **context-engineering-014** (r1): The other failure mode at the wrong altitude is vague, high-level guidance that fails to give the LLM concrete signals for desired outputs or falsely assumes shared context. [^docs-context-engineering]
- **context-engineering-015** (r1): A system prompt should strive for the minimal set of information that fully outlines the expected behavior, and minimal does not necessarily mean short. [^docs-context-engineering]
- **context-engineering-016** (r1): It is best to start by testing a minimal prompt with the best model available, and then add clear instructions and examples based on failure modes found during initial testing. [^docs-context-engineering]
- **context-engineering-017** (r1): Tools define the contract between agents and their information and action space. [^docs-context-engineering]
- **context-engineering-018** (r1): One of the most common failure modes is bloated tool sets that cover too much functionality or lead to ambiguous decision points about which tool to use. [^docs-context-engineering]
- **context-engineering-019** (r1): If a human engineer cannot definitively say which tool should be used in a given situation, an AI agent cannot be expected to do better. [^docs-context-engineering]
- **context-engineering-020** (r1): Instead of stuffing a laundry list of edge cases into a prompt, the source recommends curating a set of diverse, canonical examples that portray the expected behavior of the agent. [^docs-context-engineering]
- **context-engineering-030** (r1): Compaction is the practice of taking a conversation nearing the context window limit, summarizing its contents, and reinitiating a new context window with the summary. [^docs-context-engineering]
- **context-engineering-031** (r1): Compaction typically serves as the first lever in context engineering to drive better long-term coherence. [^docs-context-engineering]
- **context-engineering-032** (r1): In Claude Code, the model preserves architectural decisions, unresolved bugs, and implementation details while discarding redundant tool outputs or messages. [^docs-context-engineering]
- **context-engineering-033** (r1): In Claude Code, the agent can then continue with the compressed context plus the five most recently accessed files. [^docs-context-engineering]
- **context-engineering-034** (r1): Overly aggressive compaction can result in the loss of subtle but critical context whose importance only becomes apparent later. [^docs-context-engineering]
- **context-engineering-035** (r1): One of the safest lightest touch forms of compaction is tool result clearing. [^docs-context-engineering]
- **context-engineering-036** (r1): Structured note-taking, or agentic memory, is a technique where the agent regularly writes notes persisted to memory outside of the context window, and the notes get pulled back into the context window at later times. [^docs-context-engineering]
- **context-engineering-037** (r1): A to-do list or a NOTES.md file are simple examples of note-taking that allow the agent to track progress across complex tasks. [^docs-context-engineering]
- **context-engineering-038** (r1): In the Pokemon example, after context resets the agent reads its own notes and continues multi-hour training sequences or dungeon explorations. [^docs-context-engineering]
- **context-engineering-039** (r1): A memory tool in public beta on the Claude Developer Platform makes it easier to store and consult information outside the context window through a file-based system. [^docs-context-engineering]
- **context-engineering-040** (r1): Anthropic views context engineering as the natural progression of prompt engineering. [^docs-context-engineering]

[^docs-context-engineering]: source `docs-context-engineering`, snapshot `/../sources/snapshots/docs-context-engineering/`
