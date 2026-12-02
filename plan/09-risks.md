# 09 - Risk register

Each risk is mapped to the control that catches it and the fallback if the control misses. "Residual" is what remains even when the control works as designed.

| # | Risk | Control | Fallback | Residual |
|---|---|---|---|---|
| R1 | A number or name in a lesson differs from the source | Script match on numbers and names at the script gate; again on scene data and narration | Lesson fails the gate; after three retries it goes to the approver | A number that is right in the lesson but wrong in the bundle. See R2 |
| R2 | The knowledge bundle itself is wrong | Independent question set and isolation test; verification label set by someone other than the writer | Misses traced to the statement and fixed; no lessons below the pass marks | The test is a sample of 50 to 100 questions, not every statement |
| R3 | The model invents a fact not in the source | Zero-unsupported-facts rule; every fact must cite a statement; abstention score in the isolation test | Grounding failure always reaches a person | A fact the checker also wrongly believes is supported. Reduced by using a different model as checker |
| R4 | A qualifier is dropped ("maximum", "by default", "only when") | Conditions dimension, with a script listing qualifiers in cited statements | Fails the script gate | Judgement is involved; not fully mechanical |
| R5 | A simplification is true in each sentence but misleading overall | Omissions dimension, judged by the checker | Fails the script gate | Judgement only. The weakest of the nine dimensions |
| R6 | A picture says something the text does not (wrong count, wrong arrow) | Scene data carries statement references; script and checker at the scene gate | Fails the scene gate | Visual impressions that are not countable, such as relative size |
| R7 | Narration drifts from the script | Step-by-step match of narration to script | Fails the build gate | Tone or emphasis |
| R8 | The source changes and a lesson stays published as if current | Freshness computed by script from snapshots; lesson state computed as the worst label | Lesson shows "under review" or "partly outdated" with a link to the source; material errors are quarantined at once | The check runs on demand, not continuously. A change is unseen until someone registers the new version or runs the check. Mitigated, not removed: every page shows its last check date and warns by itself once that date passes the age limit, and a check is required before each release |
| R9 | A source cannot be reached to check freshness | Statements become "unchecked", never "current" by default | Lessons show "under review" | None of substance |
| R10 | The source contradicts itself or is out of date | Conflict flag; the point is not taught until resolved | Goes to the approver | A conflict nobody notices because the two passages are far apart |
| R11 | The source assumes knowledge a beginner lacks, and the model fills it in | Gap rule: never filled silently; the first-time reader lists unexplained terms | Goes to the approver with three choices | Approved background passages are marked, but are not grounded in the source |
| R12 | An analogy is mistaken for a fact | Illustrations are visibly marked, carry no real numbers or names, and can be switched off | Strict setting per course | A learner may still over-read an analogy |
| R13 | The checker shares the builder's blind spot | Fresh start, restricted inputs, and a different model recommended | Checker calibrated with planted errors before auto mode; a person samples passed work; approver for unresolved failures | Two models can share a mistake. Agent separation is not formal independent assurance |
| R14 | The question set contains a wrong reference answer | Approved once by a person; each answer cites its source location | Corrected, re-approved and the test run again | Depends on the quality of that one human review |
| R15 | Auto mode passes something a person would have stopped | Same checklist in both modes; the four always-human cases; evidence recorded per item | Review mode for sensitive courses; withdrawal | Checklists can have gaps. They are files, so they can be reviewed and strengthened |
| R16 | Someone weakens the controls by changing settings | Safety rules are not in the profile; each run records the profile used | Changelog shows which settings were in force | A person with repository access can change the scripts. Normal repository review applies |
| R17 | A changelog is edited or is incomplete | Written only by script; commits repeat the changelog line | Repository history shows the difference | Relies on normal repository controls |
| R18 | A generated component looks out of place or hides text | Grammar checks by script; overlap audit on every step, both themes, phone width | Fails the scene or build gate | Taste beyond what the grammar captures |
| R19 | A lesson is true but does not teach | Story rules; first-time reader test | Back to the builder with the exact gap | An AI reader is not a real beginner |
| R20 | Confidential material leaves the bank | Everything runs locally with approved agents; no outside voice, fonts or services; the site makes no outside requests | Not applicable | Depends on the approved agents' own hosting |
| R21 | The knowledge format changes (it is before version 1.0) | One version pinned and recorded | A migration when upgrading | Migration effort |
| R22 | The process becomes too heavy to use | No database, scheduler or service; a person is needed in only four cases; notes take the shortest path | Auto mode | Gate retries add time and cost per lesson |
| R24 | The source itself is wrong or does not apply | Out of the plugin's scope and stated as such: the plugin establishes fidelity to a named source version, not truth. Conflict and stale flags catch some cases | The source owner corrects the source; the change then flows through refresh | A lesson can be faithful to a wrong source |
| R25 | A reworded statement breaks the link between lessons and knowledge | Stable statement ids with revisions; ids never reused; split, merge and withdrawal rules | The acceptance check and reference validity (100%) catch broken links | A careless manual edit to an id |
| R26 | A stored approval is reused for work it never checked | Cache fingerprints include statement revisions, prompt, model, checklist, profile and engine versions | The whole lesson is checked again on refresh | A change to something not in the fingerprint |
| R27 | A source contains text that instructs the agent to do something | Source text is treated as data; ingest and checker cannot publish, delete or leave the topic folder; evidence is written only by scripts | Publishing requires complete gate evidence | A model can still be influenced in what it writes; the checker and grounding catch unsupported content |
| R28 | A lesson exposes material to people not allowed to see its source | Source classification; a lesson inherits the strictest restriction of its sources; the site build refuses a wider audience | Quarantine and removal from history under the retention rule | Depends on the hosting access model, which must be confirmed |
| R29 | A partial refresh leaves the rest of the lesson inconsistent | Whole-lesson checks after any refresh; dependent lessons checked against the course plan | Fails the gate | None of substance |
| R30 | The isolation test passes by answering little, or by using general knowledge | Separate pass marks for coverage and abstention; answers must cite a statement; planted checks | Misses are classified by cause before anything is changed | Small samples |
| R23 | Model cost per course is too high | Scripts-first rule: scripts do all mechanical work, cheap checks run first, results are cached by input fingerprint, refresh touches only changed steps | Lower the number of retries or use a cheaper agent for a role in the profile | Writing and judging still need a model |

## The weakest points, stated plainly

1. **Judgement-based checks** (meaning, conditions, omissions; R4, R5) are done by a model. They are independent and recorded, but not mechanical.
2. **The isolation test is a sample** (R2).
3. **Monitoring is on demand** (R8), a deliberate choice to keep the system simple. Pages state their last check date and warn when it is old.
4. **The first-time reader is not a person** (R19). The pilot adds a few real readers.
5. **The source may be wrong** (R24). The plugin does not judge sources.
6. **Checker independence is measured, not guaranteed** (R13).

These are the places where a reviewer's challenge is most useful.
