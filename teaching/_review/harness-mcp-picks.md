# MCP component picks: harness-engineering (plan-scenes, 2026-12-01)

Server: `plugin/mcp/rank_server.py` (`lesson-components`), started by `tools/mcp_pick.py` over its real stdio
JSON-RPC protocol: `initialize`, `notifications/initialized`, then one `tools/call` per need.
`LESSON_KIT_DIR=D:\Project\make-video\lesson-kit`. Every request and full result is kept in
`_review/harness-mcp/needs.json` + `results.json` (batch 1) and `needs-2.json` + `results-2.json` (batch 2).

## Totals

- 47 `tools/call` requests, 0 errors: 39 `rank_components` (36 first asks, 3 re-asks), 6 `get_component`,
  1 `list_connections`, 1 `list_packets`.
- 35 picks in the final scene plans (one per thing per plan; lesson 5's project was asked for and later
  dropped, decision 38). 17 were the MCP's number 1 (16 on the first ask, 1 after a re-ask); 10 were
  number 2; 8 were number 3. Every pick is in the top three of its call.
- Where the pick is not number 1, the course plan names that component for the thing ("one thing, one
  component") and the hit's own `not_for` / summary rules out the number 1 (below).

## Connections and packets (`list_connections`, `list_packets`)

Used in the final plans: `call-and-reply` (request, response) for harness to tools (lessons 1, 2, 4 and the
intro); `external-call` (request, response) for harness to Claude, a hosted model we do not own;
`one-way-message` (event) for tool output into the context window (lesson 3) and the eval's input to the
harness (lesson 5, where no cited statement says a reply comes back). Packets: `request`, `response`,
`event`. The hook's link and its `failure` packet were dropped after a scene checker found that no cited
statement says anything travels to the hook. Every packet has a label.

## Calls and picks

| Call | Need (short) | Top three | Pick | Why |
|---|---|---|---|---|
| intro/developer | you, who ask for the fix | developer, test-suite, agent | developer (1) | the person |
| intro/harness | the agent harness | tool, agent, language-model | agent (2) | agent is "a program that uses a language model to decide its next action"; tool is what it runs |
| intro/model | Claude | language-model, prompt, command-line | language-model (1) | the model |
| intro/tool | tools that read files, run commands | command-line, tool, search-index | tool (2) | command-line is "a text window where a person types commands" |
| intro/project | repository with failing tests | repository, test-suite, agent | repository (1) | tests live in the project |
| 01/developer | developer who gives the task | developer, test-suite, agent | developer (1) | |
| 01/project | project with the failing tests | repository, test-suite, function | repository (1) | |
| 01/model | Claude evaluates the prompt | language-model, tool, prompt | language-model (1) | |
| 01/harness | harness running the loop | agent, tool, language-model | agent (1) | |
| 01/tool | Bash runs npm test | command-line, step, tool | tool (3) | step's not_for: a command typed by a person / an agent action; command-line is a person's window; the agent calls Bash as a function |
| 02/harness | SDK runs each requested tool | tool, pull-request, rate-limiter | (re-asked) | agent not in the top three; need re-worded |
| 02/harness re-ask | harness around the model | language-model, tool, agent | agent (3) | language-model is Claude (its own thing on screen), tool is what it runs |
| 02/model | Claude requests tools | language-model, tool, pull-request | language-model (1) | |
| 02/bash | built-in Bash tool | command-line, step, tool | tool (3) | as 01/tool |
| 02/files | Read, Edit, Write | file, tool, object-storage | tool (2) | file is one saved piece of content; these are functions the agent calls |
| 02/project | project the tools act on | tool, test-suite, repository | repository (3) | tool is Bash and the file tools; test-suite kept for evals |
| 02/developer | you control the calls | tool, developer, on-call-person | developer (2) | the person, not what is controlled |
| 03/harness | harness running a session | agent, token, runner | agent (1) | |
| 03/model | Claude reads its context | context-window, language-model, command-line | language-model (2) | the window is its own thing on screen |
| 03/context | the context window | context-window, message-history, command-line | context-window (1) | holds more than messages; drawn with no count |
| 03/tool | tool whose output fills the context | test-suite, context-window, tool | tool (3) | the thing drawn is the tool, not the report or the window |
| 03/claude-md | CLAUDE.md instructions | language-model, instructions, context-window | instructions (2) | "instructions you write" |
| 03/auto-memory | notes Claude writes | memory, key-value-cache, language-model | memory (1) | |
| 04/developer | you decide what runs | tool, developer, on-call-person | developer (2) | |
| 04/harness | Claude Code asks permission | tool, language-model, permission | (re-asked) | agent not in the top three |
| 04/harness re-ask | harness running the loop | language-model, agent, tool | agent (2) | |
| 04/model | Claude picks the tools | language-model, tool, on-call-person | language-model (1) | |
| 04/tool | Bash runs npm test | command-line, step, tool | tool (3) | as 01/tool |
| 04/project | files and failing tests | test-suite, agent, repository | repository (3) | course plan; test-suite kept for evals |
| 04/permission | rules and modes allow or deny | permission, tool, on-call-person | permission (1) | |
| 04/hook | hook that can block a call | step, command-line, guardrail | guardrail (3) | what is shown is a check that can block, which is guardrail's summary |
| 05/harness | harness kept simple | language-model, agent, runner | agent (2) | |
| 05/model | the model | language-model, prompt, context-window | language-model (1) | |
| 05/project | repository with docs | repository, relational-database, test-suite | repository (1), later dropped | the part carried nothing in lesson 5 and shrank the diagram (decision 38) |
| 05/claude-md | instruction file as a map | instructions, file, context-window | instructions (1) | |
| 05/hook | rules promoted into code | test-suite, function, policy | (re-asked) | none fits a blocking check |
| 05/hook re-ask | guardrail in code: linters | guardrail, test-suite, firewall | guardrail (1) | same thing id and component as lesson 4's hook |
| 05/budget | budget caps turns or spend | agent, token-budget, retry-budget | token-budget (2) | "a limit on how much model usage a task may spend"; drawn with no count |
| 05/eval | eval with grading logic | test-suite, prompt, agent | test-suite (1) | the course plan's component; test-suite's not_for sends model answer scoring to evaluator, which is not in the top three (decision 31) |

`get_component` was read for agent, context-window, token-budget, guardrail, memory and test-suite (states,
counts and not_for). context-window and token-budget can carry counts; no cited statement gives one, so
neither is counted.
