"""
Kadi — Direct-Identifier Redaction.

ADR-003 and the README state that persistent records retain only de-identified clinical
metadata. The raw OCR excerpt stored as a ``document_text`` entity previously violated
that: it kept the first 1000 characters of the document verbatim, patient name and
contact details included.

That excerpt cannot simply be dropped — BillNyay's appeal pipeline reads it to recover
denial codes, insurer reasons and policy clauses. So direct identifiers are stripped while
the clinical and billing content the agents need is preserved.

Scope note: this removes *direct* identifiers (name, phone, government ID, email,
address, and hospital, policy, bill and claim record numbers), by labels, shapes, common
names and place on the page (ADR-065). It misses some: see docs/evaluation/masking.md for how
many. It is not formal anonymisation — a diagnosis plus a hospital name can still be
re-identifying in a small population. Documentation must not claim more than this.
"""

import re
from typing import List, Optional, Pattern, Tuple

from kadi.privacy.addresses import mask_home_addresses
from kadi.privacy.names import all_names, mask_address_blocks, mask_names
from kadi.privacy.record_numbers import find_record_numbers, mask_quoted_parts, mask_record_numbers

REDACTION_MARK = "[REDACTED]"

# The separator between a label and its value. Historically only ":" or "-" (SEC-11
# expands this): hospital documents commonly lay identity fields out in a whitespace-
# aligned table instead — "Patient Name        John Doe" with no colon at all — and that
# shape was NOT redacted before. Two-or-more spaces/tabs is deliberately required (not a
# single space) so an ordinary sentence like "Name calling is not permitted" is never
# mistaken for a labelled field.
_LABEL_SEPARATOR = r"(?:[^\S\n]*[:\-][^\S\n]*|[^\S\n]{2,})"

# Labelled identity fields: keep the label, drop the value. Bounded to a single line with
# [^\n] so a match can never run on into the following line.
_LABELLED_IDENTIFIER_PATTERNS: List[Tuple[Pattern[str], str]] = [
    (
        re.compile(
            r"(?P<label>^[^\S\n]*(?:patient(?:[^\S\n]*name)?|name[^\S\n]*of[^\S\n]*patient|"
            r"insured(?:[^\S\n]*name)?|attendant|guardian|father'?s?[^\S\n]*name|"
            r"mother'?s?[^\S\n]*name|spouse)" + _LABEL_SEPARATOR + r")[^\n]+",
            re.IGNORECASE | re.MULTILINE,
        ),
        r"\g<label>" + REDACTION_MARK,
    ),
    (
        re.compile(
            r"(?P<label>^[^\S\n]*(?:address|residence|street|city|pin(?:[^\S\n]*code)?|"
            r"contact|phone|mobile|tel(?:ephone)?|email|e-mail|abha(?:[^\S\n]*(?:number|no|id))?)"
            + _LABEL_SEPARATOR + r")[^\n]+",
            re.IGNORECASE | re.MULTILINE,
        ),
        r"\g<label>" + REDACTION_MARK,
    ),
]

# P2: the labelled-identifier patterns above only match English labels. A document with
# a Hindi/Marathi-labelled identity field (common — this project explicitly supports
# trilingual documents) was NOT redacted at all by the check above, even though the
# free-standing patterns below (email/Aadhaar/PAN/phone — script-independent, matching
# digit/character shapes) still caught those. Standard Hindi/Marathi administrative
# vocabulary, not project-invented terms.
_LABELLED_IDENTIFIER_PATTERNS_DEVANAGARI: List[Tuple[Pattern[str], str]] = [
    (
        re.compile(
            r"(?P<label>^[^\S\n]*(?:"
            r"रोगी(?:[^\S\n]*का)?[^\S\n]*नाम|मरीज़?(?:[^\S\n]*का)?[^\S\n]*नाम|"  # patient's name (Hindi)
            r"रुग्णाच[ें][^\S\n]*नाव|"  # patient's name (Marathi)
            r"पिता[^\S\n]*का[^\S\n]*नाम|माता[^\S\n]*का[^\S\n]*नाम|"  # father's/mother's name (Hindi)
            r"वडिलांचे[^\S\n]*नाव|आईचे[^\S\n]*नाव|"  # father's/mother's name (Marathi)
            r"पति[^\S\n]*/?[^\S\n]*पत्नी[^\S\n]*का[^\S\n]*नाम|"  # spouse's name (Hindi)
            r"नाम|नाव"  # bare "name" (Hindi / Marathi) — kept last, most general; not a table heading
            r")" + _LABEL_SEPARATOR + r")(?!तपशील|विवरण)[^\n]+",
            re.MULTILINE,
        ),
        r"\g<label>" + REDACTION_MARK,
    ),
    (
        re.compile(
            r"(?P<label>^[^\S\n]*(?:"
            r"पता|पत्ता|"  # address (Hindi / Marathi)
            r"संपर्क|सम्पर्क|"  # contact
            r"फोन|मोबाइल|मोबाईल|दूरभाष|"  # phone / mobile / telephone
            r"ईमेल|इमेल|"  # email
            r"आभा(?:[^\S\n]*(?:नंबर|संख्या))?"  # ABHA (Hindi transliteration)
            r")" + _LABEL_SEPARATOR + r")[^\n]+",
            re.MULTILINE,
        ),
        r"\g<label>" + REDACTION_MARK,
    ),
]

# Record numbers (failure register O3). They may sit anywhere on a line (table layouts put two
# fields side by side), so the match is not anchored. The value must contain a digit, and apart
# from UHID, MRN, CCN, URN and "driving licence" the label needs "no", "number" or "id", so "Policy clause 4.1" or "Bill amount"
# is never taken for a record number.
#
# Labels added 2026-12-10: patient/hospital/IPD/OPD/registration numbers, CCN, pre-authorisation,
# TPA, health and ration cards, PM-JAY beneficiary IDs and URN, lab and sample numbers, employee
# ID, voter ID, passport and driving licence. "Ref No" is deliberately NOT a label: denial letters
# cite IRDAI circulars as "Ref No. IRDAI/HLT/REG/CIR/...", which BimaNyay needs intact.
_RECORD_NUMBER_LABEL = (
    r"(?<!\w)(?:(?:uhid|mrn|ccn(?![a-z])|urn|driving[^\S\n]*licen[cs]e)(?:[^\S\n]*(?:no|number|id)\b)?|"
    r"(?:policy|bill|invoice|claim|admission|registration|reg\.?|membership|member|ip|op|ipd|opd|"
    r"patient|hospital|pre[^\S\n]?-?auth(?:ori[sz]ation)?|tpa|card|employee|pmjay|beneficiary|"
    r"lab|sample|voter|epic|passport)"
    r"[^\S\n]*(?:(?:no|number|id)\b|#)|"
    r"(?:पॉलिसी|पालिसी|बिल|दावा|क्लेम|भर्ती)[^\S\n]*(?:क्रमांक|संख्या|नंबर|क्र))"
)
_RECORD_NUMBER_PATTERNS: List[Tuple[Pattern[str], str]] = [
    (
        re.compile(
            r"(?P<label>" + _RECORD_NUMBER_LABEL + r"[^\S\n]*(?:[.:#|\-]+[^\S\n]*)?)"
            r"(?=[\w./\-]*\d)\w[\w/\-]*(?:\.[\w/\-]+)*(?:[^\S\n]\d{3,})*",
            re.IGNORECASE,
        ),
        r"\g<label>" + REDACTION_MARK,
    ),
]

_PATIENT_NAME_RE = re.compile(
    r"^[^\S\n]*(?:patient(?:[^\S\n]*name)?|name[^\S\n]*of[^\S\n]*patient|"
    r"रोगी(?:[^\S\n]*का)?[^\S\n]*नाम|मरीज़?(?:[^\S\n]*का)?[^\S\n]*नाम|रुग्णाच[ें][^\S\n]*नाव)"
    + _LABEL_SEPARATOR + r"(?P<value>[^\n]+)",
    re.IGNORECASE | re.MULTILINE,
)

_DATE_VALUE = (
    r"(?:[\dOol]{1,4}[/.\-]\w{1,9}[/.\-][\dOol]{1,4}|\d{1,2}[^\S\n]+[\u0900-\u0963]+,?[^\S\n]+\d{4}|\d{1,2}(?:st|nd|rd|th)?[^\S\n]+[^\W\d_]+,?[^\S\n]+\d{4}|"
    r"[^\W\d_]+[^\S\n]+\d{1,2},?[^\S\n]+\d{4})"
)
_LABEL_END = r"[^\S\n]*(?:(?:no|number)\b\.?)?[^\S\n]*[:.#\-]?[^\S\n]*)"
# Date of birth; the insurer's own reference for the claim; a bank account. A plain "Ref No." is left alone:
# letters cite IRDAI circulars that way.
_LABELLED_VALUE_PATTERNS: List[Tuple[Pattern[str], str]] = [
    (
        re.compile(
            r"(?P<label>(?<![\w\u0900-\u0963])(?:d\.?o\.?b\.?|date[^\S\n]of[^\S\n]birth|birth[^\S\n]?date|(?<!new )born(?:[^\S\n]on)?|"
            r"जन्म(?:[^\S\n]?(?:तारीख|तिथि|दिनांक|दि\.?))?|ज\.?[^\S\n]?(?:ता|दि)\.)[^\S\n]*[:\-]?[^\S\n]*)" + _DATE_VALUE,
            re.IGNORECASE,
        ),
        r"\g<label>" + REDACTION_MARK,
    ),
    (
        re.compile(
            r"(?P<label>(?<!\w)(?:our|your|claim|file)[^\S\n]+ref(?:erence)?\b\.?" + _LABEL_END
            + r"(?!IRDAI?/)(?=[\w/\-]*\d)[A-Za-z0-9][\w/\-]*",
            re.IGNORECASE,
        ),
        r"\g<label>" + REDACTION_MARK,
    ),
    (
        re.compile(r"(?P<label>(?<!\w)(?:a/?c|account|acct)\b\.?" + _LABEL_END + r"\d[\d \-]{6,20}\d", re.IGNORECASE),
        r"\g<label>" + REDACTION_MARK,
    ),
]

# Free-standing identifiers that can appear anywhere in the text.
_FREE_IDENTIFIER_PATTERNS: List[Tuple[Pattern[str], str]] = [
    # Email
    # The lookbehind starts a match only at the head of a run, which keeps long runs linear.
    (re.compile(r"(?<![\w.+-])[\w.+-]+@[\w-]+\.[\w.]{2,}\b"), REDACTION_MARK),
    # ABHA (Ayushman Bharat Health Account) number: 14 digits, optionally grouped
    # 2-4-4-4 with spaces or hyphens (e.g. "91-2345-6789-0123"). Checked before Aadhaar
    # (12 digits) so a 14-digit ABHA number is never left with a redacted 12-digit
    # substring and 2 stray leading digits.
    (re.compile(r"(?<![A-Za-z\d₹])\d{2}[ -]?\d{4}[ -]?\d{4}[ -]?\d{4}(?![A-Za-z\d])"), REDACTION_MARK),
    # Aadhaar: 12 digits, optionally grouped 4-4-4. Checked before phone numbers.
    (re.compile(r"(?<![A-Za-z\d₹])\d{4}[ -]?\d{4}[ -]?\d{4}(?![A-Za-z\d])"), REDACTION_MARK),
    # PAN: AAAAA9999A
    (re.compile(r"\b[A-Z]{5} ?\d{4} ?[A-Z]\b"), REDACTION_MARK),
    # Indian mobile number, optionally +91 prefixed. Not preceded by a currency symbol,
    # so billed amounts are never mistaken for phone numbers.
    (
        re.compile(r"(?<![\d₹.])(?:\+?91[ -]?)?\b[6-9६-९]\d{9}\b(?![\d.])"),
        REDACTION_MARK,
    ),
    # The same number written in groups, and a landline with its area code.
    (
        re.compile(
            r"(?<![\d₹.,/\-])(?:\+?91[ -]?)?[6-9६-९](?:\d{4}[ -]\d{5}|\d{2}[ -]\d{3}[ -]\d{4})\b(?![.,]?\d)"),
        REDACTION_MARK,
    ),
    (re.compile(r"(?<![\d₹.,/\-])0\d{2,4}[ -]\d{6,8}\b(?![.,]?\d)"), REDACTION_MARK),
    # A number already part-hidden by its sender ("XXXX XXXX 4821") still shows its last digits.
    (re.compile(r"(?<![\w*])[Xx*](?:[ \-]?[Xx*]){1,20}[ \-]?(?=[\dOol]*\d)[\dOol]{2,6}\b"), REDACTION_MARK),
    # Beside a phone label anywhere on the line, however it is grouped. Toll-free lines are not personal.
    (
        re.compile(
            r"(?P<label>(?<!\w)(?:mob(?:ile)?|ph(?:one)?|tel|cell|contact|whatsapp|मो|मोबाईल|मोबाइल|फोन|दूरध्वनी|भ्रमणध्वनी|संपर्क)\b\.?"
            r"[^\S\n]*(?:no|number|नं|क्र|क्रमांक)?[.:\-]*[^\S\n]*)(?!1[89]00|1860)\+?\d(?:[ \-]?[\dOol]){7,13}(?![\d.,/])",
            re.IGNORECASE,
        ),
        r"\g<label>" + REDACTION_MARK,
    ),
    # UPI ID: like an email address, without the dot.
    (re.compile(r"(?<![\w.+-])[\w.+-]{2,}@[A-Za-z]{2,}\b(?!\.\w)"), REDACTION_MARK),
]


_FIGURE = r"[\dOolI]"
# A phone number in groups of any size: a mobile (ten figures, from 6 to 9) or a landline (0 and nine or ten more).
_GROUPED_PHONE = re.compile(
    rf"(?<![A-Za-z\d₹.,/\-])(?:\(?\+?(?:00)?91\)?[ .\-]{{0,2}}|[0Oo०][ .\-]?)?[6-9६-९](?:[ .\-]?{_FIGURE}){{9}}(?![\w]|[.,/\-]\d)|"
    rf"(?<![A-Za-z\d₹.,/\-])[0Oo०][1-8१-८]{_FIGURE}{{1,3}}[ \-]{{1,2}}{_FIGURE}(?:[ \-]?{_FIGURE}){{5,7}}(?![\w]|[.,/\-]\d)"
)


def _mask_grouped_phones(text: str) -> str:
    def mask(m: "re.Match[str]") -> str:
        groups = [int(g) for g in re.split(r"[ .\-]+", m.group()) if g.isdigit()]
        priced = any(a * b == c for a, b, c in zip(groups, groups[1:], groups[2:]))  # "7500 2 15000" is a bill line
        figures = sum(c.isdigit() for c in m.group())
        return m.group() if priced or figures < 6 else REDACTION_MARK

    return _GROUPED_PHONE.sub(mask, text)


def redact_pii(text: str) -> str:
    """Removes direct personal identifiers, preserving clinical and billing content.

    Labelled fields keep their label so downstream agents still see the document's
    structure; only the identifying value is replaced.
    """
    if not text:
        return text or ""

    # Names first: the patterns below would remove the cues that show where a name is.
    names = all_names(text)
    redacted = mask_home_addresses(mask_address_blocks(text, REDACTION_MARK), names, REDACTION_MARK)
    redacted = mask_names(redacted, names, REDACTION_MARK)
    for pattern, replacement in _LABELLED_VALUE_PATTERNS:
        redacted = pattern.sub(replacement, redacted)
    for pattern, replacement in _LABELLED_IDENTIFIER_PATTERNS:
        redacted = pattern.sub(replacement, redacted)
    for pattern, replacement in _LABELLED_IDENTIFIER_PATTERNS_DEVANAGARI:
        redacted = pattern.sub(replacement, redacted)
    redacted = mask_record_numbers(_mask_grouped_phones(redacted), REDACTION_MARK)
    for pattern, replacement in _RECORD_NUMBER_PATTERNS:
        redacted = pattern.sub(replacement, redacted)
    for pattern, replacement in _FREE_IDENTIFIER_PATTERNS:
        redacted = pattern.sub(replacement, redacted)
    return mask_quoted_parts(redacted, text, REDACTION_MARK)


def labelled_patient_name(text: str) -> Optional[str]:
    """Reads the patient name from a labelled field, locally.

    The language model only sees redacted text, so the name has to come from here.
    """
    match = _PATIENT_NAME_RE.search(text or "")
    if not match:
        return None
    value = re.split(r"[^\S\n]{2,}|\|", match.group("value").strip())[0]
    return value.strip(" ,;") or None


def contains_direct_identifier(text: str) -> bool:
    """True when text still carries a recognisable direct identifier.

    Used by tests as a guard against regressions in the persistence path.
    """
    if not text:
        return False
    for pattern, _ in _LABELLED_IDENTIFIER_PATTERNS + _LABELLED_IDENTIFIER_PATTERNS_DEVANAGARI:
        for match in pattern.finditer(text):
            if REDACTION_MARK not in match.group(0):
                return True
    return bool(find_record_numbers(text)) or any(
        pattern.search(text) for pattern, _ in _RECORD_NUMBER_PATTERNS + _FREE_IDENTIFIER_PATTERNS)
