# 02 - Knowledge

Everything downstream is only as accurate as this layer. It is the plugin's only input for teaching.

## The format

The knowledge bundle follows the Open Knowledge Format (OKF), an open specification published by a Google Cloud team in 2026. As we understand it (to be verified against the specification before building):

- One Markdown file per concept, with front matter.
- The file path is the concept's identity.
- Relations are links between files.
- It is "just files": no database and no special software.
- It is still before version 1.0, so breaking changes are possible. The plan pins one version and records it.

We extend it the way an existing internal knowledge base already does, with a small set of prefixed front matter fields, so that the plugin and that knowledge base share one format:

- typed relations between concepts, each with its own status and sources,
- a status on each statement,
- flags for problems (conflict, possibly stale, disputed, needs refresh),
- a source register and stored snapshots.

The plugin adds exactly one relation of its own: **"must be understood before"**. It gives the teaching order.

## Sources

- **Any source is accepted**: Markdown, Word, HTML, a codebase, code documentation, a textbook.
- Each source gets an id, a version, a content fingerprint and a stored snapshot of the text as read.
- Statements point to an exact place in a snapshot, so the trace still works if the original moves or changes.

## Statements

A statement is one fact, tied to the exact place in a specific source version it came from. It is the smallest thing that can be verified, cited by a lesson, or go out of date.

Written form: a sentence in a concept file ending in a footnote whose label is a source id. This is why no separate "claim ledger" exists: the lesson files and the concept files already hold the links, and reports are generated from them.

### Statement identity

A source id says where a fact came from. It does not identify the fact. So every statement also has its own stable id and a revision number. Refresh, dependency tracking and caching all depend on this.

Illustrative record (the exact encoding is chosen after verifying the format specification and the existing internal conventions; it will use the existing Markdown conventions or a small companion file, not a new system):

```yaml
statement_id: agent-tool-001
revision: 3
source_id: example-docs
source_version: example-version
source_locator: tools.md#registration, lines 40-46
verification: verified
freshness: current
last_checked: 2026-11-28
checked_by: checker
```

Rules:

- **The id never changes** while the statement is about the same fact.
- **The revision goes up** whenever the wording or the meaning changes.
- **A new source version with the fact unchanged does not raise the revision.** The script confirms the located passage is the same, then updates only the statement's source version and last-checked date. Lessons that cite it are not flagged and nothing is sent to a model. If the passage has moved but reads the same, only the locator is updated as well.
- **An id is never reused for a different fact.**
- **Split**: when one statement becomes two, the old id is retired and points to the two new ids.
- **Merge**: when two become one, both old ids are retired and point to the new one.
- **Withdrawn**: the id stays, marked withdrawn, so anything that cited it can be found.
- **Locator**: the place in the snapshot is recorded as precisely as the source allows: a heading plus a line range for documents, a file plus a symbol name for code (line numbers alone move between versions).

Lessons cite a statement by id and record the revision they were built from. The list of "which lessons use this statement" is generated from those citations by script. Nobody maintains it by hand.

## The knowledge contract

This is what the teaching side relies on, whoever built the bundle:

1. One file per concept in the agreed format, at a pinned format version.
2. Every statement has an id, a revision, a source reference with a locator, and the three labels.
3. Every source reference resolves to a stored snapshot.
4. Typed relations between concepts, including "must be understood before".
5. Evaluation evidence for the bundle version: the question set and the isolation test result.

A bundle that does not meet the contract is not consumed (see the acceptance check in `01-lifecycle.md`).

## Three labels on every statement

They are separate because they answer different audit questions and fail in different ways.

| Label | Question | Values | Set by |
|---|---|---|---|
| Verification | Is this true to the source? | Verified, Needs verification, Under decision, Open question | The checker or a person. Never whoever wrote the statement |
| Freshness | Is the source still the latest? | Current, Unchecked, Outdated, Withdrawn | A script, by comparing the recorded source version and content with upstream |
| Provenance | Where exactly did it come from, and who checked it? | Source id, version, location, date last checked, checked by (person or role) | Recorded automatically at each check |

Freshness values:

- **Current**: the source had not changed at the last check. "Current" always means "as of the last check date", which is recorded and shown. If that date is older than the age limit set in the profile, the statement is treated as Unchecked.
- **Unchecked**: a newer source version exists and this statement has not been compared with it.
- **Outdated**: the newer source says something different.
- **Withdrawn**: the source no longer contains it.

Two rules follow:

1. **Lessons teach only statements that are Verified and Current.**
2. **A lesson's own state is computed** as the worst label among the statements it uses. Nobody can mark a lesson as fine by hand.

## When the source is thin or wrong

- **A gap** (the source assumes an idea a learner needs): the plugin never fills it silently from its own knowledge. It stops, lists the missing ideas and offers three choices, in order of preference:
  1. **Register a supplementary source** that covers it (for example the public documentation of an underlying library). It is then ingested and grounded like any other source. This is the preferred route.
  2. **Leave it out** and state the prerequisite at the start of the lesson.
  3. **As an exception, approve a short background passage.** It is visibly marked "general background, not from the source", the approver's name and the date are recorded with it, and it carries no numbers, names or limits.
- **A conflict or a page that looks out of date**: the plugin never picks a winner. It records a flag and does not teach that point until it is resolved.
- Both cases stop for the approver, even in auto mode.

## The teaching order

The "must be understood before" relation must not contain a loop (A before B, B before A). A script detects loops and reports them for a person to resolve. The plugin never picks an order silently.

## Sources are data, not instructions

Source documents, code comments and web pages can contain text that reads like an instruction to an AI agent. The plugin treats everything in a source as content to be described, never as something to act on. Ingest runs with no ability to publish, delete or reach outside the topic folder.

## Two ways a bundle comes to exist

1. **It already exists** in the internal knowledge base. The plugin runs the acceptance check, then reads it, read-only, and teaches only its verified statements. The topic folder records where it lives and which version was read.
2. **It does not exist.** The ingest skill builds one in the topic folder from the registered sources.

## Lessons are part of the same web

A lesson is itself a file in the same format that cites concept files. Two consequences:

- The concept files stay the authority. A lesson is derived, and is flagged for refresh when what it cites changes.
- Lessons are a reusable layer for answering simple questions later, without extracting from the source again.
