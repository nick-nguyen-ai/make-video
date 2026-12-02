"""Exact readers shared by every check: numbers, code names, meaningful words, sentences.

Standard library only, so calibrate.py and the scene check use the very same readers as the script
gate. Nothing here judges meaning; it only finds what can be matched exactly.
"""
from __future__ import annotations

import re

NUMBER_WORDS = {
    "zero": "0", "one": "1", "two": "2", "three": "3", "four": "4", "five": "5",
    "six": "6", "seven": "7", "eight": "8", "nine": "9", "ten": "10",
}
# Counting words state a count ("retries once"). Ordinals ("first", "second") are not read as
# numbers: they usually give an order, and order is the model checker's job (owner decision, 2026-12-01).
COUNT_WORDS = {"once": "1", "twice": "2", "thrice": "3", "single": "1"}
# The only stand-ins the writing rules allow for a number (FIELD-NOTES note 11: use "a", "a single",
# "another"). "a" and "another" are not number words; "a single" is, so it is the one phrase skipped.
ALLOWED_STAND_INS = ("a single",)

# A word joined to another by a hyphen ("six-sided", "one-off") is part of a compound, not a count.
_WORD = r"(?<![\w-]){}(?![\w-])"

STOP = set("""a an the that which of to and or it is in on for with what this its by from as at be are
was were has have each any some our your their we you they them who when where how into out than then
so not no but can may only just also more most very about over under there here does do did done
been being will would should could must one two three four five six seven eight nine ten zero first
second third once twice single another other same such these those you've it's isn't don't doesn't
use used uses using way ways get gets got make makes made""".split())


def numbers_in(text: str) -> set[str]:
    """Every number a text states: digits, number words, ordinals and counting words.
    A number word inside a hyphenated compound does not count; neither does "a single"."""
    found = set(re.findall(r"\d+(?:\.\d+)?", text))
    for phrase in ALLOWED_STAND_INS:
        text = re.sub(r"\b" + re.escape(phrase) + r"\b", " ", text, flags=re.I)
    for word, digit in {**NUMBER_WORDS, **COUNT_WORDS}.items():
        if re.search(_WORD.format(word), text, re.I):
            found.add(digit)
    return found


def names_in(text: str) -> set[str]:
    """Exact names: whatever is written in backticks."""
    return set(re.findall(r"`([^`]+)`", text))


def code_spans(text: str) -> list[str]:
    """Code in a statement or its quote: backticked spans and fenced blocks."""
    fenced = re.findall(r"```[^\n]*\n(.*?)```", text, re.S)
    rest = re.sub(r"```.*?```", " ", text, flags=re.S)
    return fenced + re.findall(r"`([^`\n]+)`", rest)


# A name shaped like code: it has _ . @ ( ) [ ] = or an inner capital (CamelCase, camelCase).
CODE_SHAPED = re.compile(r"[_.@()\[\]=]|[a-z][A-Z]|^[A-Z][a-z0-9]+[A-Z]")


def has_token(name: str, text: str) -> bool:
    """The name appears as a whole token: `usage_limit` is not inside `usage_limits`,
    `@agent.tool` is not inside `@agent.tool_plain`."""
    return re.search(r"(?<!\w)" + re.escape(name) + r"(?!\w)", text) is not None


def name_supported(name: str, support: str) -> bool:
    """A name is supported when it is a whole token of the code in the support, or, if it is shaped
    like code, a whole token anywhere in it. A plain word (`data`) never matches prose ("other data")."""
    if any(has_token(name, span) for span in code_spans(support)):
        return True
    return bool(CODE_SHAPED.search(name)) and has_token(name, support)


def stem(word: str) -> str:
    for suf in ("ies", "ing", "ed", "es", "s"):
        if suf == "s" and word.endswith("ss"):   # "class" is not the plural of "clas"; "classes" -> "class"
            continue
        if suf == "es" and not word[:-2].endswith(("s", "x", "z", "ch", "sh")):   # "attributes" -> "attribute"
            continue
        if len(word) > 4 and word.endswith(suf):
            return word[: -len(suf)] + ("y" if suf == "ies" else "")
    return word


def content_words(text: str) -> set[str]:
    """Meaningful words: lower case, stemmed, three letters or more, no stop words and no number words."""
    text = re.sub(r"[`*_]", " ", text)
    return {stem(w) for w in re.findall(r"[a-z][a-z0-9]+", text.lower()) if len(w) > 2 and w not in STOP}


def sentences(text: str) -> list[str]:
    """Split a paragraph into sentences. A full stop inside a code name (`result.output`) does not split."""
    parts = re.split(r"(?<=[.!?])[\"')\]]?\s+(?=[A-Z`\"'(])", text.strip())
    return [p.strip() for p in parts if p.strip()]
