"""
What is in it: "Each film coated tablet contains: Amoxycillin Trihydrate IP equivalent to Amoxycillin 500 mg ..." (ADR-078).

The name is taken from the composition, because the price list goes by ingredient. Where the pack says "equivalent to", the strength
belongs to the ingredient named after it. Without a composition the generic title ("Telmisartan Tablets IP 40 mg") is used.
"""

import re
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

from kadi.medicine_pack.words import FORM, PHARMACOPOEIA, SOLID, STRENGTH, has_an_amount, is_a_name, tidy, without_marks

_HEADER = re.compile(
    r"(?<![A-Za-z])Each\s{0,4}(?P<what>[^:\n]{0,80}?(?:\n[^:\n]{0,40}?)?)\s{0,4}(?:contains?|delivers?|provides?)(?![A-RT-Za-rt-z])[ \t:.\-–]{0,6}"
    r"|(?m:^)[ \t]*Contains[ \t]*:|(?m:^)[ \t]*Composition[ \t]*[:\-–]?(?!\s*[:\-–]?\s*Each)", re.IGNORECASE)
_PER_VOLUME = re.compile(r"(?P<volume>(?:[0-9]{1,3}(?:\.[0-9]+)?[ \t]*)?(?:ml|g|gm|gram))(?![A-Za-z])", re.IGNORECASE)
_ENDS = re.compile(
    r"(?<![A-Za-z])(?:Excipients?|Colou?r|Approved|Flavou?r|Preservative|Dos(?:age|e)|Directions?|Stor(?:e|age)|Keep|Protect|Warning|Caution|Schedule|Not[ \t]+(?:to|for)|"
    r"To[ \t]+make|For[ \t]+(?:external|oral|the|use|IV|IM|I\.V|I\.M)|To[ \t]+be|Shake|Mf[gd]|Mkt|Manufactured|Marketed|Made[ \t]+in|M\.?L\.?[ \t]*No|Lic|B\.?[ \t]?No|Batch|Lot|M\.?[ \t]?R\.?[ \t]?P|"
    r"Max(?:imum|\.)|Unit[ \t]+Sale|Exp(?![A-Za-z]{3})|Expiry|Use[ \t]+before|Net[ \t]|(?m:^)[ \t]*[0-9]{1,4}[ \t]*(?:ml|gm?)(?![A-Za-z])|[0-9]{1,3}[ \t]*(?:Vials?|Ampoules?|Cartridges?|Syringes?)(?![A-Za-z])|Indicat|Usage|Contra|Ltd|Limited|Pvt|Read[ \t])", re.IGNORECASE)
_QUANTITY_SUFFICIENT = re.compile(r"(?<![A-Za-z])q\.?[ \t]?s\.?(?![A-Za-z])", re.IGNORECASE)
_EQUIVALENT = re.compile(r"\(?(?:(?<![A-Za-z])|(?<=[IB]P)|(?<=USP))(?:equivalent|equiv|eqv|eq)[.:]?\s{0,4}t[o0](?![A-Za-z])[ \t:]*", re.IGNORECASE)
_REPEATED = re.compile(r"^\s*\([^()]*$")
_PRESERVATIVE = re.compile(r"^[ \t]*(?:Methyl|Propyl|Ethyl|Butyl)[ \t]?(?:hydroxy[ \t\-]?benzoate|paraben)|^[ \t]*(?:Benzyl[ \t]Alcohol|Benzalkonium|(?:m-)?Cresol|Chlorocresol|Phenol|Phenoxyethanol)(?![A-Za-z])", re.IGNORECASE)
_REMARK = re.compile(r"^\s*\([^()\n]{0,80}\)")
_LEAD = re.compile(r"^[\s,;:+&.\-–•*()]*(?:(?:and|with)(?![A-Za-z]))?[\s,;:+&.\-–•*)]*", re.IGNORECASE)
_FILLER = re.compile(r"\.{2,}|…|_{2,}|-{2,}")
_LIKE_A_FIGURE = re.compile(r"[0-9][ \t]*[A-Za-z]{1,4}(?![A-Za-z])")
_JOINED = re.compile(r"[,&+]|(?<![A-Za-z])(?:and|with)(?![A-Za-z])", re.IGNORECASE)
_ADDED = re.compile(r"\(\s{0,3}(?:used[ \t]+)?as[ \t]+(?:an?[ \t]+)?(?:anti[ \t\-]?oxidant|preservatives?|buffer(?:ing[ \t]+agent)?|stabili[sz](?:er|ing[ \t]+agent)|solvent|diluent|vehicle)\s{0,3}\)", re.IGNORECASE)
_WARNING = re.compile(r"(?<![A-Za-z])Not[ \t]+to[ \t]+be[ \t]+sold[^\n]*", re.IGNORECASE)
_BLANK = re.compile(r"[^\n]")
_MOST = 3_000
_MOST_LINES_AFTER = 4


@dataclass
class Composition:
    names: List[str] = field(default_factory=list)
    strengths: List[str] = field(default_factory=list)
    form: Optional[str] = None
    quote: str = ""
    unread: List[str] = field(default_factory=list)
    bare: bool = False  # only "Contains:", as a note about an additive also begins


def _without_remark(words: str) -> str:
    """"(as granules)" is left out. "(Caffeine lO mg)" stays: it is an ingredient."""
    return _REMARK.sub(lambda remark: remark.group() if has_an_amount(remark.group()) else " ", words)


def _says_more(words: str, before: str) -> bool:
    """"(Available Iodine" after "Povidone-Iodine": the same ingredient in another measure, not one more."""
    if not _REPEATED.match(words) or _EQUIVALENT.search(words) or PHARMACOPOEIA.search(words):
        return False
    named = re.findall(r"[a-z]{4,}", words.lower())
    return bool(named) and (named[0] in ("available", "elemental") or not {*named}.isdisjoint(re.findall(r"[a-z]{4,}", before.lower())))


def _start_of_added(text: str, remark: int, end: int) -> int:
    """Where "Benzyl Alcohol IP 2% v/v (as preservative)" starts. Not further up: an ingredient there that was not read has to stay seen."""
    line = text.rfind("\n", 0, remark) + 1
    for _ in range(3):  # the remark and "equivalent to" may each stand on a line of their own
        if line and (not text[line:remark].strip() or _EQUIVALENT.match(text[line:remark].lstrip())):
            line = text.rfind("\n", 0, line - 1) + 1
    if "preservatives" in text[remark:end].lower():
        for _ in range(3):  # "Methyl Paraben 0.18% / Propyl Paraben 0.02% / (as preservatives)"
            above = text.rfind("\n", 0, max(0, line - 1)) + 1
            if line and _PRESERVATIVE.match(text[above:line]):
                line = above
        if _PRESERVATIVE.match(text[line:remark]):
            return line
    own = list(STRENGTH.finditer(text, line, remark))
    until = own[-1].start() if own else remark
    starts = [line] + [h.end() for h in _HEADER.finditer(text, line, remark)] + [s.end() for s in own[:-1]]
    starts += [mark.end() for mark in re.compile(r"[,;](?=[ \t])").finditer(text, line, until)]
    return max(starts)


def only_the_medicine(text: str) -> str:
    """The text with preservatives, buffers and the sale warning blanked out, so that no ingredient is made of them. Every place stays."""

    def blank(start: int, end: int) -> None:
        nonlocal text
        text = text[:start] + _BLANK.sub(" ", text[start:end]) + text[end:]

    for warning in _WARNING.finditer(text):
        blank(*warning.span())
    for remark in _ADDED.finditer(text):
        blank(_start_of_added(text, *remark.span()), remark.end())
    return text


def _end_of_list(body: str) -> int:
    """Where the ingredients stop: at the next thing a pack prints, or at the line of the generic title or the count."""
    ends = [len(body)]
    if stop := _ENDS.search(body):
        ends.append(stop.start())
    if enough := _QUANTITY_SUFFICIENT.search(body):  # "Water for Injection IP q.s.": the part it closes is no ingredient
        ends.append(max([body.rfind(mark, 0, enough.start()) + 1 for mark in "\n,;"] + [s.end() for s in STRENGTH.finditer(body, 0, enough.start())]))
    for form in FORM.finditer(body):
        start = body.rfind("\n", 0, form.start()) + 1
        if start and body.rfind("(", start, form.start()) <= body.rfind(")", start, form.start()):
            ends.append(start)
            break
    return max(0, min(ends))


def _read_one(text: str, original: str, header: "re.Match[str]", limit: int) -> Composition:
    what = header.group("what") or ""
    form = FORM.search(what)
    volume = None if re.search(SOLID, what, re.IGNORECASE) else _PER_VOLUME.match(what)  # "Each 5 ml of suspension contains", not "Each 1 g sachet contains"
    out = Composition(form=" ".join(what.split()) if form and not volume else None, bare=header.group().strip().lower().startswith("contains"))
    body = text[header.end() : min(limit, header.end() + _MOST)]
    end = _end_of_list(body)
    if end == _MOST:  # the list goes on
        out.unread.append(original[header.start() : header.end()].strip())
    body = body[:end]
    at, last = 0, 0
    for strength in STRENGTH.finditer(body):
        words = _FILLER.sub(" ", body[at : strength.start()])
        words = _without_remark(words) if out.names else words
        if out.names and _says_more(words, out.names[-1]) and body[strength.end() :].lstrip().startswith(")"):
            at = last = body.index(")", strength.end()) + 1  # "(Available Iodine 0.5% w/v)" says more about the ingredient before it
            continue
        parts = _EQUIVALENT.split(words)
        name, salt = without_marks(_LEAD.sub("", parts[-1])), without_marks(_LEAD.sub("", "".join(parts[:-1])))
        # Two salts, two marks of the pharmacopoeia, a mark after "equivalent to", or a salt that is no name: another ingredient stands there whose
        # amount was not read.
        hidden = (
            len(parts) > 2 or any(len(PHARMACOPOEIA.findall(part)) > 1 for part in parts) or (len(parts) > 1 and PHARMACOPOEIA.search(parts[-1]))
            or (salt and not is_a_name(salt)) or re.search(r"(?<=[A-Za-z) ])\s(?:and|&)\s", _LEAD.sub("", words)))
        if hidden or not is_a_name(name):
            out.unread.append(original[header.end() + at : header.end() + strength.end()].strip())
        else:
            if len(parts) > 1 and out.names and not salt:
                out.names.pop()  # "Omeprazole Magnesium 20.6 mg equivalent to Omeprazole 20 mg" is one ingredient
                out.strengths.pop()
            amount = " ".join(strength.group().split())
            if volume and not strength.group("per") and "%" not in amount:
                amount += "/" + " ".join(volume.group("volume").split())
            out.names.append(name)
            out.strengths.append(amount)
        at = last = strength.end()
    after = _without_remark(body[last:])
    for line in [part for part in after.split("\n") if part.strip()][:_MOST_LINES_AFTER]:
        if PHARMACOPOEIA.search(line) or _LIKE_A_FIGURE.search(line) or _EQUIVALENT.search(line):
            place = body.index(line, last)
            out.unread.append(original[header.end() + place : header.end() + place + len(line)].strip())
    out.quote = original[header.start() : header.end() + last].strip()
    return out


def read_compositions(text: str, original: str) -> List[Composition]:
    """Every composition printed. A header with nothing after it counts too: something stands there that was not read."""
    headers = list(_HEADER.finditer(text))
    limits = [h.start() for h in headers[1:]] + [len(text)]
    return [_read_one(text, original, header, limit) for header, limit in zip(headers, limits)]


@dataclass(frozen=True)
class Title:
    name: str
    strength: Optional[str]
    form: str
    quote: str


def read_titles(text: str, original: str) -> List[Title]:
    """Lines such as "Telmisartan Tablets IP 40 mg": a name, a form, and the pharmacopoeia or a strength."""
    out, at, before = [], 0, ""
    for line in text.split("\n"):
        if line.strip():
            got = _title(line, original[at : at + len(line)], before)
            out += [got] if got else []
            before = line
        at += len(line) + 1
    return out


def _title(line: str, printed: str, before: str) -> Optional[Title]:
    form = FORM.search(line)
    if len(line) > 160 or not form or _HEADER.search(line):
        return None
    strength = STRENGTH.search(line)
    if not strength and not PHARMACOPOEIA.search(line):
        return None
    cut = strength.start() if strength else len(line)
    name = without_marks(line[: min(form.start(), cut)])
    rest = line[form.end() :] if not strength or strength.end() <= form.start() else line[form.end() : cut] + line[strength.end() :]
    if not is_a_name(name) or re.search(r"[A-Za-z]", without_marks(re.sub(r"\([^()]*\)", " ", rest))):
        return None  # "tablets three times a day"
    if _JOINED.search(before) and not STRENGTH.search(before) and is_a_name(re.sub(r"[,+]", " ", tidy(before))):
        return None  # the name began on the line above: "Amoxycillin and Potassium / Clavulanate Tablets IP"
    amount = " ".join(strength.group().split()) if strength else None
    return Title(re.sub(r"\s+(?:and|&)\s+", " + ", name), amount, " ".join(printed[form.start() : form.end()].split()), printed.strip())


_IN_MG = {"g": 1000.0, "gm": 1000.0, "gms": 1000.0, "mg": 1.0, "mcg": 0.001, "µg": 0.001, "μg": 0.001, "ug": 0.001}


def same_strength(one: str, other: str) -> bool:
    """1 g is 1000 mg. The volume counts only when both state it."""

    def parts(words: str) -> Tuple[float, str, str]:
        found = STRENGTH.match(words)
        if not found:
            return 0.0, words, ""
        unit = found.group("unit").lower().replace(".", "")
        amount = float(found.group("amount").replace(",", ""))
        per = re.sub(r"\s", "", words[found.end("unit") :]).lower()
        share = re.fullmatch(r"%\s*\(?w\s*/\s*([wv])\)?", unit)
        if share:  # 1% w/v is 10 mg in one ml, 1% w/w is 10 mg in one g
            return round(amount * 10, 6), "mg", "/ml" if share[1] == "v" else "/g"
        return (round(amount * _IN_MG[unit], 6), "mg", per) if unit in _IN_MG else (amount, unit[:1], per)

    a, b = parts(one), parts(other)
    return a[:2] == b[:2] and (a[2] == b[2] or not a[2] or not b[2])

