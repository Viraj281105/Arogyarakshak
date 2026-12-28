"""
Amounts in rows ("Total bill   81,500.00") and in the total row of a table, plan item K3b.

A row is trusted only when every word of its label is known. "Room rent deduction" is therefore not the refused
amount but one item of it, and "Premium paid" is nothing. The total row of a table is read only when the line above it
names every column and the figures add up. Nothing is worked out: each value stands in the letter as it is.
"""

import re
import unicodedata
from decimal import Decimal
from typing import Callable, FrozenSet, List, NamedTuple, Optional, Tuple

from kadi.denial_letter.amount_figures import _NUM
from kadi.denial_letter.letter_date import _D


class Reading(NamedTuple):
    """One amount in the letter. ``rank``: "total", "plain", or "item" for one deduction out of several."""

    start: int
    end: int
    value: str
    role: Optional[str]
    rank: str
    quote_start: int
    quote_end: int


# --------------------------------------------------------------------------------------------------------- labels

# A label counts only when every word in it is known here and its words name one role. So "Total approved amount" is the paid
# amount in any order, while "Amount payable by you", "Room rent deduction" and "Premium paid" are not.
def _words(text: str) -> FrozenSet[str]:
    return frozenset(text.split())


_AMOUNT_WORDS = _words("amount amt sum total value राशि रकम धनराशि रक्कम कुल एकूण")
_FILLERS = _AMOUNT_WORDS | _words(
    "the a of for in by to you your this net gross final finally hospital hospitalisation hospitalization treatment medical surgery"
    " insurer company insurance us made being given enclosed cashless pre-auth pre-authorisation pre-authorization preauthorisation original"
    " शुद्ध अंतिम सकल की का के गई गया गयी किया जाने वाली योग्य हेतु द्वारा उपचार इलाज अस्पताल कैशलेस प्रस्तुत हमारे कंपनी"
    " निव्वळ केलेली केलेला केलेले झालेली झालेला उपचाराचा उपचारांचा रुग्णालयाचे रुग्णालयाचा हॉस्पिटलचे प्रत्यक्ष सादर कॅशलेस करावयाची आम्ही"
)
_CLAIMED = _words(
    "claimed requested billed estimated estimate submitted अनुमानित अनुरोधित अनुरोध मांगी मांग दावाकृत"
    " मागणी मागितलेली अंदाजित अंदाजे अपेक्षित दाव्याची क्लेमची बिलाची"
)
# These name the claimed amount only beside a word for a sum: "Claim 81275" may be the number of the claim.
_CLAIMED_WEAK = _words("claim bill bills cost costs expenses charges invoice reimbursement दावा दावे क्लेम बिल बिलों खर्च व्यय लागत बिले प्रतिपूर्ति")
_PAID = _words(
    "paid payable approved settled settlement sanctioned released transferred credited remitted admissible admitted authorised authorized allowed"
    " स्वीकृत मंजूर अनुमोदित भुगतान देय अदा दिलेली मान्य"
)
_DENIED = _words(
    "deducted deduction deductions disallowed disallowance disallowances declined denied rejected refused repudiated withheld inadmissible notpaid"
    " कटौती अस्वीकृत नामंजूर अमान्य काटी रोकी घटाई अदेय कपात वजावट वजा नाकारलेली कापलेली कमी"
)
# "Total bill of hospital and medicines" is the whole bill; "Medicines bill" is one item of it.
_AND = _words("and एवं और तथा व आणि")
_MEDICINES = _words("medicine medicines pharmacy दवा दवाइयों दवाओं औषधे औषधांचे औषधांचा")
_HOSPITAL = _words("hospital अस्पताल हॉस्पिटल हॉस्पिटलचे रुग्णालय रुग्णालयाचे")
_WITH_DENIED = _words("less balance remaining शेष उर्वरित")
_NOT_PAID = re.compile(r"(?:not|non)[ \-]+(?:payable|paid|admissible|allowed|approved|admitted)|गैर[ \-]*देय|देय नहीं")
_BY_THE_PERSON = re.compile(r"by (?:you|the (?:patient|insured)|patient|insured)|(?:आपके|मरीज|रोगी) द्वारा")
# As a column heading a single word is enough; as a row it is not ("Claim 81275" may be a number of the claim).
_COLUMN_ONLY = {"claim": "claimed", "bill": "claimed", "दावा": "claimed", "क्लेम": "claimed", "बिल": "claimed", "मागणी": "claimed"}
_IN_A_SENTENCE = _words("is are was has have been we and है हैं और था आहे आहेत आणि करण्यात")
_TOTAL_WORD = re.compile(r"(?<![a-z])total|कुल|एकूण")
_NOTE = re.compile(r"\([^()]*\)|(?<![a-z])in (?:rs|inr|rupees)(?![a-z])|(?<![a-z])(?:rs|inr)(?![a-z])\.?|₹")


def _clean(label: str) -> str:
    """Lower case, no nukta, no notes in brackets, and "payab1e" as "payable"."""
    label = unicodedata.normalize("NFD", label.lower()).replace("\u093c", "").replace("ँ", "ं")
    label = re.sub(r"(?<=[a-z])1|1(?=[a-z])", "l", re.sub(r"(?<=[a-z])0|0(?=[a-z])", "o", label))
    label = _NOTE.sub(" ", label)
    label = re.sub(r"^[\s*•>\-]*(?:[0-9]{1,2}[.)]|[a-z][.)])?", "", label)
    return re.sub(r"\s+", " ", label).strip(" .:：|—–-ः")


def _role_of_words(label: str) -> Optional[str]:
    label = _NOT_PAID.sub("notpaid", label)
    words = _words(re.sub(r"[.:/]", " ", _BY_THE_PERSON.sub("by", label)))
    denied, paid = words & _DENIED, words & _PAID
    claimed, weak = words & _CLAIMED, words & _CLAIMED_WEAK
    if weak and words & _HOSPITAL and words & _AND and _TOTAL_WORD.search(label):
        words -= _AND | _MEDICINES | _HOSPITAL
    if words - _FILLERS - denied - paid - claimed - weak - (_WITH_DENIED if denied else frozenset()):
        return None
    if denied:
        return "denied"
    if paid:  # what the patient pays is not what the insurer pays
        return None if _BY_THE_PERSON.search(label) else "paid"
    return "claimed" if claimed or weak and words & (_AMOUNT_WORDS | {"hospital", "अस्पताल", "हॉस्पिटलचे", "रुग्णालयाचे"}) else None


def role_of_label(label: str) -> Tuple[Optional[str], str]:
    """(role, rank) of a whole label. (None, "item") for one deduction out of several, (None, "plain") for anything else."""
    label = _clean(label)
    role = _role_of_words(label)
    if role:
        return role, "total" if _TOTAL_WORD.search(label) else "plain"
    words = _words(_NOT_PAID.sub("notpaid", label))
    return None, "item" if len(words) <= 6 and words & _DENIED and not words & _IN_A_SENTENCE else "plain"


# ----------------------------------------------------------------------------------------------------------- rows

_CURRENCY = r"(?:(?:Rs|INR)[ \t]?\.?|₹|रु(?:पये|पए)|रु[ \t]?\.?|रू[ \t]?\.?)"
_FIGURE = rf"{_D}+(?:[ \t]?,[ \t]?{_D}{{2,3}})*(?:\.[0-9]{{1,2}})?"
_NIL = r"(?:Nil|NIL|nil|शून्य|निरंक)(?![A-Za-z\u0900-\u097F])"
_ROW = re.compile(
    rf"[ \t|,;*•>]*+(?:\(?[0-9]{{1,2}}[.)]{{0,2}}[ \t]*\|[ \t]*+)?(?:(?:[Ll]ess|LESS)[ \t]*:[ \t]*)?(?P<label>[^|:：—\t\n]{{2,70}}?)[ \t|:：—–ः\-]++"
    rf"(?:(?:{_CURRENCY}[ \t]*+)?(?P<nil>{_NIL})|(?P<cur>{_CURRENCY})[ \t]*+(?P<num>{_NUM})|(?P<bare>(?=[OolI]{{0,2}}[0-9]){_FIGURE}))",
)
_NEXT_CELL = re.compile(r"[,;|][ \t]|\||[ \t]{2,}")
_ONLY_AMOUNT = re.compile(rf"[ \t]*+(?P<cur>{_CURRENCY})[ \t]*+(?P<num>{_NUM})")
_LONGEST_ROW = 400  # a longer line is running text, not a row
_TAIL = re.compile(r"[ \t]*(?:/-|/=)?[ \t]*(?:only|मात्र|फक्त)?[ \t]*[.;।|]?", re.IGNORECASE)
_NOT_A_SUM = re.compile(r"[ \t]*(?:%|per[ \t]|a[ \t]+day|/[ \t]*(?:day|दिन)|प्रति|दररोज|each)", re.IGNORECASE)
_YEAR = re.compile(r"(?:19|20)[0-9]{2}")

# (text, figure as written, its end) -> (value, end) or None: the figure with its unit, from ``amounts``.
ReadFigure = Callable[[str, int], Optional[Tuple[str, int]]]


def _row_value(text: str, m: "re.Match[str]", line_end: int, read: ReadFigure) -> Optional[Tuple[str, int]]:
    """Value and end of the amount in a row, or None when the row holds something else."""
    if m.groupdict().get("nil"):
        return "0", m.end()
    figure = m.group("num") or m.group("bare")
    if not re.search(r"[0-9]", figure):
        if not (m.group("cur") and re.fullmatch(r"[Oo]", figure)):
            return None
        return ("0", m.end()) if not re.match(r"[A-Za-z0-9,.]?[A-Za-z0-9]", text[m.end() : m.end() + 2]) else None
    got = read(figure, m.end())
    if got is None or got[1] > line_end:
        return None
    value, end = got
    rest = text[_TAIL.match(text, end).end() : line_end]
    if re.match(r"[A-Za-z0-9]", text[end : end + 1]) or _NOT_A_SUM.match(rest):
        return None
    if m.group("cur") is None:
        if not (re.search(r"[,.]", figure) or (len(figure) >= 4 and not _YEAR.fullmatch(figure))):
            return None
        if rest.strip() and not re.match(r"[ \t]*\(|[ \t]{2,}[^\s0-9₹]", rest):
            return None  # another figure or a sentence follows: this is not a row with one amount
    return value, end


def rows(text: str, read: ReadFigure) -> List[Reading]:
    """Every "label  amount" row with a known label, and the single deductions (role None, rank "item")."""
    out: List[Reading] = []
    before = last = ""
    offset = 0
    for line in text.split("\n"):
        line_end = offset + len(line)
        alone = _ONLY_AMOUNT.match(line) if last else None
        if alone and role_of_label(before)[0] is None:  # the label stands on the line above
            m = _ONLY_AMOUNT.match(text, offset)
            role, rank = role_of_label(last)
            got = _row_value(text, m, line_end, read) if role else None
            if got:
                out.append(Reading(m.start("num"), got[1], got[0], role, rank, offset - 1 - len(last), got[1]))
        pos = offset
        for _ in range(4 if len(line) <= _LONGEST_ROW else 0):
            m = _ROW.match(text, pos, line_end)
            if m is None:
                break
            role, rank = role_of_label(m.group("label"))
            got = _row_value(text, m, line_end, read) if (role or rank == "item") else None
            if got and not (role == "claimed" and got[0] == "0"):
                at = m.start("nil") if m.group("nil") else m.start("num") if m.group("num") else m.start("bare")
                out.append(Reading(at, got[1], got[0], role, rank, m.start("label"), got[1]))
            cell = _NEXT_CELL.search(text, got[1] if got else m.end(), line_end)
            if cell is None:
                break
            pos = cell.end()
        before, last, offset = last, line, line_end + 1
    return out


# --------------------------------------------------------------------------------------------------------- tables

_TOTAL_ROW = re.compile(
    r"[ \t|]*+(?:grand[ \t]+total|total(?:[ \t]+amount)?|कुल(?:[ \t]+(?:योग|राशि))?|योग|एकूण|बेरीज)(?=[ \t|:：(])[ \t]*+(?:\((?:in[ \t]+)?(?:rs|inr|₹|rupees|रु|रू|रुपये|रुपए|रुपयांत)[ \t]?\.?\))?[ \t|:：]*",
    re.IGNORECASE,
)
_CELL = re.compile(rf"[ \t|]*+(?:{_CURRENCY}[ \t]*+)?(?P<v>{_FIGURE}|{_NIL}|[-—–](?=[ \t|]|$))(?:/-)?(?=[ \t|]|$)")
_ROWS_ABOVE = 40


def _columns(line: str) -> Optional[List[str]]:
    """The roles named by a heading line from the first known column on, or None when an unknown column stands between."""
    cells = [c for c in re.split(r"[|\t]|[ \t]{2,}", line.strip(" \t|")) if c.strip()]
    if len(cells) < 3:  # a photographed table may keep one space only
        cells = re.sub(r"\([^()]*\)", " ", line).split()
    if len(cells) > 12:
        return None
    roles = [_COLUMN_ONLY.get(_clean(c)) or role_of_label(c)[0] for c in cells]
    known = [i for i, r in enumerate(roles) if r]
    if len(known) < 2 or len(set(filter(None, roles))) != len(known) or known[-1] - known[0] + 1 != len(known):
        return None
    return [r for r in roles if r]


def table_totals(text: str, read: ReadFigure) -> List[Reading]:
    """The amounts in a total row under a heading that names every column, when they add up."""
    out: List[Reading] = []
    lines = text.split("\n")
    offset = 0
    for i, line in enumerate(lines):
        start, offset = offset, offset + len(line) + 1
        head = _TOTAL_ROW.match(line)
        if head is None or len(line) > 300:
            continue
        cells: List[Tuple[int, str]] = []
        pos = head.end()
        while len(cells) < 4 and (m := _CELL.match(line, pos)):
            figure = m.group("v")
            got = read(figure, start + m.end("v")) if re.search(r"[0-9]", figure) else ("0", 0)
            if got is None:
                break
            cells.append((start + m.start("v"), got[0]))
            pos = m.end()
        if len(cells) not in (2, 3) or line[pos:].strip(" \t|"):
            continue
        roles = next((c for above in reversed(lines[max(0, i - _ROWS_ABOVE) : i]) if (c := _columns(above[:300]))), None)
        if roles is None or len(roles) != len(cells):
            continue
        by_role = {role: Decimal(value) for role, (_, value) in zip(roles, cells)}
        if len(roles) == 3:
            if abs(by_role["claimed"] - by_role["paid"] - by_role["denied"]) > 1:
                continue
        elif "claimed" not in by_role or min(by_role["claimed"] - v for v in by_role.values()) < 0:
            continue
        for role, (at, value) in zip(roles, cells):
            out.append(Reading(at, start + len(line), value, role, "total", start, start + len(line)))
    return out
