"""
What the printed words of a policy's limits say in figures: "2% of the sum insured, maximum Rs. 5,000 per day" (ADR-083).

Words that can mean two things, or that these rules do not know, are ``unread``. They are never turned into a likely figure: the
person then compares the words with their policy themselves.
"""

import re
from typing import List, Literal, Optional, Tuple

from pydantic import BaseModel, Field

from kadi.denial_letter.amount_figures import mentions
from kadi.denial_letter.fields import normalise_digits

_END = r"(?![A-Za-z\u0900-\u097F])"
_PERCENT = re.compile(r"(?<![0-9.])([0-9]{1,3}(?:\.[0-9]{1,2})?)[ \t]*(?:%|per[ \t]?cent" + _END + r"|प्रतिशत|टक्के)", re.IGNORECASE)
_OF_THE_SUM = re.compile(r"(?<![A-Za-z])S\.?I\.?(?![A-Za-z])|sum[ \t]+(?:insured|assured)|(?:बीमा|बीमित|विमा)[ \t]*(?:राशि|रकम|रक्कम|रकमे)", re.IGNORECASE)
_PER_DAY = re.compile(r"per[ \t]+(?:day|diem)|(?:/|a)[ \t]*day|daily|प्रति[ \t]*दि(?:न|वस)|दररोज|रोज", re.IGNORECASE)
_ICU = re.compile(r"(?<![A-Za-z])(?:[A-Z]?ICC?U|CCU|HDU|intensive[ \t]+care)(?![A-Za-z])|आई\.?सी\.?यू|आयसीयू|अतिदक्षता", re.IGNORECASE)
_PARTS = re.compile(r"[;|]|,(?=[ \t])|(?<![A-Za-z])and(?![A-Za-z])|&|\n", re.IGNORECASE)
_SMALLER_ONE = re.compile(r"max(?:imum)?|up[ \t]*to|subject[ \t]+to|lower|lesser|less|अधिकतम|कमाल|जास्तीत[ \t]+जास्त|जो[ \t]+कम", re.IGNORECASE)
_LARGER_ONE = re.compile(r"min(?:imum)?(?![a-z])|at[ \t]+least|higher|greater|more|न्यूनतम|किमान|जो[ \t]+अधिक", re.IGNORECASE)
_ROOM = re.compile(r"room|ward|single|private|shar(?:ed|ing)|twin|deluxe|general|निजी|खाजगी|सामान्य|कमरा|खोली", re.IGNORECASE)
_NO_ROOM_LIMIT = re.compile(r"no[ \t]+(?:limit|cap|capping|sub-?limit|restriction)(?:[ \t]+(?:on|for)[ \t]+(?:the[ \t]+)?room(?:[ \t]+(?:rent|charges?))?)?|unlimited|(?:at|on|as[ \t]+per)?[ \t]*actuals?|any[ \t]+room|कोई सीमा नहीं|मर्यादा नाही", re.IGNORECASE)
_NONE = re.compile(r"nil|none|no|not[ \t]+applicable|n\.?[ \t]?/?a\.?|waived|शून्य|नहीं|नाही|लागू[ \t]+(?:नहीं|नाही)", re.IGNORECASE)
_NO_WAIT = re.compile(rf"(?:{_NONE.pattern}|no[ \t]+waiting(?:[ \t]+period)?|covered[ \t]+from[ \t]+(?:the[ \t]+)?(?:first[ \t]+day|day[ \t]+(?:one|1|first)))", re.IGNORECASE)
# What may stand beside a percentage that counts for every claim. Any other word may be a condition.
_EVERY_CLAIM = re.compile(
    r"(?<![A-Za-z\u0900-\u097F])(?:of|on|the|each|every|and|all|any|total|final|net|claims?|claimed|admissible|admitted|payable|eligible|approved|amounts?|bills?|per|applicable|"
    r"co-?[ \t]?pay(?:ment)?|compulsory|mandatory|voluntary|प्रत्येक|सभी|हर|दावे|दावा|दाव्यावर|पर|का|की|के|राशि)" + _END, re.IGNORECASE)
_TIME = re.compile(r"(?<![0-9.])([0-9]{1,3})[ \t]*(?:-[ \t]*)?(?:(?P<days>days?|दिन|दिवस)|(?P<months>months?|माह|महीने|महिने)|(?P<years>years?|yrs?\.?|वर्षे?|साल))" + _END, re.IGNORECASE)
_BARE_SUM = re.compile(r"(?<![0-9.,])[0-9]{1,3}(?:,[0-9]{2,3})+(?![0-9,])|(?<![0-9.,])[0-9]{4,7}(?![0-9,])")
_EACH = re.compile(r"(?:per|each|every|प्रति)[ \t]+(?:eyes?|knees?|hips?|joints?|sides?|sessions?|sittings?|deliver(?:y|ies)|trips?|आँख|आंख|डोळा|घुटना|गुडघा)", re.IGNORECASE)
_PARTLY_SERVED = re.compile(r"remain|balance|complete|served|(?<![A-Za-z])left(?![A-Za-z])|शेष|शिल्लक|बाकी|पूर्ण", re.IGNORECASE)
_LEAST_ROOM_LIMIT = 100  # a smaller sum for a day is a misread one

LimitReading = Literal["amount", "percent", "none", "room_type", "unread"]


class PrintedLimit(BaseModel):
    """``percent`` with an ``amount``: that share of the sum insured, and at most the amount."""

    reading: LimitReading
    percent: Optional[float] = None
    amount: Optional[float] = Field(None, description="Rupees.")
    per_day: bool = Field(False, description="The words say that it counts for a day.")
    each: bool = Field(False, description="The words say that it counts for one eye, knee or session.")


class PrintedShare(BaseModel):
    reading: Literal["percent", "none", "unread"]
    percent: Optional[float] = None
    sometimes: bool = Field(False, description="Other words stand beside the percentage. They may say when it counts.")


class PrintedWait(BaseModel):
    reading: Literal["time", "none", "unread"]
    days: Optional[int] = None
    months: Optional[int] = None


def _says_only(pattern: "re.Pattern[str]", text: str) -> bool:
    return bool(pattern.fullmatch(text.strip(" \t.:-–—()*")))


def _percents(text: str) -> List[float]:
    return [float(m.group(1)) for m in _PERCENT.finditer(text)]


def _sums(text: str) -> Tuple[List[float], str]:
    """The sums in the words, and the words without them."""
    found = [(start, end, float(value)) for start, end, value in mentions(text)]
    if not found:
        found = [(m.start(), m.end(), float(m.group().replace(",", ""))) for m in _BARE_SUM.finditer(text)]
    rest = text
    for start, end, _ in reversed(found):
        rest = rest[:start] + " " + rest[end:]
    return [value for _, _, value in found], rest


def _share_or_sum(text: str) -> Optional[PrintedLimit]:
    percents = _percents(text)
    sums, rest = _sums(_PERCENT.sub(" ", text))
    # A number that is left over may be a second limit, or say when this one counts.
    if len(percents) > 1 or len(sums) > 1 or re.search(r"[0-9]", rest) or _LARGER_ONE.search(text):
        return None
    if percents:
        joined = not sums or bool(_SMALLER_ONE.search(text))
        if not joined or not _OF_THE_SUM.search(text) or not 0 < percents[0] <= 100:
            return None
        return PrintedLimit(reading="percent", percent=percents[0], amount=sums[0] if sums else None)
    return PrintedLimit(reading="amount", amount=sums[0]) if sums and sums[0] > 0 else None


def printed_room_limit(words: str, quote: str = "") -> PrintedLimit:
    """The limit for an ordinary room. ``quote`` is the label with the words, which may be where "per day" stands."""
    text = normalise_digits(words)
    if _says_only(_NO_ROOM_LIMIT, text):
        return PrintedLimit(reading="none")
    if _ICU.search(text):  # intensive care has a limit of its own
        text = ", ".join(part for part in _PARTS.split(text) if not _ICU.search(part))
    limit = _share_or_sum(text)
    if limit and (limit.amount is None or limit.amount >= _LEAST_ROOM_LIMIT):
        return limit.model_copy(update={"per_day": bool(_PER_DAY.search(f"{words} {quote}"))})
    if not re.search(r"[0-9]", text) and _ROOM.search(text):
        return PrintedLimit(reading="room_type")
    return PrintedLimit(reading="unread")


def printed_treatment_limit(words: str) -> PrintedLimit:
    """The limit for the whole treatment, never one for a day."""
    limit = None if _PER_DAY.search(words) else _share_or_sum(normalise_digits(words))
    return limit.model_copy(update={"each": bool(_EACH.search(words))}) if limit else PrintedLimit(reading="unread")


def printed_co_payment(words: str) -> PrintedShare:
    text = normalise_digits(words)
    percents = _percents(text)
    if _says_only(_NONE, text) or percents == [0]:
        return PrintedShare(reading="none")
    if len(percents) != 1 or percents[0] > 100:
        return PrintedShare(reading="unread")
    rest = _EVERY_CLAIM.sub(" ", _PERCENT.sub(" ", text))
    return PrintedShare(reading="percent", percent=percents[0], sometimes=bool(re.search(r"[^\W_]", rest)))


def printed_wait(words: str) -> PrintedWait:
    text = normalise_digits(words)
    if _says_only(_NO_WAIT, text):
        return PrintedWait(reading="none")
    times = list(_TIME.finditer(text))
    if len(times) != 1 or int(times[0].group(1)) == 0 or _PARTLY_SERVED.search(text) or re.search(r"(?<![A-Za-z])(?:waived|nil|covered)(?![A-Za-z])", text, re.IGNORECASE):
        return PrintedWait(reading="unread")
    count = int(times[0].group(1))
    if times[0]["days"]:
        return PrintedWait(reading="time", days=count)
    return PrintedWait(reading="time", months=count * 12 if times[0]["years"] else count)
