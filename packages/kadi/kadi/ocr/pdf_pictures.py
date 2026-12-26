"""
Kadi — what the pictures of a PDF page will cost, found out without drawing or decoding them (ADR-051).

A few hundred bytes can hold a picture of a gigabyte, or forms that draw each other until one thing is drawn ten million
times. The PDF library decodes or lists all of it when it is asked about the page, so the file itself is looked at first.
"""

import logging
import math
import re
import zlib
from typing import Dict, Iterable, List, Optional, Set, Tuple

logger = logging.getLogger("Kadi.PdfPictures")

_MOST_CONTENT_BYTES = 64_000_000  # unpacked
_MOST_DRAWS = 100_000
_MOST_OBJECTS = 20_000
_MOST_LEVELS = 64  # forms inside forms


def _entry(doc, xref: int, name: str) -> str:
    """An entry of a PDF object, also when it is stored as an object of its own."""
    kind, value = doc.xref_get_key(xref, name)
    return doc.xref_object(int(value.split()[0])) if kind == "xref" else value


_KNOWN_FILTERS = {"FlateDecode", "DCTDecode", "LZWDecode", "CCITTFaxDecode", "JBIG2Decode", "RunLengthDecode", "ASCIIHexDecode", "ASCII85Decode", "Crypt"}


def is_jpx(doc, xref: int) -> bool:
    """Whether a picture may be JPEG 2000: any filter that is not one of the others, however its name is stored."""
    stored = " ".join(doc.xref_get_key(xref, name)[1] for name in ("Filter", "F"))
    for _ in range(4):
        if not re.search(r"\d+ \d+ R", stored):
            break
        stored = re.sub(r"(\d+) \d+ R", lambda m: doc.xref_object(int(m.group(1)), compressed=True), stored)
    else:
        return True
    return not set(re.findall(r"/([^\s/\[\]<>()]+)", stored)) <= _KNOWN_FILTERS


def pixels(doc, xref: int) -> float:
    """The size of a stored picture without decoding it. JPEG 2000 has a size of its own, which the PDF may state wrongly."""
    sides = [_entry(doc, xref, name) for name in ("Width", "Height")]
    stated = math.prod(int(side) if side.isdigit() else 0 for side in sides)
    if not is_jpx(doc, xref):
        return stated
    try:
        from io import BytesIO

        from PIL import Image

        with Image.open(BytesIO(doc.xref_stream_raw(xref))) as picture:
            return max(stated, picture.size[0] * picture.size[1])
    except Exception:  # packed twice or damaged: its size is not known
        return math.inf


def _content(doc, xref: int) -> Optional[bytes]:
    """The unpacked drawing commands of a page or form, or None when they are more than a page can need."""
    raw = doc.xref_stream_raw(xref) or b""
    packed = re.findall(r"\w+Decode", _entry(doc, xref, "Filter"))
    if packed == ["FlateDecode"]:
        try:
            data = zlib.decompressobj().decompress(raw, _MOST_CONTENT_BYTES + 1)
            return None if len(data) > _MOST_CONTENT_BYTES else doc.xref_stream(xref) or b""
        except zlib.error:
            pass
    return None if len(raw) * 1000 ** len(packed) > 4 * _MOST_CONTENT_BYTES and packed else doc.xref_stream(xref) or b""


def _refs(text: str) -> List[int]:
    return [int(number) for number in re.findall(r"(\d+) \d+ R", text)]


def _object(doc, xref: int) -> str:
    try:
        return doc.xref_object(xref, compressed=True) if 0 < xref < doc.xref_length() else ""
    except Exception:  # what cannot be read cannot be drawn
        return ""


def _resources(page) -> str:
    """The names that the commands of a page may use. A page without its own takes those of the pages above it."""
    doc, at = page.parent, page.xref
    for _ in range(_MOST_LEVELS):
        if doc.xref_get_key(at, "Resources")[0] != "null" or doc.xref_get_key(at, "Parent")[0] != "xref":
            break
        at = _refs(doc.xref_get_key(at, "Parent")[1])[0]
    return doc.xref_get_key(at, "Resources")[1]


def _stamps(page) -> List[int]:
    """The drawings of the page's annotations."""
    doc = page.parent
    annotations = doc.xref_get_key(page.xref, "Annots")[1]
    if re.fullmatch(r"\d+ \d+ R", annotations):
        annotations = _object(doc, _refs(annotations)[0])
    listed = _refs(annotations)
    looks = " ".join(doc.xref_get_key(xref, "AP")[1] for xref in listed if 0 < xref < doc.xref_length())
    return _refs(looks) + (listed if "/AP" in annotations else [])


class _Drawings:
    """The forms and patterns that a page can reach, and how often each of them draws the others."""

    def __init__(self, doc, start: Iterable[int]):
        self.texts: Dict[int, str] = {}
        self.pictures: Set[int] = set()
        self.forms: Set[int] = set()
        self.too_many = False
        todo = list(start)
        while todo:
            xref = todo.pop()
            if xref in self.texts:
                continue
            if len(self.texts) > _MOST_OBJECTS:
                self.too_many = True
                return
            text = self.texts[xref] = _object(doc, xref)
            if re.search(r"/Subtype ?/Image\b", text):
                self.pictures.add(xref)
            elif re.search(r"/Subtype ?/Form\b|/PatternType ?1\b", text) and doc.xref_is_stream(xref):
                self.forms.add(xref)
            todo += _refs(text)

    def below(self, start: Iterable[int]) -> Set[int]:
        """The forms that can be reached without going through another form."""
        seen: Set[int] = set()
        found: Set[int] = set()
        rest = list(start)
        while rest:
            xref = rest.pop()
            if xref in seen:
                continue
            seen.add(xref)
            if xref in self.forms:
                found.add(xref)
            else:
                rest += _refs(self.texts.get(xref, ""))
        return found

    def drawn_by(self, commands: bytes, resources: str) -> Tuple[int, Dict[int, int]]:
        """``(things drawn, {form: times})``. A name that is not found counts for every form it could mean, and each filled
        shape or text for every pattern."""
        named: Dict[bytes, Set[int]] = {}
        for text in [resources, *(self.texts.get(xref, "") for xref in _refs(resources))]:
            for name, number in re.findall(r"/([^\s/<>\[\]()]+) (\d+) \d+ R", text):
                named.setdefault(name.encode("latin-1", "replace"), set()).add(int(number))
        times: Dict[int, int] = {}
        things = known = 0
        for name, command in re.findall(rb"/([^\s/<>\[\]()%]+)\s+(Do|gs)\b", commands):
            if name in named:
                known += 1
                things += command == b"Do"
                for form in self.below(named[name]):
                    times[form] = times.get(form, 0) + 1
        unknown = len(re.findall(rb"\b(?:Do|gs)\b", commands)) - known
        inside = self.below(_refs(resources))
        patterns = {form for form in inside if "/PatternType" in self.texts[form]}
        fills = len(re.findall(rb"(?<![\w/])(?:[fFBbSs]|T[jJ])(?!\w)", commands)) if patterns else 0
        for form in inside:
            times[form] = times.get(form, 0) + unknown + (fills if form in patterns else 0)
        return things + unknown + commands.count(b" EI"), times


def _draws_too_much(page, resources: str, stamps: List[int], drawings: _Drawings) -> bool:
    doc = page.parent
    drawn: Dict[int, Tuple[int, Dict[int, int]]] = {}
    for form in drawings.forms:
        commands = _content(doc, form)
        if commands is None:
            return True
        own = drawings.texts[form]
        drawn[form] = drawings.drawn_by(commands, own if "/Resources" in own else resources)
    parts = [_content(doc, xref) for xref in page.get_contents()]
    if None in parts:
        return True
    things, times = drawings.drawn_by(b"\n".join(part for part in parts if part), resources)
    for form in drawings.below(stamps):  # a stamp is drawn once
        times[form] = times.get(form, 0) + 1

    cost = dict.fromkeys(drawings.forms, 0)
    for _ in range(_MOST_LEVELS):
        new = {form: own + sum(n * cost[other] for other, n in inner.items()) for form, (own, inner) in drawn.items()}
        if new == cost:
            return things + sum(n * cost[form] for form, n in times.items()) > _MOST_DRAWS
        cost = new
        if max(cost.values()) > _MOST_DRAWS:
            return True
    return True  # forms that draw themselves, or are nested deeper than any program does it


def stored_pictures(page) -> Optional[Set[int]]:
    """The numbers of all pictures a page can reach, also in forms, patterns, stamps and masks. None when the page draws more
    than can be listed: forms that draw forms make ten million pictures out of 1 KB, and each takes about 1 KB of memory."""
    try:
        resources, stamps = _resources(page), _stamps(page)
        drawings = _Drawings(page.parent, [*_refs(resources), *stamps])
        if drawings.too_many or drawings.forms and _draws_too_much(page, resources, stamps, drawings):
            return None
        return drawings.pictures
    except Exception as e:
        logger.warning("The drawings of a PDF page could not be followed: %s", type(e).__name__)
        # Without forms nothing is multiplied, and the page can be read as usual.
        return None if page.get_xobjects() else {xref for image in page.get_images(full=True) for xref in image[:2] if xref}
