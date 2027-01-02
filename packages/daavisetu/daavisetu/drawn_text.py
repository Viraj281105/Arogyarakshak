"""
What is actually drawn on the pages of a PDF this project made: each run of text with its position, and the ruled lines.

It covers what ReportLab writes (one-byte fonts with a /ToUnicode table, simple text operators). It is not a general PDF
reader. Hindi and Marathi text is drawn as joined glyphs that have no letters of their own, so such a run carries the words
stored behind it (/ActualText) and, separately, how wide the glyphs that were drawn are.
"""

import io
import re
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Tuple

from pypdf import PdfReader
from pypdf.generic import ContentStream

Matrix = Tuple[float, float, float, float, float, float]
_IDENTITY: Matrix = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)
_BFCHAR = re.compile(rb"<([0-9A-Fa-f]{2})>\s*<([0-9A-Fa-f]{4,8})>")


@dataclass
class TextRun:
    text: str  # the letters as drawn; for joined glyphs these are not the words
    behind: Optional[str] = None  # /ActualText
    # (left, right, baseline) of every piece that was drawn
    pieces: List[Tuple[float, float, float]] = field(default_factory=list)
    # Width of the drawn glyphs without the spaces, in thousandths of the font size.
    glyph_width: float = 0.0
    glyphs: int = 0  # how many were drawn, without the spaces

    @property
    def words(self) -> str:
        return self.text if self.behind is None else self.behind


@dataclass
class DrawnPage:
    width: float
    height: float
    runs: List[TextRun]
    lines: List[Tuple[float, float, float, float]]


class _Font:
    def __init__(self, font: Any) -> None:
        table = font.get("/ToUnicode")
        data = table.get_object().get_data() if table is not None else b""
        self.letters = {int(code, 16): bytes.fromhex(to.decode()).decode("utf-16-be", "replace") for code, to in _BFCHAR.findall(data)}
        self.first = int(font.get("/FirstChar") or 0)
        self.widths = [float(w) for w in (font.get("/Widths") or [])]

    def letter(self, code: int) -> str:
        return self.letters.get(code, chr(code) if not self.letters else "\ufffd")

    def width(self, code: int) -> float:
        at = code - self.first
        return self.widths[at] if 0 <= at < len(self.widths) else 0.0


def _times(m: Matrix, n: Matrix) -> Matrix:
    a, b, c, d, e, f = m
    g, h, i, j, k, o = n
    return (a * g + b * i, a * h + b * j, c * g + d * i, c * h + d * j, e * g + f * i + k, e * h + f * j + o)


def _at(m: Matrix, x: float, y: float) -> Tuple[float, float]:
    return m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5]


def _raw(text: Any) -> bytes:
    return text if isinstance(text, bytes) else text.original_bytes


class _Reader:
    def __init__(self, page: Any) -> None:
        self.fonts = {name: _Font(font.get_object()) for name, font in (page["/Resources"].get("/Font") or {}).items()}
        self.page = DrawnPage(float(page.mediabox.width), float(page.mediabox.height), [], [])
        self.ctm, self.saved = _IDENTITY, []  # type: Matrix, List[Any]
        self.line, self.here = _IDENTITY, _IDENTITY
        self.font: Optional[_Font] = None
        self.size, self.leading = 0.0, 0.0
        self.start: Optional[Tuple[float, float]] = None
        self.marked: List[Optional[TextRun]] = []
        self.run: Optional[TextRun] = None

    def move(self, x: float, y: float) -> None:
        self.line = self.here = _times((1, 0, 0, 1, x, y), self.line)

    def show(self, parts: List[Any]) -> None:
        if self.run is None or self.font is None:
            return
        x, letters = 0.0, []
        for part in parts:
            if isinstance(part, (bytes, str)):
                for code in _raw(part):
                    letter, width = self.font.letter(code), self.font.width(code)
                    letters.append(letter)
                    x += width
                    if not letter.isspace():
                        self.run.glyph_width += width
                        self.run.glyphs += 1
            else:  # moves the next glyph: part of how joined letters are placed
                x -= float(part)
                self.run.glyph_width -= float(part)
        end = _times((1, 0, 0, 1, x * self.size / 1000, 0), self.here)
        left, baseline = _at(_times(self.here, self.ctm), 0, 0)
        right, _ = _at(_times(end, self.ctm), 0, 0)
        self.run.text += "".join(letters) + "\n"
        self.run.pieces.append((left, right, baseline))
        self.here = end

    def do(self, op: bytes, args: List[Any]) -> None:
        """One step of the page. Operators that are not listed draw nothing this module looks at."""
        operator = self._OPERATORS.get(op)
        if operator is not None:
            operator(self, args)

    def _save(self, args: List[Any]) -> None:
        self.saved.append((self.ctm, self.font, self.size, self.leading))

    def _restore(self, args: List[Any]) -> None:
        if self.saved:
            self.ctm, self.font, self.size, self.leading = self.saved.pop()

    def _transform(self, args: List[Any]) -> None:
        self.ctm = _times(tuple(float(a) for a in args), self.ctm)  # type: ignore[arg-type]

    def _begin_text(self, args: List[Any]) -> None:
        self.line = self.here = _IDENTITY
        inside = next((run for run in reversed(self.marked) if run), None)
        self.run = inside or TextRun("")
        if not inside:
            self.page.runs.append(self.run)

    def _end_text(self, args: List[Any]) -> None:
        self.run = None

    def _set_font(self, args: List[Any]) -> None:
        self.font, self.size = self.fonts.get(args[0]), float(args[1])

    def _set_leading(self, args: List[Any]) -> None:
        self.leading = float(args[0])

    def _set_position(self, args: List[Any]) -> None:
        self.line = self.here = tuple(float(a) for a in args)  # type: ignore[assignment]

    def _begin_marked(self, args: List[Any]) -> None:
        behind = args[1].get("/ActualText") if len(args) > 1 and hasattr(args[1], "get") else None
        self.marked.append(TextRun("", behind=str(behind)) if behind is not None else None)
        if behind is not None:
            self.page.runs.append(self.marked[-1])

    def _end_marked(self, args: List[Any]) -> None:
        if self.marked:
            self.marked.pop()

    def _start_line(self, args: List[Any]) -> None:
        self.start = _at(self.ctm, float(args[0]), float(args[1]))

    def _draw_line(self, args: List[Any]) -> None:
        if self.start:
            self.page.lines.append((*self.start, *_at(self.ctm, float(args[0]), float(args[1]))))

    _OPERATORS: Dict[bytes, Callable[["_Reader", List[Any]], None]] = {
        b"q": _save,
        b"Q": _restore,
        b"cm": _transform,
        b"BT": _begin_text,
        b"ET": _end_text,
        b"Tf": _set_font,
        b"TL": _set_leading,
        b"Tm": _set_position,
        b"Td": lambda self, args: self.move(float(args[0]), float(args[1])),
        b"T*": lambda self, args: self.move(0, -self.leading),
        b"Tj": lambda self, args: self.show([args[0]]),
        b"TJ": lambda self, args: self.show(list(args[0])),
        b"BDC": _begin_marked,
        b"BMC": _begin_marked,
        b"EMC": _end_marked,
        b"m": _start_line,
        b"l": _draw_line,
    }


def read_pages(pdf: bytes) -> List[DrawnPage]:
    """The pages of ``pdf``. Raises whatever pypdf raises when the file cannot be read."""
    reader = PdfReader(io.BytesIO(pdf))
    pages = []
    for page in reader.pages:
        at = _Reader(page)
        for args, op in ContentStream(page["/Contents"].get_object(), reader).operations:
            at.do(op, args if isinstance(args, list) else [args])
        at.page.runs = [run for run in at.page.runs if run.pieces]
        pages.append(at.page)
    return pages
