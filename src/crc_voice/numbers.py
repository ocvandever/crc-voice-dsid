"""Spoken-number helpers for ATC phraseology."""
import re

DIGITS = {
    "zero": "0", "oh": "0", "one": "1", "two": "2", "three": "3", "tree": "3",
    "four": "4", "five": "5", "fife": "5", "six": "6", "seven": "7",
    "eight": "8", "nine": "9", "niner": "9",
}


def words_to_digits(text: str) -> str:
    """Replace spoken digit words with digits: 'three five zero' -> '3 5 0'."""
    out = []
    for tok in text.lower().split():
        out.append(DIGITS.get(tok, tok))
    return " ".join(out)


def squash_digits(text: str) -> str:
    """Join runs of single digits: '3 5 0' -> '350'."""
    return re.sub(r"\b\d(?: \d)+\b", lambda m: m.group(0).replace(" ", ""), text)
