---
type: concept
title: The tool-call loop
description: The back-and-forth in a run where the LLM decides to call a tool, the agent runs it and returns the result, until the LLM writes the final response.
x-teach-understand-before:
- tool-retries
- usage-limits
x-teach-statements:
- id: tool-call-loop-001
  revision: 1
  text: 'At the start of the dice game run, the agent sends the prompts to the LLM: the system text and the user''s message.'
  source_id: docs-tools
  source_version: v2.70.0
  locator:
    heading: Registering via Decorator {#registering-function-tools-via-decorator}
    quote: "Note over Agent: Send prompts\n    Agent ->> LLM: System: \"You're a dice game...\"<br>User: \"My guess is 4\""
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: tool-call-loop-002
  revision: 1
  text: The LLM decides to use a tool and asks the agent to call it, in the example `roll_dice()`.
  source_id: docs-tools
  source_version: v2.70.0
  locator:
    heading: Registering via Decorator {#registering-function-tools-via-decorator}
    quote: "Note over LLM: LLM decides to use<br>a tool\n\n    LLM ->> Agent: Call tool<br>roll_dice()"
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: tool-call-loop-003
  revision: 1
  text: The agent runs the tool and sends the result back to the LLM as a tool return, in the example "4".
  source_id: docs-tools
  source_version: v2.70.0
  locator:
    heading: Registering via Decorator {#registering-function-tools-via-decorator}
    quote: "Note over Agent: Rolls a six-sided die\n\n    Agent -->> LLM: ToolReturn<br>\"4\""
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: tool-call-loop-004
  revision: 1
  text: After receiving a tool result, the LLM may decide to use another tool, in the example `get_player_name()`.
  source_id: docs-tools
  source_version: v2.70.0
  locator:
    heading: Registering via Decorator {#registering-function-tools-via-decorator}
    quote: "Note over LLM: LLM decides to use<br>another tool\n\n    LLM ->> Agent: Call tool<br>get_player_name()"
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: tool-call-loop-005
  revision: 2
  text: In the dice game example, after the tool results are returned, the LLM constructs the final response and sends it to the agent as a `ModelResponse`.
  source_id: docs-tools
  source_version: v2.70.0
  locator:
    heading: Registering via Decorator {#registering-function-tools-via-decorator}
    quote: "Note over LLM: LLM constructs final response\n\n    LLM ->> Agent: ModelResponse<br>\"Congratulations Anne, ...\""
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent), round 2
- id: tool-call-loop-006
  revision: 1
  text: In the message history, a tool call appears as a `ToolCallPart` inside a `ModelResponse`.
  source_id: docs-tools
  source_version: v2.70.0
  locator:
    heading: Registering via Decorator {#registering-function-tools-via-decorator}
    quote: "ModelResponse(\n        parts=[\n            ToolCallPart(\n                tool_name='roll_dice', args={}, tool_call_id='pyd_ai_tool_call_id'\n            )"
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: tool-call-loop-007
  revision: 1
  text: In the message history, a tool result appears as a `ToolReturnPart` inside a `ModelRequest`.
  source_id: docs-tools
  source_version: v2.70.0
  locator:
    heading: Registering via Decorator {#registering-function-tools-via-decorator}
    quote: "ModelRequest(\n        parts=[\n            ToolReturnPart(\n                tool_name='roll_dice',\n                content='4',"
  critical: true
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
- id: tool-call-loop-008
  revision: 1
  text: The model's decisions are stochastic, and that compounds through the agentic loop as the agent reasons, calls tools, observes results, and reasons again.
  source_id: docs-agent
  source_version: v2.70.0
  locator:
    heading: Debugging and Monitoring
    quote: that stochasticity compounds through the agentic loop as the agent reasons, calls tools, observes results, and reasons again.
  critical: false
  verification: verified
  freshness: current
  last_checked: '2026-11-28'
  checked_by: checker (fresh subagent)
---

# The tool-call loop

The back-and-forth in a run where the LLM decides to call a tool, the agent runs it and returns the result, until the LLM writes the final response.

- **tool-call-loop-001** (r1): At the start of the dice game run, the agent sends the prompts to the LLM: the system text and the user's message. [^docs-tools]
- **tool-call-loop-002** (r1): The LLM decides to use a tool and asks the agent to call it, in the example `roll_dice()`. [^docs-tools]
- **tool-call-loop-003** (r1): The agent runs the tool and sends the result back to the LLM as a tool return, in the example "4". [^docs-tools]
- **tool-call-loop-004** (r1): After receiving a tool result, the LLM may decide to use another tool, in the example `get_player_name()`. [^docs-tools]
- **tool-call-loop-005** (r2): In the dice game example, after the tool results are returned, the LLM constructs the final response and sends it to the agent as a `ModelResponse`. [^docs-tools]
- **tool-call-loop-006** (r1): In the message history, a tool call appears as a `ToolCallPart` inside a `ModelResponse`. [^docs-tools]
- **tool-call-loop-007** (r1): In the message history, a tool result appears as a `ToolReturnPart` inside a `ModelRequest`. [^docs-tools]
- **tool-call-loop-008** (r1): The model's decisions are stochastic, and that compounds through the agentic loop as the agent reasons, calls tools, observes results, and reasons again. [^docs-agent]

Must be understood before: [tool-retries](/tool-retries.md), [usage-limits](/usage-limits.md)

[^docs-tools]: source `docs-tools`, snapshot `/../sources/snapshots/docs-tools/`
[^docs-agent]: source `docs-agent`, snapshot `/../sources/snapshots/docs-agent/`
