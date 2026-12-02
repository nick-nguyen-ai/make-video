# Checklist: question set (skill `evaluate`)

Version 2. Checked by `verify_stage.py evaluate T` together with the isolation test.

## Script checks (exact)

| # | Rule | Script |
|---|---|---|
| 1 | 20 to 100 questions (20 to 30 for a small pilot, 50 to 100 for a full topic); unique ids | `rules.py` |
| 2 | Every kind is present: number, name, relationship, condition, unanswerable | `rules.py` |
| 3 | Number and name questions are critical | `rules.py` |
| 4 | An unanswerable question's answer is "not stated", with no source fields | `rules.py` |
| 5 | An answerable question has its source id, version and quote; a number answer's number and a name answer's name are in the quote | `rules.py` |
| 6 | Every quote resolves in its registered snapshot | `teach.py eval-prepare` |
| 7 | Every planted check is an answerable question; its value is in the concept file and in no other concept file (note 10) | `rules.py` |
| 8 | A "Question set approved" entry by a person is newer than the newest source registration | `verify_stage.py` |

## Checked by process

- Written by a NEW checker from the raw sources, without opening the knowledge bundle.

## Person (case 1)

- A person reads the set and approves it for this source version, recorded with `teach.py log`.
  Again whenever a reference answer is corrected.
