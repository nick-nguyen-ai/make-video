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
   "duration": 20.29,
   "sha256": "e5a82bada846a2c60b44f7bcbd2e5463fb9990dd3e0ea0d25fef45a573100b5f",
   "key": "4857f6949417ee1f22a0db0deeadbdfc044a7e52e5cec7af61bd1a93cf4a2a4b",
   "card": "Fix the failing tests. Your project has failing tests, and you ask an agent to fix them. Something has to run the tests, read the code and change it. Tools give your agent the ability to take action, and without tools Claude can only respond with text.",
   "after": "Next, we see a model that is given tools."
  },
  {
   "step": 2,
   "title": "A model with tools",
   "text": "We just saw the failing tests and an agent asked to fix them. A model with tools. The basic building block of agentic systems is an LLM enhanced with augmentations such as retrieval, tools, and memory. With tools, Claude can read files, run commands, search code, and interact with external services. Those are the actions the failing tests need. Let's turn to the difference between an agent and a workflow.",
   "file": "voice/step-02.mp3",
   "duration": 28.32,
   "sha256": "793043e6516de033ab11d23342f0a932b5c5d6f0228c57c972101f53ae2b297d",
   "key": "df342d29ba69ea65dacca2ce20c759ac849c247d095cc34d299c48c056211f76",
   "before": "We just saw the failing tests and an agent asked to fix them.",
   "card": "A model with tools. The basic building block of agentic systems is an LLM enhanced with augmentations such as retrieval, tools, and memory. With tools, Claude can read files, run commands, search code, and interact with external services. Those are the actions the failing tests need.",
   "after": "Let's turn to the difference between an agent and a workflow."
  },
  {
   "step": 3,
   "title": "An agent, not a workflow",
   "text": "Earlier, we saw a model with tools to act. An agent, not a workflow. Workflows are systems where LLMs and tools are orchestrated through predefined code paths. Agents are systems where LLMs dynamically direct their own processes and tool usage, and keep control over how they accomplish tasks. In this course, an agent fixes the failing tests. Next, we meet the harness itself.",
   "file": "voice/step-03.mp3",
   "duration": 26.64,
   "sha256": "994eb31362837064e47e7521377284fbea736c75662b8825a9c2dd8dff6beb90",
   "key": "0de0b866bd83a6f6d0246d143f9eea0228068ac1d1993b2ca11b7f1fd9369707",
   "before": "Earlier, we saw a model with tools to act.",
   "card": "An agent, not a workflow. Workflows are systems where LLMs and tools are orchestrated through predefined code paths. Agents are systems where LLMs dynamically direct their own processes and tool usage, and keep control over how they accomplish tasks. In this course, an agent fixes the failing tests.",
   "after": "Next, we meet the harness itself."
  },
  {
   "step": 4,
   "title": "Meet the harness",
   "text": "So far we saw that an agent directs its own process. Meet the harness. An agent harness, or scaffold, is the system that enables a model to act as an agent: it processes inputs, orchestrates tool calls, and returns results. When an agent is evaluated, the harness and the model are evaluated working together. The agent that fixes the failing tests is Claude in such a harness. Coming up, we see that Claude Code is a harness.",
   "file": "voice/step-04.mp3",
   "duration": 29.65,
   "sha256": "b02242fd83173fbb4c04ac457746c3f32c59a428c3122538ed435beead5ef296",
   "key": "5188d0a6f1d7f0336319f9c06d368ddbe83cbb1c776fbeec55e7e99cb71279b6",
   "before": "So far we saw that an agent directs its own process.",
   "card": "Meet the harness. An agent harness, or scaffold, is the system that enables a model to act as an agent: it processes inputs, orchestrates tool calls, and returns results. When an agent is evaluated, the harness and the model are evaluated working together. The agent that fixes the failing tests is Claude in such a harness.",
   "after": "Coming up, we see that Claude Code is a harness."
  },
  {
   "step": 5,
   "title": "Claude Code is a harness",
   "text": "We just met the harness that lets a model act as an agent. Claude Code is a harness. Claude Code is a flexible agent harness. The Agent SDK lets you embed Claude Code's autonomous agent loop in your own applications. In this course, the failing tests example comes from the documentation of that SDK. Now let's see the loop at a glance.",
   "file": "voice/step-05.mp3",
   "duration": 23.48,
   "sha256": "02afa54b5fb1c3efe82f92e4eb46f68a37c064524045b4ba4905dd085fbce03a",
   "key": "21a594acb0355a3c78170608fc3d9b77313db75666476087afbbe4bf12ad5e61",
   "before": "We just met the harness that lets a model act as an agent.",
   "card": "Claude Code is a harness. Claude Code is a flexible agent harness. The Agent SDK lets you embed Claude Code's autonomous agent loop in your own applications. In this course, the failing tests example comes from the documentation of that SDK.",
   "after": "Now let's see the loop at a glance."
  },
  {
   "step": 6,
   "title": "The loop at a glance",
   "text": "Earlier, Claude Code was shown as a flexible agent harness. The loop at a glance. In the SDK's execution loop, Claude evaluates the prompt, calls tools to take action, receives the results, and repeats until the task is complete. The SDK runs each requested tool and collects the results, and each set of tool results feeds back to Claude for the next decision. Here the prompt asks Claude to fix the failing tests. Next, we follow the turns for the failing tests.",
   "file": "voice/step-06.mp3",
   "duration": 31.48,
   "sha256": "f978cbcd17bd591e1e0255430e958075d7573a6975cea3b32d5f9ef648ef27c6",
   "key": "abbd4641845bd3e6c1383dda181dc701afb362119d49546dc0e68cfb9adc8471",
   "before": "Earlier, Claude Code was shown as a flexible agent harness.",
   "card": "The loop at a glance. In the SDK's execution loop, Claude evaluates the prompt, calls tools to take action, receives the results, and repeats until the task is complete. The SDK runs each requested tool and collects the results, and each set of tool results feeds back to Claude for the next decision. Here the prompt asks Claude to fix the failing tests.",
   "after": "Next, we follow the turns for the failing tests."
  },
  {
   "step": 7,
   "title": "Turns for the failing tests",
   "text": "We just saw the loop evaluate, call tools and repeat. Turns for the failing tests. A turn is one pass through the loop: Claude produces output, and if it includes tool calls, the SDK executes them and the results feed back to Claude automatically. In the example, in turn 1 Claude calls Bash to run npm test. In the example, the session took four turns: three with tool calls and one final text-only response. Finally, we see how the loop ends.",
   "file": "voice/step-07.mp3",
   "duration": 31.67,
   "sha256": "9b31c019964eac4b18327d18accc6b99b1c426b90e4f5b76448e20bea421740e",
   "key": "9b8e5fdc3c00d4b4b04c7ce7499ac2ce06bc7c2d0d67164fe251153db327a103",
   "before": "We just saw the loop evaluate, call tools and repeat.",
   "card": "Turns for the failing tests. A turn is one pass through the loop: Claude produces output, and if it includes tool calls, the SDK executes them and the results feed back to Claude automatically. In the example, in turn 1 Claude calls Bash to run npm test. In the example, the session took four turns: three with tool calls and one final text-only response.",
   "after": "Finally, we see how the loop ends."
  },
  {
   "step": 8,
   "title": "Failing tests: the loop ends",
   "text": "Earlier, we followed the turns for the failing tests. Failing tests: the loop ends. Claude continues calling tools and processing results until it produces a response with no tool calls. In the example, the final turn is a text-only response from Claude with no tool calls. An agent harness orchestrates those tool calls. The last lesson shows a budget for the loop. That's the end of this lesson.",
   "file": "voice/step-08.mp3",
   "duration": 26.77,
   "sha256": "715accc33a87b2a72c0f2371d32a41149c2aceb6a1bae3b7a3b425437ab922ae",
   "key": "86412c0ae3c84d0534a2604860047cc897316e088e00917fff3986901e4269f9",
   "before": "Earlier, we followed the turns for the failing tests.",
   "card": "Failing tests: the loop ends. Claude continues calling tools and processing results until it produces a response with no tool calls. In the example, the final turn is a text-only response from Claude with no tool calls. An agent harness orchestrates those tool calls. The last lesson shows a budget for the loop.",
   "after": "That's the end of this lesson."
  }
 ]
};
