"""Number, date and noise helpers shared by the document templates."""

import random
from datetime import date
from typing import Optional

_DEVANAGARI = str.maketrans("0123456789", "०१२३४५६७८९")
MONTHS_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
MONTHS_HI = ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"]
MONTHS_MR = ["जानेवारी", "फेब्रुवारी", "मार्च", "एप्रिल", "मे", "जून", "जुलै", "ऑगस्ट", "सप्टेंबर", "ऑक्टोबर", "नोव्हेंबर", "डिसेंबर"]


def indian(amount: float, decimals: bool = False) -> str:
    """1,25,000 style grouping."""
    whole, _, frac = f"{amount:.2f}".partition(".")
    if len(whole) > 3:
        head, tail = whole[:-3], whole[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        whole = ",".join(parts + [tail])
    return f"{whole}.{frac}" if decimals else whole


def digits(s: str, language: str, rng: Optional[random.Random] = None, p_devanagari: float = 0.5) -> str:
    """Devanagari digits for hi/mr with probability p (real letters use both)."""
    if language in ("hi", "mr") and (rng is None or rng.random() < p_devanagari):
        return s.translate(_DEVANAGARI)
    return s


def fmt_date(d: date, language: str, rng: random.Random) -> str:
    style = rng.choice(["long", "slash", "dash", "dot", "ordinal"])
    months = {"en": MONTHS_EN, "hi": MONTHS_HI, "mr": MONTHS_MR}[language]
    if style == "long":
        s = f"{d.day} {months[d.month - 1]} {d.year}"
    elif style == "ordinal" and language == "en":
        sfx = "th" if 10 <= d.day % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(d.day % 10, "th")
        s = f"{d.day}{sfx} {months[d.month - 1]} {d.year}"
    elif style == "dash":
        s = f"{d.day:02d}-{d.month:02d}-{d.year}"
    elif style == "dot":
        s = f"{d.day:02d}.{d.month:02d}.{d.year}"
    else:
        s = f"{d.day:02d}/{d.month:02d}/{d.year}"
    return digits(s, language, rng)


def rupees(amount: float, language: str, rng: random.Random) -> str:
    n = indian(amount, decimals=rng.random() < 0.12)
    n = digits(n, language, rng)
    return rng.choice([f"Rs. {n}", f"Rs {n}", f"₹{n}", f"INR {n}"]) if language == "en" else rng.choice([f"रु. {n}", f"₹{n}", f"रु {n}"])


_OCR_SWAPS = {"0": "O", "1": "l", "5": "S", "8": "B"}


def ocr_noise(text: str, rng: random.Random, level: float) -> str:
    """Scan-like damage to digits and a few letters; `level` is the per-character chance on digits."""
    if level <= 0:
        return text
    out = []
    for ch in text:
        if ch in _OCR_SWAPS and rng.random() < level:
            out.append(_OCR_SWAPS[ch])
        elif ch == " " and rng.random() < level / 6:
            out.append("")
        else:
            out.append(ch)
    return "".join(out)
