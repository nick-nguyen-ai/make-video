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
   "title": "Fix the failing tests",
   "text": "Fix the failing tests. Your project has failing tests, and you ask an agent to fix them. Something has to run the tests, read the code and change it. Tools give your agent the ability to take action, and without tools Claude can only respond with text. Next, we see a model that is given tools.",
   "file": "voice/step-01.mp3",
   "duration": 19.53,
   "sha256": "e5a82bada846a2c60b44f7bcbd2e5463fb9990dd3e0ea0d25fef45a573100b5f",
   "key": "78abafa6a0c53327ec7c2cd3ff1af3006e1da074fe373ec5f56c94eed6745fb8",
   "card": "Fix the failing tests. Your project has failing tests, and you ask an agent to fix them. Something has to run the tests, read the code and change it. Tools give your agent the ability to take action, and without tools Claude can only respond with text.",
   "after": "Next, we see a model that is given tools.",
   "sentences": [
    {
     "part": "title",
     "text": "Fix the failing tests",
     "start": 0.0,
     "end": 1.429
    },
    {
     "part": "body",
     "n": 1,
     "text": "Your project has failing tests, and you ask an agent to fix them.",
     "start": 1.779,
     "end": 5.747
    },
    {
     "part": "body",
     "n": 2,
     "text": "Something has to run the tests, read the code and change it.",
     "start": 5.947,
     "end": 9.361
    },
    {
     "part": "body",
     "n": 3,
     "text": "Tools give your agent the ability to take action, and without tools Claude can only respond with text.",
     "start": 9.711,
     "end": 16.623
    },
    {
     "part": "after",
     "bridge": true,
     "text": "Next, we see a model that is given tools.",
     "start": 16.973,
     "end": 19.511
    }
   ]
  },
  {
   "step": 2,
   "title": "A model with tools",
   "text": "We just saw the failing tests and an agent asked to fix them. A model with tools. The basic building block of agentic systems is an LLM enhanced with augmentations such as retrieval, tools, and memory. With tools, Claude can read files, run commands, search code, and interact with external services. Those are the actions the failing tests need. Let's turn to the difference between an agent and a workflow.",
   "file": "voice/step-02.mp3",
   "duration": 27.56,
   "sha256": "793043e6516de033ab11d23342f0a932b5c5d6f0228c57c972101f53ae2b297d",
   "key": "6d720eb9e0e31afab384fd4b682fdd401d075a66c9a9fd44d88e8030f4727ffa",
   "before": "We just saw the failing tests and an agent asked to fix them.",
   "card": "A model with tools. The basic building block of agentic systems is an LLM enhanced with augmentations such as retrieval, tools, and memory. With tools, Claude can read files, run commands, search code, and interact with external services. Those are the actions the failing tests need.",
   "after": "Let's turn to the difference between an agent and a workflow.",
   "sentences": [
    {
     "part": "before",
     "bridge": true,
     "text": "We just saw the failing tests and an agent asked to fix them.",
     "start": 0.0,
     "end": 3.627
    },
    {
     "part": "title",
     "text": "A model with tools",
     "start": 3.977,
     "end": 5.193
    },
    {
     "part": "body",
     "n": 1,
     "text": "The basic building block of agentic systems is an LLM enhanced with augmentations such as retrieval, tools, and memory.",
     "start": 5.543,
     "end": 14.396
    },
    {
     "part": "body",
     "n": 2,
     "text": "With tools, Claude can read files, run commands, search code, and interact with external services.",
     "start": 14.746,
     "end": 21.274
    },
    {
     "part": "body",
     "n": 3,
     "text": "Those are the actions the failing tests need.",
     "start": 21.474,
     "end": 23.927
    },
    {
     "part": "after",
     "bridge": true,
     "text": "Let's turn to the difference between an agent and a workflow.",
     "start": 24.277,
     "end": 27.541
    }
   ]
  },
  {
   "step": 3,
   "title": "An agent, not a workflow",
   "text": "Earlier, we saw a model with tools to act. An agent, not a workflow. Workflows are systems where LLMs and tools are orchestrated through predefined code paths. Agents are systems where LLMs dynamically direct their own processes and tool usage, and keep control over how they accomplish tasks. In this course, an agent fixes the failing tests. Next, we meet the harness itself.",
   "file": "voice/step-03.mp3",
   "duration": 26.26,
   "sha256": "994eb31362837064e47e7521377284fbea736c75662b8825a9c2dd8dff6beb90",
   "key": "582c434b0842c38273bc016bc3f3357dd758cbd36b5cb890677683dd6e42f4d1",
   "before": "Earlier, we saw a model with tools to act.",
   "card": "An agent, not a workflow. Workflows are systems where LLMs and tools are orchestrated through predefined code paths. Agents are systems where LLMs dynamically direct their own processes and tool usage, and keep control over how they accomplish tasks. In this course, an agent fixes the failing tests.",
   "after": "Next, we meet the harness itself.",
   "sentences": [
    {
     "part": "before",
     "bridge": true,
     "text": "Earlier, we saw a model with tools to act.",
     "start": 0.0,
     "end": 2.496
    },
    {
     "part": "title",
     "text": "An agent, not a workflow",
     "start": 2.846,
     "end": 4.467
    },
    {
     "part": "body",
     "n": 1,
     "text": "Workflows are systems where LLMs and tools are orchestrated through predefined code paths.",
     "start": 4.817,
     "end": 10.983
    },
    {
     "part": "body",
     "n": 2,
     "text": "Agents are systems where LLMs dynamically direct their own processes and tool usage, and keep control over how they accomplish tasks.",
     "start": 11.333,
     "end": 20.89
    },
    {
     "part": "body",
     "n": 3,
     "text": "In this course, an agent fixes the failing tests.",
     "start": 21.09,
     "end": 24.013
    },
    {
     "part": "after",
     "bridge": true,
     "text": "Next, we meet the harness itself.",
     "start": 24.363,
     "end": 26.24
    }
   ]
  },
  {
   "step": 4,
   "title": "Meet the harness",
   "text": "So far we saw that an agent directs its own process. Meet the harness. An agent harness, or scaffold, is the system that enables a model to act as an agent: it processes inputs, orchestrates tool calls, and returns results. When an agent is evaluated, the harness and the model are evaluated working together. The agent that fixes the failing tests is Claude in such a harness. Coming up, we see that Claude Code is a harness.",
   "file": "voice/step-04.mp3",
   "duration": 29.46,
   "sha256": "b02242fd83173fbb4c04ac457746c3f32c59a428c3122538ed435beead5ef296",
   "key": "b809763aeae2fc26f91064e77c7cbad874b30a93ef2481d3d9115c9790a66c0d",
   "before": "So far we saw that an agent directs its own process.",
   "card": "Meet the harness. An agent harness, or scaffold, is the system that enables a model to act as an agent: it processes inputs, orchestrates tool calls, and returns results. When an agent is evaluated, the harness and the model are evaluated working together. The agent that fixes the failing tests is Claude in such a harness.",
   "after": "Coming up, we see that Claude Code is a harness.",
   "sentences": [
    {
     "part": "before",
     "bridge": true,
     "text": "So far we saw that an agent directs its own process.",
     "start": 0.0,
     "end": 3.605
    },
    {
     "part": "title",
     "text": "Meet the harness",
     "start": 3.955,
     "end": 5.022
    },
    {
     "part": "body",
     "n": 1,
     "text": "An agent harness, or scaffold, is the system that enables a model to act as an agent: it processes inputs, orchestrates tool calls, and returns results.",
     "start": 5.372,
     "end": 16.167
    },
    {
     "part": "body",
     "n": 2,
     "text": "When an agent is evaluated, the harness and the model are evaluated working together.",
     "start": 16.517,
     "end": 21.999
    },
    {
     "part": "body",
     "n": 3,
     "text": "The agent that fixes the failing tests is Claude in such a harness.",
     "start": 22.199,
     "end": 26.445
    },
    {
     "part": "after",
     "bridge": true,
     "text": "Coming up, we see that Claude Code is a harness.",
     "start": 26.795,
     "end": 29.44
    }
   ]
  },
  {
   "step": 5,
   "title": "Claude Code is a harness",
   "text": "We just met the harness that lets a model act as an agent. Claude Code is a harness. Claude Code is a flexible agent harness. The Agent SDK lets you embed Claude Code's autonomous agent loop in your own applications. In this course, the failing tests example comes from the documentation of that SDK. Now let's see the loop at a glance.",
   "file": "voice/step-05.mp3",
   "duration": 23.4,
   "sha256": "02afa54b5fb1c3efe82f92e4eb46f68a37c064524045b4ba4905dd085fbce03a",
   "key": "57412c8d4a33c51e55d65825c15e565ce2c001eed09046fb123093a72a905580",
   "before": "We just met the harness that lets a model act as an agent.",
   "card": "Claude Code is a harness. Claude Code is a flexible agent harness. The Agent SDK lets you embed Claude Code's autonomous agent loop in your own applications. In this course, the failing tests example comes from the documentation of that SDK.",
   "after": "Now let's see the loop at a glance.",
   "sentences": [
    {
     "part": "before",
     "bridge": true,
     "text": "We just met the harness that lets a model act as an agent.",
     "start": 0.0,
     "end": 3.563
    },
    {
     "part": "title",
     "text": "Claude Code is a harness",
     "start": 3.913,
     "end": 5.385
    },
    {
     "part": "body",
     "n": 1,
     "text": "Claude Code is a flexible agent harness.",
     "start": 5.735,
     "end": 8.423
    },
    {
     "part": "body",
     "n": 2,
     "text": "The Agent SDK lets you embed Claude Code's autonomous agent loop in your own applications.",
     "start": 8.623,
     "end": 15.215
    },
    {
     "part": "body",
     "n": 3,
     "text": "In this course, the failing tests example comes from the documentation of that SDK.",
     "start": 15.565,
     "end": 21.282
    },
    {
     "part": "after",
     "bridge": true,
     "text": "Now let's see the loop at a glance.",
     "start": 21.632,
     "end": 23.381
    }
   ]
  },
  {
   "step": 6,
   "title": "The loop at a glance",
   "text": "Earlier, Claude Code was shown as a flexible agent harness. The loop at a glance. In the SDK's execution loop, Claude evaluates the prompt, calls tools to take action, receives the results, and repeats until the task is complete. The SDK runs each requested tool and collects the results, and each set of tool results feeds back to Claude for the next decision. Here the prompt asks Claude to fix the failing tests. Next, we follow the turns for the failing tests.",
   "file": "voice/step-06.mp3",
   "duration": 30.98,
   "sha256": "f978cbcd17bd591e1e0255430e958075d7573a6975cea3b32d5f9ef648ef27c6",
   "key": "db2cc3abb7fc89ba5fe56cc4f1d9c0a3809f4c4ebec57dbb6e06a10762cb8085",
   "before": "Earlier, Claude Code was shown as a flexible agent harness.",
   "card": "The loop at a glance. In the SDK's execution loop, Claude evaluates the prompt, calls tools to take action, receives the results, and repeats until the task is complete. The SDK runs each requested tool and collects the results, and each set of tool results feeds back to Claude for the next decision. Here the prompt asks Claude to fix the failing tests.",
   "after": "Next, we follow the turns for the failing tests.",
   "sentences": [
    {
     "part": "before",
     "bridge": true,
     "text": "Earlier, Claude Code was shown as a flexible agent harness.",
     "start": 0.0,
     "end": 3.755
    },
    {
     "part": "title",
     "text": "The loop at a glance",
     "start": 4.105,
     "end": 5.257
    },
    {
     "part": "body",
     "n": 1,
     "text": "In the SDK's execution loop, Claude evaluates the prompt, calls tools to take action, receives the results, and repeats until the task is complete.",
     "start": 5.607,
     "end": 15.697
    },
    {
     "part": "body",
     "n": 2,
     "text": "The SDK runs each requested tool and collects the results, and each set of tool results feeds back to Claude for the next decision.",
     "start": 16.047,
     "end": 24.773
    },
    {
     "part": "body",
     "n": 3,
     "text": "Here the prompt asks Claude to fix the failing tests.",
     "start": 24.973,
     "end": 27.938
    },
    {
     "part": "after",
     "bridge": true,
     "text": "Next, we follow the turns for the failing tests.",
     "start": 28.288,
     "end": 30.955
    }
   ]
  },
  {
   "step": 7,
   "title": "Turns for the failing tests",
   "text": "We just saw the loop evaluate, call tools and repeat. Turns for the failing tests. A turn is one pass through the loop: Claude produces output, and if it includes tool calls, the SDK executes them and the results feed back to Claude automatically. In the example, in turn 1 Claude calls Bash to run npm test. In the example, the session took four turns: three with tool calls and one final text-only response. Finally, we see how the loop ends.",
   "file": "voice/step-07.mp3",
   "duration": 30.59,
   "sha256": "9b31c019964eac4b18327d18accc6b99b1c426b90e4f5b76448e20bea421740e",
   "key": "f72875c51b040343e934f843e00c7625db5e0743f2fc523ac6e46842f7e268a5",
   "before": "We just saw the loop evaluate, call tools and repeat.",
   "card": "Turns for the failing tests. A turn is one pass through the loop: Claude produces output, and if it includes tool calls, the SDK executes them and the results feed back to Claude automatically. In the example, in turn 1 Claude calls Bash to run npm test. In the example, the session took four turns: three with tool calls and one final text-only response.",
   "after": "Finally, we see how the loop ends.",
   "sentences": [
    {
     "part": "before",
     "bridge": true,
     "text": "We just saw the loop evaluate, call tools and repeat.",
     "start": 0.0,
     "end": 3.179
    },
    {
     "part": "title",
     "text": "Turns for the failing tests",
     "start": 3.529,
     "end": 5.107
    },
    {
     "part": "body",
     "n": 1,
     "text": "A turn is one pass through the loop: Claude produces output, and if it includes tool calls, the SDK executes them and the results feed back to Claude automatically.",
     "start": 5.457,
     "end": 16.487
    },
    {
     "part": "body",
     "n": 2,
     "text": "In the example, in turn 1 Claude calls Bash to run npm test.",
     "start": 16.837,
     "end": 21.381
    },
    {
     "part": "body",
     "n": 3,
     "text": "In the example, the session took four turns: three with tool calls and one final text-only response.",
     "start": 21.581,
     "end": 28.322
    },
    {
     "part": "after",
     "bridge": true,
     "text": "Finally, we see how the loop ends.",
     "start": 28.672,
     "end": 30.571
    }
   ]
  },
  {
   "step": 8,
   "title": "Failing tests: the loop ends",
   "text": "Earlier, we followed the turns for the failing tests. Failing tests: the loop ends. Claude continues calling tools and processing results until it produces a response with no tool calls. In the example, the final turn is a text-only response from Claude with no tool calls. An agent harness orchestrates those tool calls. The last lesson shows a budget for the loop. That's the end of this lesson.",
   "file": "voice/step-08.mp3",
   "duration": 26.16,
   "sha256": "715accc33a87b2a72c0f2371d32a41149c2aceb6a1bae3b7a3b425437ab922ae",
   "key": "424d15188b7a64432ad357fdca3717415c03e3cba9d1b4f49cfe8768b64f52ee",
   "before": "Earlier, we followed the turns for the failing tests.",
   "card": "Failing tests: the loop ends. Claude continues calling tools and processing results until it produces a response with no tool calls. In the example, the final turn is a text-only response from Claude with no tool calls. An agent harness orchestrates those tool calls. The last lesson shows a budget for the loop.",
   "after": "That's the end of this lesson.",
   "sentences": [
    {
     "part": "before",
     "bridge": true,
     "text": "Earlier, we followed the turns for the failing tests.",
     "start": 0.0,
     "end": 2.837
    },
    {
     "part": "title",
     "text": "Failing tests: the loop ends",
     "start": 3.187,
     "end": 4.958
    },
    {
     "part": "body",
     "n": 1,
     "text": "Claude continues calling tools and processing results until it produces a response with no tool calls.",
     "start": 5.308,
     "end": 12.156
    },
    {
     "part": "body",
     "n": 2,
     "text": "In the example, the final turn is a text-only response from Claude with no tool calls.",
     "start": 12.356,
     "end": 18.223
    },
    {
     "part": "body",
     "n": 3,
     "text": "An agent harness orchestrates those tool calls.",
     "start": 18.573,
     "end": 21.581
    },
    {
     "part": "body",
     "n": 4,
     "text": "The last lesson shows a budget for the loop.",
     "start": 21.781,
     "end": 24.191
    },
    {
     "part": "after",
     "bridge": true,
     "text": "That's the end of this lesson.",
     "start": 24.541,
     "end": 26.141
    }
   ]
  }
 ]
};
