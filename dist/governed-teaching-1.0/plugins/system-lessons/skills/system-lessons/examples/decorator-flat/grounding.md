# Grounding: the Decorator film

What each spoken line rests on (references/video.md, "Grounding the spoken words"). Source: the Python
3.14 documentation saved on this laptop (`pythoncore-3.14-64\Doc\html`), and the program on screen with
its real output (`code-runs.js`, written by `code_runs.py`): `code step <n>` is the program step n
shows, `run step <n>` what it printed. Check it with
`python <skill>/scripts/grounding_check.py <lesson> --docs <Doc/html folder> --video <video folder>`.

| Says | Claim | Source | Quote |
|---|---|---|---|
| 1.1 | Here is a plain Python function called greet. | doc reference/compound_stmts.html#function-definitions | A function definition is an executable statement. Its execution binds the function name in the current local namespace to a function object |
| 1.1 | The function on screen is greet. | code step 1 | def greet(name): |
| 1.2 | Called with a name, it returns a greeting. | run step 1 | 'Hello, Ana!' |
| 2.1 | To log every call without editing greet, we wrap it. | doc glossary.html#term-decorator | usually applied as a function transformation using the @wrapper syntax |
| 2.2, - | A decorator is a function that returns another function (also the lesson title "A decorator wraps a function"). | doc glossary.html#term-decorator | A function returning another function |
| 3.1 | Our decorator, log, returns wrapper. | code step 3 | return wrapper |
| 3.2 | Wrapper prints a line, then calls the original. | code step 3 | print("calling", func.__name__) return func(*args, **kwargs) |
| 3.3, - | @log above greet means greet equals log of greet (also card 3: "the same as greet = log(greet)"). | doc reference/compound_stmts.html#index-31 | The result must be a callable, which is invoked with the function object as the only argument. The returned value is bound to the function name instead of the function object. |
| 3.3 | The decorator syntax is a shorter way to write the same thing. | doc glossary.html#term-decorator | The decorator syntax is merely syntactic sugar |
| 4.1 | Now call greet again. | talk | |
| 4.2 | It prints the line first, then returns the same greeting. | run step 4 | calling greet 'Hello, Ana!' |
| - | Every call is logged (title 4): the name greet is bound to what log returns, so every call by that name runs wrapper. | doc reference/compound_stmts.html#index-31 | The returned value is bound to the function name instead of the function object. |

Not claimed: anything about `functools.wraps`, decorators with arguments, class decorators or
performance.
