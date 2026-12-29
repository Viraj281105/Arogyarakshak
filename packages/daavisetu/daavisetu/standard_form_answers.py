"""
DaaviSetu: what a family may write on the standard cashless form, and how it is printed (P1, ADR-074).

Nothing is filled in that was not answered: no "no", no 0, no date. An answer to a field of the doctor, the hospital or a
declaration is refused, whoever sends it.
"""

import re
from datetime import date, datetime, timedelta, timezone
from typing import Dict, List, Literal, Mapping, Optional, Sequence

from pydantic import BaseModel

from daavisetu.drawn_boxes import prints
from daavisetu.sheet_progress import Proposal, usable
from daavisetu.standard_form import FIELD, FIELDS, FROM_SHEET, FormField

MAX_ANSWER_CHARS = 300
_OLDEST = 130  # years
_ISO = re.compile(r"\d{4}-\d{2}-\d{2}", re.ASCII)
_AGE = re.compile(r"(\d{1,3})(?:\s{0,3}/\s{0,3}(\d{1,2}))?")

AnswerReason = Literal[
    "not_on_the_form", "not_yours_to_fill", "taken_from_your_sheet", "not_an_option", "not_a_date", "not_an_age", "age_and_birth_date_differ",
    "only_after_yes", "too_long", "cannot_be_printed", "not_found",
]


class AnswerProblem(BaseModel):
    field: str
    reason: AnswerReason


class AnswersRefused(Exception):
    """Names the fields, never what was written in them."""

    def __init__(self, problems: Sequence[AnswerProblem]) -> None:
        self.problems: List[AnswerProblem] = list(problems)
        super().__init__("; ".join(f"{p.field}: {p.reason}" for p in self.problems))


def india_today() -> date:
    return datetime.now(timezone(timedelta(hours=5, minutes=30))).date()


def _birth_date(answer: str, today: date) -> Optional[date]:
    try:
        born = date.fromisoformat(answer) if _ISO.fullmatch(answer) else None
    except ValueError:
        return None
    return born if born and today.year - _OLDEST <= born.year and born <= today else None


def _age_words(answer: str) -> Optional[str]:
    match = _AGE.fullmatch(answer)
    if not match:
        return None
    years, months = int(match[1]), None if match[2] is None else int(match[2])
    if years > _OLDEST or (months or 0) > 11:
        return None
    return f"{years} years" + ("" if months is None else f" {months} months")


def _marked(field: FormField, chosen: Optional[str]) -> str:
    return "   ".join(f"[{'X' if option == chosen else ' '}] {option}" for option in field.options)


def printed_words(field: FormField, answer: Optional[str]) -> str:
    """What stands in the box: the answer, or what the form prints there when nobody has answered."""
    if field.kind == "tick":
        return "[ ]"
    if field.options:
        return _marked(field, answer)
    return answer or ""


def _check(field: FormField, answer: str, today: date) -> tuple[Optional[str], Optional[AnswerReason]]:
    if len(answer) > MAX_ANSWER_CHARS:
        return None, "too_long"
    if field.options:
        return (answer, None) if answer in field.options else (None, "not_an_option")
    if field.kind == "date":
        born = _birth_date(answer, today)
        return (born.strftime("%d/%m/%Y"), None) if born else (None, "not_a_date")
    if field.kind == "age":
        words = _age_words(answer)
        return (words, None) if words else (None, "not_an_age")
    return (answer, None) if prints(answer) else (None, "cannot_be_printed")


def _years_on(born: date, today: date) -> int:
    return today.year - born.year - ((today.month, today.day) < (born.month, born.day))


def checked_answers(answers: Mapping[str, str], today: Optional[date] = None) -> Dict[str, str]:
    """The answers as they are printed. An empty one counts as not answered. Raises AnswersRefused."""
    today = today or india_today()
    given = {name: " ".join(text.split()) for name, text in answers.items()}
    given = {name: text for name, text in given.items() if text}
    printed: Dict[str, str] = {}
    problems: List[AnswerProblem] = []

    def refuse(name: str, reason: AnswerReason) -> None:
        problems.append(AnswerProblem(field=name, reason=reason))

    for name in given:
        if name not in FIELD:
            refuse(name[:60], "not_on_the_form")
    for field in FIELDS:
        answer = given.get(field.id)
        if answer is None:
            continue
        if field.who != "family":
            refuse(field.id, "not_yours_to_fill")
        elif field.id in FROM_SHEET:
            refuse(field.id, "taken_from_your_sheet")
        elif field.only_if_yes and given.get(field.only_if_yes) == "No":
            refuse(field.id, "only_after_yes")
        else:
            words, reason = _check(field, answer, today)
            if reason:
                refuse(field.id, reason)
            elif words:
                printed[field.id] = words
    if "age" in printed and "date_of_birth" in printed:
        years = int(printed["age"].split()[0])
        # One year of room: an age copied from a card may be from before the last birthday.
        if abs(years - _years_on(date.fromisoformat(given["date_of_birth"]), today)) > 1:
            refuse("age", "age_and_birth_date_differ")
    if problems:
        raise AnswersRefused(problems)
    return printed


def propose_answers(case_facts: Mapping[str, str]) -> Dict[str, List[Proposal]]:
    """What the case can offer for a family field. It is on the paper only after the person said yes to it. Nothing read from a
    document is offered: the only fact that fits is the insurer the person has confirmed for this case."""
    insurer = case_facts.get("insurer_name")
    return {"tpa_or_insurer": [Proposal(value=insurer.strip(), source="case_fact")]} if insurer and usable(insurer) else {}


__all__ = ["AnswerProblem", "AnswersRefused", "MAX_ANSWER_CHARS", "checked_answers", "india_today", "printed_words", "propose_answers"]
