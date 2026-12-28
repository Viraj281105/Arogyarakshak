"""
Which amount is which: claimed, paid or refused (ADR-038; rows, tables and more sentences added in plan item K3b).

Order of trust: the total row of a table and a row with a known label (``amount_rows``), then the words right beside an
amount in a sentence. An amount that two roles could claim is left out, and two different readings of one role are a
choice for the person. Nothing is worked out from the other two amounts.
"""

import re
from bisect import bisect_left, bisect_right
from decimal import Decimal
from typing import Dict, List, Optional, Tuple

from kadi.denial_letter.amount_figures import (
    _AMOUNT_RE,
    _NIL_RE,
    canonical_amount,
    mentions,
    parse_english_amount_words,
    read_figure,
)
from kadi.denial_letter.amount_rows import Reading, role_of_label, rows, table_totals
from kadi.denial_letter.models import LetterFact, fact_from, quote_from

__all__ = ["_AMOUNT_RE", "amounts", "canonical_amount", "parse_english_amount_words"]

_PAID_BEFORE = [
    r"amount\s+(?:paid|payable|settled|admitted|approved|sanctioned|released)",
    r"(?:paid|payable|settled|approved|sanctioned|admissible)\s+amount",
    r"(?<!अ)स्वीकृत\s*राशि", r"भुगतान\s*की\s*(?:गई|जाने\s*वाली)\s*राशि", r"भुगतान\s*योग्य\s*राशि", r"अदा\s*की\s*गई\s*राशि", r"भुगतान\s*राशि", r"देय\s*राशि",
    r"(?<!ना)मं?जू?र\s*रक्कम", r"दिलेली\s*रक्कम", r"देय\s*रक्कम", r"अदा\s*केलेली\s*रक्कम",
    r"स्वीकृत\s*भुगतान", r"खाते\s*में\s*भेजी\s*गई\s*राशि", r"amount\s+approved\s+and\s+paid",
    r"amount\s+payable(?:\s+under\s+(?:the\s+)?(?:claim|policy))?(?:\s+is)?",
    r"(?:amount\s+)?(?:paid|payable)(?:\s+(?:under|on|against)\s+(?:the|this|your)\s+(?:claim|policy))?\s+is\s+(?:accordingly\s+|therefore\s+|hence\s+)?",
    r"(?:have|has|had|been|hereby|are|is)\s+(?:now\s+)?(?:approved|settled|sanctioned|paid|released|credited|transferred|remitted)"
    r"(?:\s+(?:your|the|this)\s+claim)?(?:\s+(?:for|at))?(?:\s+(?:a|an)\s+(?:sum|amount)\s+of)?",
]
_DENIED_BEFORE = [
    r"(?:amount\s+)?denied", r"amount\s+(?:deducted|disallowed|refused|withheld|rejected|repudiated|declined)",
    r"(?:deducted|disallowed|rejected|repudiated|declined|non-?payable)\s+amount", r"deductions?",
    r"अस्वीकृत\s*राशि", r"काटी\s*गई\s*राशि", r"कटौती\s*(?:की\s*गई)?\s*राशि", r"नामंजूर\s*रक्कम", r"वजा\s*(?:केलेली)?\s*रक्कम",
    r"कपात\s*(?:केलेली)?\s*रक्कम", r"नाकारलेली\s*रक्कम",
    r"(?:कुल\s*)?कटौती", r"(?:कुल\s*)?वजावट", r"(?:कुल\s*)?कपात",
    r"(?:have|has|been|hereby|and|are)\s+(?:deducted|disallowed|withheld|reduced)(?:\s+(?:a|an)\s+(?:sum|amount)\s+of)?",
    r"(?:रोकी|घटाई)\s*गई\s*राशि",
]
_CLAIMED_BEFORE = [
    r"(?:clai(?:m|rn)(?:ed)?|bills?|reimbursement|invoice)\s*(?:amount)?\s*(?:for|of|:)?\s*(?:a\s+sum\s+of\s*)?",
    r"submitted\s+for\s*",
    r"दावा\s*(?:की\s*गई[ंँ]?)?\s*राशि", r"क्लेम\s*राशि", r"दावा\s*रक्कम", r"दाव्याची\s*रक्कम", r"बिल\s*राशि",
    r"दावे\s*की\s*(?:रकम|राशि|रक्कम)", r"दावा\s*केलेली\s*रक्कम", r"अनुरोधित\s*राशि",
    r"claimed\s+(?:was|is|as)", r"(?:final|total)\s+(?:hospital\s+)?bill\s+(?:[a-z]+\s+){0,6}total\s+of", r"claim(?:ed)?\s+as\s+per\s+(?:the\s+)?(?:claim\s+)?form", r"reimbursement\s+of\s+expenses\s+of",
    r"(?:आपके|आपका|आपला|आपले)\s*(?:दावे|दावा|क्लेम)",
    r"claim\s+(?:papers|documents|form)\s+for",
    r"claim\s+(?:(?:was|is|has\s+been)\s+)?(?:registered|lodged|filed|made|received|submitted|raised|preferred)(?:\s+by\s+you)?\s+for(?:\s+(?:a|an)\s+(?:sum|amount)\s+of)?",
    r"(?:final|total)\s+(?:hospital\s+)?bill\s+(?:[a-z]+\s+){0,6}(?:for|of|is|was)",
    r"(?:अंतिम|रुग्णालयाच्या)\s*(?:बिलात|बिलावर|देयकात|देयकावर)\s*(?:एकूण)?",
    r"submitted\s+by\s+(?:you|the\s+hospital|the\s+insured)\s+for(?:\s+(?:a|an)\s+(?:total\s+)?(?:sum|amount)\s+of)?",
    r"(?:request(?:ed|ing)?|estimate)\s+(?:(?!not|was|is|has)[a-z\-]+\s+){0,3}(?:of|for)",
    r"(?:दावा|क्लेम)\s*(?:प्रस्तुत\s*)?किया(?:\s*(?:है|था))?\s*,?\s*(?:उसकी|जिसकी)\s*(?:कुल\s*)?राशि",
    r"(?:अनुमानित|अंदाजित|अंदाजे|अपेक्षित)\s*(?:खर्च|व्यय|राशि|रक्कम)",
]
_PAID_AFTER = [
    r"(?:is|are|was|has\s+been|will\s+be)\s+(?:paid|settled|released|approved|sanctioned)",
    r"(?:मान्य|मंजूर|स्वीकृत)\s*(?:करण्यात\s*आल[ेा]|केल[ेा]|किया\s*गया|की\s*गई)",
    r"(?:has|have|is|are)\s+(?:been\s+|being\s+)?(?:credited|transferred|remitted|payable(?!\s+by\s+(?:you|the\s+(?:patient|insured))))",
    r"(?:इतक्या\s*)?रकमे(?:स|ला|वर)\s*(?:मंजूर|मान्य)", r"मं?जू?र\s*करून",
    r"(?:में|मध्ये)\s*(?:निपटा|स्वीकृत|मंजूर|सेटल)",
    r"की\s*स्वीकृति\s*(?:दी|प्रदान)",
    r"(?:की\s*राशि\s*)?(?:स्वीकृत|मं?जू?र)\s*(?:है|हैं|की\s*जा|किए\s*(?:गए|जाते))",
    r"(?:की\s*राशि\s*)?(?:आपके|अस्पताल\s*के)\s*(?:पंजीकृत\s*)?(?:बैंक\s*)?खाते\s*में",
    r"(?:इतकी\s*|ची\s*)?(?:रक्कम\s*)?(?:मंजूर|मान्य|अदा|जमा)\s*(?:करण्यात\s*(?:आल|येत\s*आहे)|केल)",
    r"(?:तुमच्या|आपल्या|रुग्णालयाच्या|हॉस्पिटलच्या)\s*(?:नोंदणीकृत\s*)?(?:बँक\s*)?खात्यात",
]
_DENIED_AFTER = [
    r"(?:is|are|was|stands|has\s+been|have\s+been|being)?\s*(?:hereby\s+)?(?:not\s+payable|denied|disallowed|deducted|rejected|repudiated|not\s+admissible|not\s+admitted|non-?payable)",
    r"(?:की|का|चा|ची)\s*कटौती",
    r"claimed\s+is\s+(?:hereby\s+)?(?:repudiated|rejected|denied|not\s+payable)",
    r"(?:देता\s*येणार\s*नाही|देय\s*नाही|देय\s*नहीं|भुगतान\s*नहीं)",
    r"(?:relates?|pertains?)\s+to\s+(?:[a-z\-]+\s+){0,6}(?:not|non-?)\s*payable",
    r"(?:की\s*(?:पूरी\s*|संपूर्ण\s*)?राशि\s*)?(?:अस्वीकृत|नामंजूर|अमान्य|कम)\s*(?:है|हैं|(?:की|किए|किया)\s*(?:गई|गए|गया|जाती|जाते|जाता)|कर\s*द)",
    r"(?:की\s*राशि\s*)?(?:काटे|काटी|घटाए|घटाई|रोके|रोकी)\s*(?:गए|गई|गयी)",
    r"(?:इतकी\s*|ची\s*)?(?:रक्कम\s*)?(?:नाकारण्यात|कापण्यात)\s*(?:आल|येत)",
    r"(?:इतकी\s*|ची\s*)?(?:रक्कम\s*)?(?:नामंजूर|अमान्य|वजा|कपात|कमी)\s*(?:करण्यात\s*(?:आल|येत)|केल)",
]
_CLAIMED_AFTER = [r"(?:के|का|की|चा|ची|चे|च्या)\s*(?:आपका|आपकी|आपके|आपला|आपली|आपले|तुमचा|तुमची)?\s*(?:भुगतान\s*का\s*)?(?:संशोधित\s*|सुधारित\s*)?(?:दावा|दावे|दाव्या|क्लेम|बिल|बिले)",
    r"(?:की|का)\s*(?:राशि|रक्कम)\s*(?:का|चा)\s*(?:दावा|क्लेम)",
    r"च्या\s*(?:खर्चाच्या\s*)?प्रतिपूर्ती",
    r"(?:या\s*)?रकमे(?:च्या|चा|ची)\s*(?:दावा|दाव्या)",

    r"(?:(?:was|were|has\s+been|as)\s+)?(?:claimed|requested|billed)(?:\s+by\s+(?:you|the\s+hospital))?(?!\s+(?:for|towards|under|against|is|are|as|by))",
    r"(?:की\s*राशि\s*)?के\s*लिए\s*(?:प्रतिपूर्ति\s*)?(?:प्रस्तुत\s*)?(?:किए\s*गए\s*)?(?:दावे|दावा|क्लेम|बिल)",
    r"(?:की|के|का|ची|च्या)\s*(?:राशि\s*की\s*|रकमेची\s*)?(?:माँग|मांग|मागणी)",
    r"(?:की|के)\s*प्रतिपूर्ति\s*(?:की\s*(?:माँग|मांग)|का\s*(?:दावा|अनुरोध)|हेतु|के\s*लिए)",
    r"इतक्या\s*(?:रकमे|खर्चा)(?:ची\s*(?:मागणी|बिले)|च्या\s*(?:दाव्या|प्रतिपूर्ती)|चा\s*दावा)",
    r"(?:साठी|करिता)\s*(?:सादर\s*|दाखल\s*)?(?:केलेल्या\s*)?(?:दाव्या|दावा|क्लेम|बिला)",]

# Weaker signs of the claimed amount, used only when nothing else says what an amount is.
_CLAIMED_ELSE_BEFORE = [
    r"(?:claim|bills?|expenses|invoices?|estimate)(?:\s+(?!polic|premium|cover|deposit|advance|limit|room|medicine|pharmacy|drug|lab|missing|unpaid|not\b)[a-z]+){0,4},?"
    r"\s+(?:(?:amounting|aggregating|totall?ing|adding\s+up)\s+to|totall?ing|worth|valued\s+at)(?:\s+(?:a|an)\s+(?:total|sum|amount)\s+of)?",
]
_REQUEST = r"(?:कैशलेस|कॅशलेस|प्री-?\s?ऑथ(?:राइजेशन|रायझेशन)?|पूर्व-?\s?(?:स्वीकृति|अनुमोदन|मंजूरी|मंजुरी|मान्यता)|प्रतिपूर्ति|प्रतिपूर्ती)"
_CLAIMED_ELSE_AFTER = [
    rf"(?:का|की|के)\s*(?:{_REQUEST}\s*)?(?:का\s*|की\s*|हेतु\s*)?(?:अनुरोध|म[ांँ]+ग)(?!\s*(?:शुल्क|फॉर्म|पत्र))",
    r"(?:का|की|के)\s*(?:अनुमानित\s*(?:खर्च|व्यय|राशि|लागत)|अनुमान)",
    rf"(?:चा|ची|चे|च्या|इतक्या|इतकी)\s*{_REQUEST}(?:ची|चा)?\s*(?:विनंती|मागणी)",
    r"(?:चा|चे|च्या|इतक्या|इतका)\s*अं?दाज(?:पत्रक|(?:ित|े)?\s*खर्चा?(?:ची|चा|च्या|चे)?|(?![\u0900-\u097F]))",
    r"(?:चा|ची|च्या)\s*(?:(?:वैद्यकीय|औषधोपचार|रुग्णालयीन|हॉस्पिटल(?:च्या)?|रुग्णालयाच्या|उपचार(?:ां?च्या)?|एकूण)\s+){0,2}खर्चा(?:चा|ची|च्या)\s*(?:दावा|दाव्या|क्लेम)",
]
# Bills that are missing, asked for, or of another claim are not what was claimed.
_NOT_THIS_CLAIM_AFTER = re.compile(
    r"[^.,;।]{0,60}\b(?:not|missing|without|duplicate|illegible|unsigned|wanting|short|outside|excluded|revised|reduced|corrected|within|returned|personal|attendant|wrong)\b"
    r"|[^.,;।]{0,60}(?:गलत|ग़लत|भेजें|भेजिए|भेज\s*दें|जमा\s*करें|संशोधित|निपटा|चुकीच|पाठवा|सादर\s*करा|सुधारित)", re.IGNORECASE)
_NOT_THIS_CLAIM_BEFORE = re.compile(
    r"\b(?:please|kindly|send|submit|provide|furnish|requested\s+to|original|duplicate|only|some|certain|other|previous|earlier|past|last|further|additional|pre-?hospitali[sz]ation|"
    r"post-?hospitali[sz]ation|medicines?|pharmacy|chemist|drugs?|lab|laboratory|of\s+which|out\s+of|deposit|advance|against)\b"
    r"|कृपया|पिछल|पहले\s*के|पुराने|मूल\s|केवल|सिर्फ|मागील|आधीच्या|फक्त|केवळ|मूळ\s", re.IGNORECASE)
# "The entire claimed amount of Rs. X stands rejected": X is the claimed amount and the refused one.
_WHOLE_CLAIM = re.compile(
    r"(?:(?:entire|whole|full|total)\s+claim(?:ed)?\s+amount(?:\s+of)?|(?:दावे|दावा|क्लेम)\s*की\s*(?:पूरी|संपूर्ण|सम्पूर्ण|समस्त|कुल)\s*राशि"
    r"|(?:दाव्याची|क्लेमची)\s*(?:संपूर्ण|पूर्ण|एकूण|सर्व)\s*रक्कम)[ \t:：\-–ः]*$",
    re.IGNORECASE,
)
_ONE_ITEM_BILL = re.compile(r"(?:medicines?|pharmacy|chemist|drugs?|lab|laboratory|ambulance|room|food|canteen)(?:['’]?s)?\s+(?:total\s+)?(?:bills?|invoices?)[^.]{0,20}$", re.IGNORECASE)

# Sums that are none of the three: the words right before them ("sum insured of Rs.", "you have paid Rs."), or a rate after them.
_OTHER_BEFORE = re.compile(
    r"(?:सह-?\s?|(?:आपके|मरीज|रोगी|बीमित)\s*द्वारा\s*)(?:देय|भुगतान)[^0-9]{0,20}$"
    r"|(?:you|patient|insured|family)\s+(?:(?:have|has|had|already|also)\s+){0,3}(?:paid|deposited)\s+(?:(?:a|an)\s+(?:sum|amount)\s+of\s+)?$"
    r"|(?:premium|sum\s+insured|(?:sub-?)?limit|co-?pay(?:ment)?|deductible|room\s+rent|up\s+to|policy\s+of|cover(?:age)?"
    r"|प्रीमियम|हप्ता|बीमा\s*(?:राशि|धन)|विमा\s*रक्कम|सीमा|मर्यादा|किराया|भाडे)"
    r"(?:\s+(?:amount|paid|payable|claimed|is|was|of|at|for|under|the|your|policy|भुगतान|है|आहे)){0,4}[ \t:：\-–ः]*$",
    re.IGNORECASE,
)
_RATE_AFTER = re.compile(r"[ \t]*(?:/-)?[ \t]*(?:per[ \t]+(?:day|eye|person|year)|/[ \t]*(?:day|दिन)|a[ \t]+day|प्रति[ \t]*(?:दिन|दिवस)|दररोज)", re.IGNORECASE)
_EXPENSES = re.compile(r"claim|bill|expense|estimate|request", re.IGNORECASE)
_TOTAL_SUM_OF = re.compile(r"(?:for|of|to|totall?ing|worth)\s+(?:a\s+|an\s+)?total\s+(?:sum\s+|amount\s+)?(?:of\s+)?$", re.IGNORECASE)
_DECIDED = re.compile(
    r"approv|settl|paid|pay|sanction|deduct|disallow|reject|repudiat|den(?:y|ied)|declin|limit|rent|premium|insured|cover|policy", re.IGNORECASE
)
_SENTENCE_END = re.compile(r"(?<!\bMr)(?<!\bMrs)(?<!\bMs)(?<!\bDr)(?<!\bRs)(?<!\bNo)(?<!\b[A-Z])[.।;](?=\s)|\n[ \t]*\n")
# "Rs. 6,300 for gloves and Rs. 15,200 for food": parts of a sum, not the sum.
_MORE_PARTS = re.compile(r"[ \t]*(?:/-)?[ \t]*(?:for|towards|against|on|के\s*लिए|साठी|बद्दल)[ \t][^.।\n]{0,60}(?:,|&|and|और|तथा|एवं|आणि|व)[ \t]*$", re.IGNORECASE)
_WRAPPED_LINE = 45  # a line at least this long runs on into the next one


def _roles_tail(before: str, patterns: List[str]) -> Optional[int]:
    """Start offset of a label that ends right where the amount begins, e.g. 'Amount paid: '."""
    tail = before[-90:]
    for p in patterns:
        m = re.search(rf"(?:{p})[ \t:：\-–ः]*$", tail, re.IGNORECASE)
        if m:
            return len(before) - len(tail) + m.start()
    return None


def _roles_head(after: str, patterns: List[str]) -> Optional[int]:
    head = after[:80]
    for p in patterns:
        m = re.match(rf"[ \t]*(?:/-)?[ \t]*(?:{p})", head, re.IGNORECASE)
        if m:
            return m.end()
    return None


def _under_a_list_of_labels(text: str, start: int) -> bool:
    """The amount stands alone under two labels ("Amount claimed / Amount approved / Rs. ..."): whose it is cannot be seen."""
    line = text.rfind("\n", 0, start) + 1
    if text[line:start].strip():
        return False
    above = text[max(0, line - 200) : line].rstrip("\n").split("\n")[-2:]
    return len(above) == 2 and all(role_of_label(a)[0] for a in above)


def _text_after(text: str, end: int, next_start: int) -> str:
    """What follows an amount on its line, and on the next when the sentence runs on."""
    after = text[end : min(next_start, end + 90)]
    first, newline, more = after.partition("\n")
    line_start = text.rfind("\n", 0, end) + 1
    line_end = text.find("\n", end)
    if not newline or line_end - line_start < _WRAPPED_LINE and len(first.strip(" \t/-")) < 2:
        return first
    following = more.split("\n")[0]
    return first if re.search(r"[:：|]|[ \t]{3,}", following) or first.rstrip().endswith((".", "।")) else f"{first} {following}"


def _classify(text: str, start: int, end: int, prev_end: int, next_start: int) -> Optional[Tuple[str, int, int]]:
    """Which amount this is (claimed / paid / denied) and the quote span, or None if the context is not clear."""
    before = text[max(prev_end, start - 320) : start].replace("\n", " ")
    base = start - len(before)
    after = _text_after(text, end, next_start)
    if _OTHER_BEFORE.search(before[-90:]) or _RATE_AFTER.match(after):
        return None
    hits: List[Tuple[str, int, int]] = []
    for role, bp, ap in (
        ("paid", _PAID_BEFORE, _PAID_AFTER),
        ("denied", _DENIED_BEFORE, _DENIED_AFTER),
        ("claimed", _CLAIMED_BEFORE, _CLAIMED_AFTER),
    ):
        b = _roles_tail(before, bp)
        if b is not None:
            hits.append((role, base + b, end))
            continue
        a = _roles_head(after, ap)
        if a is not None:
            hits.append((role, start, end + a))
    whole = _WHOLE_CLAIM.search(before[-90:])
    if whole and [h[0] for h in hits] == ["denied", "claimed"]:
        hits.pop()  # ``_readings`` adds the claimed amount
    if [h[0] for h in hits] == ["claimed"] and hits[0][1] < start and _ONE_ITEM_BILL.search(before[-60:]):
        return None
    if not hits and not _NOT_THIS_CLAIM_AFTER.match(after) and not _NOT_THIS_CLAIM_BEFORE.search(_SENTENCE_END.split(before)[-1]):
        b, a = _roles_tail(before, _CLAIMED_ELSE_BEFORE), _roles_head(after, _CLAIMED_ELSE_AFTER)
        if b is not None or a is not None:
            hits.append(("claimed", start if b is None else base + b, end + (a or 0)))
    if not hits:
        ending = re.match(r"[ \t]*(?:/-)?[ \t]*(?:का|के|की|चा|चे|ची)\s*(?:है|हैं|था|थी|आहे|होता|होती)", after)
        if ending and re.search(r"दावा|दावे|क्लेम|claim", before[-160:], re.IGNORECASE):
            hits.append(("claimed", start, end + ending.end()))
    if [h[0] for h in hits] == ["paid", "claimed"] and (hits[0][1] < hits[1][1] or hits[0][2] > end and re.match(r"[ \t]*(?:/-)?[ \t]*(?:में|मध्ये|(?:इतक्या\s*)?रकमे(?:स|ला|वर))", after)):
        hits.pop()  # "settled your claim for": the claim is only what was settled
    if not hits and _TOTAL_SUM_OF.search(before):
        sentence = _SENTENCE_END.split(text[start - len(before) : start])[-1]
        if _EXPENSES.search(sentence) and not _DECIDED.search(sentence):
            hits.append(("claimed", start - len(sentence.lstrip()), end))
    if len(hits) != 1:
        return None  # no clear reading, or two roles claim it: leave it unassigned
    return hits[0]


def _readings(text: str) -> List[Reading]:
    """Every amount with its role, in order. A table's total row and a labelled row settle what stands inside them."""

    def read(figure: str, end: int) -> Optional[Tuple[str, int]]:
        return read_figure(text, figure, end)

    settled = table_totals(text, read)
    table_lines = {r.quote_start: r.quote_end for r in settled}
    settled += [r for r in rows(text, read) if text.rfind("\n", 0, r.start) + 1 not in table_lines]
    # Where a table line or a labelled amount stands, and whether its role is settled there.
    spans = {start: (end, True) for start, end in table_lines.items()}
    spans.update({r.start: (r.end, r.role is not None) for r in settled if table_lines.get(r.quote_start) != r.end})
    span_starts = sorted(spans)
    found = mentions(text)
    starts = sorted({a for a, _, _ in found} | set(spans))
    ends = sorted({b for _, b, _ in found} | {b for b, _ in spans.values()})
    out = list(settled)
    for i, (start, end, value) in enumerate(found):
        at = span_starts[bisect_left(span_starts, end) - 1] if span_starts and span_starts[0] < end else None
        in_span = at is not None and start < spans[at][0]
        if in_span and spans[at][1]:
            continue
        earlier, later = bisect_right(ends, start), bisect_left(starts, end)
        prev_end = ends[earlier - 1] if earlier else 0
        next_start = starts[later] if later < len(starts) else len(text)
        verdict = _classify(text, start, end, prev_end, next_start)
        if verdict is None or _under_a_list_of_labels(text, start):
            continue
        role, q_start, q_end = verdict
        if role == "claimed" and _NIL_RE.fullmatch(text[start:end]):
            continue
        rank = "item" if role == "denied" and in_span else "plain"
        if role == "denied" and _WHOLE_CLAIM.search(text[max(prev_end, start - 90) : start].replace("\n", " ")):
            out.append(Reading(start, end, value, "claimed", "plain", max(prev_end, text.rfind("\n", 0, start) + 1), q_end))
        if role == "denied" and i + 1 < len(found) and found[i + 1][0] == next_start and _MORE_PARTS.match(text[end:next_start]):
            rank = "item"
            out.append(Reading(*found[i + 1], None, "item", *found[i + 1][:2]))
        out.append(Reading(start, end, value, role, rank, q_start, q_end))
    return sorted(out, key=lambda r: r.start)


def _refused(readings: List[Reading]) -> List[Reading]:
    """A stated total goes before the rest, and single deductions count only when there is just one."""
    denied = [r for r in readings if r.role == "denied"]
    for rank in ("total", "plain"):
        chosen = [r for r in denied if r.rank == rank]
        if chosen:
            return chosen
    items = {(r.start, r.value) for r in readings if r.rank == "item"}
    return denied if len({value for _, value in items}) == 1 else []


def _fact(readings: List[Reading], original: str) -> LetterFact:
    """ "81,500" and "81,500.00" are the same reading: the first one is kept."""
    first: Dict[Decimal, str] = {}
    pairs = []
    for r in readings:
        pairs.append((first.setdefault(Decimal(r.value), r.value), quote_from(original, r.quote_start, r.quote_end)))
    return fact_from(pairs)


def amounts(text: str, original: str) -> Dict[str, LetterFact]:
    """claimed_amount / paid_amount / denied_amount facts."""
    readings = _readings(text)
    return {
        "claimed_amount": _fact([r for r in readings if r.role == "claimed"], original),
        "paid_amount": _fact([r for r in readings if r.role == "paid"], original),
        "denied_amount": _fact(_refused(readings), original),
    }
