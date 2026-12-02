Design an isometric component library for animated "how this system works" lessons.

## What it is for

I have an engine that turns a technical process into a step-by-step animated lesson: components stand on an isometric grid, packets travel between them, one step adds one idea. The same components are also rendered into narrated videos. Today there are 9 plain components (boxes, a cylinder, a tray, a laptop, a person) and every lesson looks alike. I want a rich library with many options per component, so lessons can look different from each other and the animation has more life, while staying clear enough to teach beginners.

The audience is engineers and non-engineers inside a bank. Tone: precise, calm, professional. No vendor logos or trademarked icons (no AWS, GitHub, Kafka marks): generic glyphs only.

## The look to extend (keep these, build on them)

Isometric projection, in SVG user units. A world point (x, y, z) lands at:

    screen x = (x - y) * 29.44
    screen y = (x + y) * 17 - z * 34

+x runs to the lower right, +y to the lower left, z is up, one unit is one grid cell.

Colour tokens (CSS variables; never use a literal colour inside a component):

    light: --bg #e8edf1  --surface #f8fafb  --ink #142033  --muted #586478  --line #c8d1db
           --grid #d4dce4  --shade #2a3446  --accent #2d5bd0  --ok #23845a  --event #c47417  --bad #c2413a
    dark:  --bg #0d131c  --surface #151d29  --ink #e3e8ef  --muted #8b97a9  --line #2a3648
           --grid #1c2633  --shade #04070b  --accent #7398f3  --ok #4dbb86  --event #e7a24c  --bad #ec6c62

Each component has one --hue. Its faces are mixes of that hue, so one hue change recolours it:

    top face:   16% hue into --surface          left face:  42% hue into --surface
    right face: 70% hue into --shade            outline:    40% hue into --ink, 1 px

Current hues: service #4f6fbf, worker #2f8a86, external #9a7a4c, cache #c25f8a, database #7559b8, client / person / queue #7d889b, dead-letter #c2413a. You may propose more hues, as long as each pair stays distinguishable in both themes and for colour-blind readers.

Type: IBM Plex Mono for labels on the diagram, Space Grotesk for titles, IBM Plex Sans for body. Everything must still look right with system fallback fonts.

## Hard rules (the engine depends on these)

1. **The name goes on the component.** Every component keeps a flat, light, uncluttered area on its top face that fits two centred lines of 10 monospace characters at 11 px (about 70 x 30 units). Nothing decorative may enter that area. Icons, slots, lights and texture go on the side faces, the edges, or around the name area.
2. **States.** Every component must read clearly in: default; active (doing the work now: accent outline and tint); ok (green check badge on the right corner of the top face); error (red tint and a cross badge); dim (30% opacity, still recognisable by silhouette alone); entering (drops in from about 20 units above while fading in).
3. **Silhouette.** Each component's outline must be describable as at most 3 convex polygons. An automatic check uses them to guarantee that no text ever overlaps a component. Give me the points.
4. **Footprint.** Standard footprints, so components are interchangeable in a layout: large 2.3 x 2.3 units, medium 2.0 x 2.0, small 1.5 x 1.5, long 1.1 x 3.8, plus a round one of radius 1.15. Heights between 0.2 and 1.4 units. State the footprint and height of each.
5. **Two themes.** Light and dark, both designed, not inverted.
6. **SVG only.** Inline SVG shapes with stable class names (face-top, face-left, face-right, detail, light, name-area, badge). No raster images, no filters heavier than a soft drop shadow, no external scripts or assets. It must run with no network.
7. **Motion is a function of time.** Every animation must be definable as a pure function of a phase p from 0 to 1 (so a video renderer can draw any frame on its own). No randomness, no timers, nothing that only works while playing. Each loop also needs a still pose for readers with reduced motion.
8. **Readable small.** A component is often shown at 1x to 1.5x. It must be recognisable at 1x and still be recognisable when dimmed.

## Components to design

For each, give 2 to 4 visibly different variants (not recolours), so a lesson author has real choices.

- **Compute:** service, worker, serverless function, container, pod / cluster, virtual machine, batch job, scheduler / cron.
- **Data:** relational database, document store, cache, object storage, data warehouse, search index, ledger / append-only log, file share.
- **Messaging:** queue, event stream / topic, dead-letter queue, pub/sub hub, mailbox / email.
- **Network and edge:** load balancer, API gateway, firewall, CDN / edge, DNS, VPN / private link, proxy.
- **Security:** secrets vault, HSM / key store, identity provider, certificate, audit log.
- **Clients and people:** browser, mobile app, desktop app, terminal / CLI, kiosk or ATM, a person, a team, an operator on call.
- **Outside and legacy:** third-party service, partner bank, mainframe / core banking system, regulator, payment network.
- **Operations:** monitoring, alerting, dashboard, CI/CD runner, artifact registry, feature flag.

## Beyond components

- **Packets** (what travels, at most 16 units across): request, response, event, failure, dead letter, and payload shapes such as a document, a token or key, a batch, a stream of small items. Plus arrival effects: success, failure, rejected, queued.
- **Links** (lines on the ground between components): synchronous, asynchronous, external, dead, encrypted, replicated, two-way, and a "hot" state for the link in use.
- **Zones** (translucent regions on the ground that group components, with the zone's name written along a ground edge): network zone, trust boundary, account or VPC, region, on-premises vs cloud.
- **Callouts:** a note box with a leader line, and a pill label that sits beside a link. Four tones: neutral, success, warning, failure.
- **Ground and ambience:** the grid itself, and 2 or 3 quiet alternatives (dots, contour, plain), plus optional scenery that never competes with components.

## Motion vocabulary (this is what makes it less boring)

For each component give an idle loop and a "working" loop, 2 to 4 seconds, subtle: lights blinking in sequence, a fan or disk turning, items sliding along a queue, a gauge filling, a lock closing, a door of a vault turning, pages stacking in a ledger. Also design: entering, leaving, the error reaction, the success reaction, and how a packet is received (absorbed, bounced, queued). Describe each as keyframes over the phase p, with the easing named.

## How to work

1. **First, three style directions** on the same six components (service, database, queue, load balancer, person, secrets vault), each direction shown in default, active, error and dim, in both themes, with one short animation each. Make the three genuinely different in character: for example one quiet and technical, one more illustrative with more detail, one bold and graphic. Stop there and let me pick.
2. **Then the full library** in the chosen direction.

## What I need back

A gallery page with:

- one section per category; each component at 2x in every state, in both themes, variants side by side, animations playing with a control to pause and to scrub the phase;
- a size test row: every component at 1x, dimmed and not;
- a "scene" example: 8 to 10 components on the grid with links, zones, packets and callouts, to show how they sit together without any text touching a component;
- a spec for each component as copyable data: id, category, footprint, height, hue, the silhouette polygons, the name area rectangle, the list of animated parts with their keyframes over p;
- the SVG of each component built from the projection above (world coordinates in comments), so it can be ported to code mechanically.
