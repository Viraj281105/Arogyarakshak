"""Words of clause references in English, Hindi and Marathi. The Hindi and Marathi lists have not been reviewed by a native speaker."""

import re
from typing import Optional

LABEL = (
    r"(?:(?:Exclusion[ \t]+)?(?:Clause|Article|Para(?:graph)?|Section|Sec\.|Exclusion|Excl\.|Condition|Cl\.?)(?![A-Za-z])"
    r"|(?:अपवर्जन[ \t]+|वगळणूक[ \t]+)?(?:खंड|खण्ड|धारा|कलम|परिच्छेद|अनुच्छेद|पैरा|क्लॉ?ज|क्लॉझ|सेक्शन|शर्त|अट|अपवर्जन|वगळणूक|बहिष्करण|अपवाद)(?![\u0900-\u097F]))"
)
PART_LABEL = r"(?:Section|Part|Chapter|Annexure|Schedule|भाग|परिशिष्ट|अनुलग्नक)"
PART_NAME = r"(?:(?-i:[IVX]{1,5})|(?-i:[A-H]))(?![A-Za-z0-9])"
CODE = re.compile(r"(?<![A-Za-z])Excl\.?[ \t\-–]*(\d{2})(?!\d|\.\d)", re.IGNORECASE)

# A line that ends like this goes on with a reference, so a number at the start of the next line is not a heading.
LEADS_TO_REFERENCE = re.compile(
    r"(?:(?<![A-Za-z])(?:clause|section|article|para|exclusion|condition|sub-?clause)[ \t]+nos?\.?"
    r"|(?<![A-Za-z])(?:clauses?|sections?|articles?|para(?:graph)?s?|exclusions?|conditions?|sub-?clauses?|and|or|to|of|in|on|by|at|for|from|with|under|see|per|"
    r"than|the|a|an|refer|also|between|upto|only|is|are|not)"
    r"|(?<![\u0900-\u097F])(?:खंड|खण्ड|धारा|कलम|अनुच्छेद|परिच्छेद|शर्त|अट|अपवर्जन|वगळणूक|क्रमांक|और|या|व|आणि|किंवा|तथा|एवं|देखें|पाहा)"
    r"|\d[a-z)]{0,3},|&)[ \t]*$",
    re.IGNORECASE,
)
# "...; and" ends an item of a list, not a reference.
ENDS_AN_ITEM = re.compile(r"[;,:][ \t]*(?:and|or|और|या|आणि|किंवा)[ \t]*$", re.IGNORECASE)
# The first word after a number that shows it is an amount, or a reference inside a sentence.
AMOUNT_WORDS = frozenset("lakh lakhs lac lacs crore crores per percent rs inr km kg mg ml mm cm लाख करोड़ कोटी रुपये प्रतिशत टक्के".split())
NOT_A_TITLE = AMOUNT_WORDS | frozenset(
    "day days month months year years hour hours week weeks time times "
    "and or to of above below shall is are was will may does do has have applies read with if "
    "दिन दिनों दिवस दिवसांच्या महीने महिने वर्ष वर्षे घंटे तास के का की को में से और या व आणि किंवा नुसार प्रमाणे मध्ये चा ची चे च्या".split()
)
CONTENTS = re.compile(r"^\W*(?:table[ \t]+of[ \t]+)?(?:contents|index)\W*$|^\W*(?:अनुक्रमणिका|अनुक्रम|विषय[ \t\-]*सूची)\W*$", re.IGNORECASE)
FIRST_WORD = re.compile(r"[^\W\d_](?:[^\W\d_]|[\u0900-\u097F])*")

_ROMAN = {"i": 1, "v": 5, "x": 10}


def roman(text: str) -> Optional[int]:
    """``"iv"`` -> 4; None for anything that is not written as a Roman number is."""
    values = [_ROMAN.get(c) for c in text.casefold()]
    if not values or None in values:
        return None
    total = sum(-v if v < max(values[k:]) else v for k, v in enumerate(values))
    return total if to_roman(total) == text.casefold() else None


def to_roman(number: int) -> str:
    out = ""
    for value, letters in ((10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")):
        while 0 < value <= number:
            out, number = out + letters, number - value
    return out


def part_key(name: str) -> str:
    """"Section C" -> "c", "Section III" -> "3"."""
    number = roman(name)
    return str(number) if number else name.casefold()
