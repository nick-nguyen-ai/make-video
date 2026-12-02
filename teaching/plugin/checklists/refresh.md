# Checklist: refresh (skill `refresh`)

Version 2. Refresh re-enters the normal stages; each is done when its `verify_stage.py` prints PASS.

## Script checks (exact)

| # | Rule | Script |
|---|---|---|
| 1 | The new version is registered for every source of the topic | `teach.py register` |
| 2 | Freshness was recomputed for every statement and every lesson | `teach.py freshness` |
| 3 | An unreachable source makes its statements unchecked, never current | `teach.py freshness` |
| 4 | Flagged lessons are marked on the site at once, without waiting for approval | `site.py` |
| 5 | The controlled change test prints PASS on every line | `refresh_test.py` |
| 6 | Every stage that was re-entered passes again: `verify_stage.py ingest`, `evaluate`, then `write-script`, `plan-scenes` and `build` for each flagged lesson, then `publish` | `verify_stage.py` |

## Person

- Touched questions are approved again (case 1).
- Withdrawal is confirmed by the approver (case 4).
