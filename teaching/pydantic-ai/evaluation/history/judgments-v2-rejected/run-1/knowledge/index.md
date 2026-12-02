---
okf_version: "0.3"
title: pydantic-ai knowledge bundle
---

# pydantic-ai knowledge bundle

- [Running an agent](/agent-run.md): What happens when you call a run method on an agent: it converses with the LLM until a final response is reached and returns a result.
- [Agent](/agent.md): The central object of Pydantic AI: a container that holds the instructions, tools, output type and model used to talk to an LLM.
- [Dependencies](/dependencies.md): Data and services (such as a database connection) that you pass into a run so instructions, tools and output validators can use them.
- [Function tools](/function-tools.md): Python functions registered with an agent that the model can ask to have called, to take actions or fetch extra information.
- [Instructions](/instructions.md): The text the developer writes to tell the LLM how to behave, given to the agent as static, dynamic or per-run instructions.
- [Output validation and output retries](/output-validation.md): How the final answer is checked against the output type and extra validators, and how the model is asked to try again when the check fails.
- [Structured output](/structured-output.md): Making the agent return data of a declared type, set with output_type, instead of free text.
- [The tool-call loop](/tool-call-loop.md): The back-and-forth in a run where the LLM decides to call a tool, the agent runs it and returns the result, until the LLM writes the final response.
- [Tool retries](/tool-retries.md): How a failed tool call is handed back to the model so it can try again, and how many times that is allowed.
- [Usage limits](/usage-limits.md): Caps on tokens, requests, tool calls and cost that stop a run from going on too long or costing too much.
