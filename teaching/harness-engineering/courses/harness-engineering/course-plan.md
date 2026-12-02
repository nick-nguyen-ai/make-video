# Course plan: Harness engineering

## Header

- **Level**: beginner
- **Form**: pages for the five lessons, plus a short introduction (page and video, narrated with the male voice of the profile)
- **Look**: kit (the profile's `design.look`)
- **Story style**: walkthrough for lessons 1 to 5; note for the introduction
- **Source**: public engineering writing and documentation from Anthropic and OpenAI, nine sources (agent loop, memory, permissions and hooks documentation; articles on building effective agents, writing tools for agents, context engineering, evals, and harness engineering), all registered at version 2026-12-01

## The question the course answers

What does a language model need around it to work as an agent that can fix the failing tests in your project?

## Arc, from easy to hard

The teaching order of the knowledge bundle is repo-knowledge -> what-is-an-agent -> agent-loop -> context-window -> claude-md-memory -> auto-memory -> context-engineering -> evals-and-harness -> run-limits -> tool-calling -> permission-system -> hooks -> architecture-enforcement -> permission-modes -> tool-design. It is one valid order of the "must be understood before" relation, which is a partial order. The lessons follow that relation, not the one line:

- Lesson 1 covers what-is-an-agent, evals-and-harness (the harness definition) and agent-loop. what-is-an-agent comes before agent-loop and evals-and-harness, as the relation asks.
- Lesson 2 covers tool-calling and tool-design. Both need only agent-loop (lesson 1); tool-calling comes before tool-design inside the lesson.
- Lesson 3 covers context-window, context-engineering, claude-md-memory and auto-memory. context-window needs only agent-loop (lesson 1) and comes first in the lesson; claude-md-memory comes before auto-memory.
- Lesson 4 covers permission-system, permission-modes and hooks. permission-system needs tool-calling (lesson 2) and comes before permission-modes and hooks; hooks need agent-loop (lesson 1).
- Lesson 5 covers repo-knowledge, architecture-enforcement, run-limits and the evals part of evals-and-harness, with the summary statements of what-is-an-agent. architecture-enforcement needs hooks (lesson 4) and repo-knowledge; repo-knowledge has nothing before it, so its place at the top of the line is only the sort's tie-break.

| # | Lesson | Question | Assumes | Sets up for later |
|---|---|---|---|---|
| 1 | What a harness is | What does a model need around it to fix your failing tests? | The prerequisite line: simple code, files, tests, shell commands and git, and what a language model (LLM) is. Claude, SDK, retrieval, prompt and session come as one-line background passages | Claude, the model behind the agent; the agent harness; Claude Code as a flexible agent harness, and the Agent SDK (the SDK) that embeds its loop; the loop of prompt, tool calls and results; the turn; that agents trade latency and cost for better task performance |
| 2 | Tools and tool calls | How does the agent that fixes the failing tests act on your project? | Lesson 1: agent, harness, loop, turn, Claude, the SDK, Claude Code | Built-in tools, the tool call and its result, tool descriptions; that you control whether a call may run (lesson 4) |
| 3 | Memory and context | How does the agent keep track of the failing tests, in a session and from one session to the next? | Lessons 1 and 2: loop, turn, session, tool call, tool result, tool description | The context window, compaction, CLAUDE.md and auto memory; that both are context, not enforced configuration (lesson 4) |
| 4 | Guardrails, permissions and hooks | How do you stop the agent that fixes the failing tests from doing what you did not want? | Lessons 1 to 3: tool call, `Bash`, tool result, CLAUDE.md, auto memory, session | Permission rules, permission modes and hooks; that rules can be enforced in code (lesson 5) |
| 5 | What makes a good harness | What do the sources recommend for a harness like the one that fixes the failing tests? | Lessons 1 to 4: harness, loop, turn, tool, context, CLAUDE.md, hook | Closes the course: start simple, a map not a manual, rules in code, a budget for the loop, evals |

## Shared threads

- **The failing tests** (the source's own example: the agent loop documentation follows a session for the prompt "Fix the failing tests", where Claude calls `Bash` to run `npm test` in turn 1 and the session takes four turns) is the carried example of every lesson and the introduction. The keyword "failing tests" is named in every step.
- **The same agent in every lesson**: lesson 1 shows it as a model in a harness, lesson 2 gives it tools, lesson 3 gives it context and memory, lesson 4 puts guardrails around it, lesson 5 asks what makes its harness good.
- **Open threads closed later**: lesson 2 ends on "you control whether those calls are allowed to execute", which lesson 4 shows; lesson 3 ends on "context, not enforced configuration", which lesson 4 answers with hooks; lesson 1's "latency and cost" returns in lesson 5 as a budget for the loop.
- **The same picture in every lesson**: the developer, the harness, the language model, the tools and the repository with its tests stand in the same places, with the same components (see Design).

## Voice

- Short sentences, present tense, second person ("your project").
- Where a source has an exact phrase for a fact, the lesson uses that phrase. The subject of a source sentence is kept ("Claude", "the SDK", "Claude Code"); the lessons do not swap in "the harness" where the source names something else.
- Exact names are written in code style and spelled as in the source.
- One spelling per term: agent, agent harness (short: harness), model (Claude; LLM on first use), tool, tool call, tool result, built-in tools, loop, turn, session, context window, token, compaction, CLAUDE.md, auto memory, permission mode, hook, eval, task.
- Source words with two meanings, and how the lessons keep them apart:
  - **harness**: the sources use "agent harness" (the system around the model) and "evaluation harness" (the system that runs evals). The lessons use "harness" only for the agent harness; the evaluation harness is not taught.
  - **prompt**: the text given to the model, and a permission prompt (Claude Code asking you to approve a call). The lessons write the second one always as "permission prompt", and "prompts" as a verb only where a cited statement does.
  - **model**: always the language model. "Claude", "the model" and "the LLM" name the same thing; lesson 1 says so in a background line.
  - **memory**: in the lessons, always agent memory (CLAUDE.md files, auto memory, notes). Computer memory is not mentioned.
  - **context**: "context" and "the context window" mean what the model can see in a session. Lesson 2 has a background line at first use; lesson 3 explains the context window.

## Story style per lesson

- Lessons 1 to 5: `walkthrough` (it suits "how something works - a mechanism, a request path, a run").
- The course introduction: `note` (one concept, said quickly: what the course is about).

## Design: one thing, one component

The look is kit. Each recurring thing was ranked with `scripts/rank.py "<what it is and does>" --look kit --level beginner --top 3`; the choice is among the top three, and the same component is used in every lesson and the introduction.

| Thing | Component | Why |
|---|---|---|
| You, the developer who gives the task | developer | Top three: developer, agent, instructions. Top hit; agent is what does the task, instructions are what the developer writes |
| The agent harness | agent | Top three for "the harness: the system that lets a model act as an agent, running its loop": agent, language-model, external-system. Its summary "a program that uses a language model to decide its next action" fits the harness; language-model is the model inside it; external-system is someone else's software |
| The model (Claude) | language-model | Top three: language-model, context-window, retriever. Top hit; the context window is what it reads, a retriever finds passages |
| A tool (`Bash`, `Read`, `Edit`) | tool | Top three: step, command-line, tool. Step is a job step and command-line is a window a person types in; tool is "a function an agent can call to read data or take an action", which is what the source says |
| The project and its failing tests | repository | Top three: repository, test-suite, agent. The tests live inside the project, so the repository is the place the agent works on; test-suite is kept for evals (below) |
| The context window | context-window | Top three: context-window, language-model, command-line. Top hit |
| A CLAUDE.md file | instructions | Top three: instructions, language-model, file. CLAUDE.md files are "instructions you write"; a plain file would not show that they guide the model |
| Auto memory | memory | Top three: memory, key-value-cache, agent. Top hit; a cache keeps answers for a short time, auto memory carries knowledge across sessions |
| A permission rule or mode | permission | Top three: permission, tool, on-call-person. Top hit; the tool is what the rule allows or blocks |
| A hook | guardrail | Top three for "a hook: a guardrail that inspects each tool call before it runs and can block it": guardrail, tool, on-call-person. A hook can block a tool call, which is what a guardrail does; it is not itself a tool the model calls |
| A turn or budget limit | token-budget | Top three: token-budget, context-window, message-history. Its summary "a limit on how much model usage a task may spend" fits `max_turns` and `max_budget_usd`; the others are what fills up, not the cap |
| An eval | test-suite | Top three for "an evaluation: a set of test tasks that grades the agent's output": test-suite, agent, build-artifact. A set of tasks with graders is closest to a test suite; the agent is what is graded |

## Assumed, not explained by the source (gaps)

The nine sources do not explain these for a beginner. They are handled as follows.

| Gap | Handling |
|---|---|
| Simple code, a file, a test, a shell command, git, a project folder | Assumed (in the prerequisite line of the introduction and lesson 1) |
| What a language model (LLM) is, and that Claude is one | Assumed (in the prerequisite line); a one-line background passage in lesson 1 says Claude is a language model |
| What an SDK is, retrieval, a prompt, a session (lesson 1) | One-line background passage |
| Context, as what the model can see (lesson 2) | One-line background passage; lesson 3 explains the context window |
| A token, a system prompt, a kilobyte (lesson 3) | One-line background passage |
| A sandbox, "deterministic", a permission prompt (lesson 4) | One-line background passage |
| A linter, an AI system being graded (lesson 5) | One-line background passage |
| Manage permissions: the order in which deny, ask and allow rules are checked | Left out; it is not in the knowledge bundle. Lesson 4 states only that `disallowed_tools` blocks listed tools regardless of other settings, and that a hook's deny holds in every permission mode |
| MCP, API, subagent, container or VM, CLI | Left out of the lessons; statements that need them are not cited |
| Hook configuration (matchers, exit codes, the JSON a hook returns) | Left out; out of the bundle's scope |
| The evaluation harness | Left out; the lessons use "harness" only for the agent harness |

These are approver decisions. They were taken by the builder under owner delegation, 2026-12-01 (delegated, not a person's review); see `_review/harness-decisions.md`.
