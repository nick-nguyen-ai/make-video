# Course plan: How Pydantic AI agents work

## Header

- **Level**: beginner
- **Form**: pages for the three lessons, plus a short introduction (page and video)
- **Look**: kit (the profile's `design.look`)
- **Story style**: walkthrough for lessons 1 to 3; note for the introduction
- **Source**: the Pydantic AI documentation, five pages (agent, dependencies, index, output, tools). Lessons first built from v2.70.0; every statement is checked current at v2.77.0, the newest registered version

## The question the course answers

How does a program get a reliable answer out of a language model by using a Pydantic AI agent?

## Arc, from easy to hard

The teaching order of the knowledge bundle is agent -> instructions -> agent-run -> function-tools -> dependencies -> structured-output -> tool-call-loop -> tool-retries -> output-validation -> usage-limits. It is one valid order of the "must be understood before" relation. The lessons follow that relation: lesson 1 covers agent, instructions and agent-run; lesson 2 covers function-tools, tool-call-loop and tool-retries; lesson 3 covers structured-output, output-validation and usage-limits. Structured output needs only agent-run, so it may come after the tool loop; lesson 3 uses the tool loop of lesson 2 (the output tool). The dependencies concept is not taught (see gaps).

| # | Lesson | Question | Assumes | Sets up for later |
|---|---|---|---|---|
| 1 | What happens when you run an agent | What happens between asking an agent a question and reading its answer? | Simple Python: functions, classes, constructors, parameters, attributes and decorators. What a language model is comes as a one-line background passage | "A run is a conversation"; the idea of output; that a run has no built-in message limit |
| 2 | How an agent uses a tool | How does an agent get something done that a model cannot do by itself? | Lesson 1: agent, instructions, run, output | The loop (model asks, agent runs, result goes back); retries |
| 3 | Getting an answer you can rely on | How do you make an agent return data your program can trust, without letting a run go on forever? | Lessons 1 and 2: run, output, tool, retry | Closes the thread opened in lesson 1 by capping the run |

## Shared threads

- **The dice game** (from the documentation's own example) is the carried example of lessons 1 and 2: the same program, first without a tool, then with `roll_dice()`.
- **The bank support agent** (also from the documentation) is the carried example of lesson 3, because the source ties output types to it.
- **"A run is a conversation"** is stated in lesson 1, shown turning as a loop in lesson 2, and bounded in lesson 3.
- **The open question at the end of lesson 1** (nothing limits the messages in a run) is answered in lesson 3 (the request limit).
- **The same picture in every lesson**: your program, the agent and the language model stand in the same places, with the same components (see Design).

## Voice

- Short sentences, present tense, second person ("your program").
- Where the documentation has an exact phrase for a fact, the lesson uses that phrase.
- Exact API names are written in code style and spelled as in the source.
- One spelling per term: agent, model (LLM on first use), instructions, run, output, tool, tool return, output type, retry budget, request limit.
- "Model" always means the language model. The documentation also uses "model" for a Pydantic data model. The lessons write that one only as "Pydantic model", and lesson 3 has a background line at first use saying a Pydantic model is not a language model.

## Story style per lesson

- Lessons 1 to 3: `walkthrough` (it suits "how something works - a mechanism, a request path, a run").
- The course introduction: `note` (one concept, said quickly: what the course is about).

## Design: one thing, one component

The look is kit. Each recurring thing was ranked with `scripts/rank.py "<what it is and does>" --look kit --level beginner`; the choice is among the top three, and the same component is used in every lesson and the introduction.

| Thing | Component | Why |
|---|---|---|
| Your program | your-program | Top three: your-program, service, user. Top hit; not service (it is the reader's own code that makes the calls) and not user (a program, not a person) |
| The agent | agent | Top three: language-model, agent, message-history. Its confused_with language-model says choose agent when the part acts and loops, which it does; message-history is what the agent keeps, not the agent |
| The model (LLM) | language-model | Top three: language-model, prompt, context-window. Top hit; prompt and context-window are what the model reads, not the model |
| Instructions | instructions | Top three: instructions, developer, language-model. Top hit; developer is the person who writes them, language-model is who reads them |
| The messages of a run | message-history | Top three: message-history, context-window, batch-job. Top hit; the list goes back to the model with each request and grows one slot per message |
| A tool (a Python function) | tool | Top three: tool, function, agent. Top hit; confused_with function says choose tool when an agent chooses when to call it |
| A retry budget (tool retries, output retries) | retry-budget | Top three: retry-budget, retry, permission. Top hit; retry is a single attempt, not the count of attempts allowed and used |
| The output type | schema | Top three: schema, language-model, build-artifact. Top hit; it is a structure the reply must fit |
| An output validator | guardrail | Top three: retry, guardrail, function. Retry is a single further attempt, not a check; function is ordinary code called directly; guardrail is a check that inspects output and can block it |
| The request limit | token-budget | Top three: token-budget, retry-budget, language-model. Model turns are model usage, not retries; token-budget is a limit on how much model usage a task may spend, a total spent once |

## Assumed, not explained by the source (gaps)

The five pages do not explain these for a beginner. They are handled as follows.

| Gap | Handling |
|---|---|
| Simple Python: function, class, constructor, parameter, attribute, decorator | Assumed (in the prerequisite line of lesson 1) |
| What a language model is | One-line background passage, in lessons 1 and 2. It carries no numbers or names |
| What an SDK is; what a provider is; what "synchronous" means (lesson 1) | One-line background passage |
| What a docstring is; what "validate" and "stochastic" mean (lesson 2) | One-line background passage |
| What Pydantic is | Assumed (in the prerequisite line); a Pydantic model gets a one-line background passage in lesson 3 |
| Structured data, a schema, raising an exception (lesson 3) | One-line background passage |
| The message part names (`ModelRequest`, `ToolCallPart` and so on) | Left out of the lessons |
| How tool retries are counted and what happens when they run out | Left out; the lessons state only the default retry count |
| Dependencies (`deps_type`, `RunContext`) | Left out of the lessons; in the knowledge bundle only |

These are approver decisions. They were taken by the builder during the pilot and are listed here for the owner's review; they are not yet owner-approved.
