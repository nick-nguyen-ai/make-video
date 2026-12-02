# Checklist: release check (skill `publish`)

Version 2. Done means `verify_stage.py publish T` prints PASS.

## Script checks (exact)

| # | Rule | Script |
|---|---|---|
| 1 | Freshness was checked against the newest registered version | `teach.py freshness`, `rules.py` |
| 2 | Every lesson of every course passes `verify_stage.py build` | `verify_stage.py` |
| 3 | Only lessons with every required gate passed and a built page are in the site; the rest are listed | `site.py` |
| 4 | Every lesson shows its source version, last checked date and state; a flagged lesson is never shown as current | `site.py` |
| 5 | Every source is public; anything else stops for a person | `rules.py` |
| 6 | No site page loads anything from another host (scripts, styles, fonts, images) | `rules.py` |
| 7 | Each course changelog has a "... published" entry written by `teach.py log` | `verify_stage.py` |
| 8 | The site was built after the newest gate evidence | `verify_stage.py` |

## Builder (after PASS)

- Open `site/index.html` and each course page: sidebar order, source stamp, source links, quiz.
- The commit message starts with the topic and course name and repeats the changelog line.

## Person

- No lesson goes to a wider audience than its sources allow.
- No video is published that a person has not listened to (note 32).
- Withdrawal is the approver's decision (case 4).
