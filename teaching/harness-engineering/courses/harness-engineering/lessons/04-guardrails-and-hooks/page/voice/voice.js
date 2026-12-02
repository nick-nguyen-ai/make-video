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
   "title": "More than the failing tests",
   "text": "More than the failing tests. While it fixes the failing tests, the agent could also edit a file you never meant it to touch. The autonomous nature of agents means higher costs and the potential for compounding errors, so the source recommends extensive testing in sandboxed environments along with the appropriate guardrails. Next, we see that you decide what may run.",
   "file": "voice/step-01.mp3",
   "duration": 23.64,
   "sha256": "80f8c4ec5a0aa5c18ce053a6ba0ec56c565f051c36d5471df1dbac7ee8d268b1",
   "key": "cccaecc5ca1a73ca8ae550cadf06e2b2a639346087e4fee0602c8e3568aef134",
   "card": "More than the failing tests. While it fixes the failing tests, the agent could also edit a file you never meant it to touch. The autonomous nature of agents means higher costs and the potential for compounding errors, so the source recommends extensive testing in sandboxed environments along with the appropriate guardrails.",
   "after": "Next, we see that you decide what may run."
  },
  {
   "step": 2,
   "title": "You decide what may run",
   "text": "We just saw that the agent could touch more than the failing tests. You decide what may run. Claude determines which tools to call based on the task, but you control whether those calls are allowed to execute. Claude Code uses a tiered permission system to balance power and safety. The calls for the failing tests pass through it. Now let's see reading and editing the tests.",
   "file": "voice/step-02.mp3",
   "duration": 23.93,
   "sha256": "3379e50c0d32e054c7dccd4a5a9818c122bad57465f5ce69801868cc788f6adf",
   "key": "0fa51699594f80f2e13db97b3c3d1743c7b2d8310afc88ad079ddab5dddd2f0c",
   "before": "We just saw that the agent could touch more than the failing tests.",
   "card": "You decide what may run. Claude determines which tools to call based on the task, but you control whether those calls are allowed to execute. Claude Code uses a tiered permission system to balance power and safety. The calls for the failing tests pass through it.",
   "after": "Now let's see reading and editing the tests."
  },
  {
   "step": 3,
   "title": "Reading and editing the tests",
   "text": "Earlier, we saw that you decide what may run. Reading and editing the tests. Read-only tools such as file reads and Grep need no approval within the working directory and additional directories. File modification needs approval except files such as Claude Code's own plan and auto memory files. Reading the failing tests and changing the code fall in different tiers. Let's turn to allow rules.",
   "file": "voice/step-03.mp3",
   "duration": 26.68,
   "sha256": "7b09f3d80d4a4801ad4d5a5889accba93fee9458224f11473af7464a54bc912e",
   "key": "a5aeebb1e408820e33b5181f8eaced8bf276654ca36be6820ac42543e53c7da0",
   "before": "Earlier, we saw that you decide what may run.",
   "card": "Reading and editing the tests. Read-only tools such as file reads and Grep need no approval within the working directory and additional directories. File modification needs approval except files such as Claude Code's own plan and auto memory files. Reading the failing tests and changing the code fall in different tiers.",
   "after": "Let's turn to allow rules."
  },
  {
   "step": 4,
   "title": "Allow rules",
   "text": "So far we saw reading and editing fall in different tiers. Allow rules. You can scope individual tools with rules like \"Bash(npm *)\" to auto-approve specific commands. Such a rule lets the agent run npm test for the failing tests without asking. Coming up, deny rules.",
   "file": "voice/step-04.mp3",
   "duration": 20.69,
   "sha256": "59a48f06481bfaa9782c6cb5983fe12111f5bd9821011364ae84b4f8e7d2d354",
   "key": "51941e6d38b7dbbc28aea44d29755b002a246d47c76a6de08b62d10ddfab40dd",
   "before": "So far we saw reading and editing fall in different tiers.",
   "card": "Allow rules. You can scope individual tools with rules like \"Bash(npm *)\" to auto-approve specific commands. Such a rule lets the agent run npm test for the failing tests without asking.",
   "after": "Coming up, deny rules."
  },
  {
   "step": 5,
   "title": "Deny rules",
   "text": "We just saw allow rules approve specific commands. Deny rules. disallowed_tools / disallowedTools blocks listed tools, regardless of other settings. Picture a tool you never want near the failing tests. Next, we look at permission modes.",
   "file": "voice/step-05.mp3",
   "duration": 16.4,
   "sha256": "c6064947e71ffa214d7aa28db2bbd08135d736c725679b036663e06d66f102be",
   "key": "59b9e61c78a02ab22f139a8f5add092c4a209e4d3399bfca35ef2942295e6f77",
   "before": "We just saw allow rules approve specific commands.",
   "card": "Deny rules. disallowed_tools / disallowedTools blocks listed tools, regardless of other settings. Picture a tool you never want near the failing tests.",
   "after": "Next, we look at permission modes."
  },
  {
   "step": 6,
   "title": "Permission modes",
   "text": "Earlier, we saw deny rules block listed tools. Permission modes. Claude Code supports several permission modes that control how it approves tool calls. In the plan mode, Claude reads files and runs read-only shell commands to explore but does not edit your source files. Picture the agent studying the failing tests in that mode. Now let's see hooks around the failing tests.",
   "file": "voice/step-06.mp3",
   "duration": 25.04,
   "sha256": "0f31d0c958626fb5442033b7431f51db46fb2291c3f0612b0ca51758dee7292a",
   "key": "5ea40d377bef0f88e73a64babe3286ea08eac67299aafc7734248d0fd2497a92",
   "before": "Earlier, we saw deny rules block listed tools.",
   "card": "Permission modes. Claude Code supports several permission modes that control how it approves tool calls. In the plan mode, Claude reads files and runs read-only shell commands to explore but does not edit your source files. Picture the agent studying the failing tests in that mode.",
   "after": "Now let's see hooks around the failing tests."
  },
  {
   "step": 7,
   "title": "Hooks around the failing tests",
   "text": "We just saw permission modes control how calls are approved. Hooks around the failing tests. Hooks are user-defined shell commands that Claude Code runs at specific points in its lifecycle. The PreToolUse event fires before a tool call executes and can block it. That includes a call made for the failing tests. Finally, we see a hook that blocks an action in every permission mode.",
   "file": "voice/step-07.mp3",
   "duration": 25.68,
   "sha256": "9c41a7f8f7b3f78e621a1527c8ebaa7d5d4bfdf53fb72285a905b3b858a592fc",
   "key": "0c61913864a54396e23990f85e397db57c805011633b36731795d386c9f408df",
   "before": "We just saw permission modes control how calls are approved.",
   "card": "Hooks around the failing tests. Hooks are user-defined shell commands that Claude Code runs at specific points in its lifecycle. The PreToolUse event fires before a tool call executes and can block it. That includes a call made for the failing tests.",
   "after": "Finally, we see a hook that blocks an action in every permission mode."
  },
  {
   "step": 8,
   "title": "PreToolUse hooks fire in every mode",
   "text": "Earlier, we saw hooks that run at points in the lifecycle. PreToolUse hooks fire in every mode. To block an action regardless of what Claude decides, use a PreToolUse hook instead of CLAUDE.md or auto memory. PreToolUse hooks fire before any permission-mode check, in every permission mode. Picture such a hook guarding the failing tests. That's the end of this lesson.",
   "file": "voice/step-08.mp3",
   "duration": 25.78,
   "sha256": "7c8cfb10eab3bd0a9fe97464fbec126c055127fc0a4b03a01f21d38ed84480af",
   "key": "a05d9cb240d52452b5c4407bd15518439e9912204805149310880a6df8f368d9",
   "before": "Earlier, we saw hooks that run at points in the lifecycle.",
   "card": "PreToolUse hooks fire in every mode. To block an action regardless of what Claude decides, use a PreToolUse hook instead of CLAUDE.md or auto memory. PreToolUse hooks fire before any permission-mode check, in every permission mode. Picture such a hook guarding the failing tests.",
   "after": "That's the end of this lesson."
  }
 ]
};
