# Grounding: the Decorator film

Source: the Python documentation saved on this laptop, `%LOCALAPPDATA%\Python\pythoncore-3.14-64\Doc\html`
(Python 3.14). Every claim the film makes in words (narration, titles, step cards, the note) is listed
with what supports it. Two kinds of support:

- **doc**: a file and anchor in the local documentation;
- **run**: the program on screen and its real output, captured by `code_runs.py` (`code-runs.js`).

No script checked these claims against the documentation; this table was written by hand. A script did
check the names and numbers on screen: `teach.py`'s `check_scene` found every one of them in the two
documentation pages below or in the program shown.

| # | Claim (where) | Support |
|---|---|---|
| 1 | "Here is a plain Python function called greet." (narration 1, card 1) | doc: `reference/compound_stmts.html#function-definitions` (a function definition binds the function name to a function object); run: step 1's program |
| 2 | "Call it with a name, and it returns a greeting." (narration 1, card 1) | run: step 1's console, `>>> greet("Ana")` gives `'Hello, Ana!'` |
| 3 | "To log every call without editing greet, we wrap it." (narration 2, card 2, title 2, the note "not edited") | doc: `glossary.html#term-decorator` (a decorator is "usually applied as a function transformation using the @wrapper syntax"); run: greet's two lines are the same in steps 1 and 3 |
| 4 | "A decorator is a function that returns another function." (narration 2, card 2; lesson title "A decorator wraps a function") | doc: `glossary.html#term-decorator`: "A function returning another function" |
| 5 | "Our decorator, log, returns wrapper." (narration 3, card 3) | run: step 3's program, line 5 `return wrapper` |
| 6 | "Wrapper prints a line, then calls the original." (narration 3, card 3) | run: lines 3 and 4 of the program; step 4's console prints `calling greet` before the value |
| 7 | "@log above greet means greet equals log of greet." (narration 3, card 3: "the same as `greet = log(greet)`"; title 3 "@log goes on top") | doc: `reference/compound_stmts.html#index-31`: the decorator's result "is invoked with the function object as the only argument. The returned value is bound to the function name"; the same section gives `@f1(arg) @f2 def func()` as roughly `func = f1(arg)(f2(func))`; the grammar there puts `decorators` before `"def"`; `glossary.html#term-decorator`: "The decorator syntax is merely syntactic sugar" |
| 8 | "Now call greet again. It prints the line first, then returns the same greeting." (narration 4, card 4) | run: step 4's console: `calling greet`, then `'Hello, Ana!'`, the same value as step 1 |
| 9 | "Every call is logged" (title 4), "How @log logs every call of greet without changing greet." (summary) | doc: claim 7 (the name greet is bound to what log returns, so every call by that name runs wrapper); run: step 4's console |

Not claimed: anything about `functools.wraps`, decorators with arguments, class decorators or
performance. The film shows one call, so it says nothing about how often the line prints beyond
"every call" (claim 9).
