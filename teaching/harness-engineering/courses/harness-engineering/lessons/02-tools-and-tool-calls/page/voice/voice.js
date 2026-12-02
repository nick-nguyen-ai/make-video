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
   "duration": 20.38,
   "sha256": "42cc08ba257f111ad9c09f03f1c672787db9be6fbe61239ac938a9f7842111b5",
   "key": "4ba7bd1e0e100c8d9ecc8bff1be7868204e1815d88d69326d34cd93cf2a44eec",
   "card": "Text is not enough. The agent from the first lesson has to fix the failing tests. It must run the tests, open the files and edit the code. Tools give your agent the ability to take action, and without tools Claude can only respond with text.",
   "after": "Next, we look at the built-in tools for the failing tests."
  },
  {
   "step": 2,
   "title": "Built-in tools for failing tests",
   "text": "We just saw that text alone is not enough. Built-in tools for failing tests. The SDK includes the same built-in tools that power Claude Code. The file operation tools Read, Edit, and Write read, modify, and create files. The execution tool Bash runs shell commands, scripts, and git operations. In the example, in turn 1 Claude calls Bash to run npm test. Now let's see how Claude asks and the SDK runs.",
   "file": "voice/step-02.mp3",
   "duration": 29.99,
   "sha256": "78c3ab679c929d61ef3a7b64610bf2edca9100a62d7fd82b28a9aba733f8057f",
   "key": "62d06de47cc3cf3ab4afe5e80decc1bea7687beba04ddb0a869de9aa81dae325",
   "before": "We just saw that text alone is not enough.",
   "card": "Built-in tools for failing tests. The SDK includes the same built-in tools that power Claude Code. The file operation tools Read, Edit, and Write read, modify, and create files. The execution tool Bash runs shell commands, scripts, and git operations. In the example, in turn 1 Claude calls Bash to run npm test.",
   "after": "Now let's see how Claude asks and the SDK runs."
  },
  {
   "step": 3,
   "title": "Claude asks, the SDK runs",
   "text": "Earlier, we saw the built-in tools that read, edit and run. Claude asks, the SDK runs. Claude evaluates the current state and may respond with text, request one or more tool calls, or both. The SDK runs each requested tool and collects the results, and each set of tool results feeds back to Claude for the next decision. Each run of the failing tests comes back to Claude this way. Let's turn to how descriptions steer the calls.",
   "file": "voice/step-03.mp3",
   "duration": 28.69,
   "sha256": "871742ca3fc612b9ca816a5826eb238e0951d0f731287bc46a0f9fdf6b7de135",
   "key": "62c0000c417997571e2ec9cf7916472694b9b4de13a175125ad6e6272d285de6",
   "before": "Earlier, we saw the built-in tools that read, edit and run.",
   "card": "Claude asks, the SDK runs. Claude evaluates the current state and may respond with text, request one or more tool calls, or both. The SDK runs each requested tool and collects the results, and each set of tool results feeds back to Claude for the next decision. Each run of the failing tests comes back to Claude this way.",
   "after": "Let's turn to how descriptions steer the calls."
  },
  {
   "step": 4,
   "title": "Descriptions steer the calls",
   "text": "So far we saw Claude ask while the SDK runs the tools. Descriptions steer the calls. Tool descriptions and specs are loaded into the agent's context, so they can collectively steer agents toward effective tool-calling behaviors. Avoid ambiguity by clearly describing expected inputs and outputs. A tool that runs the failing tests needs such a description too. Coming up, tools should be clear and distinct.",
   "file": "voice/step-04.mp3",
   "duration": 28.17,
   "sha256": "5c459d84597a052661eb295ccdbc082166b987759fd5292c793e6bc2d709de71",
   "key": "19be94de56f250461f0e3883063af1fb1d867d9c2cb5de842b43afa790d05d4e",
   "before": "So far we saw Claude ask while the SDK runs the tools.",
   "card": "Descriptions steer the calls. Tool descriptions and specs are loaded into the agent's context, so they can collectively steer agents toward effective tool-calling behaviors. Avoid ambiguity by clearly describing expected inputs and outputs. A tool that runs the failing tests needs such a description too.",
   "after": "Coming up, tools should be clear and distinct."
  },
  {
   "step": 5,
   "title": "Clear, distinct tools",
   "text": "We just saw that tool descriptions steer the calls. Clear, distinct tools. More tools do not always lead to better outcomes. Each tool you build should have a clear, distinct purpose. Too many tools or overlapping tools can distract agents from pursuing efficient strategies. The failing tests need a way to run the tests and a way to change the code. Next, we look at returning only what matters.",
   "file": "voice/step-05.mp3",
   "duration": 26.49,
   "sha256": "95b5d569c742ebe5b4426a75b64c1eb0ee0a925e9fb91b3c80dbac3eaac4088a",
   "key": "253754f2332285bad26ae235a9c6846afe4d90588840b252be39e42c98706c62",
   "before": "We just saw that tool descriptions steer the calls.",
   "card": "Clear, distinct tools. More tools do not always lead to better outcomes. Each tool you build should have a clear, distinct purpose. Too many tools or overlapping tools can distract agents from pursuing efficient strategies. The failing tests need a way to run the tests and a way to change the code.",
   "after": "Next, we look at returning only what matters."
  },
  {
   "step": 6,
   "title": "Return what matters",
   "text": "Earlier, we saw that each tool needs a clear, distinct purpose. Return what matters. Tool implementations should return only high signal information back to agents and prioritize contextual relevance over flexibility. In the example, instead of a read_logs tool, the source suggests a search_logs tool which only returns relevant log lines and some surrounding context. The same advice holds for a tool that runs the failing tests. Finally, we see how the failing tests get fixed.",
   "file": "voice/step-06.mp3",
   "duration": 32.59,
   "sha256": "36d8ca7fd181ea7f0246b40e7cd64c2beca78c156e0f3d133fe40524772b669d",
   "key": "18ee5a4d7debdc922631fab480ddad188443ca565bc4d7a25fb8c49b6c96ff0d",
   "before": "Earlier, we saw that each tool needs a clear, distinct purpose.",
   "card": "Return what matters. Tool implementations should return only high signal information back to agents and prioritize contextual relevance over flexibility. In the example, instead of a read_logs tool, the source suggests a search_logs tool which only returns relevant log lines and some surrounding context. The same advice holds for a tool that runs the failing tests.",
   "after": "Finally, we see how the failing tests get fixed."
  },
  {
   "step": 7,
   "title": "How the failing tests get fixed",
   "text": "We just saw that tools should return what matters. How the failing tests get fixed. The agent acts on the failing tests through tool calls: Claude requests them, the SDK runs each requested tool, and the results feed back to Claude. Claude determines which tools to call based on the task, but you control whether those calls are allowed to execute. The fourth lesson shows how. That's the end of this lesson.",
   "file": "voice/step-07.mp3",
   "duration": 26.77,
   "sha256": "eee14b71077a7699a626508e17c1f1fb9fd916fe10a10bc88d7d27034ff52cad",
   "key": "62673ec20d48b6eb92a08612017fecd9c9ca324889cbdfc16e7617c70fc44451",
   "before": "We just saw that tools should return what matters.",
   "card": "How the failing tests get fixed. The agent acts on the failing tests through tool calls: Claude requests them, the SDK runs each requested tool, and the results feed back to Claude. Claude determines which tools to call based on the task, but you control whether those calls are allowed to execute. The fourth lesson shows how.",
   "after": "That's the end of this lesson."
  }
 ]
};
