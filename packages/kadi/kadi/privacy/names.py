"""
Kadi: finding people's names in letters and bills so they can be masked.

Rules, not a model: a name is recognised by what stands next to it (a title, a label such as "Member Name:",
"Dear", "your wife", the address block under "To,"). ``kadi.privacy.name_runs`` adds names that no such cue announces.
A name found once is then masked wherever else it appears.
"""

import re
from typing import Collection, List, Set

from kadi.privacy.addresses import ADDRESS_LINE as _ADDRESS_LINE, first_column
from kadi.privacy.name_runs import ENDING, find_unlabelled_names, is_common_name, is_organisation_ahead

_SPACE = r"[^\S\n]"
# A name is up to five words. These words end it: they start the next field, or are not names.
_STOP = (
    r"(?:policy|claim|age|sex|gender|dob|d\.o\.b|date|address|hospital|clinic|labs?|pathlabs|mobile|phone|contact|"
    r"email|uhid|mrn|bill|ref|reference|subject|sub|re|the|is|was|were|who|has|have|had|at|on|for|in|of|and|or|to|"
    r"under|with|from|not|shall|will|may|must|means|that|this|your|our|admitted|insured|patient|member|ward|room|"
    r"diagnosis|relation|relationship|male|female|years?|yrs?|no|number|id|examined|sir|madam|circular|if|do|we|it|"
    r"mr|mrs|ms|miss|master|shri|smt|sri|kum|kumari|late|dr|doctor)"
)
_WORD = r"[^\W\d_](?:[^\W\d_]|['’\-](?=[^\W\d_]))*\.?"
_CAPITAL_WORD = r"(?-i:[A-Z])(?:[^\W\d_]|['’\-](?=[^\W\d_]))*\.?"
_NAME = rf"(?P<name>(?!{_STOP}\b){_WORD}(?:{_SPACE}(?!{_STOP}\b){_WORD}){{0,4}})"
_CAPITAL_NAME = rf"(?P<name>(?!{_STOP}\b){_CAPITAL_WORD}(?:{_SPACE}(?!{_STOP}\b){_CAPITAL_WORD}){{0,4}})"
_TITLE = rf"(?:(?:mr|mrs|ms|miss|master|shri|smt|sri|kum|kumari|late)\b\.?{_SPACE}*)"
# "Master Circular" and "Late Submission" are not people, so these two count only beside another cue.
_PLAIN_TITLE = rf"(?:(?:mr|mrs|ms|shri|smt|sri|kum|kumari)\b\.?{_SPACE}*)"

_PERSON = (
    r"(?:policy[^\S\n]?holder|insured(?:[^\S\n](?:person|member))?|primary[^\S\n]insured|life[^\S\n]assured|"
    r"main[^\S\n]member|member|patient|claimant|complainant|proposer|nominee|beneficiary|employee|attendant|guardian)"
)
_LABEL = rf"(?<!\w)(?:name{_SPACE}of{_SPACE}(?:the{_SPACE})?{_PERSON}|{_PERSON}(?:['’]?s)?(?:{_SPACE}name)?)"
_SEPARATOR = rf"(?:{_SPACE}*[:\-]{_SPACE}*|{_SPACE}{{2,}})"

_DEV = r"\u0900-\u0963\u0970-\u097F"  # Devanagari letters and signs, without digits and dandas
_WORD_DEV = rf"(?:[{_DEV}]+(?:-[{_DEV}]+)*|[A-Z][A-Za-z]+)"  # a Latin name can follow a Hindi title
_STOP_DEV = (
    r"(?:जी|को|के|की|का|ने|से|में|यांना|यांचे|यांची|यांचा|यांच्या|यांनी|यांस|महोदय|महोदया|पॉलिसी|दावा|पॉलिसीधारक|"
    rf"विमाधारक|बीमाधारक|आणि|और|व)(?![{_DEV}])"
)
_NAME_DEV = rf"(?P<name>(?!{_STOP_DEV}){_WORD_DEV}(?:{_SPACE}(?!{_STOP_DEV}){_WORD_DEV}){{0,3}})"
_TITLE_DEV = r"(?:श्रीमती|श्रीमति|श्रीमान|श्री|सुश्री|कुमारी|कु\.|सौ)\.?"
_LABEL_DEV = (
    r"(?:बीमाधारक|विमाधारक|पॉलिसीधारक|बीमित(?:[^\S\n]व्यक्ति)?|दावेदार|दावाकर्ता|प्रस्तावक|रोगी|मरीज़?|रुग्ण)"
    r"(?:[^\S\n](?:का|के)[^\S\n]नाम|(?:ाचे|ाचें|चे)[^\S\n]नाव)?"
)

_CUES = [
    # "Mr. Ramesh Kulkarni", "late Smt Sunita Patil"
    re.compile(rf"(?<!\w){_PLAIN_TITLE}{_CAPITAL_NAME}", re.IGNORECASE),
    # "Member Name: Ramesh Kulkarni", "Patient: Mrs. Sunita", also in the middle of a line
    re.compile(rf"{_LABEL}{_SEPARATOR}{_TITLE}*{_NAME}", re.IGNORECASE),
    # "Patient Name Ramesh Kulkarni": a single space, so only with capitals
    re.compile(rf"(?<!\w){_PERSON}{_SPACE}name{_SPACE}{_TITLE}*{_CAPITAL_NAME}", re.IGNORECASE),
    # "Dear Ramesh Kulkarni,"
    re.compile(rf"(?<!\w)dear{_SPACE}+{_TITLE}*{_CAPITAL_NAME}", re.IGNORECASE),
    # "your wife Sunita Patil"
    re.compile(
        rf"(?<!\w)(?:your|his|her|my){_SPACE}(?:wife|husband|son|daughter|father|mother|spouse|child|brother|sister)"
        rf"{_SPACE}*,?{_SPACE}*{_TITLE}*{_CAPITAL_NAME}",
        re.IGNORECASE,
    ),
    # "Dr. Anil Mehta" (a person), not "Dr. D. Y. Patil Hospital"
    re.compile(rf"(?<!\w)(?:dr|doctor)\b\.?{_SPACE}*{_CAPITAL_NAME}", re.IGNORECASE),
    re.compile(rf"(?<![{_DEV}]){_TITLE_DEV}{_SPACE}+{_NAME_DEV}"),
    re.compile(rf"(?<![{_DEV}]){_LABEL_DEV}{_SPACE}*[:\-]{_SPACE}*(?:{_TITLE_DEV}{_SPACE}*)?{_NAME_DEV}"),
    # "Name: Ramesh Kulkarni" alone on its line. A medicine or an organisation can follow the same label.
    re.compile(
        rf"^{_SPACE}*name{_SPACE}*[:\-]{_SPACE}*{_TITLE}*{_CAPITAL_NAME}{_SPACE}*$", re.IGNORECASE | re.MULTILINE),
]
_TO_BLOCK = re.compile(
    rf"^{_SPACE}*(?:to|प्रति){_SPACE}*[,:]?{_SPACE}*\n(?P<block>(?:{_SPACE}*\S[^\n]*(?:\n|$)){{1,7}})",
    re.IGNORECASE | re.MULTILINE,
)
# A name alone on its line, with the person's address under it and no "To,".
_NAME_LINE = re.compile(
    rf"^{_SPACE}*(?:(?i:{_PLAIN_TITLE}){_CAPITAL_WORD}(?:{_SPACE}{_CAPITAL_WORD}){{0,4}}|{_TITLE_DEV}{_SPACE}+{_WORD_DEV}"
    rf"(?:{_SPACE}{_WORD_DEV}){{0,3}}){_SPACE}*,?{_SPACE}*$"
)
_BLOCK_END = re.compile(
    r"^\s*(?:(?:dear|sub|subject|re|ref|date|policy|claim)\b|विषय|दिनांक|प्रिय|महोदय)", re.IGNORECASE)

# Not a person: who a letter is addressed to, organisations, and what else can follow "Name:".
_NOT_A_PERSON = re.compile(
    r"\b(?:sir|madam|customer|policy[^\S\n]?holder|insured|claimant|member|patient|team|valued|officer|manager|"
    r"department|desk|cell|grievance|ombudsman|insurance|insurer|assurance|ltd|limited|company|hospital|clinic|"
    r"pathlabs|pharmacy|tpa|irdai|bank|tab|cap|syrup|inj|name|nil|na|self|same|above|enclosed|family|floater|stable|"
    r"wife|husband|son|daughter|father|mother|spouse|child|yes|known|case|consultation|visit|fees?|charges?)\b"
    r"|अधिकारी|कंपनी|कार्यालय|लोकपाल|रुग्णालय|अस्पताल|हॉस्पिटल|विभाग|ग्राहक",
    re.IGNORECASE,
)
_ORGANISATION_NEXT = re.compile(
    rf"^{_SPACE}?(?:\w+{_SPACE})?(?:hospital|clinic|labs?|pathlabs|nursing|medical|institute)\b", re.IGNORECASE)


def find_names(text: str) -> Set[str]:
    """Every name in ``text`` that stands next to a cue."""
    names: Set[str] = set()
    for pattern in _CUES:
        for m in pattern.finditer(text):
            name = m.group("name").strip(" .,-")
            if len(name) > 1 and not _NOT_A_PERSON.search(name) and not _ORGANISATION_NEXT.match(text[m.end("name"):]):
                names.add(name)
    return names


def mask_address_blocks(text: str, mark: str) -> str:
    """The lines under "To," are the person's name and address, unless they address an office. Under a name alone
    on its line, only lines that look like an address are masked."""

    def mask(m: "re.Match[str]") -> str:
        block = m.group("block")
        if _NOT_A_PERSON.search(block):
            return m.group(0)
        out: List[str] = []
        ended = False
        for line in block.split("\n"):
            ended = ended or bool(_BLOCK_END.match(line))
            out.append(line if ended or not line.strip() else mark)
        return m.group(0)[: m.start("block") - m.start()] + "\n".join(out)

    lines = _TO_BLOCK.sub(mask, text).split("\n")
    for i, line in enumerate(lines):
        if not _NAME_LINE.match(line):
            continue
        for j in range(i + 1, min(i + 6, len(lines))):
            if not lines[j].strip() or _BLOCK_END.match(lines[j]) or not _ADDRESS_LINE.search(lines[j]):
                break
            lines[j] = first_column(lines[j], mark)
    return "\n".join(lines)


# "श्री [REDACTED]": in text masked once already, only the title is left.
_BARE_TITLES = frozenset("श्री श्रीमती श्रीमति श्रीमान सुश्री सौ कु कुमारी डॉ डा चि स्व कै".split())


def all_names(text: str) -> Set[str]:
    """Names beside a cue, and names shown by a common name word or by their place."""
    found = find_names(text) | find_unlabelled_names(text)
    return {name for name in found if name.strip(" .") not in _BARE_TITLES}


def _spellings(part: str) -> Set[str]:
    return {part, part.upper(), part.capitalize()} if part.isascii() else {part}


def mask_names(text: str, names: Collection[str], mark: str) -> str:
    """``text`` with every one of ``names`` masked wherever it appears, whole or as a part of it. A hospital or a
    road that carries the same surname is kept."""

    def unless_organisation(m: "re.Match[str]") -> str:
        return m.group() if is_organisation_ahead(m.string, m.end()) else mark

    for name in sorted(names, key=len, reverse=True):
        pattern = rf"(?<![\w{_DEV}]){re.escape(name)}{ENDING if not name.isascii() else ''}{'?' if not name.isascii() else ''}(?![\w{_DEV}])"
        text = re.sub(pattern, mark if " " in name else unless_organisation, text, flags=re.IGNORECASE)
    parts = {p.strip(".") for name in names for p in name.split() if not p.islower() or not p.isascii()}
    parts = {p for p in parts if len(p) > 3 or (len(p) == 3 and is_common_name(p))}
    for part in sorted(parts, key=len, reverse=True):
        spelt = "|".join(re.escape(s) for s in sorted(_spellings(part)))
        ending = "" if part.isascii() else f"{ENDING}?"
        text = re.sub(rf"(?<![\w{_DEV}])(?:{spelt}){ending}(?![\w{_DEV}])", unless_organisation, text)
    return text
