# SPEC - From Push to Production (video)

GOAL:    A teammate new to CI/CD finishes able to say what happens between `git push` and production,
         and that people only make the decisions.
OUTPUT:  HyperFrames, 1920 x 1080, 30 fps, MP4 for Slack.
TIME:    narration-driven: 11 scenes, each = lead (0.55 s, 0.9 s for the first) + voice + tail (0.75 s,
         3.2 s for the last; some scenes hold longer so key lines can be read). 105 s. The voice is the clock: every change lands on a phrase.

STORY:   Follows the lesson `lessons/github-actions` exactly (the person's own storyboard): one cart bug fix,
         commit a1b2c3d, travels push -> event -> runners -> steps -> cache -> red X -> green -> build ->
         staging -> approve -> production -> recap. Device: one diagram that grows. Form: one continuous
         take over one isometric world; the camera reframes per step, it never cuts.

LOOK:    the lesson's own medium, an isometric engineering diagram on a light drafting grid.
         ground #e8edf1 with the iso grid in #d4dce4 (1 px), no grain, no vignette.
         ink #142033, muted #586478. Accent #2d5bd0 (commands, active parts) - one focus per frame.
         status colours carry meaning only: ok #23845a, event #c47417, failure #c2413a.
         node faces: hue mixed with surface #f8fafb (top 16%, left 42%, right 70% toward #2a3446).
         display: Space Grotesk 700, 68 px, -1.5% tracking, top-left at x 192, y 108 (title-safe).
         key line: IBM Plex Sans 500, 32 px, #586478, under the title, max 1150 px wide.
         diagram text: IBM Plex Mono 500, 14 svg units (21-40 px on screen depending on the camera).
OBJECTS: laptop (base + leaning screen), a person, GitHub repo / Actions / staging / production as
         rack boxes with slots and a status LED, runners as smaller teal boxes, a pink cache block,
         a purple cylinder registry. Packets are dots with a chip label; failures burst in a red ring.
MOTION:  camera: viewBox tween 1.2 s power2.inOut at each scene start, framing only the step's active parts
         (content box x 120-1800, y 330-1020, max zoom 2.9x); in-step shots 1.1 s. The world fades out under
         the title band (y 240-320) and at the side edges.
         node enter: drops 26 px with opacity, 0.6 s expo.out. links draw 0.5 s power2.out after both ends exist.
         packets: sine.inOut along the link, the lesson's own durations (0.4-1.4 s).
         notes: opacity + scale 0.94 -> 1 from the anchor, 0.35 s expo.out; multi-line notes reveal per line on cues.
         titles: per word blur 6 px -> 0 + opacity, 0.13 s each, 0.067 s apart, no translate; exit blur-out 0.2 s.
SHOTS:   one per lesson step; each changes on its narration phrases (beats in assets/beats.js).
SOUND:   voice (Kokoro af_heart, local); bundled effects only on visible events: pop when a box lands,
         error on the failed test, ping on the green check and on production going live. No music bed
         (no free music source on this machine).
BANNED:  dark void, glow, gradients, glass cards; cream paper + serif; centred everything; fade-and-slide-up
         on every element; titles moving after they land; three cards in a row; KPI strips / HUD readouts
         (the lesson's metric strip is dropped - its numbers moved into notes); logo in a corner.
QA:      frame 0 (thumbnail shows laptop, you, repo and the title); each scene mid-point; the red X;
         the green check; approve -> production; recap at full view; last frame (take-away held 2 s+).
