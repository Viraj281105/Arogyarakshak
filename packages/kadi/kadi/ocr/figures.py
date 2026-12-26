"""
Kadi — figures as an OCR engine writes them, in the form they were printed.

The engine puts spaces into a price ("1, 500 . 00"), takes a comma for a point ("2.100.00") or the rule of a table for a
letter. A wrong amount is worse than a missing one, so a figure is only changed when it can be read in one way.
Only text that came from a picture goes through this; a digital document says what it means.
"""

import re
from decimal import Decimal
from typing import List, Optional

_LONGEST = 40  # characters in a figure, spaces included. It also keeps the patterns below from slowing down.
_CURRENCY = re.compile(r"(?:₹|rs\.?|inr)\s*", re.IGNORECASE)
_NUMBER = re.compile(r"(?:\d{1,2}(?:,\d{2}){0,3},\d{3}|\d{3},\d{3}|\d{1,9})(?:\.\d{1,2})?")
# What a repair may lead to. "100, 200" is two figures; with paise behind it, it is one.
# The last 1 of ",001" may be the rule of the table.
_PRICE = re.compile(r"(?![0०]|.*,001$)(?:(?:\d{1,2}(?:,\d{2}){0,3},\d{3}|\d{1,9})(?:\.\d{2})?|\d{3},\d{3}\.\d{2})")
_SEPARATORS = re.compile(r"\s*([.,](?:\s*[.,])*)\s*")
_RULE_AFTER_PAISE = re.compile(r"(?<=\.00)\s*[lI]$")
# "900 _ 00", "120 00" and "1,500 00" lost their point. "10 00" may be a quantity and a rate, or a time.
_LOST_POINT = re.compile(r"(?:\s*_\s*|(?<=\d{3})\s+)(?=[0०]{2}$)")
_PAISE = re.compile(r"(.+)\.(\d\d)|(.+),([0०]{2})")  # "650,30" may be two figures
_LETTER = r"(?:[^\W\d_]|[\u0900-\u0963])"  # the vowel signs of Devanagari are no letters to Python
_PRICE_AFTER_WORDS = re.compile(rf"(?<={_LETTER}{_LETTER})((?:[.:]\s*|\s+)(?:₹\s*)?)(\d[\d,]{{2,}})\s*\.\s*(\d\d)$")
# A figure with marks in it that are no digits. One in brackets or with a minus is a refund and stays as it is.
_MARKED = re.compile(r"[SlI|\s]*(\d[\dOolI|.,_(\s]*\d)[lI|\s]*")


def _number(cell: str) -> Optional[Decimal]:
    return Decimal(cell.replace(",", "")) if _NUMBER.fullmatch(cell) else None


def _letters_as_digits(figure: str) -> Optional[str]:
    """O and l inside a figure are 0 and 1. None when an l may be the rule between two columns ("2l500.00")."""
    digits = figure[:1] + re.sub("[lI]", "1", re.sub("[Oo]", "0", figure[1:-1])) + figure[-1:]
    for place in range(1, len(figure) - 1):
        if figure[place] in "lI" and _number(digits[:place]) and _number(digits[place + 1:]):
            return None
    return digits


def _price(text: str) -> Optional[str]:
    """The printed form of a cell that holds nothing but a figure, or None when that is not certain."""
    figure = _SEPARATORS.sub(lambda m: "," if "," in m.group(1) else ".", text.strip("| "))
    figure = _LOST_POINT.sub(",", _RULE_AFTER_PAISE.sub("", figure))
    if re.search(r"[.,]", figure):
        figure = _letters_as_digits(figure) or ""
    match = _PAISE.fullmatch(figure)
    if match:
        figure = (match.group(1) or match.group(3)).replace(".", ",") + "." + (match.group(2) or match.group(4))
    elif "," in figure:
        figure = figure.replace(".", ",")  # "2.04,000". What "8,500.001" becomes is no price.
    return figure if _PRICE.fullmatch(figure) else None


def tidy_figures(text: str) -> str:
    """One piece of OCR text, put right when all of it is one figure. Behind words only a price's own point is closed up."""
    if len(text) <= _LONGEST:
        cell = text.strip("| ")
        currency = _CURRENCY.match(cell)
        head = currency.group() if currency else ""
        price = _price(cell[len(head):])
        # "5000|" may be 50.00 with a point that was not seen, or 50001.
        if price and not ("|" in text and price.isdigit() and len(price) > 3):
            return head + price
    line = text.rstrip("| ")
    match = _PRICE_AFTER_WORDS.search(line[-_LONGEST:])
    if match and _PRICE.fullmatch(f"{match.group(2)}.{match.group(3)}"):
        return line[:len(line) - len(match.group())] + f"{match.group(1)}{match.group(2)}.{match.group(3)}"
    return text


def _grouped(amount: Decimal) -> str:
    """1,63,000 or 1,500.00: the last three digits, then two by two."""
    whole, _, paise = str(amount).partition(".")
    head, last = whole[:-3], whole[-3:]
    groups = [head[max(0, end - 2):end] for end in range(len(head), 0, -2)][::-1]
    return ",".join([*groups, last]) + (f".{paise}" if paise else "")


def _settled(cells: List[str]) -> str:
    """The last cell of a row. When it is no proper figure ("1 500.00") but its digits are exactly those of the quantity
    times the rate in front of it, that product is what is printed. Other digits are never replaced."""
    last = cells[-1]
    marked = _MARKED.fullmatch(last) if 3 <= len(cells) and len(last) <= _LONGEST and _number(last) is None else None
    if not marked:
        return last
    quantity, rate = _number(cells[-3]), _number(cells[-2])
    amount = rate * (1 if quantity is None else quantity) if rate else None  # a "1" is easily missed
    if not amount or (quantity is not None and quantity != int(quantity)):
        return last
    figure = re.sub("[lI]", "1", re.sub("[Oo]", "0", marked.group(1)))
    digits = re.sub(r"\D", "", figure)
    if len(digits) < 3:
        return last
    if re.search(r"\D\d\d$", figure):
        return _grouped(amount.quantize(Decimal("0.01"))) if Decimal(digits) == amount * 100 else last
    if Decimal(digits) == amount:
        return _grouped(amount.quantize(Decimal(1)))
    # "450.000" for 450.00, and "300.001" where the last 1 is the rule of the table. Only a quantity that was read proves it.
    rest = _number(figure[:-1]) if quantity is not None and re.search(r"\.\d\d[01]$", figure) else None
    return _grouped(amount.quantize(Decimal("0.01"))) if rest == amount else last


def _is_a_product(figures: List[str], before: str) -> bool:
    """Quantity, rate and amount that prove each other, in narrow columns that the engine joined: "4 45 180", or "45 900" with
    a quantity of 20 in the cell before."""
    if len(figures) == 2:
        figures = [before, *figures]
    numbers = [_number(figure) for figure in figures]
    if len(numbers) != 3 or not all(numbers):
        return False
    quantity, rate, amount = numbers
    # A short "rate" may be the thousands of the amount. Then the cell before must at least look like a quantity.
    return quantity * rate == amount and (len(figures[1]) > 2 or quantity < 100 and quantity == int(quantity))


def _is_unclear(cell: str, before: str) -> bool:
    """True for "1 500.00", which is 1,500.00 or a quantity of 1 and 500.00. Not for "1 1,200.00" or "40.00 500.00", nor for
    figures that prove each other."""
    currency = _CURRENCY.match(cell)
    figure = cell[currency.end() if currency else 0:].strip()
    if len(cell) > _LONGEST or not re.fullmatch(r"\d[\d.,_\s]*\s[\d.,_\s]*\d", figure):
        return False
    if _is_a_product(figure.split(), before):
        return False
    if re.search(r"\s0\d", figure):
        return True  # no figure starts like that
    *groups, last = re.split(r"[.,_\s]+", figure)
    whole = ",".join(groups)
    one_price = _NUMBER.fullmatch(f"{whole},{last}") or _NUMBER.fullmatch(f"{whole}.{last}")
    return bool(one_price) and figure[0] != "0" and not re.search(r"\.\d\d\s+\d", figure)


def tidy_row(row: str) -> str:
    """A line of a table, its cells two spaces apart, with the figures in the form they were printed. A last figure that can
    be read in two ways gets a " ?" behind it: it stays visible, and no charge is read from the line."""
    cells = [tidy_figures(cell) for cell in row.split("  ")]
    while len(cells) > 2 and cells[-1].strip() == "|" and _number(cells[-2]) is not None:
        cells.pop()  # the rule at the end of the table
    last = _settled(cells)
    return "  ".join([*cells[:-1], f"{last} ?" if len(cells) > 1 and _is_unclear(last, cells[-2]) else last])
