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
   "title": "A question for a model",
   "text": "A question for a model. Your Python program is running a dice game. A player has made a guess, and you want a language model to tell them how it went. Something has to carry that question to the model and bring an answer back. Next, we meet the agent that sits between your program and the model.",
   "file": "voice/step-01.mp3",
   "duration": 18.7,
   "sha256": "7d29cc586b3f5047fbf0965dd6635175d78fa5bd95093747508e498d8352bbbd",
   "key": "a2c985e1c38e4414837d8c932a6979a7226c4012fc18ed541db7bba5307a8c6c",
   "card": "A question for a model. Your Python program is running a dice game. A player has made a guess, and you want a language model to tell them how it went. Something has to carry that question to the model and bring an answer back.",
   "after": "Next, we meet the agent that sits between your program and the model.",
   "sentences": [
    {
     "part": "title",
     "text": "A question for a model",
     "start": 0.0,
     "end": 1.557
    },
    {
     "part": "body",
     "n": 1,
     "text": "Your Python program is running a dice game.",
     "start": 1.907,
     "end": 4.638
    },
    {
     "part": "body",
     "n": 2,
     "text": "A player has made a guess, and you want a language model to tell them how it went.",
     "start": 4.838,
     "end": 9.638
    },
    {
     "part": "body",
     "n": 3,
     "text": "Something has to carry that question to the model and bring an answer back.",
     "start": 9.988,
     "end": 14.212
    },
    {
     "part": "after",
     "bridge": true,
     "text": "Next, we meet the agent that sits between your program and the model.",
     "start": 14.562,
     "end": 18.679
    }
   ]
  },
  {
   "step": 2,
   "title": "Meet the agent",
   "text": "We just saw a question with nothing yet to carry it. Meet the agent. Pydantic AI is the Python AI SDK this course is about. In it, agents are the primary interface for interacting with LLMs. You can think of an agent, the Agent class, as a container for a set of components. The dice game will fill that container in the next steps. Now let's see how instructions set the rules for the dice game.",
   "file": "voice/step-02.mp3",
   "duration": 26.65,
   "sha256": "97f0c784cd8484225e39c0a1e94c44323ce0bfc6e593d430688fd182ef53f64d",
   "key": "35aea7af117d56489ecd7b8d2e381ed194ad140f786f0880435f5245637c55cd",
   "before": "We just saw a question with nothing yet to carry it.",
   "card": "Meet the agent. Pydantic AI is the Python AI SDK this course is about. In it, agents are the primary interface for interacting with LLMs. You can think of an agent, the Agent class, as a container for a set of components. The dice game will fill that container in the next steps.",
   "after": "Now let's see how instructions set the rules for the dice game.",
   "sentences": [
    {
     "part": "before",
     "bridge": true,
     "text": "We just saw a question with nothing yet to carry it.",
     "start": 0.0,
     "end": 2.923
    },
    {
     "part": "title",
     "text": "Meet the agent",
     "start": 3.273,
     "end": 4.339
    },
    {
     "part": "body",
     "n": 1,
     "text": "Pydantic AI is the Python AI SDK this course is about.",
     "start": 4.689,
     "end": 9.233
    },
    {
     "part": "body",
     "n": 2,
     "text": "In it, agents are the primary interface for interacting with LLMs.",
     "start": 9.433,
     "end": 13.849
    },
    {
     "part": "body",
     "n": 3,
     "text": "You can think of an agent, the Agent class, as a container for a set of components.",
     "start": 14.199,
     "end": 19.362
    },
    {
     "part": "body",
     "n": 4,
     "text": "The dice game will fill that container in the next steps.",
     "start": 19.562,
     "end": 22.698
    },
    {
     "part": "after",
     "bridge": true,
     "text": "Now let's see how instructions set the rules for the dice game.",
     "start": 23.048,
     "end": 26.632
    }
   ]
  },
  {
   "step": 3,
   "title": "Instructions set the rules",
   "text": "So far, the agent sits between your program and the model. Instructions set the rules. Instructions are a set of instructions for the LLM, written by the developer. For the dice game they explain how to judge a guess. Instructions you already know when writing the code are static. They can be defined via the instructions parameter of the Agent constructor. Next, the agent gets a model it can swap with a string.",
   "file": "voice/step-03.mp3",
   "duration": 26.85,
   "sha256": "33883f03c5b50dfc36a4cfb91e06c3ba28fa3251c679f7fd1954bacae2b8c884",
   "key": "78839c4febe54eb07c2e504be52d4fa1140a557d8130fbeb428a62a86a0eb5b0",
   "before": "So far, the agent sits between your program and the model.",
   "card": "Instructions set the rules. Instructions are a set of instructions for the LLM, written by the developer. For the dice game they explain how to judge a guess. Instructions you already know when writing the code are static. They can be defined via the instructions parameter of the Agent constructor.",
   "after": "Next, the agent gets a model it can swap with a string.",
   "sentences": [
    {
     "part": "before",
     "bridge": true,
     "text": "So far, the agent sits between your program and the model.",
     "start": 0.0,
     "end": 3.691
    },
    {
     "part": "title",
     "text": "Instructions set the rules",
     "start": 4.041,
     "end": 5.619
    },
    {
     "part": "body",
     "n": 1,
     "text": "Instructions are a set of instructions for the LLM, written by the developer.",
     "start": 5.969,
     "end": 11.047
    },
    {
     "part": "body",
     "n": 2,
     "text": "For the dice game they explain how to judge a guess.",
     "start": 11.247,
     "end": 14.063
    },
    {
     "part": "body",
     "n": 3,
     "text": "Instructions you already know when writing the code are static.",
     "start": 14.413,
     "end": 18.039
    },
    {
     "part": "body",
     "n": 4,
     "text": "They can be defined via the instructions parameter of the Agent constructor.",
     "start": 18.239,
     "end": 22.997
    },
    {
     "part": "after",
     "bridge": true,
     "text": "Next, the agent gets a model it can swap with a string.",
     "start": 23.347,
     "end": 26.824
    }
   ]
  },
  {
   "step": 4,
   "title": "Choose a model",
   "text": "We just saw the developer write instructions for the agent. Choose a model. An agent can have an optional default LLM model. The model can also be specified when running the agent. Virtually every model and provider can be used, and they are swappable with a string. The dice game names its model with such a string. Now let's run the agent and watch the prompts travel.",
   "file": "voice/step-04.mp3",
   "duration": 24.46,
   "sha256": "5393a5e688eb9cbd6675aae72b0ce93eb874bb5844c13a868719f5b91487e5ea",
   "key": "5c9e3ba044882c03855e4d09ff9ed34a0eecd180914f0ae60a23d93c0e78fd73",
   "before": "We just saw the developer write instructions for the agent.",
   "card": "Choose a model. An agent can have an optional default LLM model. The model can also be specified when running the agent. Virtually every model and provider can be used, and they are swappable with a string. The dice game names its model with such a string.",
   "after": "Now let's run the agent and watch the prompts travel.",
   "sentences": [
    {
     "part": "before",
     "bridge": true,
     "text": "We just saw the developer write instructions for the agent.",
     "start": 0.0,
     "end": 3.413
    },
    {
     "part": "title",
     "text": "Choose a model",
     "start": 3.763,
     "end": 4.894
    },
    {
     "part": "body",
     "n": 1,
     "text": "An agent can have an optional default LLM model.",
     "start": 5.244,
     "end": 8.636
    },
    {
     "part": "body",
     "n": 2,
     "text": "The model can also be specified when running the agent.",
     "start": 8.836,
     "end": 12.335
    },
    {
     "part": "body",
     "n": 3,
     "text": "Virtually every model and provider can be used, and they are swappable with a string.",
     "start": 12.685,
     "end": 17.911
    },
    {
     "part": "body",
     "n": 4,
     "text": "The dice game names its model with such a string.",
     "start": 18.111,
     "end": 20.97
    },
    {
     "part": "after",
     "bridge": true,
     "text": "Now let's run the agent and watch the prompts travel.",
     "start": 21.32,
     "end": 24.435
    }
   ]
  },
  {
   "step": 5,
   "title": "Run the agent",
   "text": "So far, the agent has instructions and a model. Run the agent. Now the dice game calls agent.run_sync(), a plain, synchronous function, and passes the player's message. The agent sends the prompts to the LLM, including the user's message. Running the agent means conducting a conversation with the LLM until a final response is reached. Next, we see how a plain text response ends the run.",
   "file": "voice/step-05.mp3",
   "duration": 27.16,
   "sha256": "31aa092f45b4b776242d75a890738b11894afb268626a5dd102a643a949919a3",
   "key": "8836f16fb3c7cd18fa5effc8f6dac225ce2dcb8ada0d67d4acccffc065905774",
   "before": "So far, the agent has instructions and a model.",
   "card": "Run the agent. Now the dice game calls agent.run_sync(), a plain, synchronous function, and passes the player's message. The agent sends the prompts to the LLM, including the user's message. Running the agent means conducting a conversation with the LLM until a final response is reached.",
   "after": "Next, we see how a plain text response ends the run.",
   "sentences": [
    {
     "part": "before",
     "bridge": true,
     "text": "So far, the agent has instructions and a model.",
     "start": 0.0,
     "end": 3.157
    },
    {
     "part": "title",
     "text": "Run the agent",
     "start": 3.507,
     "end": 4.531
    },
    {
     "part": "body",
     "n": 1,
     "text": "Now the dice game calls agent.run_sync(), a plain, synchronous function, and passes the player's message.",
     "start": 4.881,
     "end": 12.007
    },
    {
     "part": "body",
     "n": 2,
     "text": "The agent sends the prompts to the LLM, including the user's message.",
     "start": 12.357,
     "end": 16.815
    },
    {
     "part": "body",
     "n": 3,
     "text": "Running the agent means conducting a conversation with the LLM until a final response is reached.",
     "start": 17.015,
     "end": 23.671
    },
    {
     "part": "after",
     "bridge": true,
     "text": "Next, we see how a plain text response ends the run.",
     "start": 24.021,
     "end": 27.136
    }
   ]
  },
  {
   "step": 6,
   "title": "The run ends",
   "text": "We just saw the agent send the prompts to the model. The run ends. Output is the final value returned from running an agent. An agent can have a structured output type: the datatype the LLM must return at the end of a run, if one is specified. The dice game agent specifies none. Any plain text response from the model is then used as the output, and the run ends when it arrives. Now let's see where your program reads the answer.",
   "file": "voice/step-06.mp3",
   "duration": 28.94,
   "sha256": "7bfe79e0eec8c391e2343406d423352317e4bd0af02394dc103b048939d03640",
   "key": "a5be1b27aeb107dbc7a219126e657f6836dd4e12b606b9248db80c146d73e92b",
   "before": "We just saw the agent send the prompts to the model.",
   "card": "The run ends. Output is the final value returned from running an agent. An agent can have a structured output type: the datatype the LLM must return at the end of a run, if one is specified. The dice game agent specifies none. Any plain text response from the model is then used as the output, and the run ends when it arrives.",
   "after": "Now let's see where your program reads the answer.",
   "sentences": [
    {
     "part": "before",
     "bridge": true,
     "text": "We just saw the agent send the prompts to the model.",
     "start": 0.0,
     "end": 2.859
    },
    {
     "part": "title",
     "text": "The run ends",
     "start": 3.209,
     "end": 4.147
    },
    {
     "part": "body",
     "n": 1,
     "text": "Output is the final value returned from running an agent.",
     "start": 4.497,
     "end": 8.231
    },
    {
     "part": "body",
     "n": 2,
     "text": "An agent can have a structured output type: the datatype the LLM must return at the end of a run, if one is specified.",
     "start": 8.431,
     "end": 16.559
    },
    {
     "part": "body",
     "n": 3,
     "text": "The dice game agent specifies none.",
     "start": 16.909,
     "end": 19.149
    },
    {
     "part": "body",
     "n": 4,
     "text": "Any plain text response from the model is then used as the output, and the run ends when it arrives.",
     "start": 19.349,
     "end": 25.877
    },
    {
     "part": "after",
     "bridge": true,
     "text": "Now let's see where your program reads the answer.",
     "start": 26.227,
     "end": 28.915
    }
   ]
  },
  {
   "step": 7,
   "title": "Read the answer",
   "text": "So far, a plain text response from the model ended the run. Read the answer. The run hands back a result. The dice game reads the final answer from the result's output attribute and shows it to the player. The output is wrapped in a result so that you can access other data about the run as well. Finally, let's ask how long a run can be.",
   "file": "voice/step-07.mp3",
   "duration": 22.4,
   "sha256": "2a9eaf224995b68e9dd1a83ff3787a486029edf4d502514cf58aec3212e6be6b",
   "key": "da645ce5cdc435f526edba505db88e7bb899f530a9a493d1bdb405942075060b",
   "before": "So far, a plain text response from the model ended the run.",
   "card": "Read the answer. The run hands back a result. The dice game reads the final answer from the result's output attribute and shows it to the player. The output is wrapped in a result so that you can access other data about the run as well.",
   "after": "Finally, let's ask how long a run can be.",
   "sentences": [
    {
     "part": "before",
     "bridge": true,
     "text": "So far, a plain text response from the model ended the run.",
     "start": 0.0,
     "end": 3.947
    },
    {
     "part": "title",
     "text": "Read the answer",
     "start": 4.297,
     "end": 5.449
    },
    {
     "part": "body",
     "n": 1,
     "text": "The run hands back a result.",
     "start": 5.799,
     "end": 7.399
    },
    {
     "part": "body",
     "n": 2,
     "text": "The dice game reads the final answer from the result's output attribute and shows it to the player.",
     "start": 7.599,
     "end": 13.828
    },
    {
     "part": "body",
     "n": 3,
     "text": "The output is wrapped in a result so that you can access other data about the run as well.",
     "start": 14.178,
     "end": 19.511
    },
    {
     "part": "after",
     "bridge": true,
     "text": "Finally, let's ask how long a run can be.",
     "start": 19.861,
     "end": 22.379
    }
   ]
  },
  {
   "step": 8,
   "title": "How long can a run be?",
   "text": "We just saw the dice game read the answer from the result. How long can a run be? The dice game's run was a conversation the agent held for it, from message to output. An agent run might represent an entire conversation, and there is no limit to how many messages can be exchanged in a single run. A separate guard does exist by default: a limit on requests to the model. The last lesson shows it. That's the end of this lesson.",
   "file": "voice/step-08.mp3",
   "duration": 28.49,
   "sha256": "78d9a1ee39385b214a0365a954c5ac3bea2834fad2f08fa0ecc235514d6d6834",
   "key": "602146e46b94cf93b05b5bb5a7126dda8cf92e0d1625324fc6617df72122bb11",
   "before": "We just saw the dice game read the answer from the result.",
   "card": "How long can a run be? The dice game's run was a conversation the agent held for it, from message to output. An agent run might represent an entire conversation, and there is no limit to how many messages can be exchanged in a single run. A separate guard does exist by default: a limit on requests to the model. The last lesson shows it.",
   "after": "That's the end of this lesson.",
   "sentences": [
    {
     "part": "before",
     "bridge": true,
     "text": "We just saw the dice game read the answer from the result.",
     "start": 0.0,
     "end": 3.115
    },
    {
     "part": "title",
     "text": "How long can a run be?",
     "start": 3.465,
     "end": 4.873
    },
    {
     "part": "body",
     "n": 1,
     "text": "The dice game's run was a conversation the agent held for it, from message to output.",
     "start": 5.223,
     "end": 10.684
    },
    {
     "part": "body",
     "n": 2,
     "text": "An agent run might represent an entire conversation, and there is no limit to how many messages can be exchanged in a single run.",
     "start": 11.034,
     "end": 19.738
    },
    {
     "part": "body",
     "n": 3,
     "text": "A separate guard does exist by default: a limit on requests to the model.",
     "start": 19.938,
     "end": 24.802
    },
    {
     "part": "body",
     "n": 4,
     "text": "The last lesson shows it.",
     "start": 25.002,
     "end": 26.517
    },
    {
     "part": "after",
     "bridge": true,
     "text": "That's the end of this lesson.",
     "start": 26.867,
     "end": 28.467
    }
   ]
  }
 ]
};
