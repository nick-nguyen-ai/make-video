/*
 * From git push to production: how GitHub Actions runs CI/CD, for beginners.
 * Lesson format: see references/lesson-format.md in the system-lessons skill.
 */
(function () {
  const seq = window.Lessons.seq;

  window.LESSON = {
    title: 'From Push to Production',
    eyebrow: 'GitHub Actions · CI/CD basics',
    summary: 'Follow one bug fix from git push to production and see what GitHub Actions does at each stop: events, runners, jobs, caches, checks and deployments.',
    minutes: 10,
    level: 'Beginner',

    nodes: {
      laptop: { kind: 'client', x: 0, y: 0, label: 'Your laptop' },
      you: { kind: 'person', x: 6.2, y: 4.8, label: 'You' },
      github: { kind: 'service', x: 6.2, y: 0, label: 'GitHub repo' },
      actions: { kind: 'service', x: 6.2, y: -5.8, label: 'GitHub Actions' },
      runner1: { kind: 'worker', x: 12.8, y: -5.8, label: 'Runner 1' },
      runner2: { kind: 'worker', x: 6.2, y: -10.8, label: 'Runner 2' },
      cache: { kind: 'cache', x: 12.8, y: -12, label: 'Cache' },
      registry: { kind: 'db', x: 12.8, y: 2, label: 'Container registry' },
      staging: { kind: 'service', x: 12.8, y: 8.2, label: 'Staging' },
      prod: { kind: 'service', x: 19, y: 2, label: 'Production' },
    },

    links: [
      { from: 'laptop', to: 'github' },
      { from: 'github', to: 'actions', style: 'async' },
      { from: 'actions', to: 'runner1' },
      { from: 'actions', to: 'runner2' },
      { from: 'runner1', to: 'cache' },
      { from: 'runner1', to: 'registry' },
      { from: 'registry', to: 'staging' },
      { from: 'registry', to: 'prod' },
      { from: 'you', to: 'github', arrows: 'end' },
    ],

    legend: [
      { kind: 'req', label: 'command / job' },
      { kind: 'res', label: 'success' },
      { kind: 'event', label: 'event' },
      { kind: 'error', label: 'failure' },
    ],

    metrics: [
      { id: 'checks', label: 'Checks passed' },
      { id: 'time', label: 'Pipeline time' },
      { id: 'staging', label: 'On staging' },
      { id: 'prod', label: 'In production' },
    ],

    learn: [
      { text: 'What starts a workflow', step: 2 },
      { text: 'Jobs, runners and why they start fresh', step: 3 },
      { text: 'Steps: <code>uses</code> vs <code>run</code>', step: 4 },
      { text: 'Caching to make runs fast', step: 5 },
      { text: 'How a failing test blocks the merge', step: 6 },
      { text: 'Continuous integration', step: 7 },
      { text: 'Build once, deploy the same image everywhere', step: 8 },
      { text: 'Continuous delivery vs continuous deployment', step: 10 },
    ],

    steps: [
      {
        title: 'You push a fix. Then what?',
        short: 'Push',
        tag: 'Problem',
        add: ['laptop', 'you', 'github'],
        body: `<p>You fixed a bug in the shopping cart on branch <code>fix-cart</code> and ran <code>git push</code>.</p>
               <p>Without automation, someone now has to remember to run the tests, build the app and copy it to the servers, by hand, every time. People forget steps. Robots don't.</p>`,
        key: { label: 'Key idea', text: 'CI/CD is a robot that does the same checks and releases on every change, the same way every time.' },
        status: { you: 'active' },
        metrics: { checks: 'none', time: 'manual', staging: 'v1.4.1', prod: 'v1.4.1' },
        notes: [{ node: 'laptop', text: 'commit a1b2c3d\n"Fix cart total"', side: 'right' }],
        flows: seq({ from: 'laptop', to: 'github', label: 'git push', dur: 1400 }),
      },
      {
        title: 'Your push is an event',
        short: 'Event',
        tag: 'How it works',
        add: ['actions'],
        body: `<p>GitHub announces everything that happens in a repo as an <b>event</b>: a push, a pull request, a new tag, even a timer.</p>
               <p>GitHub Actions looks in your repo's <code>.github/workflows/</code> folder for YAML files whose <code>on:</code> line matches the event, and starts each one.</p>`,
        key: { label: 'Key idea', text: 'A workflow is a YAML file that says when to run (on) and what to run (jobs).' },
        status: { github: 'active', actions: 'active' },
        notes: [{ node: 'actions', text: 'ci.yml\non: [push, pull_request]', side: 'right' }],
        flows: seq(
          { from: 'laptop', to: 'github', label: 'git push', dur: 700 },
          { from: 'github', to: 'actions', kind: 'event', label: 'push · fix-cart', dur: 1300 },
        ),
      },
      {
        title: 'Jobs go to runners',
        short: 'Runners',
        tag: 'Concept',
        add: ['runner1', 'runner2'],
        body: `<p>A workflow has one or more <b>jobs</b>. Each job runs on a <b>runner</b>: a brand-new virtual machine GitHub starts for you, such as <code>ubuntu-latest</code>.</p>
               <p>The runner starts empty and is thrown away when the job ends. Jobs without <code>needs:</code> start at the same time, so <code>test</code> and <code>lint</code> run side by side.</p>`,
        key: { label: 'Key idea', text: 'A fresh machine every run means "it works on my machine" can\'t hide here.' },
        status: { actions: 'active', runner1: 'active', runner2: 'active' },
        metrics: { checks: '0 / 2' },
        notes: [
          { node: 'runner1', text: 'job: test\nubuntu-latest', side: 'right' },
          { node: 'runner2', text: 'job: lint\nubuntu-latest', side: 'right' },
        ],
        flows: seq(
          { from: 'actions', to: 'runner1', label: 'job: test', dur: 1300 },
          { from: 'actions', to: 'runner2', label: 'job: lint', dur: 1300, with: true },
        ),
      },
      {
        title: 'Steps run one after another',
        short: 'Steps',
        tag: 'How it works',
        body: `<p>Inside a job, <b>steps</b> run top to bottom on the same machine. A <code>uses:</code> step runs a ready-made action, like <code>actions/checkout</code>, which downloads your code. A <code>run:</code> step runs a shell command.</p>
               <p>If any step fails, the job stops there and is marked failed.</p>`,
        status: { runner1: 'active', runner2: 'dim' },
        metrics: { time: '4m 10s' },
        notes: [{ node: 'runner1', text: '1 checkout\n2 setup-node@v4\n3 npm ci\n4 npm test', side: 'right' }],
        flows: seq(
          { from: 'runner1', to: 'actions', label: 'uses: actions/checkout', dur: 1300 },
          { from: 'actions', to: 'runner1', kind: 'res', label: 'code @ a1b2c3d', dur: 1300 },
        ),
      },
      {
        title: 'A cache turns minutes into seconds',
        short: 'Cache',
        tag: 'Technique',
        add: ['cache'],
        body: `<p><code>npm ci</code> downloads hundreds of packages on every run, because the runner starts empty.</p>
               <p>A cache saves the download folder under a key made from a hash of <code>package-lock.json</code>. Next run, the same key restores it in seconds. Change a dependency and the key changes, so you never get stale packages.</p>`,
        key: { label: 'Key idea', text: 'Same lockfile, same key, cache hit.' },
        status: { runner1: 'active', cache: 'active', runner2: 'dim' },
        metrics: { time: '1m 05s' },
        notes: [{ node: 'cache', text: 'key: npm-9f3e1c\n312 MB', side: 'above' }],
        flows: seq(
          { from: 'runner1', to: 'cache', label: 'restore npm-9f3e1c', dur: 1200 },
          { from: 'cache', to: 'runner1', kind: 'res', label: 'hit · 312 MB', dur: 900 },
        ),
      },
      {
        title: 'A test fails',
        short: 'Red X',
        tag: 'Failure',
        body: `<p>One test expects the cart total to be <code>42.00</code> and gets <code>4200</code>: the fix forgot that prices are stored in cents.</p>
               <p>The test job fails, a red X appears on pull request #42, and the merge button stays locked. The bug was caught in about a minute, before any customer saw it.</p>`,
        status: { runner1: 'error', runner2: 'ok', cache: 'dim' },
        metrics: { checks: '1 / 2' },
        notes: [
          { node: 'runner1', text: 'cart.test.js\nexpected 42.00\nreceived 4200', side: 'above', tone: 'bad' },
          { node: 'laptop', text: '✗ PR #42\nmerge blocked', side: 'right', tone: 'bad' },
        ],
        flows: seq(
          { burst: 'runner1', kind: 'error' },
          { from: 'runner1', to: 'actions', kind: 'error', label: 'npm test: exit 1', wait: 200 },
          { from: 'actions', to: 'github', kind: 'error', label: 'check failed' },
          { from: 'github', to: 'laptop', kind: 'error', label: '✗ on PR #42' },
        ),
      },
      {
        title: 'Fix it, push again, get a green check',
        short: 'Green',
        tag: 'Fix',
        body: `<p>You divide by 100, commit <code>e5f6a7b</code> and push. The same workflow runs again by itself, both jobs pass, and the check turns green.</p>
               <p>This loop, where every push is built and tested automatically and you hear back in minutes, is <b>continuous integration</b> (CI).</p>`,
        key: { label: 'Key idea', text: 'CI: merge small changes often, and let the robot check every one.' },
        status: { runner1: 'ok', runner2: 'ok', github: 'ok', cache: 'dim' },
        metrics: { checks: '2 / 2' },
        notes: [{ node: 'laptop', text: '✓ All checks passed\nready to merge', side: 'right', tone: 'ok' }],
        flows: seq(
          { from: 'laptop', to: 'github', label: 'git push · e5f6a7b', dur: 900 },
          { from: 'github', to: 'actions', kind: 'event', dur: 800 },
          { from: 'actions', to: 'runner1', dur: 800 },
          { from: 'actions', to: 'runner2', dur: 800, with: true },
          { from: 'runner1', to: 'actions', kind: 'res', label: 'passed', dur: 900, wait: 500 },
          { from: 'runner2', to: 'actions', kind: 'res', dur: 900, with: true },
          { from: 'actions', to: 'github', kind: 'res', label: '2 / 2 checks', dur: 800 },
          { from: 'github', to: 'laptop', kind: 'res', dur: 800 },
        ),
      },
      {
        title: 'Merging to main builds the release',
        short: 'Build',
        tag: 'How it works',
        add: ['registry'],
        body: `<p>Merging the pull request is a push to <code>main</code>, another event. A second workflow, <code>deploy.yml</code>, builds a Docker image and pushes it to a container registry, tagged with the commit ID.</p>
               <p>That one image is what every environment will run, so what you tested is exactly what you ship.</p>`,
        key: { label: 'Key idea', text: 'Build once, then deploy that same artifact everywhere.' },
        status: { runner1: 'active', registry: 'active', runner2: 'dim', cache: 'dim' },
        metrics: { checks: '2 / 2', time: '2m 30s' },
        notes: [{ node: 'registry', text: 'app:e5f6a7b\n184 MB', side: 'right' }],
        flows: seq(
          { from: 'github', to: 'actions', kind: 'event', label: 'push · main', dur: 1100 },
          { from: 'actions', to: 'runner1', label: 'job: build', dur: 1000 },
          { from: 'runner1', to: 'registry', label: 'docker push', dur: 1300, wait: 400 },
        ),
      },
      {
        title: 'Deploy to staging automatically',
        short: 'Staging',
        tag: 'How it works',
        add: ['staging'],
        body: `<p>The next job deploys the image to <b>staging</b>: a copy of production with test data. Then quick smoke tests check that the home page and checkout respond.</p>
               <p>The deploy needs a password for the server. It comes from the repo's encrypted <b>secrets</b>, never from the code.</p>`,
        status: { staging: 'active', registry: 'active', runner1: 'dim', runner2: 'dim', cache: 'dim' },
        metrics: { staging: 'v1.4.2' },
        notes: [{ node: 'staging', text: 'secrets.STAGING_KEY\nsmoke tests ✓', side: 'above', tone: 'ok' }],
        flows: seq(
          { from: 'registry', to: 'staging', label: 'deploy app:e5f6a7b', dur: 1400 },
          { burst: 'staging', kind: 'res', wait: 300 },
        ),
      },
      {
        title: 'Approve, then production',
        short: 'Production',
        tag: 'Concept',
        add: ['prod'],
        body: `<p>Production is an <b>environment</b> with a required reviewer, so the workflow pauses until someone clicks Approve. Then the same image goes live.</p>
               <p>That is <b>continuous delivery</b>: every green build is ready to release with one click. Skip the approval and ship automatically, and it is <b>continuous deployment</b>.</p>`,
        key: { label: 'Key idea', text: 'Delivery: a human presses the button. Deployment: nobody needs to.' },
        status: { you: 'active', prod: 'ok', staging: 'ok', runner1: 'dim', runner2: 'dim', cache: 'dim' },
        metrics: { prod: 'v1.4.2' },
        notes: [
          { node: 'you', text: 'Review deployments\n→ Approve', side: 'below' },
          { node: 'prod', text: 'v1.4.2 live', side: 'right', tone: 'ok' },
        ],
        flows: seq(
          { from: 'you', to: 'github', label: 'Approve', dur: 1200 },
          { from: 'github', to: 'actions', kind: 'event', label: 'approved', dur: 1000 },
          { from: 'registry', to: 'prod', label: 'deploy app:e5f6a7b', dur: 1400, wait: 300 },
          { burst: 'prod', kind: 'res' },
        ),
      },
      {
        title: 'The whole pipeline',
        short: 'Recap',
        tag: 'Recap',
        body: `<p><b>CI</b>: every push is tested on a fresh machine and you hear back in minutes. <b>CD</b>: every green change on <code>main</code> is built once and promoted from staging to production.</p>
               <p>You write the YAML once. After that, the robot runs the same checklist on every change, and people only make the decisions.</p>`,
        key: { label: 'Take away', text: 'Automate the repeatable path. Keep humans for decisions.' },
        status: { github: 'ok', runner1: 'ok', runner2: 'ok', staging: 'ok', prod: 'ok' },
        notes: [
          { node: 'laptop', text: 'git push', side: 'right' },
          { node: 'prod', text: 'live ~9 min later', side: 'right', tone: 'ok' },
        ],
        flows: seq(
          { from: 'laptop', to: 'github', dur: 500 },
          { from: 'github', to: 'actions', kind: 'event', dur: 500, wait: 40 },
          { from: 'actions', to: 'runner1', dur: 500, wait: 40 },
          { from: 'actions', to: 'runner2', dur: 500, with: true },
          { from: 'runner1', to: 'cache', dur: 400, wait: 40 },
          { from: 'cache', to: 'runner1', kind: 'res', dur: 400, wait: 20 },
          { from: 'runner1', to: 'registry', dur: 600, wait: 200 },
          { from: 'registry', to: 'staging', dur: 600, wait: 40 },
          { from: 'registry', to: 'prod', dur: 600, wait: 300 },
          { burst: 'prod', kind: 'res' },
        ),
      },
    ],
  };
})();
