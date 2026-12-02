# Prompt: write the question set (checker)

Send to a NEW checker agent as written. Replace `{TOPIC}`, `{V}` and `{SCOPE}`. The default below
is 26 questions, as in the pilot; for a full topic raise the counts in proportion (target 50 to 100).

---

You are the CHECKER. Write an independent evaluation question set from the raw sources in
`{TOPIC}\sources\snapshots\`. It will test a knowledge base someone else extracted. Do NOT open
anything under `{TOPIC}\knowledge`. Use only the sources, never your own knowledge.

Scope the knowledge base declares: {SCOPE}. Ask about the main, clearly stated facts in scope.

Write exactly 26 questions to `{TOPIC}\evaluation\questions.json`:

```
{ "id": "q01", "question": "...", "answer": "short and exact",
  "kind": "number" | "name" | "relationship" | "condition" | "unanswerable",
  "critical": true, "source_id": "docs-tools", "source_version": "{V}",
  "quote": "exact verbatim substring that proves the answer" }
```

Mix: 6 number, 6 name, 5 relationship, 5 condition, 4 unanswerable.

- The answer must be stated in the quote. If you had to count, add or infer to get it, do not ask
  that question.
- A number answer holds the number as the quote writes it. A name answer is the name alone, copied
  from the quote (no added `@`, no explanation after it).
- `critical` is true for number and name questions and for any limit or default.
- An unanswerable question is on topic and plausible, and is NOT answered anywhere in the sources.
  Search all files to confirm. Its answer is "not stated"; it has no source fields.
- Quotes are verbatim, one contiguous piece.

Also list the ids of 3 answerable questions whose answer is a single distinctive number or name,
for planted checks. Self-check all quotes against the sources. Report counts per kind, then as the
last line `quote self-check: <n> problems`.
