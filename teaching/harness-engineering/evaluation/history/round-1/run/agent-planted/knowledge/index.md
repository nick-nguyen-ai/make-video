---
okf_version: "0.3"
title: harness-engineering knowledge bundle
---

# harness-engineering knowledge bundle

- [The agent loop](/agent-loop.md): Prompt, evaluate, call tools, feed results back, repeat until no tool calls remain.
- [Enforcing architecture and taste](/architecture-enforcement.md): Mechanical rules, linters and layers that keep agent-written code coherent.
- [Auto memory](/auto-memory.md): Notes Claude writes for itself, the MEMORY.md index and its limits.
- [CLAUDE.md memory files](/claude-md-memory.md): Instruction files that carry knowledge across sessions, where they live and how they load.
- [Context engineering](/context-engineering.md): Curating the smallest set of high-signal tokens, retrieval, compaction, notes and sub-agents.
- [The context window and compaction](/context-window.md): What fills the context window, automatic compaction, and keeping context efficient.
- [Evals and the agent harness](/evals-and-harness.md): What an evaluation is, its parts, and the definition of an agent harness.
- [Hooks](/hooks.md): Callbacks and shell commands that fire at points in the loop and can block tool calls.
- [Permission modes](/permission-modes.md): The modes that control how tool calls are approved, in Claude Code and in the SDK.
- [The permission system](/permission-system.md): Tiered approval by tool type, allow and deny options, and prompts.
- [Repository knowledge for agents](/repo-knowledge.md): Giving agents a map in the repo instead of a giant instruction file.
- [Turn and budget limits](/run-limits.md): How max turns and max budget cap the loop and what happens when they hit.
- [Tools and tool calling](/tool-calling.md): Built-in tools, how tool calls run, and how denied calls come back to Claude.
- [Designing good tools](/tool-design.md): How to choose, name, describe and shape the output of tools for agents.
- [What an agent is](/what-is-an-agent.md): Agents versus workflows, the augmented LLM, and when to use agents.
