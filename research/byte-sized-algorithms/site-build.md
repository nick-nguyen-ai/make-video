# byte-sized-algorithms.vercel.app - how the course is built

Read-only study of the public site (brand name in the page: "Algo Lab"), done on 2026-11-28 with headless Chrome.
Purpose: copy structure and technique only. No lesson text, pseudocode or assets are reproduced here; examples use placeholder values.

Evidence labels used on every claim:

- **[code]** = seen in the shipped JavaScript/CSS/HTML text
- **[page]** = seen in the running page (DOM, localStorage, screenshot, resource list)
- **[inferred]** = my conclusion, not directly shown

Files that were read (shipped bundle, hashed names will change on their next deploy):

| File | Size | Role |
|---|---|---|
| `/` (index.html) | 3 KB | shell, meta tags, inline theme script |
| `assets/index-BKyL8mWK.js` | 50 KB | course map, i18n, shell, search, progress, router, iso math |
| `assets/scene-BZ2kI7q5.js` | 41 KB | scene engine, shared SVG parts, 3 standard cards, 3 scene kits |
| `assets/scene-CIc0CAPu.js` | 5 KB | graph scene kit |
| `assets/basics-D71IzsaR.js` | 159 KB | lesson batch 1 (27 lessons) |
| `assets/structures-Cs3hQIWB.js` | 113 KB | lesson batch 2 (32 lessons) |
| `assets/techniques-x3qS0Y78.js` | 103 KB | lesson batch 3 (27 lessons) |
| `assets/index-Y6bcg-HW.css` | 55 KB | all styling, both themes |

Total for the whole course in English: about 470 KB of JS uncompressed (about 170 KB transferred), one CSS file, two self-hosted fonts. [page]

---

## 1. Full course map

86 lessons, 14 sections ("chapters" in their code), 529 steps in total. The lesson order and titles come from one static object in the main bundle [code]; the step counts come from the search dialog, which prints "N steps" per lesson and "86 lessons - 529 steps" in its footer [page]. Slugs are the hash routes: `#/<slug>/<step number, 1-based>`.

Lessons load in three batches (see section 3). The batch column shows which chunk holds each section [code].

| # | Section | Batch | Slug | Title | Steps |
|---|---|---|---|---|---|
| 1 | 01 Foundations | basics | big-o | Big-O Notation | 7 |
| 2 | 01 Foundations | basics | memory | Memory & Pointers | 7 |
| 3 | 01 Foundations | basics | recursion | Recursion | 7 |
| 4 | 01 Foundations | basics | divide-and-conquer | Divide & Conquer | 7 |
| 5 | 02 Arrays & Strings | basics | arrays | Arrays | 6 |
| 6 | 02 Arrays & Strings | basics | dynamic-arrays | Dynamic Arrays | 7 |
| 7 | 02 Arrays & Strings | basics | two-pointers | Two Pointers | 6 |
| 8 | 02 Arrays & Strings | basics | sliding-window | Sliding Window | 6 |
| 9 | 02 Arrays & Strings | basics | prefix-sums | Prefix Sums | 6 |
| 10 | 02 Arrays & Strings | basics | maximum-subarray | Maximum Subarray | 6 |
| 11 | 02 Arrays & Strings | basics | merge-intervals | Merge Intervals | 6 |
| 12 | 02 Arrays & Strings | basics | pattern-matching | Pattern Matching | 6 |
| 13 | 02 Arrays & Strings | basics | kmp | KMP Search | 6 |
| 14 | 02 Arrays & Strings | basics | matrices | 2D Arrays | 5 |
| 15 | 03 Linked Lists | basics | linked-lists | Singly Linked Lists | 7 |
| 16 | 03 Linked Lists | basics | doubly-linked-lists | Doubly Linked Lists | 6 |
| 17 | 03 Linked Lists | basics | fast-slow | Fast & Slow Pointers | 7 |
| 18 | 03 Linked Lists | basics | reversing-a-list | Reversing a List | 8 |
| 19 | 03 Linked Lists | basics | merge-sorted-lists | Merging Sorted Lists | 6 |
| 20 | 03 Linked Lists | basics | lru-cache | LRU Cache | 6 |
| 21 | 04 Stacks & Queues | basics | stacks | Stacks | 6 |
| 22 | 04 Stacks & Queues | basics | balanced-brackets | Balanced Brackets | 6 |
| 23 | 04 Stacks & Queues | basics | queues | Queues | 6 |
| 24 | 04 Stacks & Queues | basics | circular-buffer | Circular Buffer | 6 |
| 25 | 04 Stacks & Queues | basics | deques | Deques | 8 |
| 26 | 04 Stacks & Queues | basics | monotonic-stack | Monotonic Stack | 8 |
| 27 | 04 Stacks & Queues | basics | monotonic-queue | Monotonic Queue | 6 |
| 28 | 05 Hashing | structures | hash-tables | Hash Tables | 6 |
| 29 | 05 Hashing | structures | collision-handling | Collision Handling | 6 |
| 30 | 05 Hashing | structures | resizing | Resizing & Rehashing | 5 |
| 31 | 05 Hashing | structures | sets-and-maps | Sets & Maps | 6 |
| 32 | 05 Hashing | structures | bloom-filters | Bloom Filters | 6 |
| 33 | 06 Trees | structures | binary-trees | Binary Trees | 6 |
| 34 | 06 Trees | structures | tree-traversals | Tree Traversals | 5 |
| 35 | 06 Trees | structures | lowest-common-ancestor | Lowest Common Ancestor | 6 |
| 36 | 06 Trees | structures | binary-search-trees | Binary Search Trees | 6 |
| 37 | 06 Trees | structures | bst-deletion | BST Deletion | 6 |
| 38 | 06 Trees | structures | balanced-trees | Balanced Trees | 6 |
| 39 | 06 Trees | structures | tries | Tries | 6 |
| 40 | 06 Trees | structures | segment-trees | Segment Trees | 6 |
| 41 | 07 Heaps | structures | binary-heaps | Binary Heaps | 6 |
| 42 | 07 Heaps | structures | building-a-heap | Building a Heap | 6 |
| 43 | 07 Heaps | structures | priority-queues | Priority Queues | 6 |
| 44 | 07 Heaps | structures | top-k | Top-K Problems | 6 |
| 45 | 07 Heaps | structures | median-of-a-stream | Median of a Stream | 6 |
| 46 | 07 Heaps | structures | heap-sort | Heap Sort | 6 |
| 47 | 08 Graphs | structures | graph-representation | Graph Representation | 6 |
| 48 | 08 Graphs | structures | breadth-first-search | Breadth-First Search | 5 |
| 49 | 08 Graphs | structures | depth-first-search | Depth-First Search | 6 |
| 50 | 08 Graphs | structures | connected-components | Connected Components | 5 |
| 51 | 08 Graphs | structures | cycle-detection | Cycle Detection | 5 |
| 52 | 08 Graphs | structures | topological-sort | Topological Sort | 6 |
| 53 | 08 Graphs | structures | strongly-connected-components | Strongly Connected Components | 7 |
| 54 | 08 Graphs | structures | shortest-paths | Shortest Paths | 6 |
| 55 | 08 Graphs | structures | bellman-ford | Bellman-Ford | 6 |
| 56 | 08 Graphs | structures | floyd-warshall | Floyd-Warshall | 6 |
| 57 | 08 Graphs | structures | union-find | Union-Find | 6 |
| 58 | 08 Graphs | structures | minimum-spanning-trees | Minimum Spanning Trees | 5 |
| 59 | 08 Graphs | structures | prims-algorithm | Prim's Algorithm | 6 |
| 60 | 09 Sorting & Searching | techniques | binary-search | Binary Search | 7 |
| 61 | 09 Sorting & Searching | techniques | binary-search-on-answer | Binary Search on the Answer | 6 |
| 62 | 09 Sorting & Searching | techniques | simple-sorts | Simple Sorts | 8 |
| 63 | 09 Sorting & Searching | techniques | merge-sort | Merge Sort | 6 |
| 64 | 09 Sorting & Searching | techniques | quick-sort | Quick Sort | 6 |
| 65 | 09 Sorting & Searching | techniques | quickselect | Quickselect | 6 |
| 66 | 09 Sorting & Searching | techniques | counting-radix-sort | Counting & Radix Sort | 8 |
| 67 | 09 Sorting & Searching | techniques | stability-and-limits | Stability & the Sorting Limit | 7 |
| 68 | 10 Greedy Algorithms | techniques | interval-scheduling | Interval Scheduling | 6 |
| 69 | 10 Greedy Algorithms | techniques | huffman-coding | Huffman Coding | 6 |
| 70 | 10 Greedy Algorithms | techniques | when-greedy-fails | When Greedy Fails | 6 |
| 71 | 11 Backtracking | techniques | subsets | Subsets | 5 |
| 72 | 11 Backtracking | techniques | permutations | Permutations | 7 |
| 73 | 11 Backtracking | techniques | n-queens | N-Queens | 6 |
| 74 | 11 Backtracking | techniques | maze | Solving a Maze | 6 |
| 75 | 12 Dynamic Programming | techniques | memoization | Memoization | 6 |
| 76 | 12 Dynamic Programming | techniques | tabulation | Tabulation | 6 |
| 77 | 12 Dynamic Programming | techniques | grid-paths | Grid Paths | 6 |
| 78 | 12 Dynamic Programming | techniques | knapsack | Knapsack | 6 |
| 79 | 12 Dynamic Programming | techniques | coin-change | Coin Change | 6 |
| 80 | 12 Dynamic Programming | techniques | longest-increasing-subsequence | Longest Increasing Subsequence | 6 |
| 81 | 12 Dynamic Programming | techniques | sequences | Sequences | 6 |
| 82 | 12 Dynamic Programming | techniques | edit-distance | Edit Distance | 5 |
| 83 | 13 Bit Manipulation | techniques | bits-and-masks | Bits & Masks | 6 |
| 84 | 13 Bit Manipulation | techniques | bit-tricks | Bit Tricks | 7 |
| 85 | 13 Bit Manipulation | techniques | bitsets | Bitsets | 6 |
| 86 | 14 Hard Problems | techniques | p-vs-np | P vs NP | 6 |

Section sizes: 4, 10, 6, 7, 5, 8, 6, 13, 8, 3, 4, 8, 3, 1. Steps per lesson range from 5 to 8 (most are 6). [page]

The earlier `links.txt` capture was partial (cut off after n-queens); the table above is the complete list.

How the map is declared [code]: one object `{ chapters: [{ title, lessons: [{ title, id }] }] }` built with a tiny helper `lesson(title, id = null)`. A lesson with `id: null` is rendered in the sidebar as a disabled "Coming soon" item, so the map can list lessons before they are written. Lesson count, flat ordered id list, "title by id" and "chapter/lesson index by id" are all derived from this one object.

---

## 2. How lessons are defined

**Verdict: hybrid, mostly data.** Each lesson is a plain JS object (data) whose step list is fully declarative. The diagram is produced by a scene-builder function that the lesson names in one field; that function is code, but most lessons reuse a shared "scene kit" and only pass a config object. [code]

### 2.1 Lesson object fields [code]

| Field | Type | Meaning |
|---|---|---|
| `id` | string | slug, must match the course map |
| `title` | string | lesson title (also in the course map) |
| `createScene` | `(stageElement) => { show(state, {animate, intro}), destroy() }` | builds the SVG scene; usually `el => kit(el, configObject)` |
| `cards` | array of card factories | right-rail panels, in order. Each factory is called with the lesson controller and returns `{ el, update(stepIndex), destroy? }` |
| `steps` | array of step objects | the walkthrough |

### 2.2 Step object fields [code]

| Field | Required | Meaning |
|---|---|---|
| `label` | yes | short name: shown in the step rail, in the "Next: ..." button, in search |
| `title` | no | card heading; falls back to `label` |
| `kind` | no (set on almost all) | one-word chip in the card header (a category of step) |
| `body` | yes | array of paragraph strings; limited inline HTML (`<strong>`, `<em>`) |
| `note` | no (about 1 step in 3) | callout `{ title, text, icon? }`; icon is a named icon (default a light bulb; also seen: bolt, alert) |
| `state` | yes | declarative scene state for this step, passed to `scene.show()`. Shape depends on the scene kit |
| `facts` | on almost all | data for the facts table card: `{ rows: [...], note }` |
| `lines` | on most | array of 1-based pseudocode line numbers to highlight |
| extra per-card keys | rare | a custom card reads its own key from the step (seen: `memory`, `search`) |

`facts.rows[]` item fields: `label`, `detail` (small grey text), `value` (number or string, shown as a chip), `active` (highlight row), and the optional variants `chips: [{ text, tone }]` (several chips instead of one value) and `meter` (0..1 progress bar). The card itself adds an "is-changed" flash when a row's value differs from the previous step. [code]

Lessons usually build `facts` with a small local helper function, so each step is one call such as `facts(8, "lin")` instead of a repeated literal. [code]

### 2.3 Shape example (structure only, placeholder values)

```js
// pseudocode is one template string; indentation defines nesting
const code = `
name(args):
    keyword: some line
    another line        // comment
`;

const lesson = {
  id: "my-slug",
  title: "My Lesson",
  createScene: (el) => rowKit(el, { values: { a: 5, b: 2, c: 9 }, cells: 3, markers: ["i", "j"] }),
  cards: [stepCard, codeCard(code), factsCard("Table heading")],
  steps: [
    {
      label: "Short step name",
      kind: "Concept",
      body: ["First paragraph with <strong>one term</strong>.", "Second paragraph."],
      note: { title: "Notice", text: "One-sentence aside.", icon: "bolt" },
      state: { row: ["a", "b", "c"], lit: ["a"], marks: { i: 0 }, say: { over: 0, text: "bubble" } },
      facts: { rows: [{ label: "X", detail: "unit", value: 1, active: true }], note: "Footnote." },
      lines: [1, 2],
    },
    // ... 5 to 8 steps
  ],
};
```

### 2.4 Scene kits versus per-lesson scene code [code]

A scene kit is a function `(element, config) => { show, destroy }`. Internally it creates every actor once (all blocks, edges, tags, a "runner" dot, a "say" bubble), and its `show(state, { intro })` turns the step's declarative state into per-actor animation targets by diffing against what is currently visible. Lesson authors never write tweens.

| Scene kit | Lives in | Config (per lesson) | State keys per step (examples) | Lessons using it |
|---|---|---|---|---|
| Row / sort kit | shared scene chunk | `values, cells, face, behind, markers` | `row, piles, held, script, bands, marks, lit, found, dim, say, key, after` | 18 |
| Tree kit | shared scene chunk | `labels, spread, room, waiting, headroom` | `tree, lit, found, dim, ends, marks, levels, walk, notes, ghost, tour, say` | 19 |
| Table kit (DP grids) | shared scene chunk | `rows, cols, across, down` | `values, lit, found, dim, say` | 13 |
| Graph kit | second scene chunk | `nodes {id: {at, label}}, edges [[a, b, weight]], directed` | `nodes, edges, lit, found, dim, marks, hot, cold, weights, tour, say` | 13 |
| Batch-local builders | inside a lesson batch | varies | varies | 23 lessons over 16 builders |

So 63 of 86 lessons are "kit + config + steps" (pure data), and 23 use a scene builder written for one lesson or a small family (for example the big-o lesson, the memory/pointer lesson, linked lists with 4 lessons sharing one builder). All 16 batch-local builders sit in the first batch except two. [code, counted from `createScene` call sites]

Recurring state vocabulary across kits: `lit` (active), `found` (success), `dim` (greyed out), `marks` (small labels on items), `say` (a speech-bubble tag at an item), `tour`/`walk` (a dot that travels a path and marks items in order), `script` (an ordered list of micro-moves inside one step: swap, hop, shift, lift, look, note, mark). [code]

### 2.5 Cards [code]

Three standard card factories, used by 78+ lessons in the fixed order step card, code card, facts card:

1. **Step card** - renders every step as a page (`title`, `body`, `note`), a "Step N / total" header with the `kind` chip, and Back / Next buttons. Pages slide left or right on change. Next button text is "Next: <next step label>", then "Next lesson: <title>" on the last step (or "Try another: ..." when the course wraps round).
2. **Code card** (`codeCard(source)`) - splits the template string into lines `{ indent, text }`, numbers them, highlights keywords by regex (if, else, while, for each, for, repeat, until, return, error), arrows and `//` comments, marks lines listed in `step.lines` as focused and scrolls them into view.
3. **Facts card** (`factsCard(heading)`) - a definition list driven by `step.facts`.

Five custom cards exist for single lessons (CSS classes `memory`, `cost-card`, `order-card`, `scale-card`, `search-card`). They are display-only panels that read an extra key from the step. [code]

### 2.6 Translations [code]

Lessons are authored in English only. The English string itself is the lookup key. For each language there are four lazy JSON chunks: `ui`, `basics`, `structures`, `techniques` (one per lesson batch), holding `{ sourceString: translation }`, with a per-lesson scope taking priority over a shared scope. A generic walker translates a lesson's steps by key name: an allowlist of translatable keys (`label, title, kind, body, text, note, notes, detail, value, say, says, answer, values, marks, chips`) and a blocklist of structural keys (`at, over, start, icon, tone, meter, active, step`). Placeholders use `{name}` substitution. 21 languages are declared, two right-to-left; a language without a `ui` file shows a "Soon" badge.

---

## 3. Framework and build

| Topic | Finding | Evidence |
|---|---|---|
| UI framework | None. Vanilla JS: template-literal HTML strings assigned with `innerHTML`, event delegation on containers, small module-level state | [code] |
| Bundler | Vite (`__vite__mapDeps`, modulepreload polyfill, `vite:preloadError`, hashed files under `/assets/`) | [code] |
| Hosting | Vercel static hosting | [page] (domain) / [inferred] |
| Routing | Hand-written hash router: `hashchange` listener splits `location.hash` on `/` into slug and step. Stepping uses `history.replaceState` so Back does not walk through steps. Unknown or empty slug opens the first lesson (there is no landing page) | [code], [page] |
| Code splitting | Main bundle + shared scene chunk + 3 lesson batches (4 + 4 + 6 sections). Opening a lesson loads only its batch (plus that batch's translation file); afterwards all batches are preloaded on idle (skipped under Save-Data) so search covers everything | [code], [page] |
| Scene drawing | Inline **SVG**, 2D. Isometric look is computed in JS, not CSS 3D: `project(x, y, z) = [ox + (x - y) * cos(25deg), oy + (x + y) * sin(25deg) - z]`. Helpers return SVG path strings for a "plate" (flat rounded rectangle) and a "prism" (top, left, right faces, base, edges, face centres). Text is placed on faces with a `matrix(...)` skew transform. No canvas drawing, no WebGL, no CSS `transform-style: preserve-3d` | [code], [page] (0 canvas elements; scene is one `<svg class="scene">` with about 85 `<g data-actor>` groups) |
| Striped faces | SVG `<pattern>` fills (rotated rectangles) in several densities, plus a blur `<filter>` for soft ground shadows | [code] |
| Floor grid | A second SVG under the scene with a diamond `<pattern>`, sharing the scene's viewBox | [code] |
| Animation library | None. Own tween engine on `requestAnimationFrame` | [code] |
| Fonts | Inter (variable) and JetBrains Mono, self-hosted woff2 | [page] |
| CSS | One hand-written stylesheet with CSS custom properties, container queries (`@container lesson`), 7 width breakpoints, 15 keyframe animations for the shell | [code] |

### Scene engine details worth copying [code]

- `createStage(element, { view, origin, floor, defs, label, room, bare })` returns `{ iso, add, set, spot, flow, get, has, destroy }`.
- `add(id, { markup, className, props, depth, pivot, draw, shape, tracks, rides, setText, update })` registers an actor: one `<g>` whose position comes from logical props `x, y, z` (plus `o` opacity, `s` scale, `g` ground height for the shadow).
- `set(targets, { animate })` takes a map `actorId -> target` or `actorId -> [target, target, ...]` (a queue). A target mixes destination props with tween options: `delay, dur, ease, arc, path, land, bob, enter, from, fx, cls, text, depth, data`. Any actor not mentioned fades out. That one rule is what makes steps declarative and lets the learner jump to any step in any order.
- Easings: `linear, in, out, inOut, back, drop`. Effects: `squash` on landing, `shake`, `hop`, an idle `bob`, arcs and multi-point paths for moves.
- Draw order is by a numeric `depth` per actor; the engine reorders DOM children when depths change.
- **Auto camera**: after each step the engine measures the bounding box of visible actors and animates the SVG `viewBox` to fit, with margins; label tags are ignored for the "solid" box, and it widens first when new content would fall outside. A `ResizeObserver` refits on layout change.
- `flow(routes)` emits small dots ("beads") travelling along routes with a pop at the end; `spot(rect)` flashes a floor highlight.
- Tag labels auto-size by measuring text with an offscreen canvas `measureText`, and scale up on narrow screens.
- `prefers-reduced-motion`: all targets are applied instantly, no flows or spots.
- First show of a lesson passes `intro: true` so kits stagger actors in.

---

## 4. Course shell features

| Feature | Finding | Evidence |
|---|---|---|
| Layout | Top bar; three columns: course sidebar, main lesson card (title + diagram stage + step rail), right rail of cards. Below 1260 px the sidebar becomes a drawer opened by a menu button, with a scrim and focus handling | [code], [page] |
| Top navigation | Learn (active), Practice, Cheatsheets, Challenges, Progress. The last four are buttons that only show a "coming soon" toast | [code], [page] |
| Sidebar | Collapsible tree: 14 folders numbered 01-14, each with a `done/total` counter; one folder open at a time; lesson rows show a file icon that becomes a checked file when finished; current lesson highlighted. ARIA tree roles | [code], [page] |
| Progress display | Pill at the bottom of the sidebar: bar plus `done / 86`. Lesson header shows "Lesson N of M" in the section with a small isometric staircase, one stair per lesson in the section, finished stairs filled | [code], [page] |
| Progress storage | `localStorage` only. Keys: `algolab:done` (JSON array of finished lesson ids), `algolab:recent` (JSON array, max 5, of `{ id, step }`), `algolab:theme` (`dark` or `light`), `algolab:lang` (language code). A lesson is marked done when the learner reaches its last step. All access is wrapped in try/catch | [code]; [page] confirmed `algolab:done = ["big-o"]` and pill "1 / 86" after stepping to step 7 |
| Search | Command palette opened by the search button or Ctrl/Cmd+K. Empty query shows "Recent" (resume at the saved step) then every section with its lessons and step counts. Typing does ranked local matching over lesson titles, initials, section names, step labels, bold terms in step text, then full step text (8 score tiers, max 40 hits), with accent folding and `<mark>` highlighting. A hit on a step deep-links to `#/slug/step`. Keys: Up/Down, PageUp/PageDown, Enter, Esc | [code], [page] |
| Next / previous lesson | No separate prev-lesson control. On the last step the Next button becomes "Next lesson: <title>" (wraps to the first lesson after the last). Otherwise navigation is via sidebar or search | [code], [page] |
| Step rail | "In this lesson" strip under the diagram: numbered dots with labels, click to jump to any step, auto-scrolls to keep neighbours visible, arrow buttons when it overflows, "Step N of M" | [code], [page] |
| Keyboard | Left/Right arrows step back/forward (ignored inside inputs or with modifiers); Ctrl/Cmd+K toggles search; Esc closes search, drawer, language menu; arrows/Home/End inside the language menu | [code]; [page] arrows verified |
| Themes | Light and dark. Inline script in `<head>` sets `data-theme` on `<html>` before first paint from storage or the OS setting; toggle button swaps it (using the View Transitions API when available) and updates `theme-color`. Follows OS changes until the learner chooses | [code], [page] |
| Languages | Menu with 21 languages (see 2.6), sets `lang` and `dir` on `<html>`, re-renders the shell and current lesson in place | [code] |
| Deep links | Every step has a URL; document title is "<lesson> - Algo Lab" | [code], [page] |
| Toasts | One reusable status toast (used for "coming soon" and fetch errors) | [code] |
| Accounts / backend | **None found.** No login, no cookies, no `fetch` to any API, no analytics, no service worker. The only network requests are the site's own static files | [code] (searched for fetch, XMLHttpRequest, sendBeacon, WebSocket, serviceWorker, gtag, analytics); [page] resource list and empty `document.cookie` |
| Offline | No service worker, so not installable/offline by design; but after the idle preload everything needed is in memory | [code], [inferred] |

---

## 5. What a learner can do beyond Back/Next

| Interaction | Result |
|---|---|
| Jump to any step via the step rail or a deep link | Found [code], [page] |
| Arrow-key stepping | Found [code], [page] |
| Search and jump to a lesson or a specific step; resume recent lessons | Found [code], [page] |
| Switch theme, switch language | Found [code], [page] |
| Collapse/expand sidebar sections | Found [code] |
| Quizzes, questions with answers, scoring | **Not found.** Searched all lesson batches for quiz/choices/answer handling; those words appear only inside lesson prose and scene state. No input handling exists in lesson chunks (zero `addEventListener` calls there) |
| Learner-changeable inputs (edit the array, pick n, sliders) | **Not found.** The only `<input>` on the site is the search box. No range inputs, no drag handlers, no editable fields |
| Playback controls (play/pause, autoplay, replay, scrubbing) | **Not found.** No timers driving steps (`setInterval` absent; timeouts only schedule in-step effects). Each step's animation plays once when the step is shown; re-entering the step replays the transition from the neighbouring state |
| Speed control | **Not found** |
| Code sandbox / runnable code | **Not found.** Pseudocode is static text with line highlighting. "Practice" and "Challenges" in the top nav are placeholders |
| Audio / narration | **Not found** (no Audio or speech API use) |
| Clicking objects inside the diagram | **Not found.** The scene SVG has no event listeners |
| Notes, bookmarks, export, sharing buttons | **Not found** (only the URL itself) |

In short the learner model is: read a step, watch the diagram move to that step's state, step on. All interactivity lives in the shell, none in the lessons.

---

## Could not determine

- Their source layout and authoring workflow (only the minified bundle is public): whether lessons are hand-written or generated, and how translations are produced. The JSON-per-language file names (`./<lang>/<batch>.json`) are visible in the bundle; the tooling is not.
- Exact Vite version or minifier.
- Whether any server-side analytics exists at the host level (nothing in the page).
- Per-lesson mapping of the 16 batch-local scene builders to lesson slugs was not traced one by one; only counts per builder were taken.
- Mobile layout was read from CSS breakpoints only, not screenshot-tested.

## Takeaways for our own course tool (inferred)

1. One static course map (sections -> lessons with slug/title, null slug = "coming soon") drives sidebar, search, progress, next-lesson and lazy loading.
2. A lesson = `{ id, title, createScene, cards, steps }`; a step = `{ label, kind, body[], note?, state, facts?, lines? }`. Steps hold a full scene *state*, not a delta, so any step can be shown from any other.
3. A small set of scene kits (row, tree, table, graph) covers about three quarters of an algorithms course; the rest need bespoke builders on the same stage engine.
4. Cards are plug-ins with one contract `{ el, update(stepIndex) }`, so new panel types cost little.
5. Everything is static files plus four localStorage keys; nothing needs a server, which fits an offline requirement once the fonts and chunks are bundled locally.
