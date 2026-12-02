# Lesson 2 rebuilt from the new kit

Old pick: what the current lesson uses (12-part library). New pick: chosen by a Haiku agent from the ranker's top three, guidance cards only.

| Thing | Need | Old | Ranked top three | New pick | Base shape | Why |
|---|---|---|---|---|---|---|
| program | Your Python program, the dice game. | client | service, configuration, log | **service** | block | The only candidate that names a running program, though a dice game is not really a request-serving service. |
| agent | The agent. It runs tools and keeps the loop going. | service | agent, tool, human-approval-step | **agent** | block | A program using a language model to decide its next action fits a component that runs tools and keeps the loop going. |
| model | The language model. It decides which tool to ask for. | external | language-model, tool, prompt | **language-model** | block | The language model component is the model itself, which decides which tool to ask for. |
| roll | The dice tool, a Python function that does real work. | worker | tool, function, service | **tool** | block | The dice tool is a function an agent can call to take an action. |
| name | A second tool, a Python function. | worker | tool, function, reviewer | **tool** | block | A second tool that an agent can call is a function an agent can call to take an action. |
| messages | The messages of this run, growing with each turn of the loop. | queue | context-window, agent, human-approval-step | **None** | - | Context-window is the limited space per request, and its own versus line says it is not a record of the whole run over time, which is what the messages are. |
| retries | The tool retry count, a small budget of one retry. | tray | retry, token-budget, tool | **retry** | cube | Retry is one more attempt at a failed call, which matches a retry count of one, though the need is phrased as a budget. |
| program-agent | Your program calls the agent and waits for the output. | link | call-and-reply, external-call, blocked-route | **call-and-reply** | line | The program sends a request to the agent and waits for the output, and both parts are ours. |
| agent-model | The agent sends the messages to the hosted language model and waits for its reply. | link | call-and-reply, external-call, one-way-message | **external-call** | line | The hosted language model is a part we do not own, and the agent waits for its reply. |
| agent-tool | The agent runs a tool, a function inside our own program, and gets its result back. | link | blocked-route, external-call, ghost-link | **None** | - | The tool is our own function, so external-call does not fit, and blocked-route and ghost-link describe a closed or unused line rather than a working call with a result back. |
| p-prompt | The prompts and the user's message travelling from the agent to the model. | req | failure, request, response | **request** | packet | The prompts and user message going from the agent to the model are a question travelling to the part that will act on it. |
| p-description | The tool's description, sent to the model so it knows what the tool is for. | event | event, failure | **None** | - | A tool description is information sent to the model, not an event, a request for action, or a failure, so no candidate fits. |
| p-call | The model asking the agent to call roll_dice(). | event | request, failure, response | **request** | packet | The model asking the agent to call roll_dice() is a command travelling to the part that will act on it. |
| p-result | The tool's result, the number 4, coming back to the agent. | res | response, failure | **response** | packet | The tool's result coming back to the agent is the answer travelling back to the part that asked. |
| p-return | The tool return, the result passed from the agent back to the model. | res | response, failure | **response** | packet | The tool return passed back to the model is the answer travelling back to the part that asked. |
| p-final | The model's final response coming back to the agent. | res | response, failure | **response** | packet | The model's final response coming back to the agent is the answer travelling back to the part that asked. |
| p-retry | The agent tells the model the arguments were invalid so it retries. | bad | request | **request** | packet | Request is the only candidate offered; a failure packet would fit the invalid-arguments error better, but it is not on the list. |
