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
   "duration": 21.16,
   "sha256": "2c02068c5f1b0cb27196bf9cf7e0db7ddc948464388a5b4b6b6c5472485f0803",
   "key": "7ea42855b4c53c3ff7393f527579e105887bf3df4b132b834f67e9414b48311b",
   "card": "Where the failing tests sit. The agent is fixing the failing tests. It runs tests, reads files and writes replies. Where does all of that go? The context window is the total amount of information available to Claude during a session, and it does not reset between turns within a session.",
   "after": "Next, we see what fills the window.",
   "sentences": [
    {
     "part": "title",
     "text": "Where the failing tests sit",
     "start": 0.0,
     "end": 1.493
    },
    {
     "part": "body",
     "n": 1,
     "text": "The agent is fixing the failing tests.",
     "start": 1.843,
     "end": 4.126
    },
    {
     "part": "body",
     "n": 2,
     "text": "It runs tests, reads files and writes replies.",
     "start": 4.326,
     "end": 7.398
    },
    {
     "part": "body",
     "n": 3,
     "text": "Where does all of that go?",
     "start": 7.598,
     "end": 8.942
    },
    {
     "part": "body",
     "n": 4,
     "text": "The context window is the total amount of information available to Claude during a session, and it does not reset between turns within a session.",
     "start": 9.292,
     "end": 18.935
    },
    {
     "part": "after",
     "bridge": true,
     "text": "Next, we see what fills the window.",
     "start": 19.285,
     "end": 21.141
    }
   ]
  },
  {
   "step": 2,
   "title": "What fills the window",
   "text": "We just saw where the failing tests sit in the context window. What fills the window. Everything accumulates in the context window: the system prompt, tool definitions, conversation history, tool inputs, and tool outputs. Large tool outputs consume significant context, and reading a big file or running a command with verbose output can use thousands of tokens in a single turn. A long report from the failing tests can be such an output. Now let's see how to curate what goes in.",
   "file": "voice/step-02.mp3",
   "duration": 32.58,
   "sha256": "368dcae4a57907ccc8539672d6c04f63c0298d133719eefdb81017913b23439c",
   "key": "a921e161c723280727323a1d5f05c83257f7cfe76b1ea699cd22ec5d562f7cc6",
   "before": "We just saw where the failing tests sit in the context window.",
   "card": "What fills the window. Everything accumulates in the context window: the system prompt, tool definitions, conversation history, tool inputs, and tool outputs. Large tool outputs consume significant context, and reading a big file or running a command with verbose output can use thousands of tokens in a single turn. A long report from the failing tests can be such an output.",
   "after": "Now let's see how to curate what goes in.",
   "sentences": [
    {
     "part": "before",
     "bridge": true,
     "text": "We just saw where the failing tests sit in the context window.",
     "start": 0.0,
     "end": 3.541
    },
    {
     "part": "title",
     "text": "What fills the window",
     "start": 3.891,
     "end": 5.107
    },
    {
     "part": "body",
     "n": 1,
     "text": "Everything accumulates in the context window: the system prompt, tool definitions, conversation history, tool inputs, and tool outputs.",
     "start": 5.457,
     "end": 14.823
    },
    {
     "part": "body",
     "n": 2,
     "text": "Large tool outputs consume significant context, and reading a big file or running a command with verbose output can use thousands of tokens in a single turn.",
     "start": 15.173,
     "end": 26.181
    },
    {
     "part": "body",
     "n": 3,
     "text": "A long report from the failing tests can be such an output.",
     "start": 26.381,
     "end": 29.901
    },
    {
     "part": "after",
     "bridge": true,
     "text": "Now let's see how to curate what goes in.",
     "start": 30.251,
     "end": 32.555
    }
   ]
  },
  {
   "step": 3,
   "title": "Curate what goes in",
   "text": "Earlier, we saw what fills the window. Curate what goes in. Context engineering is the art and science of curating what will go into the limited context window from a constantly evolving universe of possible information. Good context engineering means finding the smallest possible set of high-signal tokens that maximize the likelihood of some desired outcome. For the failing tests, the desired outcome is passing tests. Let's turn to compaction for long sessions.",
   "file": "voice/step-03.mp3",
   "duration": 31.72,
   "sha256": "e41463b330adc49eaf561eb39e663ead2c54e373e77a7f27b7fe07b6e6571686",
   "key": "e5a70f67fc0fbfdb472e630145e700a53b688d03626acfdaa0ef53e3fb057e95",
   "before": "Earlier, we saw what fills the window.",
   "card": "Curate what goes in. Context engineering is the art and science of curating what will go into the limited context window from a constantly evolving universe of possible information. Good context engineering means finding the smallest possible set of high-signal tokens that maximize the likelihood of some desired outcome. For the failing tests, the desired outcome is passing tests.",
   "after": "Let's turn to compaction for long sessions.",
   "sentences": [
    {
     "part": "before",
     "bridge": true,
     "text": "Earlier, we saw what fills the window.",
     "start": 0.0,
     "end": 2.048
    },
    {
     "part": "title",
     "text": "Curate what goes in",
     "start": 2.398,
     "end": 3.742
    },
    {
     "part": "body",
     "n": 1,
     "text": "Context engineering is the art and science of curating what will go into the limited context window from a constantly evolving universe of possible information.",
     "start": 4.092,
     "end": 14.972
    },
    {
     "part": "body",
     "n": 2,
     "text": "Good context engineering means finding the smallest possible set of high-signal tokens that maximize the likelihood of some desired outcome.",
     "start": 15.322,
     "end": 25.114
    },
    {
     "part": "body",
     "n": 3,
     "text": "For the failing tests, the desired outcome is passing tests.",
     "start": 25.314,
     "end": 28.855
    },
    {
     "part": "after",
     "bridge": true,
     "text": "Let's turn to compaction for long sessions.",
     "start": 29.205,
     "end": 31.701
    }
   ]
  },
  {
   "step": 4,
   "title": "Compaction for long sessions",
   "text": "So far we saw that we should curate what goes in. Compaction for long sessions. Compaction is the practice of taking a conversation nearing the context window limit, summarizing its contents, and reinitiating a new context window with the summary. Overly aggressive compaction can result in the loss of subtle but critical context whose importance only becomes apparent later. A long session on the failing tests can reach that limit. Coming up, the failing tests come back tomorrow.",
   "file": "voice/step-04.mp3",
   "duration": 31.92,
   "sha256": "2ec527754a8dbc5d0e89b52a701d648503187262f2fcc1d4f3ac6e0e6fb783d9",
   "key": "52b3a567eb2b8bc49af30853393823cc1cdb5b0b61537e9d0315eac9f5fc108d",
   "before": "So far we saw that we should curate what goes in.",
   "card": "Compaction for long sessions. Compaction is the practice of taking a conversation nearing the context window limit, summarizing its contents, and reinitiating a new context window with the summary. Overly aggressive compaction can result in the loss of subtle but critical context whose importance only becomes apparent later. A long session on the failing tests can reach that limit.",
   "after": "Coming up, the failing tests come back tomorrow.",
   "sentences": [
    {
     "part": "before",
     "bridge": true,
     "text": "So far we saw that we should curate what goes in.",
     "start": 0.0,
     "end": 2.965
    },
    {
     "part": "title",
     "text": "Compaction for long sessions",
     "start": 3.315,
     "end": 5.129
    },
    {
     "part": "body",
     "n": 1,
     "text": "Compaction is the practice of taking a conversation nearing the context window limit, summarizing its contents, and reinitiating a new context window with the summary.",
     "start": 5.479,
     "end": 16.38
    },
    {
     "part": "body",
     "n": 2,
     "text": "Overly aggressive compaction can result in the loss of subtle but critical context whose importance only becomes apparent later.",
     "start": 16.73,
     "end": 25.242
    },
    {
     "part": "body",
     "n": 3,
     "text": "A long session on the failing tests can reach that limit.",
     "start": 25.442,
     "end": 28.727
    },
    {
     "part": "after",
     "bridge": true,
     "text": "Coming up, the failing tests come back tomorrow.",
     "start": 29.077,
     "end": 31.893
    }
   ]
  },
  {
   "step": 5,
   "title": "The failing tests, tomorrow",
   "text": "We just saw compaction help with long sessions. The failing tests, tomorrow. Tomorrow you start a new session on the failing tests. Each Claude Code session begins with a fresh context window, and CLAUDE.md files and auto memory carry knowledge across sessions. CLAUDE.md files are instructions you write to give Claude persistent context. Next, we look at notes Claude writes itself.",
   "file": "voice/step-05.mp3",
   "duration": 26.01,
   "sha256": "7e7eead2c17d29a32c6dc1d409d2464865b04211b65ad22bda85d650f986d44e",
   "key": "8ec2458283801c450b28c1fec56501c5f3f292d5f8218c3be23832eb53df1ba0",
   "before": "We just saw compaction help with long sessions.",
   "card": "The failing tests, tomorrow. Tomorrow you start a new session on the failing tests. Each Claude Code session begins with a fresh context window, and CLAUDE.md files and auto memory carry knowledge across sessions. CLAUDE.md files are instructions you write to give Claude persistent context.",
   "after": "Next, we look at notes Claude writes itself.",
   "sentences": [
    {
     "part": "before",
     "bridge": true,
     "text": "We just saw compaction help with long sessions.",
     "start": 0.0,
     "end": 2.624
    },
    {
     "part": "title",
     "text": "The failing tests, tomorrow",
     "start": 2.974,
     "end": 4.681
    },
    {
     "part": "body",
     "n": 1,
     "text": "Tomorrow you start a new session on the failing tests.",
     "start": 5.031,
     "end": 8.06
    },
    {
     "part": "body",
     "n": 2,
     "text": "Each Claude Code session begins with a fresh context window, and CLAUDE.md files and auto memory carry knowledge across sessions.",
     "start": 8.26,
     "end": 17.519
    },
    {
     "part": "body",
     "n": 3,
     "text": "CLAUDE.md files are instructions you write to give Claude persistent context.",
     "start": 17.869,
     "end": 23.095
    },
    {
     "part": "after",
     "bridge": true,
     "text": "Next, we look at notes Claude writes itself.",
     "start": 23.445,
     "end": 25.984
    }
   ]
  },
  {
   "step": 6,
   "title": "Notes Claude writes itself",
   "text": "Earlier, we saw the failing tests come back tomorrow. Notes Claude writes itself. Auto memory is notes Claude writes itself based on your corrections and preferences. A correction about the failing tests can become such a note. Claude does not save something every session, and it decides what is worth remembering based on whether the information would be useful in a future conversation. Finally, we see that this is context, not rules.",
   "file": "voice/step-06.mp3",
   "duration": 27.61,
   "sha256": "3c32dc1aa77182bd48676cd6816995ea12ed3f80000f904c7c026a985ce79bde",
   "key": "b69cecb3416d95eed9c3aa09b6a0e8596d8d026d46acba40d0c54dcc393e5912",
   "before": "Earlier, we saw the failing tests come back tomorrow.",
   "card": "Notes Claude writes itself. Auto memory is notes Claude writes itself based on your corrections and preferences. A correction about the failing tests can become such a note. Claude does not save something every session, and it decides what is worth remembering based on whether the information would be useful in a future conversation.",
   "after": "Finally, we see that this is context, not rules.",
   "sentences": [
    {
     "part": "before",
     "bridge": true,
     "text": "Earlier, we saw the failing tests come back tomorrow.",
     "start": 0.0,
     "end": 3.136
    },
    {
     "part": "title",
     "text": "Notes Claude writes itself",
     "start": 3.486,
     "end": 5.022
    },
    {
     "part": "body",
     "n": 1,
     "text": "Auto memory is notes Claude writes itself based on your corrections and preferences.",
     "start": 5.372,
     "end": 10.556
    },
    {
     "part": "body",
     "n": 2,
     "text": "A correction about the failing tests can become such a note.",
     "start": 10.756,
     "end": 14.169
    },
    {
     "part": "body",
     "n": 3,
     "text": "Claude does not save something every session, and it decides what is worth remembering based on whether the information would be useful in a future conversation.",
     "start": 14.519,
     "end": 24.29
    },
    {
     "part": "after",
     "bridge": true,
     "text": "Finally, we see that this is context, not rules.",
     "start": 24.64,
     "end": 27.584
    }
   ]
  },
  {
   "step": 7,
   "title": "Context, not rules",
   "text": "We just saw notes that Claude writes itself. Context, not rules. For the failing tests, the context window holds the work of a session, and CLAUDE.md files and auto memory carry knowledge across sessions. Claude treats CLAUDE.md files and auto memory as context, and they are not enforced configuration. That's the end of this lesson.",
   "file": "voice/step-07.mp3",
   "duration": 23.95,
   "sha256": "26fc0be544a1da3924f3150c41f7012259ae7b4558bd7bec1b62cbae960db177",
   "key": "45bdc37c920c6153e786f65023f9ca80caf883dfe5089ad4e96666636aeb2ab0",
   "before": "We just saw notes that Claude writes itself.",
   "card": "Context, not rules. For the failing tests, the context window holds the work of a session, and CLAUDE.md files and auto memory carry knowledge across sessions. Claude treats CLAUDE.md files and auto memory as context, and they are not enforced configuration.",
   "after": "That's the end of this lesson.",
   "sentences": [
    {
     "part": "before",
     "bridge": true,
     "text": "We just saw notes that Claude writes itself.",
     "start": 0.0,
     "end": 2.539
    },
    {
     "part": "title",
     "text": "Context, not rules",
     "start": 2.889,
     "end": 4.275
    },
    {
     "part": "body",
     "n": 1,
     "text": "For the failing tests, the context window holds the work of a session, and CLAUDE.md files and auto memory carry knowledge across sessions.",
     "start": 4.625,
     "end": 14.204
    },
    {
     "part": "body",
     "n": 2,
     "text": "Claude treats CLAUDE.md files and auto memory as context, and they are not enforced configuration.",
     "start": 14.554,
     "end": 21.978
    },
    {
     "part": "after",
     "bridge": true,
     "text": "That's the end of this lesson.",
     "start": 22.328,
     "end": 23.928
    }
   ]
  }
 ]
};
