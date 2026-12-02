# Open items for 03-reliable-answers

Written by forms.py on 2026-12-01. Target: `pydantic-ai\courses\how-agents-work\lessons\03-reliable-answers`. The run stopped here for a person: nothing below was fixed.

## Form `grounding`: 0 of 2 checker rounds used

Script checks that fail (no checker starts until they pass):

- grounding: step 4 qualifier: drops "structured outputs" from structured-output-008 ("Structured outputs, like tools, use Pydantic to build the JSON schema used for the tool, a") in "Pydantic validates the data returned by the model."

Blocking lines of the last result (2026-12-01, round ?):

| Unit | Question | Sentence | Flagged by | Quoted | Proposed fix |
|---|---|---|---|---|---|
| 4.5 | G2 Cited | So the support program can rely on the shape. | 3 of 3 | So the support program can rely on the shape. | In the bank support example, the response from the agent is guaranteed to be a `SupportOutput`. |
| 4.5 | G3 Meaning | So the support program can rely on the shape. | 3 of 3 | So the support program can rely on the shape. | In the bank support example, the response from the agent is guaranteed to be a `SupportOutput`. |
| 8.2 | G2 Cited | The support program now gets a `SupportOutput`, not text it must guess at. | 2 of 3 | not text it must guess at | In the bank support example, the response from the agent is guaranteed to be a `SupportOutput`. |
| 8.2 | G3 Meaning | The support program now gets a `SupportOutput`, not text it must guess at. | 2 of 3 | not text it must guess at | In the bank support example, the response from the agent is guaranteed to be a `SupportOutput`. |

## Form `reader`: 0 of 2 checker rounds used

Script checks that fail (no checker starts until they pass):

- grounding: step 4 qualifier: drops "structured outputs" from structured-output-008 ("Structured outputs, like tools, use Pydantic to build the JSON schema used for the tool, a") in "Pydantic validates the data returned by the model."

Blocking lines of the last result (2026-12-01, round ?):

| Unit | Question | Sentence | Flagged by | Quoted | Proposed fix |
|---|---|---|---|---|---|
| step 2 | R2 Words explained |  | 1 of 1 | dataclasses; simple scalar types; type unions | Never explained what a type union is. |
| step 3 | R2 Words explained |  | 1 of 1 | output function; parameters schema; special output tool | Not explained what a parameters schema of a tool is. |

8 open item(s).
