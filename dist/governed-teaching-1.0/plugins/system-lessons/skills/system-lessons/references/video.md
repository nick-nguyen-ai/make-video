# A narrated video of a lesson

Turns a finished lesson into an MP4 (1920x1080, 30 fps): the same isometric diagram, a voice
explaining each step, and every change on screen landing on the words that describe it. The video
uses the lesson's own `lesson.js`, `shapes.js` and `layout.js` (and, for a lesson in the kit look,
`kit.js` and `kit.css`), so it looks like the lesson and passes the same overlap audit.

The whole path runs offline: no cloud voice, no CDN, no font service, no package download at
render time. See "Offline" below.

Do this only for a lesson that already passes `verification.md`. A video cannot fix an unclear lesson.

## What you need on the machine

| Tool | For | Notes |
|---|---|---|
| Node.js 22.21+ (24 tested), Python 3.9+ | scripts | 22.21+ so the offline guard can route the CLI's own requests |
| FFmpeg + ffprobe on PATH | joining voice clips, measuring sound, encoding | on Windows a winget install may not be on PATH in the current shell; add its `bin` folder |
| HyperFrames CLI, installed | check, snapshots, render, `tts` | install once from your package mirror: `npm install -g hyperframes@<version>` (0.9.80 or newer; 0.9.106 tested). A copy in the npx cache is found too. Always run it as `node scripts/hf.mjs <command>`, never through npx or the plugin launcher: both ask the npm registry. |
| chrome-headless-shell | frame capture | the CLI's own browser in `~/.cache/hyperframes/chrome`, put there when the machine is set up, or any Chrome named by `HYPERFRAMES_BROWSER_PATH`. With neither, `hf.mjs` stops instead of letting the CLI download one. |
| A local voice | narration | default: Kokoro (`pip install kokoro-onnx soundfile`; the model and voices live in `~/.cache/hyperframes/tts`, put there once when the machine is set up). Or `command` (any local TTS), `recorded`, or `silent`. Nothing is sent to a cloud service. |
| Sound effects (optional) | pop, error, ping, whoosh | `new_video.py` copies them from the HyperFrames `media-use` skill when it is installed. Without them the film has voice only, and the build says so. |

## Offline

A render needs nothing but the files in the video folder and the tools above. Four things used to
reach the network; each is now shut:

| What | Was | Now |
|---|---|---|
| GSAP (the animation library) | a `<script>` from a CDN | `assets/vendor/gsap.min.js`, copied from the copy bundled in the HyperFrames CLI (GSAP's own licence, in its header) |
| Fonts | the renderer downloaded JetBrains Mono from Google Fonts because `Consolas` was in a font stack: it swaps system names (Consolas, Arial, Segoe UI, system-ui, ...) for look-alikes it fetches | every font ships in `assets/fonts` with its licence (IBM Plex Mono for the paper look; Instrument Sans and JetBrains Mono, OFL, for the kit look), and every stack is one shipped family plus a generic: `"Instrument Sans", sans-serif` |
| The CLI itself | `npx hyperframes@>=0.9.80` asks the npm registry on every run | `scripts/hf.mjs` runs the installed CLI with node |
| The CLI's side traffic | update check, skills sync, auto install, telemetry | turned off by `hf.mjs` (`HYPERFRAMES_NO_UPDATE_CHECK`, `HYPERFRAMES_SKIP_SKILLS`, `HYPERFRAMES_NO_AUTO_INSTALL`, `HYPERFRAMES_NO_OPTIONAL_INSTALL`, `HYPERFRAMES_NO_TELEMETRY`, `DO_NOT_TRACK`) |

Three checks keep it that way:

- `scripts/check_offline.mjs` fails when any file in the project points at an http(s) address.
  `new_video.py`, `build.mjs` and `hf.mjs` all run it. The only http(s) text it allows is listed
  in that file: XML namespace names, a licence comment at the top of a file, this machine
  (loopback), and the link inside a GSAP warning message.
- `hf.mjs` names the browser, so the CLI never downloads one.
- `hf.mjs` routes every web request the CLI, its tools (Python, ffmpeg) or the page in the browser
  could make through a guard on 127.0.0.1 that refuses it and writes it to `offline.log`
  (`NODE_USE_ENV_PROXY` with `HTTPS_PROXY` for the CLI; `PRODUCER_RESTRICT_PAGE_NETWORK` with
  `HYPERFRAMES_CAPTURE_PROXY` for the page). A run in which anything tried is a failed run, even
  when the video came out. `offline.log` ends each run with `0 network request(s)`.

The guard is a tripwire and a record, not a firewall: it sees what honours a proxy setting. On a
machine that must never reach the network, block it at the machine as well. Rules for anyone
changing the template:

- No URL in the template: no CDN link, no font service `<link>`, no remote image. Ship the file
  and use a relative path.
- No system font name in a font stack, not even as a fallback: only a shipped family and
  `monospace`, `sans-serif` or `serif`.
- Never run the CLI through `npx` or `plugin-cli.mjs`. Never set `HYPERFRAMES_CACHE_DIR` (it moves
  the browser cache too, so the CLI would download a browser).
- The CLI, its browser and the Kokoro model are put on the machine once, when it is set up, from
  your mirrors. After that nothing is fetched.

## The kit look

A lesson with `theme: 'kit'` becomes a video in the kit look, like its page: the kit's white, grey
and yellow drawings with black outlines on a dotted canvas, Instrument Sans for every word, grey
lines that turn black while traffic runs on them, black requests and yellow answers, dark notes
with white text, and the key idea in the page's callout box (white, black line, yellow shadow).

- The art is the engine's, never a copy: `new_video.py` copies the lesson's `engine/kit.js` (the
  drawings) and `kit.css` (the kit's tokens, drawing styles and fonts), both generated by
  `import_kit.py`, into `assets/lesson/`. `build.mjs` links `kit.css`, loads `kit.js` between
  `shapes.js` and `layout.js`, and sets `<html data-art="kit">`, where the kit's tokens live.
- `kit.css` also dresses the engine's own parts (names, notes, lines, packets, the borrowed tray)
  in the kit's tokens, the same rules the lesson page uses: colours, widths and weights only, under
  `html:root[data-art="kit"]`, which outranks the composition's paper-look rules. It has no CSS
  transitions: the film moves everything. `compositions/diagram.html` keeps only what is the
  film's: the text sizes, the one font family it ships, a still drawing, the canvas dots and the
  titles. The renderer scopes a composition's styles to it, so those rules key on
  `data-art="kit"` on the composition's `#root`, which `film.js` sets.
- Links are drawn by the engine's `drawLink` (shapes.js), as on the page: a dependency's ticks and
  open head, a copy's chevrons; a dependency turns red with the kit's cross while the part it
  needs is in error.
- Counts on kit lanes and trays are drawn as on the page, by the engine's own code (`kitCount`,
  `kitArtClass`, `layout.nameTag` and `nameTag`): slots that fill or empty one after another when
  the step's status lands, or the number in a black chip in the name tag above eight.
- A node a step `remove`s fades out at the start of that step (its links with it), and lands again
  if a later step adds it back. A failure or a `burst` shows as the engine's ring on the floor
  round the part (`burstRing`), under every part, never over one.
- The film is drawn in the kit's light colours; the page follows the viewer's theme.
- `film.js` puts a part's state (active, done, failed, dimmed) on its kit drawing, uses the kit's
  own tick and cross, the kit's line kinds (arrows, a stream's channel, a blocked route's bar), and
  measures text in the sans face for the overlap audit.
- A lesson in any other look keeps the paper look. Run `new_video.py <lesson> <video> --refresh`
  after the lesson or the kit changes.

## Workflow

### 1. Scaffold

```bash
python <skill>/scripts/new_video.py <lesson-dir> <video-dir>                 # placeholders that already run
python <skill>/scripts/new_video.py <lesson-dir> <video-dir> --example github-actions   # a finished pair to study
python <skill>/scripts/new_video.py <lesson-dir> <video-dir> --refresh       # later: pull in lesson or engine changes
```

You then own two files in `<video-dir>`: `narration.json` and `assets/beats.js`. Everything else is
the renderer; do not edit it per video. The script ends with the offline check and refuses a
project that points at any http(s) address.

### 2. Write the narration (`narration.json`)

```json
{ "engine": "kokoro", "voice": "af_heart", "speed": 0.92, "gap": 0.3, "loudness": -17.5,
  "say": { "npm ci": "N P M C I" },
  "scenes": [
    ["You fixed a bug in the shopping cart, and ran git push.", "Now someone has to test it, build it, and ship it.", "Every single time."],
    ["To GitHub, your push is an event.", "..."]
  ] }
```

- **One scene per lesson step**, in order. The counts must match.
- **Each phrase is a cue point**: the picture can change when a phrase starts or ends. Split a
  sentence where something should happen on screen ("Check out the code." / "Set up Node." / ...).
- About **19 words a scene**, 26 at most. A beginner needs the pace: do not pack more in.
- Say what the picture does not: never read the step title or the notes aloud word for word.
- Write numbers the way they are spoken ("forty-two hundred dollars"). Put words the voice
  mispronounces in `say` (audio only; the cue text stays as written).
- `engine`: `kokoro` (default), `command` (any local TTS through a command template),
  `recorded` (a person's recordings, one file per phrase), or `silent` (no voice: phrases timed at
  0.4 s a word, to build, check and render the picture before a voice exists). See the header of
  `scripts/make_voice.py`.

### 3. Generate the voice

```bash
python scripts/make_voice.py          # every scene; writes assets/voice/sNN.wav and timing.js
python scripts/make_voice.py s06      # after editing only scene 6
```

Phrases are cached, so changing one sentence re-generates one clip. Each scene is levelled to the
same loudness with a peak limit.

### 4. Choreograph (`assets/beats.js`)

One entry per lesson step. An empty `{}` uses the defaults (new nodes land on the first phrase,
packets start 0.3 s into it, notes on the second phrase, the key idea on the last). Start there,
look at the frames, then move things onto the words that name them.

A **time** is one of:

- `{ cue, d, edge }` - phrase number `cue` of the scene (0-based), shifted `d` seconds, at the
  phrase's `start` (default), `end`, `mid`, or `frac` with `f` (0-1). `cue: -1` is the scene start.
- `{ flow, d, edge }` - packet number `flow` of this step leaving (`start`) or arriving (`end`),
  so a change lands exactly when the packet that causes it does (a badge when the result arrives).

| Field | Meaning |
|---|---|
| `enter: { nodeId: time \| 'start' }` | when a node the step adds lands. `'start'` = already there at 0 s (use for step 1: frame 0 is the thumbnail) |
| `status: time`, `statusBase: {}` | when the lesson's status map applies; `statusBase` replaces the map |
| `also: [{ ...time, status: {} }]` | later status changes in the step (green check on arrival, a node dimming) |
| `notes: [{ at, lines: [time], until, override }]` | per note, lesson notes first, then `addNotes`. `lines` reveals a multi-line note line by line |
| `addNotes: [note]` | notes only the video has. Notes that replace each other over time share a `slot` (one spot) |
| `flows: [{ from: index, at: time }]` | packet groups: packet `from` onward starts at `at`, keeping the lesson's spacing |
| `dur: { index: seconds }`, `labelOff: [index]`, `noLabels` | packet travel time; drop label pills |
| `key: time`, `keyText: '...'` | when the key line appears; a shorter wording than the lesson's (6-9 words) |
| `shots: [{ at, focus: [nodeId], notes }]` | camera moves inside the step: frame these nodes from `at`. The first is the step's framing. `notes: false` frames the nodes without their notes |
| `camera: 'full'`, `focus: [nodeId]` | frame every node; or add nodes to the default framing |
| `lead`, `tail` | seconds of picture before / after this scene's narration (give a late key line time to be read) |
| `sfx: [{ file, at, volume }]` | extra sounds. A pop on every landing node and an error tone on a failure are automatic |

**A step with beats** (lesson.js `beats`, "Beats" in `lesson-format.md`) is timed by them, as on
the page with the voice on: a part a beat reveals lands when its sentence starts (with its links and
notes), a held note appears then, a held status (focus, state) lands then, and a sent packet leaves
then. The rest of the step is there when the scene starts. `schedule.js` reads what a beat holds
with the engine's own `Lessons.beatHold`, so page and film cannot drift. Two rules, checked by
`build.mjs`: the scene's phrases are the card's body sentences, word for word, one phrase each (body
sentence n is cue n - 1); and the step's `beats.js` entry sets no `enter`, `status`, `statusBase`,
`also`, `flows` or note `at` (camera fields, `tail`, `addNotes` and `sfx` are fine).

Guidelines that make it read well:

- **Reveal on the word.** A node lands when the voice names it; a note appears with the phrase it
  illustrates; a result badge appears when its packet arrives (`{ flow: N, edge: 'end' }`).
- **Keep the camera close.** By default it frames only the nodes the step is about. When a step
  spans the diagram, add `shots` that follow the action (the failure, then the red X travelling
  back) instead of one wide frame with small text.
- **Give text time.** A line needs about 0.5 s + 0.3 s a word on screen. Shorten the key line with
  `keyText`, show it earlier, or add `tail`.
- Nothing should sit still for more than 3 seconds unless the stillness is the point.

### 5. Build, check, look

```bash
node scripts/build.mjs        # writes index.html; its last line must say "no overlaps"
```

`build.mjs` runs the lesson engine's overlap audit on every scene at the video's text size and
refuses to write `index.html` while any text overlaps a node, another text, a link or a packet's
path. Fix overlaps in the lesson (more space, shorter text) or in `beats.js`, never with
`--allow-overlaps`.

`node scripts/build.mjs --times` also prints every cue, packet, note and shot in film seconds: use
it to see what a `cue` or `flow` time resolves to, and to pick the seconds for snapshots.

It also refuses to write `index.html` while the project points at any http(s) address.

Then, from the video folder, through the offline launcher (the installed CLI, never npx):

```bash
node scripts/hf.mjs where                                   # the CLI and the browser it will use
node scripts/hf.mjs check --json > check.json 2> check.err  # lint, runtime, layout, motion, contrast, craft, audio (long: read the file)
node scripts/hf.mjs snapshot --no-end --at 0,9.5,18         # full frames + contact sheets in .hyperframes/artifacts/snapshots/<id>/
```

Contact sheets are for a first pass only (9 frames a sheet, about 600 px each): judge text on the
full-size frames.

Take one frame near the end of every scene and one mid-scene, **look at every one**, and go through
the video section of `verification.md`. `check` warns about lines shown too briefly
(`line_unread`) and stretches where nothing changes (`dead_stretch`): fix both in `beats.js`
(reveal a note line by line, move a change onto a later phrase, shorten the key line).

`text_below_floor` (text under 28 px) is the one warning you may keep, and only for these: node names
and labels in a deliberately wide shot, such as the recap. Bring it down first by adding `shots` so
the camera stays close; what remains goes in the hand-off note with the smallest size. The files
that warning points to (`look.md`, `motion.md`) belong to HyperFrames, not to this skill.

### How the camera frames a shot

A shot frames its `focus` nodes, the notes on those nodes, and the label of a packet only when both
ends of that packet are in focus, fitted into the area below the title (up to 2.9x zoom). The world
fades out under the title band and at the left and right edges. So:

- **Text of the step must never be cut.** `build.mjs` warns `... is cut by the frame edge` when a
  note or label is on screen during a shot but only partly inside it. Add its node to that shot's
  `focus`, or time it (or the shot) so it shows in a shot that holds it.
- **Nodes outside the focus may be cut or faded by the frame**: they are context. If a cut node
  distracts (a name sliced in half next to the action), add it to the focus or dim it.
- A change anchored to a packet can land just as a shot leaves. After moving a shot, check
  `--times`: text needs about 0.5 s + 0.3 s a word on screen before the camera moves on.

### 6. Render and measure

```bash
node scripts/hf.mjs render -o renders/<name>.mp4 --quality delivery > render.log 2>&1
ffmpeg -hide_banner -i renders/<name>.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|Peak):"
ffmpeg -v error -y -ss 37.5 -i renders/<name>.mp4 -frames:v 1 frame-37.png      # a frame from the file itself
```

`offline.log` must end the run with `0 network request(s)`, and `render.log` must not say
`Fetched ... from Google Fonts`; otherwise the render was not offline (see "Offline").

Aim for about -16 to -14 LUFS integrated and a true peak under -1 dB (change `loudness` in
`narration.json` and re-run `make_voice.py` to move it). Pull a few frames from the MP4 itself and
compare them with the snapshots. Nobody has checked that the voice says the script: say in the
hand-off that the sound was measured, not heard, and ask the person to listen once before sharing.

## Common mistakes

- Narration and lesson step counts differ: the build stops with the three counts.
- Everything in a scene appears at once: nothing is tied to a phrase. Use `cue` and `flow` times.
- A status badge that appears before its packet arrives: anchor it with `{ flow: N, edge: 'end' }`.
- A wide frame with tiny text: add `shots`.
- A URL or a system font name in the template (a CDN, a font service, `Consolas` as a fallback):
  the build and `hf.mjs` stop. Ship the file; use a shipped family plus a generic.
- Running the CLI through npx or `plugin-cli.mjs`: it asks the npm registry. Use `node scripts/hf.mjs`.
- Editing `assets/film.js` for one video: change `beats.js`; if the renderer lacks something, change
  the skill's `video/template/` and run `new_video.py ... --refresh`.
