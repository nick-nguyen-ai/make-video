/*
 * Choreography: when each thing in the lesson happens, as a cue in that scene's narration.
 * One entry per lesson step (assets/lesson/lesson.js), in order. Every field is described in the
 * skill's references/video.md. One framing for the whole film, as in the approved pilot intro:
 * nothing moves between steps.
 *
 * Every step of this lesson has beats (lesson.js `beats`, from the scene plan): they time what
 * appears, lights up or turns green, as on the page with the voice on, so no entry here sets
 * `enter`, `status` or a note's `at`. The film's narration is the step cards' body sentences,
 * one phrase each, word for word.
 */
(function () {
  const all = ['developer', 'project', 'model', 'harness', 'bash'];
  window.BEATS = [
    { focus: all },   // 1 Fix the failing tests: you on sentence 1, Claude and its note on sentence 2
    { focus: all },   // 2 The harness around the model: it lands on sentence 1, lights up on sentence 2
    { focus: all },   // 3 Tools: they land on "With tools", light up on the lesson on tools
    { focus: all },   // 4 The simplest solution possible: the note, then the harness turns green
    { focus: all, tail: 1.2 },   // 5 Built from the sources: the note on sentence 1
  ];
})();
