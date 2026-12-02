/* written by page_voice.py from voice.json; do not edit */
window.LESSON_VOICE = {
 "engine": "kokoro",
 "voice": "am_puck",
 "speed": 0.92,
 "bitrate": "48k",
 "reads": "the before line, the step title and the body paragraphs of the step card, then the after line",
 "steps": [
  {
   "step": 1,
   "title": "Where the failing tests sit",
   "text": "Where the failing tests sit. The agent is fixing the failing tests. It runs tests, reads files and writes replies. Where does all of that go? The context window is the total amount of information available to Claude during a session, and it does not reset between turns within a session. Next, we see what fills the window.",
   "file": "voice/step-01.mp3",
   "duration": 21.85,
   "sha256": "2c02068c5f1b0cb27196bf9cf7e0db7ddc948464388a5b4b6b6c5472485f0803",
   "key": "0a41700c08c8b456a8d37a9bdea4d05decd3283d37b0fdd3ded3ee42ac81b229",
   "card": "Where the failing tests sit. The agent is fixing the failing tests. It runs tests, reads files and writes replies. Where does all of that go? The context window is the total amount of information available to Claude during a session, and it does not reset between turns within a session.",
   "after": "Next, we see what fills the window."
  },
  {
   "step": 2,
   "title": "What fills the window",
   "text": "We just saw where the failing tests sit in the context window. What fills the window. Everything accumulates in the context window: the system prompt, tool definitions, conversation history, tool inputs, and tool outputs. Large tool outputs consume significant context, and reading a big file or running a command with verbose output can use thousands of tokens in a single turn. A long report from the failing tests can be such an output. Now let's see how to curate what goes in.",
   "file": "voice/step-02.mp3",
   "duration": 32.65,
   "sha256": "368dcae4a57907ccc8539672d6c04f63c0298d133719eefdb81017913b23439c",
   "key": "fed37be5576ba8adff8bee90e6435236ffa3447684edfe325c9da39224bbc10e",
   "before": "We just saw where the failing tests sit in the context window.",
   "card": "What fills the window. Everything accumulates in the context window: the system prompt, tool definitions, conversation history, tool inputs, and tool outputs. Large tool outputs consume significant context, and reading a big file or running a command with verbose output can use thousands of tokens in a single turn. A long report from the failing tests can be such an output.",
   "after": "Now let's see how to curate what goes in."
  },
  {
   "step": 3,
   "title": "Curate what goes in",
   "text": "Earlier, we saw what fills the window. Curate what goes in. Context engineering is the art and science of curating what will go into the limited context window from a constantly evolving universe of possible information. Good context engineering means finding the smallest possible set of high-signal tokens that maximize the likelihood of some desired outcome. For the failing tests, the desired outcome is passing tests. Let's turn to compaction for long sessions.",
   "file": "voice/step-03.mp3",
   "duration": 32.25,
   "sha256": "e41463b330adc49eaf561eb39e663ead2c54e373e77a7f27b7fe07b6e6571686",
   "key": "c64eb57968d3d8403d5aef4393d6560b4a1e48a65769b8802371244e904abc7e",
   "before": "Earlier, we saw what fills the window.",
   "card": "Curate what goes in. Context engineering is the art and science of curating what will go into the limited context window from a constantly evolving universe of possible information. Good context engineering means finding the smallest possible set of high-signal tokens that maximize the likelihood of some desired outcome. For the failing tests, the desired outcome is passing tests.",
   "after": "Let's turn to compaction for long sessions."
  },
  {
   "step": 4,
   "title": "Compaction for long sessions",
   "text": "So far we saw that we should curate what goes in. Compaction for long sessions. Compaction is the practice of taking a conversation nearing the context window limit, summarizing its contents, and reinitiating a new context window with the summary. Overly aggressive compaction can result in the loss of subtle but critical context whose importance only becomes apparent later. A long session on the failing tests can reach that limit. Coming up, the failing tests come back tomorrow.",
   "file": "voice/step-04.mp3",
   "duration": 32.31,
   "sha256": "2ec527754a8dbc5d0e89b52a701d648503187262f2fcc1d4f3ac6e0e6fb783d9",
   "key": "3ac1c50082129376626fd03f0a8b760a45fd400b8972fcef3e3a2904f6d50dc6",
   "before": "So far we saw that we should curate what goes in.",
   "card": "Compaction for long sessions. Compaction is the practice of taking a conversation nearing the context window limit, summarizing its contents, and reinitiating a new context window with the summary. Overly aggressive compaction can result in the loss of subtle but critical context whose importance only becomes apparent later. A long session on the failing tests can reach that limit.",
   "after": "Coming up, the failing tests come back tomorrow."
  },
  {
   "step": 5,
   "title": "The failing tests, tomorrow",
   "text": "We just saw compaction help with long sessions. The failing tests, tomorrow. Tomorrow you start a new session on the failing tests. Each Claude Code session begins with a fresh context window, and CLAUDE.md files and auto memory carry knowledge across sessions. CLAUDE.md files are instructions you write to give Claude persistent context. Next, we look at notes Claude writes itself.",
   "file": "voice/step-05.mp3",
   "duration": 26.45,
   "sha256": "7e7eead2c17d29a32c6dc1d409d2464865b04211b65ad22bda85d650f986d44e",
   "key": "434a3a270c1b7b57e840f5b1dd1bc9c3c2b2cf163dd3aef49198e36df720d5db",
   "before": "We just saw compaction help with long sessions.",
   "card": "The failing tests, tomorrow. Tomorrow you start a new session on the failing tests. Each Claude Code session begins with a fresh context window, and CLAUDE.md files and auto memory carry knowledge across sessions. CLAUDE.md files are instructions you write to give Claude persistent context.",
   "after": "Next, we look at notes Claude writes itself."
  },
  {
   "step": 6,
   "title": "Notes Claude writes itself",
   "text": "Earlier, we saw the failing tests come back tomorrow. Notes Claude writes itself. Auto memory is notes Claude writes itself based on your corrections and preferences. A correction about the failing tests can become such a note. Claude does not save something every session, and it decides what is worth remembering based on whether the information would be useful in a future conversation. Finally, we see that this is context, not rules.",
   "file": "voice/step-06.mp3",
   "duration": 28.22,
   "sha256": "3c32dc1aa77182bd48676cd6816995ea12ed3f80000f904c7c026a985ce79bde",
   "key": "3b2a472ce0cf4bc834e856b732e29bb5f5046aeeb35ba661f3b8f1697e929158",
   "before": "Earlier, we saw the failing tests come back tomorrow.",
   "card": "Notes Claude writes itself. Auto memory is notes Claude writes itself based on your corrections and preferences. A correction about the failing tests can become such a note. Claude does not save something every session, and it decides what is worth remembering based on whether the information would be useful in a future conversation.",
   "after": "Finally, we see that this is context, not rules."
  },
  {
   "step": 7,
   "title": "Context, not rules",
   "text": "We just saw notes that Claude writes itself. Context, not rules. For the failing tests, the context window holds the work of a session, and CLAUDE.md files and auto memory carry knowledge across sessions. Claude treats CLAUDE.md files and auto memory as context, and they are not enforced configuration. That's the end of this lesson.",
   "file": "voice/step-07.mp3",
   "duration": 23.95,
   "sha256": "26fc0be544a1da3924f3150c41f7012259ae7b4558bd7bec1b62cbae960db177",
   "key": "fcaf1a0d42412c03d191fb9e23a2ec8fa7378d7799e01a46c39a59b8e3a7a484",
   "before": "We just saw notes that Claude writes itself.",
   "card": "Context, not rules. For the failing tests, the context window holds the work of a session, and CLAUDE.md files and auto memory carry knowledge across sessions. Claude treats CLAUDE.md files and auto memory as context, and they are not enforced configuration.",
   "after": "That's the end of this lesson."
  }
 ]
};
