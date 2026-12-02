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
   "title": "Text is not enough",
   "text": "Text is not enough. The agent from the first lesson has to fix the failing tests. It must run the tests, open the files and edit the code. Tools give your agent the ability to take action, and without tools Claude can only respond with text. Next, we look at the built-in tools for the failing tests.",
   "file": "voice/step-01.mp3",
   "duration": 19.75,
   "sha256": "42cc08ba257f111ad9c09f03f1c672787db9be6fbe61239ac938a9f7842111b5",
   "key": "b3817acce5167db903b205f7616b191d10fecd3ee68a253c1a76c4f25becff1c",
   "card": "Text is not enough. The agent from the first lesson has to fix the failing tests. It must run the tests, open the files and edit the code. Tools give your agent the ability to take action, and without tools Claude can only respond with text.",
   "after": "Next, we look at the built-in tools for the failing tests.",
   "sentences": [
    {
     "part": "title",
     "text": "Text is not enough",
     "start": 0.0,
     "end": 1.216
    },
    {
     "part": "body",
     "n": 1,
     "text": "The agent from the first lesson has to fix the failing tests.",
     "start": 1.566,
     "end": 5.321
    },
    {
     "part": "body",
     "n": 2,
     "text": "It must run the tests, open the files and edit the code.",
     "start": 5.521,
     "end": 8.955
    },
    {
     "part": "body",
     "n": 3,
     "text": "Tools give your agent the ability to take action, and without tools Claude can only respond with text.",
     "start": 9.305,
     "end": 16.217
    },
    {
     "part": "after",
     "bridge": true,
     "text": "Next, we look at the built-in tools for the failing tests.",
     "start": 16.567,
     "end": 19.725
    }
   ]
  },
  {
   "step": 2,
   "title": "Built-in tools for failing tests",
   "text": "We just saw that text alone is not enough. Built-in tools for failing tests. The SDK includes the same built-in tools that power Claude Code. The file operation tools Read, Edit, and Write read, modify, and create files. The execution tool Bash runs shell commands, scripts, and git operations. In the example, in turn 1 Claude calls Bash to run npm test. Now let's see how Claude asks and the SDK runs.",
   "file": "voice/step-02.mp3",
   "duration": 28.6,
   "sha256": "78c3ab679c929d61ef3a7b64610bf2edca9100a62d7fd82b28a9aba733f8057f",
   "key": "00e8355f906b27dd8f85943a89e8f848b654a2898816ee21c7256b3e9a10da70",
   "before": "We just saw that text alone is not enough.",
   "card": "Built-in tools for failing tests. The SDK includes the same built-in tools that power Claude Code. The file operation tools Read, Edit, and Write read, modify, and create files. The execution tool Bash runs shell commands, scripts, and git operations. In the example, in turn 1 Claude calls Bash to run npm test.",
   "after": "Now let's see how Claude asks and the SDK runs.",
   "sentences": [
    {
     "part": "before",
     "bridge": true,
     "text": "We just saw that text alone is not enough.",
     "start": 0.0,
     "end": 2.389
    },
    {
     "part": "title",
     "text": "Built-in tools for failing tests",
     "start": 2.739,
     "end": 4.723
    },
    {
     "part": "body",
     "n": 1,
     "text": "The SDK includes the same built-in tools that power Claude Code.",
     "start": 5.073,
     "end": 9.447
    },
    {
     "part": "body",
     "n": 2,
     "text": "The file operation tools Read, Edit, and Write read, modify, and create files.",
     "start": 9.647,
     "end": 15.215
    },
    {
     "part": "body",
     "n": 3,
     "text": "The execution tool Bash runs shell commands, scripts, and git operations.",
     "start": 15.565,
     "end": 20.279
    },
    {
     "part": "body",
     "n": 4,
     "text": "In the example, in turn 1 Claude calls Bash to run npm test.",
     "start": 20.479,
     "end": 25.023
    },
    {
     "part": "after",
     "bridge": true,
     "text": "Now let's see how Claude asks and the SDK runs.",
     "start": 25.373,
     "end": 28.573
    }
   ]
  },
  {
   "step": 3,
   "title": "Claude asks, the SDK runs",
   "text": "Earlier, we saw the built-in tools that read, edit and run. Claude asks, the SDK runs. Claude evaluates the current state and may respond with text, request one or more tool calls, or both. The SDK runs each requested tool and collects the results, and each set of tool results feeds back to Claude for the next decision. Each run of the failing tests comes back to Claude this way. Let's turn to how descriptions steer the calls.",
   "file": "voice/step-03.mp3",
   "duration": 28.46,
   "sha256": "871742ca3fc612b9ca816a5826eb238e0951d0f731287bc46a0f9fdf6b7de135",
   "key": "40fdf214ce18718764e06f151dfa10c5d8976f04b35f47132a729ba62d033ed7",
   "before": "Earlier, we saw the built-in tools that read, edit and run.",
   "card": "Claude asks, the SDK runs. Claude evaluates the current state and may respond with text, request one or more tool calls, or both. The SDK runs each requested tool and collects the results, and each set of tool results feeds back to Claude for the next decision. Each run of the failing tests comes back to Claude this way.",
   "after": "Let's turn to how descriptions steer the calls.",
   "sentences": [
    {
     "part": "before",
     "bridge": true,
     "text": "Earlier, we saw the built-in tools that read, edit and run.",
     "start": 0.0,
     "end": 3.52
    },
    {
     "part": "title",
     "text": "Claude asks, the SDK runs",
     "start": 3.87,
     "end": 5.726
    },
    {
     "part": "body",
     "n": 1,
     "text": "Claude evaluates the current state and may respond with text, request one or more tool calls, or both.",
     "start": 6.076,
     "end": 12.753
    },
    {
     "part": "body",
     "n": 2,
     "text": "The SDK runs each requested tool and collects the results, and each set of tool results feeds back to Claude for the next decision.",
     "start": 13.103,
     "end": 21.829
    },
    {
     "part": "body",
     "n": 3,
     "text": "Each run of the failing tests comes back to Claude this way.",
     "start": 22.029,
     "end": 25.549
    },
    {
     "part": "after",
     "bridge": true,
     "text": "Let's turn to how descriptions steer the calls.",
     "start": 25.899,
     "end": 28.437
    }
   ]
  },
  {
   "step": 4,
   "title": "Descriptions steer the calls",
   "text": "So far we saw Claude ask while the SDK runs the tools. Descriptions steer the calls. Tool descriptions and specs are loaded into the agent's context, so they can collectively steer agents toward effective tool-calling behaviors. Avoid ambiguity by clearly describing expected inputs and outputs. A tool that runs the failing tests needs such a description too. Coming up, tools should be clear and distinct.",
   "file": "voice/step-04.mp3",
   "duration": 27.5,
   "sha256": "5c459d84597a052661eb295ccdbc082166b987759fd5292c793e6bc2d709de71",
   "key": "1a5c7d69bcb7e3a00f267e53afccbe449822739f7b78b298c5fdbc268349f72b",
   "before": "So far we saw Claude ask while the SDK runs the tools.",
   "card": "Descriptions steer the calls. Tool descriptions and specs are loaded into the agent's context, so they can collectively steer agents toward effective tool-calling behaviors. Avoid ambiguity by clearly describing expected inputs and outputs. A tool that runs the failing tests needs such a description too.",
   "after": "Coming up, tools should be clear and distinct.",
   "sentences": [
    {
     "part": "before",
     "bridge": true,
     "text": "So far we saw Claude ask while the SDK runs the tools.",
     "start": 0.0,
     "end": 3.712
    },
    {
     "part": "title",
     "text": "Descriptions steer the calls",
     "start": 4.062,
     "end": 5.641
    },
    {
     "part": "body",
     "n": 1,
     "text": "Tool descriptions and specs are loaded into the agent's context, so they can collectively steer agents toward effective tool-calling behaviors.",
     "start": 5.991,
     "end": 15.42
    },
    {
     "part": "body",
     "n": 2,
     "text": "Avoid ambiguity by clearly describing expected inputs and outputs.",
     "start": 15.77,
     "end": 20.485
    },
    {
     "part": "body",
     "n": 3,
     "text": "A tool that runs the failing tests needs such a description too.",
     "start": 20.685,
     "end": 24.653
    },
    {
     "part": "after",
     "bridge": true,
     "text": "Coming up, tools should be clear and distinct.",
     "start": 25.003,
     "end": 27.477
    }
   ]
  },
  {
   "step": 5,
   "title": "Clear, distinct tools",
   "text": "We just saw that tool descriptions steer the calls. Clear, distinct tools. More tools do not always lead to better outcomes. Each tool you build should have a clear, distinct purpose. Too many tools or overlapping tools can distract agents from pursuing efficient strategies. The failing tests need a way to run the tests and a way to change the code. Next, we look at returning only what matters.",
   "file": "voice/step-05.mp3",
   "duration": 25.16,
   "sha256": "95b5d569c742ebe5b4426a75b64c1eb0ee0a925e9fb91b3c80dbac3eaac4088a",
   "key": "b7b8cc571a78bade24fdc8d9bd03678fd84dff16a203bfabeffb89fa26127043",
   "before": "We just saw that tool descriptions steer the calls.",
   "card": "Clear, distinct tools. More tools do not always lead to better outcomes. Each tool you build should have a clear, distinct purpose. Too many tools or overlapping tools can distract agents from pursuing efficient strategies. The failing tests need a way to run the tests and a way to change the code.",
   "after": "Next, we look at returning only what matters.",
   "sentences": [
    {
     "part": "before",
     "bridge": true,
     "text": "We just saw that tool descriptions steer the calls.",
     "start": 0.0,
     "end": 2.816
    },
    {
     "part": "title",
     "text": "Clear, distinct tools",
     "start": 3.166,
     "end": 4.446
    },
    {
     "part": "body",
     "n": 1,
     "text": "More tools do not always lead to better outcomes.",
     "start": 4.796,
     "end": 7.847
    },
    {
     "part": "body",
     "n": 2,
     "text": "Each tool you build should have a clear, distinct purpose.",
     "start": 8.047,
     "end": 11.055
    },
    {
     "part": "body",
     "n": 3,
     "text": "Too many tools or overlapping tools can distract agents from pursuing efficient strategies.",
     "start": 11.405,
     "end": 17.549
    },
    {
     "part": "body",
     "n": 4,
     "text": "The failing tests need a way to run the tests and a way to change the code.",
     "start": 17.749,
     "end": 22.25
    },
    {
     "part": "after",
     "bridge": true,
     "text": "Next, we look at returning only what matters.",
     "start": 22.6,
     "end": 25.139
    }
   ]
  },
  {
   "step": 6,
   "title": "Return what matters",
   "text": "Earlier, we saw that each tool needs a clear, distinct purpose. Return what matters. Tool implementations should return only high signal information back to agents and prioritize contextual relevance over flexibility. In the example, instead of a read_logs tool, the source suggests a search_logs tool which only returns relevant log lines and some surrounding context. The same advice holds for a tool that runs the failing tests. Finally, we see how the failing tests get fixed.",
   "file": "voice/step-06.mp3",
   "duration": 32.17,
   "sha256": "36d8ca7fd181ea7f0246b40e7cd64c2beca78c156e0f3d133fe40524772b669d",
   "key": "e9583cb9efa18460476f1dcf4380e1d554238f4161cf4110ddf17037270c8420",
   "before": "Earlier, we saw that each tool needs a clear, distinct purpose.",
   "card": "Return what matters. Tool implementations should return only high signal information back to agents and prioritize contextual relevance over flexibility. In the example, instead of a read_logs tool, the source suggests a search_logs tool which only returns relevant log lines and some surrounding context. The same advice holds for a tool that runs the failing tests.",
   "after": "Finally, we see how the failing tests get fixed.",
   "sentences": [
    {
     "part": "before",
     "bridge": true,
     "text": "Earlier, we saw that each tool needs a clear, distinct purpose.",
     "start": 0.0,
     "end": 3.627
    },
    {
     "part": "title",
     "text": "Return what matters",
     "start": 3.977,
     "end": 5.214
    },
    {
     "part": "body",
     "n": 1,
     "text": "Tool implementations should return only high signal information back to agents and prioritize contextual relevance over flexibility.",
     "start": 5.564,
     "end": 14.929
    },
    {
     "part": "body",
     "n": 2,
     "text": "In the example, instead of a read_logs tool, the source suggests a search_logs tool which only returns relevant log lines and some surrounding context.",
     "start": 15.279,
     "end": 25.071
    },
    {
     "part": "body",
     "n": 3,
     "text": "The same advice holds for a tool that runs the failing tests.",
     "start": 25.271,
     "end": 28.983
    },
    {
     "part": "after",
     "bridge": true,
     "text": "Finally, we see how the failing tests get fixed.",
     "start": 29.333,
     "end": 32.149
    }
   ]
  },
  {
   "step": 7,
   "title": "How the failing tests get fixed",
   "text": "We just saw that tools should return what matters. How the failing tests get fixed. The agent acts on the failing tests through tool calls: Claude requests them, the SDK runs each requested tool, and the results feed back to Claude. Claude determines which tools to call based on the task, but you control whether those calls are allowed to execute. The fourth lesson shows how. That's the end of this lesson.",
   "file": "voice/step-07.mp3",
   "duration": 26.48,
   "sha256": "eee14b71077a7699a626508e17c1f1fb9fd916fe10a10bc88d7d27034ff52cad",
   "key": "66601d024e47a2481fe846256c773948bbfde0d1895f5209e7f66d5d00b0afdb",
   "before": "We just saw that tools should return what matters.",
   "card": "How the failing tests get fixed. The agent acts on the failing tests through tool calls: Claude requests them, the SDK runs each requested tool, and the results feed back to Claude. Claude determines which tools to call based on the task, but you control whether those calls are allowed to execute. The fourth lesson shows how.",
   "after": "That's the end of this lesson.",
   "sentences": [
    {
     "part": "before",
     "bridge": true,
     "text": "We just saw that tools should return what matters.",
     "start": 0.0,
     "end": 2.581
    },
    {
     "part": "title",
     "text": "How the failing tests get fixed",
     "start": 2.931,
     "end": 4.766
    },
    {
     "part": "body",
     "n": 1,
     "text": "The agent acts on the failing tests through tool calls: Claude requests them, the SDK runs each requested tool, and the results feed back to Claude.",
     "start": 5.116,
     "end": 15.185
    },
    {
     "part": "body",
     "n": 2,
     "text": "Claude determines which tools to call based on the task, but you control whether those calls are allowed to execute.",
     "start": 15.535,
     "end": 22.682
    },
    {
     "part": "body",
     "n": 3,
     "text": "The fourth lesson shows how.",
     "start": 22.882,
     "end": 24.503
    },
    {
     "part": "after",
     "bridge": true,
     "text": "That's the end of this lesson.",
     "start": 24.853,
     "end": 26.453
    }
   ]
  }
 ]
};
