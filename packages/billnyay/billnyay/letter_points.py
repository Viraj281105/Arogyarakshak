"""
BillNyay: the letter to the hospital, checked line by line.

Each point asked about becomes one line of the letter. `LetterPoint` holds what that line must name and the only numbers it
may state, taken from the audit and not from the text. A number that is right on another line is wrong on this one.
"""

from dataclasses import dataclass
from typing import FrozenSet, Iterable, List, Sequence, Tuple

from kadi.letter_claims import numbers


@dataclass(frozen=True)
class LetterPoint:
    names: Tuple[str, ...]  # copied from the bill or the rate list, so their own digits are no figures
    figures: FrozenSet[str]


def point(names: Iterable[str], amounts: Iterable[float] = (), texts: Iterable[str] = ()) -> LetterPoint:
    """``amounts`` in rupees; ``texts`` are other wordings with numbers the line may state (a basis, a date, a count)."""
    written = [f"{a:.0f}" if float(a).is_integer() else f"{a:,.2f}" for a in amounts]
    return LetterPoint(tuple(n for n in names if n), frozenset(numbers("\n".join([*written, *texts]))))


def check_points(letter: str, points: Sequence[LetterPoint]) -> List[str]:
    """What is wrong with the lines of ``letter``, one description for each. It names the line, never its text."""
    lines = [line for line in letter.splitlines() if line.startswith("- ")]
    if len(lines) != len(points):
        return [f"{len(points)} points were asked for and the letter has {len(lines)} lines"]
    wrong: List[str] = []
    for n, (line, expected) in enumerate(zip(lines, points), 1):
        rest = line
        for name in sorted(expected.names, key=len, reverse=True):
            if name not in line:
                wrong.append(f"line {n} does not name its item")
            rest = rest.replace(name, " ")
        stated = numbers(rest)
        if stated - expected.figures:
            wrong.append(f"line {n} states a number that is not on this line of the bill or its rate: {sorted(stated - expected.figures)}")
        if expected.figures - stated:
            wrong.append(f"line {n} leaves out or changes a number: {sorted(expected.figures - stated)}")
    return wrong
