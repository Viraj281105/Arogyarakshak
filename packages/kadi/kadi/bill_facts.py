"""
Kadi: what a bill says about its own total and the stay.

Read while the text is in memory, because the document itself is never kept (ADR-003). Only amounts and two dates are
returned, so BillNyay can later check that the lines add up and that the days fit (ADR-047). Anything unclear is left out.
"""

import re
from datetime import date
from typing import Any, Dict, List, Optional

from kadi.denial_letter.fields import normalise_digits
from kadi.denial_letter.letter_date import date_at
from kadi.bill_words import has_devanagari
from kadi.line_items import has_unread_amounts, line_in_english, normalise_amount

_LAST_AMOUNT = re.compile(
    r"(?P<amount>(?<![\d.,])\d[\d,]*(?:\.\d{1,2})?)\s*(?:\((?:paid|unpaid|due|pending|cash|card|upi|only)\)|/-|only|paid)?\s*$",
    re.IGNORECASE,
)
_WORD = re.compile(r"[a-z]+")
_CURRENCY_WORDS = {"rs", "inr", "rupees"}
# A total's label has only these words, so "Total Knee Replacement" stays a charge.
_TOTAL_LABEL = {
    "total", "subtotal", "sub", "grand", "gross", "net", "final", "bill", "billed", "hospital", "amount", "amt", "charges", "value", "sum", "due",
    "payable", "balance", "to", "be", "of", "the", "in", "for",
}
_TOTAL_SIGNS = ({"total"}, {"subtotal"}, {"payable"}, {"balance"}, {"net", "amount"}, {"bill", "amount"})
_ADJUSTMENT = {
    "discount", "concession", "rebate", "waiver", "refund", "advance", "deposit", "paid", "received", "round", "rounded", "rounding", "tax", "gst",
    "cgst", "sgst", "igst", "vat", "cess", "tds", "copay", "deductible", "approved", "sanctioned", "settled", "insurance", "tpa",
}
_MAX_LINE_CHARS = 300
_MOST_KEPT = 20

_ADMISSION = re.compile(r"(?<![a-z])(?:admission|admitted|d\.?o\.?a)(?![a-z])|भर्ती|भरती|दाखल|प्रवेश", re.IGNORECASE)
_DISCHARGE = re.compile(r"(?<![a-z])(?:discharged?|d\.?o\.?d)(?![a-z])|डिस्चार्ज|छुट्टी|सुट्टी", re.IGNORECASE)
_NOT_YET = re.compile(r"(?:expected|planned|tentative|estimated|provisional|proposed|likely)\s+(?:date\s+of\s+)?$", re.IGNORECASE)
_LABEL_TO_DATE = 25
_MOST_LABELS = 200
_LONGEST_STAY_DAYS = 366


def _amounts(text: str) -> tuple[List[float], List[float]]:
    totals: List[float] = []
    adjustments: List[float] = []
    for line in text.splitlines():
        if len(line) > _MAX_LINE_CHARS:
            continue
        understood = True
        if has_devanagari(line):
            reading = line_in_english(line)
            line, understood = reading.text, reading.complete
        match = _LAST_AMOUNT.search(line)
        if not match:
            continue
        words = [w for w in _WORD.findall(line[: match.start()].lower()) if w not in _CURRENCY_WORDS]
        found = set(words)
        if found & _ADJUSTMENT and len(words) <= 6:
            kept = adjustments
        elif understood and found and found <= _TOTAL_LABEL and any(sign <= found for sign in _TOTAL_SIGNS):
            kept = totals
        else:
            continue
        amount = normalise_amount(match.group("amount"))
        if amount > 0 and len(kept) < _MOST_KEPT:
            kept.append(amount)
    return totals, adjustments


def _labelled_date(text: str, label: "re.Pattern[str]", other: "re.Pattern[str]") -> Optional[date]:
    """The one date written right after ``label``. None when there is none, or when two differ."""
    found = set()
    for count, match in enumerate(label.finditer(text)):
        if count >= _MOST_LABELS:
            return None
        if _NOT_YET.search(text[max(0, match.start() - 40) : match.start()]):
            continue
        for pos in range(match.end(), min(len(text), match.end() + _LABEL_TO_DATE + 1)):
            if text[pos] == "\n" or other.match(text, pos):
                break
            hit = date_at(text, pos)
            if hit:
                found.add(date.fromisoformat(hit[0]))
                break
            if text[pos].isdigit():
                break
    return found.pop() if len(found) == 1 else None


def read_bill_facts(text: str, *, complete: bool) -> Dict[str, Any]:
    """``complete`` is False when only part of the document could be read, so its lines cannot be expected to add up."""
    text = normalise_digits(text or "")
    totals, adjustments = _amounts(text)
    admission = _labelled_date(text, _ADMISSION, _DISCHARGE)
    discharge = _labelled_date(text, _DISCHARGE, _ADMISSION)
    known = admission is not None and discharge is not None and 0 <= (discharge - admission).days <= _LONGEST_STAY_DAYS
    return {
        "totals": totals,
        "adjustments": adjustments,
        "admission": admission.isoformat() if known else None,
        "discharge": discharge.isoformat() if known else None,
        "complete": bool(complete) and not has_unread_amounts(text),
    }
