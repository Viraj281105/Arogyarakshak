"""
Kadi — making a picture of a page easier to read (ADR-051).

A phone photo shows the table the page lies on, a page seen at an angle, and light that falls off to one side. The OCR
engine reads the words anyway, but gets figures wrong in the dark part and sees one table row at several heights. Each
step here changes the picture only when it is sure of what it sees, and otherwise returns it as it was.

The picture is held in memory and never written to disk.
"""

import math
from typing import Any, Optional

# A smaller picture is a snippet or an icon, not a page.
MIN_SIDE_PX = 500
# Pages are looked at in this size to find their edges and their tilt.
_LOOK_PX = 1000
# The page must fill this share of the picture, and the rest must look like something else.
_MIN_PAGE_SHARE = 0.35
_MAX_PAGE_SHARE = 0.985
_MIN_CONTRAST = 35
# A line of print outside the page is looked for in this size, as at least this many letters side by side.
_PRINT_LOOK_PX = 1600
_LETTERS_IN_A_LINE = 4
_MAX_TILT = 5.0  # degrees
_LEAST_MOVE_PX = 3
_MOST_POINTS = 40000
_LEAST_POINTS = 300
_CURVE_GAIN = 1.15
_STRIPS = 3  # parts of the width that must each get sharper lines
_STRIP_GAIN = 1.05
# A tilt this small does not show within a strip and moves no amount to another row, so it need only do no harm there.
_SMALL_TILT = 0.005  # of the page height
_NO_HARM = 0.85
_SIDEWAYS_GAIN = 1.5
# The paper differs by more than this between its bright and its dark parts.
_UNEVEN_LIGHT = 30
# Capital letters lower than this are too small for the engine. Much larger ones are no better: a rupee sign is then read as
# a figure or as "<".
_SMALL_LETTER_PX = 14
_GOOD_LETTER_PX = 19
_MOST_ENLARGED = 2.0
_MOST_ENLARGED_PIXELS = 8_000_000
_MOST_ENLARGED_SIDE = 4000
_LEAST_LETTERS = 30
_GRAINY = 3.0  # clean scans and photos have 1 to 2, a photo in poor light 4 to 5


def _grey(image: Any) -> Any:
    import cv2

    return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if image.ndim == 3 else image


def _runs_along_three_edges(corners: Any, width: int, height: int) -> bool:
    """A page of which only one side lies inside the picture is more likely a page with a tinted part."""
    near = 0.015 * max(width, height)
    x, y = corners[:, 0], corners[:, 1]
    return sum(int((side <= near).sum() >= 2) for side in (x, y, width - 1 - x, height - 1 - y)) >= 3


def _print_outside(image: Any, corners: Any) -> bool:
    """Whether a line of print, dark or light, stands outside the corners."""
    import cv2
    import numpy as np

    scale = min(1.0, _PRINT_LOOK_PX / max(image.shape[:2]))
    grey = cv2.resize(_grey(image), None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    page = np.zeros_like(grey)
    cv2.fillConvexPoly(page, np.round(corners * scale).astype(np.int32), 255)
    page = cv2.dilate(page, np.ones((9, 9), np.uint8))  # the edge of the paper is not print
    for look in (grey, 255 - grey):
        ink = cv2.adaptiveThreshold(look, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 25, 15)
        ink[page > 0] = 0
        count, labels, boxes, _ = cv2.connectedComponentsWithStats(ink)
        wide, high, area = boxes[:, 2], boxes[:, 3], boxes[:, 4]
        letter = (high >= 5) & (high <= 45) & (wide <= 2.5 * high) & (area >= 8)
        letter[0] = False
        # Letters of a line touch once each is made wider; specks and the grain of a table do not form such lines.
        joined = cv2.dilate((letter[labels] * 255).astype(np.uint8), np.ones((1, 15), np.uint8))
        lines, line_of, spans, _ = cv2.connectedComponentsWithStats(joined)
        first = np.flatnonzero(letter)
        middle = boxes[first, 1] + high[first] // 2, boxes[first, 0] + wide[first] // 2
        letters = np.bincount(line_of[middle], minlength=lines)
        if ((letters >= _LETTERS_IN_A_LINE) & (spans[:, 2] >= 3 * spans[:, 3])[: len(letters)])[1:].any():
            return True
    return False


def _page_corners(image: Any) -> Optional[Any]:
    """The corners of a bright page on a darker background: top left, top right, bottom right, bottom left."""
    import cv2
    import numpy as np

    height, width = image.shape[:2]
    scale = _LOOK_PX / max(height, width)
    small = cv2.resize(_grey(image), None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    smooth = cv2.medianBlur(small, 9)
    # Closing fills the letters, so that the page is one bright area.
    smooth = cv2.morphologyEx(smooth, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    _, paper = cv2.threshold(smooth, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    contours, _ = cv2.findContours(paper, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None
    hull = cv2.convexHull(max(contours, key=cv2.contourArea))
    around = cv2.arcLength(hull, True)
    corners = next((c for c in (cv2.approxPolyDP(hull, e * around, True) for e in (0.01, 0.02, 0.03, 0.05)) if len(c) == 4), None)
    if corners is None:
        return None
    share = cv2.contourArea(corners) / small.size
    # The four sides must follow the edge of the paper: a shadow over a corner must not cut it off.
    if not _MIN_PAGE_SHARE <= share <= _MAX_PAGE_SHARE or cv2.contourArea(hull) < 0.97 * cv2.contourArea(corners):
        return None
    inside = np.zeros_like(small)
    cv2.fillConvexPoly(inside, corners, 255)
    outside = cv2.erode(255 - inside, np.ones((9, 9), np.uint8)) > 0
    if outside.sum() < 0.005 * small.size:
        return None
    if np.median(small[inside > 0]) - np.median(small[outside]) < _MIN_CONTRAST:
        return None
    # Print outside the area means that it is not the whole page, e.g. a page with a dark heading or a tinted foot.
    edges = cv2.Canny(small, 60, 160) > 0
    if edges[outside].mean() > 0.25 * edges[inside > 0].mean():
        return None
    points = corners.reshape(4, 2).astype(np.float32) / scale
    if _runs_along_three_edges(points, width, height) or _print_outside(image, points):
        return None
    total, difference = points.sum(axis=1), np.diff(points, axis=1).ravel()
    ordered = [points[total.argmin()], points[difference.argmin()], points[total.argmax()], points[difference.argmax()]]
    return np.array(ordered, dtype=np.float32) if len({tuple(p) for p in ordered}) == 4 else None


def _only_the_page(image: Any) -> Any:
    import cv2
    import numpy as np

    corners = _page_corners(image)
    if corners is None:
        return image
    top_left, top_right, bottom_right, bottom_left = corners
    width = int(max(math.dist(top_left, top_right), math.dist(bottom_left, bottom_right)))
    height = int(max(math.dist(top_left, bottom_left), math.dist(top_right, bottom_right)))
    if min(width, height) < MIN_SIDE_PX:
        return image
    flat = np.array([(0, 0), (width, 0), (width, height), (0, height)], dtype=np.float32)
    return cv2.warpPerspective(image, cv2.getPerspectiveTransform(corners, flat), (width, height), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def _even_light(image: Any) -> Any:
    """The picture divided by the brightness of the bare paper around each point."""
    import cv2
    import numpy as np

    grey = _grey(image)
    height, width = grey.shape
    small = cv2.resize(grey, (max(1, width // 8), max(1, height // 8)), interpolation=cv2.INTER_AREA)
    size = max(3, min(small.shape) // 20) | 1
    paper = cv2.medianBlur(cv2.dilate(small, np.ones((size, size), np.uint8)), min(size | 1, 31))
    if np.percentile(paper, 95) - np.percentile(paper, 5) < _UNEVEN_LIGHT:
        return image
    background = cv2.resize(paper, (width, height), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    even = np.clip(grey.astype(np.float32) / np.maximum(background, 1) * 245, 0, 255).astype(np.uint8)
    return cv2.cvtColor(even, cv2.COLOR_GRAY2BGR)


def _ink(image: Any) -> Any:
    """``(ys, xs, shape)`` of the dark points of the print, in a smaller copy of the picture."""
    import cv2
    import numpy as np

    grey = _grey(image)
    scale = _LOOK_PX / max(grey.shape)
    if scale < 1:
        grey = cv2.resize(grey, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    ink = cv2.adaptiveThreshold(grey, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 25, 15)
    border = max(4, min(ink.shape) // 40)  # the edge of the paper is not print
    ink[:border], ink[-border:], ink[:, :border], ink[:, -border:] = 0, 0, 0, 0
    ys, xs = np.nonzero(ink)
    step = len(ys) // _MOST_POINTS + 1
    return ys[::step], xs[::step], ink.shape


def _line_shape(image: Any) -> Any:
    """How the lines of print run: ``(a, b, c)`` of a height ``a*t + b*t^2 + c*t^3``, as a share of the page height, for
    ``t`` from -1 at the left edge to 1 at the right. A tilted page has only ``a``; a page that does not lie flat has more.

    When every point is moved back by the right curve, the print falls into narrow rows with white between them. The
    sharpest rows win; a curve must beat a straight line clearly. The words of each part of the page must get sharper too:
    two level lists side by side can also be bent until their rows meet, and an amount would then stand in the wrong row."""
    import numpy as np

    ys, xs, (height, width) = _ink(image)
    if len(ys) < _LEAST_POINTS:
        return np.zeros(3)
    t = xs / (width - 1) * 2 - 1
    powers = np.stack([t, t**2, t**3])

    def sharpness(shape: Any, grain: float, of: Any = slice(None)) -> float:
        rows = ((ys[of] - (shape @ powers[:, of]) * height) / grain).astype(int)
        counts = np.bincount(rows - rows.min()).astype(np.float64)
        return float((np.diff(counts) ** 2).sum())

    strips = [of for of in ((xs * _STRIPS // width) == k for k in range(_STRIPS)) if of.any()]

    def gain_in_strips(shape: Any) -> float:
        return sum(sharpness(shape, 1, of) for of in strips) / max(1.0, sum(sharpness(np.zeros(3), 1, of) for of in strips))

    def climb(shape: Any, which: Any, step: float, grain: float) -> Any:
        """The best shape near ``shape``, trying one term after the other with smaller and smaller steps."""
        best, score = shape, sharpness(shape, grain)
        while step >= 0.0004:
            better = False
            for k in which:
                for sign in (step, -step):
                    tried = best.copy()
                    tried[k] += sign
                    value = sharpness(tried, grain)
                    if value > score:
                        best, score, better = tried, value, True
            if not better:
                step /= 2
        return best

    most = math.tan(math.radians(_MAX_TILT)) * width / height / 2
    slopes = [np.array([a, 0.0, 0.0]) for a in np.arange(-most, most + 1e-9, 0.002)]
    straight = climb(max(slopes, key=lambda v: sharpness(v, 2)), (0,), 0.001, 1)
    starts = [np.array([a, b, c]) for a in np.arange(-0.03, 0.031, 0.01) for b in np.arange(-0.02, 0.021, 0.01) for c in np.arange(-0.03, 0.031, 0.01)]
    starts.sort(key=lambda v: sharpness(v, 4), reverse=True)
    curves = [climb(climb(v, (0, 1, 2), 0.004, 3), (0, 1, 2), 0.001, 1) for v in [straight, *starts[:4]]]
    curve = max(curves, key=lambda v: sharpness(v, 1))
    if sharpness(curve, 1) > _CURVE_GAIN * sharpness(straight, 1) and gain_in_strips(curve) > _STRIP_GAIN:
        return curve
    least = _NO_HARM if abs(straight[0]) <= _SMALL_TILT else _STRIP_GAIN
    return straight if gain_in_strips(straight) > least else np.zeros(3)


def may_lie_on_its_side(image: Any) -> bool:
    """A hint that the print stands in columns instead of rows. The straight columns of a table can give it too, so the
    caller must compare the page turned with the page as it is."""
    import numpy as np

    ys, xs, _ = _ink(image)
    if len(ys) < _LEAST_POINTS:
        return False

    def sharpest(along: Any, across: Any) -> float:
        best = 0.0
        for slope in np.arange(-0.06, 0.061, 0.005):
            rows = ((along - slope * across) / 2).astype(int)
            counts = np.bincount(rows - rows.min()).astype(np.float64)
            best = max(best, float((np.diff(counts) ** 2).sum()))
        return best

    return sharpest(xs, ys) > _SIDEWAYS_GAIN * sharpest(ys, xs)


def _straight(image: Any) -> Any:
    import cv2
    import numpy as np

    shape = _line_shape(image)
    height, width = image.shape[:2]
    t = np.linspace(-1, 1, width)
    moved = (shape @ np.stack([t, t**2, t**3])) * height
    if np.abs(moved).max() < _LEAST_MOVE_PX:
        return image
    room = int(np.ceil(np.abs(moved).max()))
    down = np.arange(-room, height + room, dtype=np.float32)[:, None] + moved[None, :].astype(np.float32)
    across = np.broadcast_to(np.arange(width, dtype=np.float32), down.shape)
    return cv2.remap(image, across.copy(), down, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def _without_grain(image: Any) -> Any:
    """Smooths a photo taken in poor light. A clean picture stays sharp, since smoothing joins the strokes of thin type."""
    import cv2
    import numpy as np

    grey = _grey(image).astype(np.float32)
    # Between four neighbours paper and print cancel out, and the grain of the picture is left.
    grain = np.median(np.abs(grey[1:, 1:] - grey[:-1, 1:] - grey[1:, :-1] + grey[:-1, :-1])) / 0.6745 / 2
    return cv2.GaussianBlur(image, (3, 3), 0) if grain > _GRAINY else image


def _letter_height(image: Any) -> Optional[float]:
    """The height of the capital letters in pixels, or None when there is too little print to tell."""
    import cv2
    import numpy as np

    ink = cv2.adaptiveThreshold(_grey(image), 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 25, 15)
    boxes = cv2.connectedComponentsWithStats(ink)[2][1:]
    wide, high, area = boxes[:, 2], boxes[:, 3], boxes[:, 4]
    letters = high[(high >= 4) & (high <= 80) & (wide <= 3 * high) & (area >= 8) & (area >= 0.15 * wide * high)]
    return float(np.percentile(letters, 90)) if len(letters) >= _LEAST_LETTERS else None


def _large_enough(image: Any) -> Any:
    import cv2

    height, width = image.shape[:2]
    room = min(_MOST_ENLARGED, math.sqrt(_MOST_ENLARGED_PIXELS / (height * width)), _MOST_ENLARGED_SIDE / max(height, width))
    letter = _letter_height(image) if room > 1 else None
    if letter is None or letter >= _SMALL_LETTER_PX:
        return image
    scale = min(_GOOD_LETTER_PX / letter, room)
    return cv2.resize(image, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)


def page_alone(image: Any) -> Any:
    """The page without what lies around it, evenly lit. ``image`` is a BGR array."""
    return image if min(image.shape[:2]) < MIN_SIDE_PX else _even_light(_only_the_page(image))


def level_page(image: Any) -> Any:
    """An upright page with level lines of print."""
    return image if min(image.shape[:2]) < MIN_SIDE_PX else _straight(image)


def clear_print(image: Any, smooth: bool = True) -> Any:
    """A level page with print that is large enough to read, and without grain if ``smooth``."""
    if min(image.shape[:2]) < MIN_SIDE_PX:
        return image
    return _large_enough(_without_grain(image) if smooth else image)


def prepare_page(image: Any) -> Any:
    """All steps, for a picture that is known to be upright."""
    return clear_print(level_page(page_alone(image)))
