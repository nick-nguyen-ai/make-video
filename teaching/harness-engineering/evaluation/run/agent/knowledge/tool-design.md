---
type: concept
title: Designing good tools
description: How to choose, name, describe and shape the output of tools for agents.
x-teach-understand-before: []
x-teach-statements:
- id: tool-design-013
  revision: 1
  text: In computing, deterministic systems produce the same output every time given identical inputs.
  source_id: docs-writing-tools-for-agents
  source_version: '2026-12-01'
  locator:
    heading: What is a tool?
    quote: In computing, deterministic systems produce the same output every time given identical inputs
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-design-014
  revision: 1
  text: Tools are a new kind of software which reflects a contract between deterministic systems and non-deterministic agents.
  source_id: docs-writing-tools-for-agents
  source_version: '2026-12-01'
  locator:
    heading: What is a tool?
    quote: Tools are a new kind of software which reflects a contract between deterministic systems and non-deterministic agents.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-design-015
  revision: 1
  text: In the example of a user asking whether to bring an umbrella, an agent might call the weather tool, answer from general knowledge, or ask a clarifying question about location, and occasionally it might hallucinate or fail to grasp how to use a tool.
  source_id: docs-writing-tools-for-agents
  source_version: '2026-12-01'
  locator:
    heading: What is a tool?
    quote: an agent might call the weather tool, answer from general knowledge, or even ask a clarifying question about location first. Occasionally, an agent might hallucinate or even fail to grasp how to use a tool.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-design-016
  revision: 1
  text: Writing software for agents means fundamentally rethinking the approach, and tools should be designed for agents rather than written the way functions and APIs are for other developers.
  source_id: docs-writing-tools-for-agents
  source_version: '2026-12-01'
  locator:
    heading: What is a tool?
    quote: This means fundamentally rethinking our approach when writing software for agents
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-design-017
  revision: 1
  text: More tools do not always lead to better outcomes.
  source_id: docs-writing-tools-for-agents
  source_version: '2026-12-01'
  locator:
    heading: Choosing the right tools for agents
    quote: More tools don’t always lead to better outcomes.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-design-018
  revision: 1
  text: LLM agents have limited context, meaning there are limits to how much information they can process at once, whereas computer memory is cheap and abundant.
  source_id: docs-writing-tools-for-agents
  source_version: '2026-12-01'
  locator:
    heading: Choosing the right tools for agents
    quote: LLM agents have limited "context" (that is, there are limits to how much information they can process at once), whereas computer memory is cheap and abundant.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-design-019
  revision: 2
  text: In the address book example, if an LLM agent uses a tool that returns all contacts and then has to read through each one token-by-token, it is wasting its limited context space on irrelevant information.
  source_id: docs-writing-tools-for-agents
  source_version: '2026-12-01'
  locator:
    heading: Choosing the right tools for agents
    quote: if an LLM agent uses a tool that returns ALL contacts and then has to read through each one token-by-token, it's wasting its limited context space on irrelevant information
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-design-020
  revision: 1
  text: In the address book example, the source suggests implementing a `search_contacts` or `message_contact` tool instead of a `list_contacts` tool.
  source_id: docs-writing-tools-for-agents
  source_version: '2026-12-01'
  locator:
    heading: Choosing the right tools for agents
    quote: In the address book case, you might choose to implement a `search_contacts` or `message_contact` tool instead of a `list_contacts` tool.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-design-021
  revision: 1
  text: The source recommends building a few thoughtful tools targeting specific high-impact workflows that match your evaluation tasks, and scaling up from there.
  source_id: docs-writing-tools-for-agents
  source_version: '2026-12-01'
  locator:
    heading: Choosing the right tools for agents
    quote: We recommend building a few thoughtful tools targeting specific high-impact workflows, which match your evaluation tasks and scaling up from there.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-design-022
  revision: 1
  text: Tools can consolidate functionality, handling potentially multiple discrete operations or API calls under the hood.
  source_id: docs-writing-tools-for-agents
  source_version: '2026-12-01'
  locator:
    heading: Choosing the right tools for agents
    quote: Tools can consolidate functionality, handling potentially multiple discrete operations (or API calls) under the hood.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-design-023
  revision: 1
  text: In the example, instead of separate `list_users`, `list_events`, and `create_event` tools, the source suggests a `schedule_event` tool which finds availability and schedules an event.
  source_id: docs-writing-tools-for-agents
  source_version: '2026-12-01'
  locator:
    heading: Choosing the right tools for agents
    quote: Instead of implementing a `list_users`, `list_events`, and `create_event` tools, consider implementing a `schedule_event` tool which finds availability and schedules an event.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-design-024
  revision: 1
  text: In the example, instead of a `read_logs` tool, the source suggests a `search_logs` tool which only returns relevant log lines and some surrounding context.
  source_id: docs-writing-tools-for-agents
  source_version: '2026-12-01'
  locator:
    heading: Choosing the right tools for agents
    quote: Instead of implementing a `read_logs` tool, consider implementing a `search_logs` tool which only returns relevant log lines and some surrounding context.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-design-025
  revision: 1
  text: In the example, instead of `get_customer_by_id`, `list_transactions`, and `list_notes` tools, the source suggests a `get_customer_context` tool which compiles a customer's recent and relevant information all at once.
  source_id: docs-writing-tools-for-agents
  source_version: '2026-12-01'
  locator:
    heading: Choosing the right tools for agents
    quote: Instead of implementing `get_customer_by_id`, `list_transactions`, and `list_notes` tools, implement a `get_customer_context` tool which compiles all of a customer’s recent & relevant information all at once.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-design-026
  revision: 1
  text: Each tool you build should have a clear, distinct purpose.
  source_id: docs-writing-tools-for-agents
  source_version: '2026-12-01'
  locator:
    heading: Choosing the right tools for agents
    quote: Make sure each tool you build has a clear, distinct purpose.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-design-027
  revision: 1
  text: Too many tools or overlapping tools can distract agents from pursuing efficient strategies.
  source_id: docs-writing-tools-for-agents
  source_version: '2026-12-01'
  locator:
    heading: Choosing the right tools for agents
    quote: Too many tools or overlapping tools can also distract agents from pursuing efficient strategies.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-design-033
  revision: 1
  text: Tool implementations should return only high signal information back to agents and prioritize contextual relevance over flexibility.
  source_id: docs-writing-tools-for-agents
  source_version: '2026-12-01'
  locator:
    heading: Returning meaningful context from your tools
    quote: tool implementations should take care to return only high signal information back to agents. They should prioritize contextual relevance over flexibility
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-design-034
  revision: 1
  text: Tools should avoid low-level technical identifiers such as `uuid`, `256px_image_url`, and `mime_type`, because fields like `name`, `image_url`, and `file_type` are much more likely to directly inform agents' downstream actions and responses.
  source_id: docs-writing-tools-for-agents
  source_version: '2026-12-01'
  locator:
    heading: Returning meaningful context from your tools
    quote: 'eschew low-level technical identifiers (for example: `uuid`, `256px_image_url`, `mime_type`). Fields like `name`, `image_url`, and `file_type` are much more likely to directly inform agents’ downstream actions and responses.'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-design-035
  revision: 1
  text: Resolving arbitrary alphanumeric UUIDs to more semantically meaningful language, or even a 0-indexed ID scheme, significantly improves Claude's precision in retrieval tasks by reducing hallucinations.
  source_id: docs-writing-tools-for-agents
  source_version: '2026-12-01'
  locator:
    heading: Returning meaningful context from your tools
    quote: resolving arbitrary alphanumeric UUIDs to more semantically meaningful and interpretable language (or even a 0-indexed ID scheme) significantly improves Claude’s precision in retrieval tasks by reducing hallucinations.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-design-036
  revision: 1
  text: A simple `response_format` enum parameter lets the agent control whether a tool returns concise or detailed responses.
  source_id: docs-writing-tools-for-agents
  source_version: '2026-12-01'
  locator:
    heading: Returning meaningful context from your tools
    quote: You can enable both by exposing a simple `response_format` enum parameter in your tool, allowing your agent to control whether tools return `“concise”` or `“detailed”` responses (images below).
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-design-037
  revision: 1
  text: In the example, a detailed tool response is 206 tokens.
  source_id: docs-writing-tools-for-agents
  source_version: '2026-12-01'
  locator:
    heading: Returning meaningful context from your tools
    quote: 'Here’s an example of a detailed tool response (206 tokens):'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-design-038
  revision: 1
  text: In the example, a concise tool response is 72 tokens.
  source_id: docs-writing-tools-for-agents
  source_version: '2026-12-01'
  locator:
    heading: Returning meaningful context from your tools
    quote: 'Here’s an example of a concise tool response (72 tokens):'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-design-039
  revision: 1
  text: In the example, Slack threads and thread replies are identified by unique `thread_ts` which are required to fetch thread replies.
  source_id: docs-writing-tools-for-agents
  source_version: '2026-12-01'
  locator:
    heading: Returning meaningful context from your tools
    quote: Slack threads and thread replies are identified by unique `thread_ts` which are required to fetch thread replies.
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-design-040
  revision: 1
  text: The structure of a tool response, such as XML, JSON, or Markdown, can have an impact on evaluation performance, and there is no one-size-fits-all solution.
  source_id: docs-writing-tools-for-agents
  source_version: '2026-12-01'
  locator:
    heading: Returning meaningful context from your tools
    quote: 'can have an impact on evaluation performance: there is no one-size-fits-all solution.'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-design-041
  revision: 1
  text: LLMs are trained on next-token prediction and tend to perform better with formats that match their training data.
  source_id: docs-writing-tools-for-agents
  source_version: '2026-12-01'
  locator:
    heading: Returning meaningful context from your tools
    quote: This is because LLMs are trained on next-token prediction and tend to perform better with formats that match their training data.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-design-048
  revision: 1
  text: Tool descriptions and specs are loaded into the agent's context, so they can collectively steer agents toward effective tool-calling behaviors.
  source_id: docs-writing-tools-for-agents
  source_version: '2026-12-01'
  locator:
    heading: Prompt-engineering your tool descriptions
    quote: Because these are loaded into your agents’ context, they can collectively steer agents toward effective tool-calling behaviors.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-design-049
  revision: 1
  text: When writing tool descriptions and specs, think of how you would describe the tool to a new hire on your team.
  source_id: docs-writing-tools-for-agents
  source_version: '2026-12-01'
  locator:
    heading: Prompt-engineering your tool descriptions
    quote: think of how you would describe your tool to a new hire on your team.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-design-050
  revision: 1
  text: 'Avoid ambiguity by clearly describing expected inputs and outputs, and name input parameters unambiguously: instead of a parameter named `user`, try a parameter named `user_id`.'
  source_id: docs-writing-tools-for-agents
  source_version: '2026-12-01'
  locator:
    heading: Prompt-engineering your tool descriptions
    quote: 'Avoid ambiguity by clearly describing (and enforcing with strict data models) expected inputs and outputs. In particular, input parameters should be unambiguously named: instead of a parameter named `user`, try a parameter named `user_id`.'
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
- id: tool-design-051
  revision: 1
  text: Even small refinements to tool descriptions can yield dramatic improvements.
  source_id: docs-writing-tools-for-agents
  source_version: '2026-12-01'
  locator:
    heading: Prompt-engineering your tool descriptions
    quote: Even small refinements to tool descriptions can yield dramatic improvements.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-12-01'
  checked_by: checker
---

# Designing good tools

How to choose, name, describe and shape the output of tools for agents.

- **tool-design-013** (r1): In computing, deterministic systems produce the same output every time given identical inputs. [^docs-writing-tools-for-agents]
- **tool-design-014** (r1): Tools are a new kind of software which reflects a contract between deterministic systems and non-deterministic agents. [^docs-writing-tools-for-agents]
- **tool-design-015** (r1): In the example of a user asking whether to bring an umbrella, an agent might call the weather tool, answer from general knowledge, or ask a clarifying question about location, and occasionally it might hallucinate or fail to grasp how to use a tool. [^docs-writing-tools-for-agents]
- **tool-design-016** (r1): Writing software for agents means fundamentally rethinking the approach, and tools should be designed for agents rather than written the way functions and APIs are for other developers. [^docs-writing-tools-for-agents]
- **tool-design-017** (r1): More tools do not always lead to better outcomes. [^docs-writing-tools-for-agents]
- **tool-design-018** (r1): LLM agents have limited context, meaning there are limits to how much information they can process at once, whereas computer memory is cheap and abundant. [^docs-writing-tools-for-agents]
- **tool-design-019** (r2): In the address book example, if an LLM agent uses a tool that returns all contacts and then has to read through each one token-by-token, it is wasting its limited context space on irrelevant information. [^docs-writing-tools-for-agents]
- **tool-design-020** (r1): In the address book example, the source suggests implementing a `search_contacts` or `message_contact` tool instead of a `list_contacts` tool. [^docs-writing-tools-for-agents]
- **tool-design-021** (r1): The source recommends building a few thoughtful tools targeting specific high-impact workflows that match your evaluation tasks, and scaling up from there. [^docs-writing-tools-for-agents]
- **tool-design-022** (r1): Tools can consolidate functionality, handling potentially multiple discrete operations or API calls under the hood. [^docs-writing-tools-for-agents]
- **tool-design-023** (r1): In the example, instead of separate `list_users`, `list_events`, and `create_event` tools, the source suggests a `schedule_event` tool which finds availability and schedules an event. [^docs-writing-tools-for-agents]
- **tool-design-024** (r1): In the example, instead of a `read_logs` tool, the source suggests a `search_logs` tool which only returns relevant log lines and some surrounding context. [^docs-writing-tools-for-agents]
- **tool-design-025** (r1): In the example, instead of `get_customer_by_id`, `list_transactions`, and `list_notes` tools, the source suggests a `get_customer_context` tool which compiles a customer's recent and relevant information all at once. [^docs-writing-tools-for-agents]
- **tool-design-026** (r1): Each tool you build should have a clear, distinct purpose. [^docs-writing-tools-for-agents]
- **tool-design-027** (r1): Too many tools or overlapping tools can distract agents from pursuing efficient strategies. [^docs-writing-tools-for-agents]
- **tool-design-033** (r1): Tool implementations should return only high signal information back to agents and prioritize contextual relevance over flexibility. [^docs-writing-tools-for-agents]
- **tool-design-034** (r1): Tools should avoid low-level technical identifiers such as `uuid`, `256px_image_url`, and `mime_type`, because fields like `name`, `image_url`, and `file_type` are much more likely to directly inform agents' downstream actions and responses. [^docs-writing-tools-for-agents]
- **tool-design-035** (r1): Resolving arbitrary alphanumeric UUIDs to more semantically meaningful language, or even a 0-indexed ID scheme, significantly improves Claude's precision in retrieval tasks by reducing hallucinations. [^docs-writing-tools-for-agents]
- **tool-design-036** (r1): A simple `response_format` enum parameter lets the agent control whether a tool returns concise or detailed responses. [^docs-writing-tools-for-agents]
- **tool-design-037** (r1): In the example, a detailed tool response is 206 tokens. [^docs-writing-tools-for-agents]
- **tool-design-038** (r1): In the example, a concise tool response is 72 tokens. [^docs-writing-tools-for-agents]
- **tool-design-039** (r1): In the example, Slack threads and thread replies are identified by unique `thread_ts` which are required to fetch thread replies. [^docs-writing-tools-for-agents]
- **tool-design-040** (r1): The structure of a tool response, such as XML, JSON, or Markdown, can have an impact on evaluation performance, and there is no one-size-fits-all solution. [^docs-writing-tools-for-agents]
- **tool-design-041** (r1): LLMs are trained on next-token prediction and tend to perform better with formats that match their training data. [^docs-writing-tools-for-agents]
- **tool-design-048** (r1): Tool descriptions and specs are loaded into the agent's context, so they can collectively steer agents toward effective tool-calling behaviors. [^docs-writing-tools-for-agents]
- **tool-design-049** (r1): When writing tool descriptions and specs, think of how you would describe the tool to a new hire on your team. [^docs-writing-tools-for-agents]
- **tool-design-050** (r1): Avoid ambiguity by clearly describing expected inputs and outputs, and name input parameters unambiguously: instead of a parameter named `user`, try a parameter named `user_id`. [^docs-writing-tools-for-agents]
- **tool-design-051** (r1): Even small refinements to tool descriptions can yield dramatic improvements. [^docs-writing-tools-for-agents]

[^docs-writing-tools-for-agents]: source `docs-writing-tools-for-agents`, snapshot `/../sources/snapshots/docs-writing-tools-for-agents/`
