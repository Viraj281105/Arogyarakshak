"""Kadi: finding home addresses so they can be masked. An office or hospital address is not personal and stays."""

import re
from typing import Collection, List

from kadi.privacy.name_runs import DEV, ORGANISATION

_SP = r"[^\S\n]"
_W = rf"[\w{DEV}]"

# Words that show a home.
_HOME = re.compile(
    r"\b(?:flat|house[ ]?no|h\.?[ ]?no|door[ ]no|d\.?[ ]?no|bungalow|apartments?|appts?|society|chawl|niwas|nivas|residency|row[ ]house|at[ ]post|"
    rf"at[ ]&[ ]post|vill(?:age)?)\b|(?<![{DEV}])(?:फ्लैट|फ्लॅट|मकान|घर[ ]?(?:क्र|नं|संख्या)|सोसायटी|सोसाइटी|अपार्टमेंट|चाळ|निवास|बंगला|मु\.?[ ]?पो|ग्राम(?=[ ]?(?:व[ ]|एवं[ ])?पो|[ ]?[:\-]))(?![{DEV}])",
    re.IGNORECASE,
)
# Words found in any address.
ADDRESS_LINE = re.compile(
    r"\b(?:flat|house|plot|apartments?|society|colony|sector|road|rd|lane|street|marg|nagar|chowk|near|opp|dist(?:rict)?|"
    r"taluka|tal|village|post|wing|tower|residency|niwas|nivas|bungalow|chawl|gali|mohalla|phase|cross|layout|enclave|vihar|puram|peth|"
    r"wadi|pada|bazar|bazaar|gaon|ganj|garden|heights|galli|h\.?[ ]?no|door[ ]no|behind|main|block)\b[^\d]*(?:,|$)|"
    r"\b[1-9]\d{2}[ ]?\d{3}\b(?![,.]?\d)|[१-९][०-९]{2}[ ]?[०-९]{3}(?![,.]?\d)|"
    rf"(?<![{DEV}])(?:[{DEV}]*(?:नगर|वाडी|वाडा|पेठ|गंज|पुरा|पुरम)|फ्लैट|फ्लॅट|मार्ग|रोड|रस्ता|गली|गल्ली|सोसायटी|कॉलनी|कॉलोनी|चौक|जिला|जिल्हा|तालुका|तहसील|निवास|भवन|"
    rf"सदन|मु\.?[ ]?पो|मोहल्ला|सेक्टर|विहार|अपार्टमेंट|मकान|घर[ ]?(?:क्र|नं)|प्लॉट|बंगला|चाळ|के[ ]पास|जवळ|ग्राम|पोस्ट|थाना|ता\.|जि\.)(?![{DEV}])",
    re.IGNORECASE,
)
BLOCK_END = re.compile(
    r"^\s*(?:(?:dear|sub|subject|re|ref|date|policy|claim|phone|mobile|mob|age|bill|admission)\b|विषय|दिनांक|प्रिय|महोदय|संदर्भ|आयु|वय|उम्र)", re.IGNORECASE)
_LABEL = re.compile(
    rf"(?<!{_W})(?:(?:residential|permanent|present|home|correspondence|postal)[^\S\n])?(?:address|addr|add)(?:\.|(?!{_W}))|"
    rf"(?<!{_W})(?:residing[^\S\n]at|resident[^\S\n]of|r/o|residence)(?!{_W})|(?<!{_W})(?:पता(?![ ]+(?:चल|लग|नह|कर))|पत्ता|निवासी|राहणार|रहिवासी|रा\.)(?!{_W})",
    re.IGNORECASE,
)
_OFFICE = re.compile(rf"(?<!{_W}){ORGANISATION}(?!{_W})|\b(?:office|department|dept|chambers)\b|कार्यालय", re.IGNORECASE)
_STREET = re.compile(
    r"road|rd|marg|nagar|chowk|street|lane|colony|society|apartments?|building|bhavan|bhawan|complex|market|co|मार्ग|रोड|नगर|चौक|रस्ता|पथ|कॉलनी|कॉलोनी|"
    r"सोसायटी|भवन|फुले|बाल|जन|सेवा", re.IGNORECASE)
_MONEY = re.compile(r"(?:rs|inr|₹|रु)[. ]*\d|\d\.\d\d\b", re.IGNORECASE)


def _is_office(line: str) -> bool:
    return any(not _STREET.fullmatch(m.group()) for m in _OFFICE.finditer(line))


def _is_address(line: str) -> bool:
    return bool(line.strip() and not BLOCK_END.match(line) and ADDRESS_LINE.search(line) and not _MONEY.search(line))


def mask_home_addresses(text: str, names: Collection[str], mark: str) -> str:
    """Labelled addresses with the lines they run on to, lines under a name, and lines that name a home."""
    lines = text.split("\n")
    known = {n.casefold() for n in names}
    out: List[str] = list(lines)
    i = 0
    while i < len(lines):
        line, following = lines[i], False
        label = _LABEL.search(line)
        rest = line[label.end():] if label else ""
        value = rest.lstrip(" \t:.-–")
        bare = re.sub(rf"^{_SP}*(?:(?:mr|mrs|ms|shri|smt|dr)\b\.?|श्रीमती|श्री\.?|सौ\.?|सुश्री)?{_SP}*", "", line, flags=re.IGNORECASE)
        if label and value and (_is_address(value) or _HOME.search(value)) and not _is_office(line[:label.start()] + value):
            cut = re.search(rf"{_SP}{{3,}}\S|\|", value)  # another column beside it
            value = value[:cut.start()] if cut else value
            at = line.index(value, label.end())
            out[i] = line[:at] + mark + line[at + len(value):]
            following = True
        elif bare.strip(" ,.").casefold() in known:
            following = True
        elif _HOME.search(line) and _is_address(line) and not _is_office(line) and len(line) < 90 and not label:
            out[i] = mark
            following = True
        i += 1
        for _ in range(4):
            if not following or i >= len(lines) or not _is_address(lines[i]) or _is_office(lines[i]) or ":" in lines[i]:
                break
            out[i] = mark
            i += 1
    return "\n".join(out)
