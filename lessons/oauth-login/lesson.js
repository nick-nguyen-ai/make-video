/*
 * Sign in with Google: OAuth 2.0 authorization code flow with PKCE, end to end.
 * Lesson format: see references/lesson-format.md in the system-lessons skill.
 */
(function () {
  const seq = window.Lessons.seq;

  window.LESSON = {
    title: 'Sign in with Google',
    eyebrow: 'Identity · Lesson 1',
    summary: 'Follow ana@example.com from the Sign in with Google button to a Redis-backed session, and see how state, PKCE and refresh tokens keep the login safe.',
    minutes: 10,
    level: 'Onboarding',

    nodes: {
      user: { kind: 'person', x: -4.42, y: 0, label: 'Ana' },
      browser: { kind: 'client', x: 0, y: 0, label: 'Browser' },
      attacker: { kind: 'external', x: 0, y: -5.5, label: 'evil.example' },
      backend: { kind: 'service', x: 5.52, y: 6.5, label: 'Web app backend' },
      redis: { kind: 'cache', x: 5.52, y: 12.9, label: 'Redis sessions' },
      google: { kind: 'external', x: 11.04, y: 0, label: 'Google auth server' },
      gapi: { kind: 'external', x: 16.5, y: 6.5, label: 'Google Calendar API' },
    },

    links: [
      { from: 'user', to: 'browser' },
      { from: 'browser', to: 'backend' },
      { from: 'backend', to: 'redis' },
      { from: 'browser', to: 'google', style: 'external' },
      { from: 'backend', to: 'google', style: 'external' },
      { from: 'backend', to: 'gapi', style: 'external' },
      { from: 'attacker', to: 'browser', style: 'dead' },
    ],

    metrics: [
      { id: 'redirects', label: 'Redirects' },
      { id: 'gcalls', label: 'Calls to Google' },
      { id: 'token', label: 'Token valid for', unit: 's' },
      { id: 'blocked', label: 'Forgeries blocked' },
    ],

    learn: [
      { text: 'Why our app never sees the Google password', step: 3 },
      { text: 'PKCE: why a stolen code is useless', step: 5 },
      { text: 'What to check before trusting an ID token', step: 6 },
      { text: 'Why tokens stay in Redis, not the browser', step: 7 },
      { text: 'How the state parameter stops login CSRF', step: 9 },
      { text: 'Refreshing an expired access token', step: 11 },
    ],

    steps: [
      {
        title: 'Ana clicks Sign in with Google',
        short: 'Click',
        tag: 'Problem',
        add: ['user', 'browser', 'backend'],
        body: `<p>Ana wants to log in to <code>app.example.com</code> with her Google account. We must never see her Google password, yet we need <b>proof</b>, not a claim, of who she is.</p>
               <p>The button is a plain link to our own backend. Nothing has been sent to Google yet.</p>`,
        key: { label: 'Key idea', text: 'Google proves who Ana is. Our app only checks that proof.' },
        status: { user: 'active', browser: 'active' },
        notes: [{ node: 'user', text: 'ana@example.com', side: 'left' }],
        flows: seq(
          { from: 'user', to: 'browser', label: 'click', dur: 800 },
          { from: 'browser', to: 'backend', label: 'GET /auth/google', dur: 1300 },
        ),
      },
      {
        title: 'The backend creates a state and a PKCE secret',
        short: 'State + PKCE',
        tag: 'Technique',
        add: ['redis'],
        body: `<p>Before redirecting, the backend makes two random values: a <code>state</code> and a PKCE <code>code_verifier</code>. It stores both in Redis under a short-lived cookie id, <code>tmp_7f3a</code>, for 10 minutes.</p>
               <p>Google will only ever see the <code>code_challenge</code>, the SHA-256 hash of the verifier. The verifier itself never leaves our server.</p>`,
        key: { label: 'Key idea', text: 'We keep the secret and send only its hash, so later we can prove we are the ones who started this login.' },
        status: { backend: 'active', redis: 'active', user: 'dim' },
        notes: [
          { node: 'backend', text: 'state    = Qx9fT2...\nverifier = dBjftJeZ...\nchallenge = SHA256(verifier)', side: 'right' },
          { node: 'redis', text: 'oauth:tmp_7f3a\nTTL 600 s', side: 'left' },
        ],
        flows: seq(
          { from: 'backend', to: 'redis', label: 'SET oauth:tmp_7f3a', dur: 1000 },
          { from: 'redis', to: 'backend', kind: 'res', label: 'OK', dur: 700 },
        ),
      },
      {
        title: 'Ana signs in on Google, not on our site',
        short: 'Consent',
        tag: 'How it works',
        add: ['google'],
        body: `<p>The backend answers with a <code>302</code> to <code>accounts.google.com</code>, carrying our <code>client_id</code>, the scopes, the <code>state</code> and the <code>code_challenge</code>.</p>
               <p>Ana types her password and approves the consent screen <b>on Google's page</b>. Google remembers the challenge for the code it is about to issue.</p>`,
        status: { google: 'active', user: 'active', redis: 'dim' },
        metrics: { redirects: 1 },
        notes: [
          { node: 'browser', text: 'scope=openid email\nstate=Qx9fT2...\ncode_challenge=E9Mr...', side: 'right' },
          { node: 'google', text: 'app.example.com wants:\nemail, profile, calendar', side: 'right' },
        ],
        flows: seq(
          { from: 'backend', to: 'browser', kind: 'res', label: '302 to Google' },
          { from: 'browser', to: 'google', label: 'GET /o/oauth2/v2/auth', dur: 1400 },
          { from: 'google', to: 'browser', kind: 'res', label: 'sign-in + consent', dur: 1200 },
          { from: 'user', to: 'browser', label: 'password, Allow', dur: 900, wait: 400 },
          { from: 'browser', to: 'google', label: 'POST consent', dur: 1200 },
        ),
      },
      {
        title: 'Google sends Ana back with a one-time code',
        short: 'Callback',
        tag: 'How it works',
        body: `<p>Google redirects the browser to our callback with a short-lived, single-use <code>code</code> and the same <code>state</code> we sent.</p>
               <p>Before anything else, the backend loads <code>oauth:tmp_7f3a</code> from Redis and compares the two states. They match, so this callback belongs to the login this browser started.</p>`,
        status: { backend: 'active', redis: 'active', user: 'dim', google: 'dim' },
        metrics: { redirects: 2 },
        notes: [
          { node: 'browser', text: '/auth/callback\n?code=4/0AeaY...\n&state=Qx9fT2...', side: 'right' },
          { node: 'backend', text: 'state == stored ✓', side: 'left', tone: 'ok' },
        ],
        flows: seq(
          { from: 'google', to: 'browser', kind: 'res', label: '302 code + state', dur: 1300 },
          { from: 'browser', to: 'backend', label: 'GET /auth/callback', dur: 1200 },
          { from: 'backend', to: 'redis', label: 'GET oauth:tmp_7f3a', dur: 900 },
          { from: 'redis', to: 'backend', kind: 'res', label: 'state, verifier', dur: 800 },
        ),
      },
      {
        title: 'Trade the code and the verifier for tokens',
        short: 'Code exchange',
        tag: 'Key idea',
        body: `<p>Server to server, the backend posts the <code>code</code>, our <code>client_secret</code> and the <code>code_verifier</code> to Google's token endpoint.</p>
               <p>Google hashes the verifier and checks it against the challenge from step 3. Only then does it return an <b>ID token</b>, an <b>access token</b> valid for 3599 s and a <b>refresh token</b>.</p>`,
        key: { label: 'Key idea', text: 'A code stolen from the URL is worthless: only the server holding the verifier can redeem it.' },
        status: { backend: 'active', google: 'active', user: 'dim', browser: 'dim', redis: 'dim' },
        metrics: { gcalls: 1, token: 3599 },
        notes: [{ node: 'google', text: 'SHA256(verifier)\n== challenge ✓', side: 'right', tone: 'ok' }],
        flows: seq(
          { from: 'backend', to: 'google', label: 'POST /token', dur: 1300 },
          { from: 'google', to: 'backend', kind: 'res', label: 'id + access + refresh', dur: 1300, wait: 400 },
        ),
      },
      {
        title: 'Check the ID token before trusting it',
        short: 'Validate',
        tag: 'Technique',
        body: `<p>The ID token is a signed JWT. The backend verifies its RS256 signature with Google's public keys (JWKS, cached as the response headers allow), then checks the claims.</p>
               <p><code>iss</code> must be Google, <code>aud</code> our <code>client_id</code>, and <code>exp</code> in the future. We key the account on <code>sub</code>, which never changes, not on the email.</p>`,
        key: { label: 'Rule of thumb', text: 'Decode is not verify. An unchecked JWT is just a claim anyone could write.' },
        status: { backend: 'active', user: 'dim', browser: 'dim', redis: 'dim', google: 'dim' },
        metrics: { gcalls: 2 },
        notes: [{ node: 'backend', text: '✓ RS256 signature\n✓ iss, aud = our app\n✓ exp not passed', side: 'left', tone: 'ok' }],
        flows: seq(
          { from: 'backend', to: 'google', label: 'GET /oauth2/v3/certs', dur: 1000 },
          { from: 'google', to: 'backend', kind: 'res', label: 'JWKS keys', dur: 1000 },
          { burst: 'backend', kind: 'res' },
        ),
      },
      {
        title: 'Create our own session in Redis',
        short: 'Session',
        tag: 'How it works',
        body: `<p>The backend stores the tokens and Ana's <code>sub</code> in Redis under a new session id, deletes the one-time <code>oauth:tmp_7f3a</code> entry, and redirects home with a cookie.</p>
               <p>The cookie is <code>HttpOnly</code> and <code>Secure</code>, and it holds only a random id. Scripts on the page cannot read it, and the Google tokens never reach the browser.</p>`,
        key: { label: 'Key idea', text: 'The browser holds a session id. The Google tokens stay on the server.' },
        status: { redis: 'active', user: 'ok', browser: 'ok', google: 'dim' },
        metrics: { redirects: 3 },
        notes: [
          { node: 'redis', text: 'sess:9c1e  sub=1103...\naccess, refresh tokens\nTTL 7 days', side: 'left' },
          { node: 'browser', text: 'Set-Cookie: sid=9c1e\nHttpOnly; Secure', side: 'right', tone: 'ok' },
        ],
        flows: seq(
          { from: 'backend', to: 'redis', label: 'SET sess:9c1e', dur: 1000 },
          { from: 'redis', to: 'backend', kind: 'res', label: 'OK', dur: 700 },
          { from: 'backend', to: 'browser', kind: 'res', label: '302 / + sid cookie', dur: 1300 },
        ),
      },
      {
        title: 'An attacker plants their own code',
        short: 'Login CSRF',
        tag: 'Failure',
        add: ['attacker'],
        body: `<p>An attacker runs the flow with <b>their own</b> Google account, stops before the callback, and hides the callback URL on <code>evil.example</code>. Ana visits the page and her browser loads it.</p>
               <p>If the backend skipped the state check, it would redeem the attacker's code and log Ana into the attacker's account. Anything she saves there, the attacker can read.</p>`,
        status: { attacker: 'error', backend: 'error', user: 'dim', redis: 'dim', google: 'dim' },
        notes: [
          { node: 'attacker', text: 'hidden <img> to\n/auth/callback?code=EVIL', tone: 'bad' },
          { node: 'backend', text: 'without a state check:\nAna = attacker account', side: 'left', tone: 'bad' },
        ],
        flows: seq(
          { from: 'attacker', to: 'browser', kind: 'error', label: 'hidden callback link', dur: 1300 },
          { from: 'browser', to: 'backend', kind: 'error', label: 'GET /callback?code=EVIL', dur: 1300 },
        ),
      },
      {
        title: 'The state check rejects the forged callback',
        short: 'Reject',
        tag: 'Fix',
        body: `<p>The forged URL carries the attacker's <code>state</code>. The backend looks up the value stored for Ana's browser, finds no match, and answers <code>400</code> without ever calling Google.</p>
               <p>PKCE would also fail this exchange, since Ana's verifier does not match the attacker's challenge. The state check stops it one round trip earlier.</p>`,
        key: { label: 'Key idea', text: 'The state binds the callback to the browser that started the login.' },
        status: { backend: 'ok', redis: 'active', attacker: 'dim', user: 'dim', google: 'dim' },
        metrics: { blocked: 1 },
        notes: [{ node: 'backend', text: 'state Zz1... != stored\n→ 400, no exchange', side: 'left', tone: 'ok' }],
        flows: seq(
          { from: 'browser', to: 'backend', kind: 'error', label: 'state=Zz1...', dur: 1100 },
          { from: 'backend', to: 'redis', label: 'GET stored state', dur: 900 },
          { from: 'redis', to: 'backend', kind: 'res', label: 'no match', dur: 800 },
          { from: 'backend', to: 'browser', kind: 'error', label: '400 state mismatch', dur: 1200 },
        ),
      },
      {
        title: 'An hour later, the access token expires',
        short: 'Token expired',
        tag: 'Failure',
        add: ['gapi'],
        remove: ['attacker'],
        body: `<p>Ana opens her dashboard, which shows her next meetings. The backend calls the Calendar API with the access token from Redis.</p>
               <p>That token was valid for 3599 s, and it is now 61 minutes later. Google answers <code>401 invalid_token</code>. Ana's session is still fine; only the Google token is stale.</p>`,
        status: { gapi: 'error', backend: 'active', user: 'dim', google: 'dim', redis: 'dim' },
        metrics: { token: 0 },
        notes: [{ node: 'gapi', text: 'ya29.a0... expired\n61 min after login', side: 'right', tone: 'bad' }],
        flows: seq(
          { from: 'browser', to: 'backend', label: 'GET /dashboard', dur: 1000 },
          { from: 'backend', to: 'gapi', label: 'GET /calendar/v3/events', dur: 1200 },
          { from: 'gapi', to: 'backend', kind: 'error', label: '401 invalid_token', dur: 1100 },
        ),
      },
      {
        title: 'Refresh the token, then retry once',
        short: 'Refresh',
        tag: 'Fix',
        body: `<p>The backend posts the refresh token to <code>/token</code> with <code>grant_type=refresh_token</code>, saves the new access token in Redis, and retries the call once.</p>
               <p>A per-session lock makes parallel requests share one refresh. If Google answers <code>invalid_grant</code> (Ana revoked access), we delete the session and send her to sign in again.</p>`,
        key: { label: 'Key idea', text: 'Access tokens are short-lived on purpose. The refresh token, kept on the server, renews them silently.' },
        status: { backend: 'active', google: 'active', gapi: 'ok', user: 'dim' },
        metrics: { gcalls: 3, token: 3599 },
        notes: [{ node: 'google', text: 'grant_type=\nrefresh_token', side: 'right' }],
        flows: seq(
          { from: 'backend', to: 'google', label: 'POST /token (refresh)', dur: 1200 },
          { from: 'google', to: 'backend', kind: 'res', label: 'new access_token', dur: 1100 },
          { from: 'backend', to: 'redis', label: 'SET sess:9c1e', dur: 800 },
          { from: 'backend', to: 'gapi', label: 'retry with new token', dur: 1100, wait: 300 },
          { from: 'gapi', to: 'backend', kind: 'res', label: '200 events', dur: 1000 },
          { from: 'backend', to: 'browser', kind: 'res', label: '200 dashboard', dur: 1000 },
        ),
      },
      {
        title: 'Who holds what, at the end',
        short: 'Recap',
        tag: 'Recap',
        body: `<p>Ana typed her password only on Google. The front channel carried just a <code>state</code>, a hash and a one-time code. The secrets, the verifier, the client secret and the tokens, moved server to server.</p>
               <p>State stops forged callbacks, PKCE makes stolen codes useless, ID token checks make the identity trustworthy, and the refresh token keeps API calls working.</p>`,
        key: { label: 'Take away', text: 'Check state, redeem with the verifier, verify the JWT, and keep every token on the server.' },
        status: { user: 'ok', browser: 'ok', backend: 'ok', redis: 'ok' },
        notes: [
          { node: 'browser', text: 'holds only sid=9c1e', side: 'right', tone: 'ok' },
          { node: 'redis', text: 'tokens live here', side: 'left' },
        ],
        flows: seq(
          { from: 'browser', to: 'backend', dur: 450 },
          { from: 'backend', to: 'redis', dur: 450, wait: 40 },
          { from: 'backend', to: 'browser', kind: 'res', dur: 450, wait: 40 },
          { from: 'browser', to: 'google', dur: 500, wait: 40 },
          { from: 'user', to: 'browser', dur: 400, wait: 40 },
          { from: 'google', to: 'browser', kind: 'res', dur: 500, wait: 40 },
          { from: 'browser', to: 'backend', dur: 450, wait: 40 },
          { from: 'backend', to: 'google', dur: 500, wait: 40 },
          { from: 'google', to: 'backend', kind: 'res', dur: 500, wait: 40 },
          { from: 'backend', to: 'redis', dur: 450, wait: 40 },
          { from: 'backend', to: 'browser', kind: 'res', dur: 450, wait: 40 },
          { from: 'backend', to: 'gapi', dur: 500, wait: 200 },
          { from: 'gapi', to: 'backend', kind: 'res', dur: 500 },
        ),
      },
    ],
  };
})();
