# From Push to Production - narration

Source: the system lesson at `lessons/github-actions` (same 11 steps, same example: one cart bug fix).
Viewer: a teammate who has never set up CI/CD. One idea to leave with: every change goes through the
same automatic checklist, and people only make the decisions.

Each scene is one TTS clip. Phrases separated by `/` are cue points: the picture changes on them.

| # | Scene | Narration | Words |
|---|---|---|---|
| 1 | Push | You fixed a bug in the shopping cart / and ran git push. / Now someone has to test it, build it and ship it. / Every single time. | 25 |
| 2 | Event | To GitHub, your push is an event. / GitHub Actions finds every workflow file that listens for it, / and starts it. | 20 |
| 3 | Runners | Each job gets a runner: / a brand-new machine that starts empty and is thrown away afterwards. / Test and lint run side by side. | 24 |
| 4 | Steps | Inside a job, steps run in order. / Check out the code, / set up Node, / install, / then test. | 18 |
| 5 | Cache | On an empty machine, installing packages is slow. / A cache keyed on your lockfile / brings them back in seconds. | 19 |
| 6 | Red X | Then a test fails. / The cart shows forty-two hundred dollars instead of forty-two. / The pull request gets a red X, / and the merge is blocked. | 26 |
| 7 | Green | You fix it and push again. / Everything reruns on its own, / and the check turns green. / That loop is continuous integration. | 21 |
| 8 | Build | Merging to main is another event. / A second workflow builds one Docker image / and stores it, tagged with the commit. | 20 |
| 9 | Staging | That image goes to staging first, / using a password from the repo's secrets. / Smoke tests confirm checkout still works. | 19 |
| 10 | Production | Production waits for a person to approve. / That's continuous delivery. / Let it ship without asking, / and it's continuous deployment. | 20 |
| 11 | Recap | So you push, / and the robot tests, builds and ships, the same way every time. / You just make the decisions. | 20 |

About 232 words; the finished video runs 1:45 (Kokoro af_heart at 0.92 speed).
Numbers on screen (4m 10s to 1m 05s, commit IDs, versions) are the lesson's illustrative values.
