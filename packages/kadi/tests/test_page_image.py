"""A picture of a page is made easier to read, and left as it is when it is not clearly a page (ADR-051)."""

import time

import numpy as np
import pytest

from kadi.ocr import page_image
from kadi.ocr.page_image import may_lie_on_its_side, prepare_page

cv2 = pytest.importorskip("cv2")

W, H = 900, 1270


def _page(ink=20, paper=250):
    """A page with a heading and rows of "words"; the rows are 30 px apart."""
    page = np.full((H, W, 3), paper, np.uint8)
    rng = np.random.default_rng(1)
    for row in range(30):
        y, x = 120 + row * 34, 70
        while x < W - 200:
            w = int(rng.integers(25, 90))
            if row % 6:
                for stroke in range(x, x + w, 7):  # letters, not bars
                    cv2.rectangle(page, (stroke, y), (stroke + 3, y + 13), (ink, ink, ink), -1)
            x += w + int(rng.integers(14, 160))
    return page


def _spread(image):
    """How the print is spread over the rows: high when it stands in sharp rows."""
    counts = (cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) < 128).sum(axis=1).astype(float)
    return float((np.diff(counts) ** 2).sum())


def _on_a_table(page, table=70, margin=90, slant=25):
    h, w = page.shape[:2]
    corners = np.float32([(margin + slant, margin), (margin + w, margin + slant), (margin + w - slant, margin + h), (margin, margin + h - slant)])
    move = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), corners)
    return cv2.warpPerspective(page, move, (w + 2 * margin, h + 2 * margin), borderMode=cv2.BORDER_CONSTANT, borderValue=(table, table, table))


def test_the_table_around_the_page_is_cut_away():
    out = prepare_page(_on_a_table(_page()))
    edge = np.concatenate([out[5, 20:-20, 0], out[-6, 20:-20, 0], out[20:-20, 5, 0], out[20:-20, -6, 0]])
    assert np.percentile(edge, 10) > 180  # paper, not table


def test_a_tilted_page_gets_level_rows():
    page = _page()
    turn = cv2.getRotationMatrix2D((W / 2, H / 2), 1.4, 1)
    tilted = cv2.warpAffine(page, turn, (W, H), borderValue=(250, 250, 250))
    assert _spread(tilted) < 0.3 * _spread(page)
    out = page_image._straight(tilted)
    assert _spread(out) > 0.6 * _spread(page)


def test_a_page_that_does_not_lie_flat_gets_level_rows():
    page = _page()
    lift = (16 * np.sin(np.linspace(0, 4.4, W))).astype(int)
    curled = page[(np.arange(H)[:, None] + lift[None, :]).clip(0, H - 1), np.arange(W)[None, :]]
    # Print that is moved by parts of a pixel gets softer edges, so the flat page itself is out of reach.
    assert _spread(page_image._straight(curled)) > 3 * _spread(curled)


def _two_lists(offset, amounts=1080):
    """Two lists of charges side by side whose rows do not stand at the same height."""
    page = np.full((1754, 1240, 3), 250, np.uint8)
    cv2.putText(page, "SAMPLE HOSPITAL", (400, 120), 0, 0.7, (0, 0, 0), 2)
    for x, right, down in ((60, 430, 0), (680, amounts, offset)):
        for n in range(18):
            cv2.putText(page, f"Item {chr(65 + n) * 4}", (x, 250 + down + n * 44), 0, 0.7, (0, 0, 0), 2)
            cv2.putText(page, f"{1000 + n}.00", (right, 250 + down + n * 44), 0, 0.7, (0, 0, 0), 2)
    return page


@pytest.mark.parametrize("offset", [0, 8, 12, 18, 20, 25])
@pytest.mark.parametrize("amounts", [860, 1080])
def test_level_lists_side_by_side_are_not_bent_into_each_other(offset, amounts):
    """Bending would move an amount to the name in the row above or below."""
    shape = page_image._line_shape(_two_lists(offset, amounts))
    name, amount = (2 * x / 1240 - 1 for x in (680, amounts + 50))
    moved = [1754 * sum(k * t ** (n + 1) for n, k in enumerate(shape)) for t in (name, amount)]
    assert abs(moved[0] - moved[1]) < 44 / 5  # the rows are 44 apart


def test_light_that_falls_off_is_evened_out():
    page = (_page().astype(float) * np.linspace(1, 0.4, W)[None, :, None]).astype(np.uint8)
    out = page_image._even_light(page)
    paper = [np.percentile(out[:, x:x + 50, 0], 90) for x in (20, W // 2, W - 80)]
    assert max(paper) - min(paper) < 15


def test_only_a_grainy_picture_is_smoothed():
    page, rng = _page(), np.random.default_rng(5)
    grainy = np.clip(page + rng.normal(0, 7, page.shape[:2])[:, :, None], 0, 255).astype(np.uint8)
    assert page_image._without_grain(page) is page
    assert page_image._without_grain(grainy)[:60].std() < 0.6 * grainy[:60].std()


@pytest.mark.parametrize("picture", [np.full((1200, 900, 3), 255, np.uint8), np.zeros((1200, 900, 3), np.uint8)])
def test_an_empty_picture_does_no_harm(picture):
    assert prepare_page(picture).size


def test_a_clean_level_page_and_a_small_picture_are_not_touched():
    page = cv2.resize(_page(), None, fx=1.4, fy=1.4)
    assert prepare_page(page) is page
    snippet = _page()[:300, :400]
    assert prepare_page(snippet) is snippet


def _typed(size, height=1000, width=800):
    """Lines of real letters; ``size`` 1 gives capitals of about 21 pixels."""
    page = np.full((height, width, 3), 250, np.uint8)
    for n, y in enumerate(range(60, height - 40, int(50 * size) + 5)):
        cv2.putText(page, f"Charge Number {n} 1500.00", (40, y), 0, size, (0, 0, 0), 1 if size < 0.8 else 2)
    return page


def test_only_small_print_is_enlarged_whatever_the_size_of_the_picture():
    large, small = _typed(1.0), _typed(0.45)
    assert page_image._large_enough(large) is large
    out = page_image._large_enough(small)
    assert out.shape[1] > 1.5 * small.shape[1]
    assert 17 <= page_image._letter_height(out) <= 23


def test_an_enlarged_picture_stays_within_the_limits():
    strip = _typed(0.45, height=8000, width=500)
    out = page_image._large_enough(strip)
    assert max(out.shape) <= 8000 and out.shape[0] * out.shape[1] <= 8_000_000


def test_a_dark_heading_with_print_in_it_is_not_cut_off():
    page = _page()
    page[:200] = 40
    for x in range(60, 800, 12):
        page[60:140, x:x + 5] = 240
    assert page_image._page_corners(page) is None


def _bill(height=1754, tint_from=1.0, tint=1.0, last_row=None):
    """A clean bill whose foot is printed on a tinted ground, with the last charge there."""
    page = np.full((height, 1240, 3), 250, np.uint8)
    rows = [*range(250, int(height * 0.7), 50), *([last_row] if last_row else [])]
    for n, y in enumerate(rows):
        cv2.putText(page, f"{n + 1}  Charge number {n + 1}", (90, y), 0, 0.8, (0, 0, 0), 2)
        cv2.putText(page, f"{(n + 1) * 137}.00", (980, y), 0, 0.8, (0, 0, 0), 2)
    page[int(height * tint_from):] = (page[int(height * tint_from):] * tint).astype(np.uint8)
    return page


@pytest.mark.parametrize("tint_from", [0.75, 0.8, 0.85])
@pytest.mark.parametrize("tint", [0.85, 0.75, 0.6, 0.4])
def test_a_tinted_foot_is_not_cut_off(tint_from, tint):
    page = _bill(tint_from=tint_from, tint=tint, last_row=1600)
    assert page_image._page_corners(page) is None


@pytest.mark.parametrize("tint", [0.8, 0.6])
def test_a_tinted_foot_of_a_page_on_a_table_is_not_cut_off(tint):
    picture = _on_a_table(_bill(tint_from=0.8, tint=tint, last_row=1600), table=100)
    corners = page_image._page_corners(picture)
    assert corners is None or cv2.pointPolygonTest(corners.reshape(-1, 1, 2), (700.0, 1700.0), False) > 0


def test_one_line_beside_the_page_is_enough_to_keep_the_whole_picture():
    picture = _on_a_table(_page(), table=150, margin=120)
    assert page_image._page_corners(picture) is not None
    cv2.putText(picture, "Total 4500.00", (300, picture.shape[0] - 30), 0, 0.7, (20, 20, 20), 2)
    assert page_image._page_corners(picture) is None


def test_the_page_is_cut_out_of_a_table_with_a_grain():
    h, w = _on_a_table(_page()).shape[:2]
    rng = np.random.default_rng(2)
    yy, xx = np.mgrid[0:h, 0:w]
    wood = 80 + 12 * np.sin(yy / 5 + 3 * np.sin(xx / 170)) + rng.normal(0, 5, (h, w))
    picture = _on_a_table(_page(), table=0)
    picture = np.where(picture < 1, wood[:, :, None], picture).clip(0, 255).astype(np.uint8)
    assert page_image._page_corners(picture) is not None


def test_a_page_on_its_side_is_noticed():
    page = np.full((1270, 900, 3), 250, np.uint8)
    words = "the claim was looked at and the stay of this patient is not payable under clause of policy".split()
    for n in range(30):
        text = " ".join(words[(n * 7 + k * 5) % len(words)] for k in range(9))
        cv2.putText(page, text, (50 + n % 3 * 15, 120 + n * 36), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (20, 20, 20), 2)
    assert not may_lie_on_its_side(page)
    assert may_lie_on_its_side(np.ascontiguousarray(np.rot90(page)))


def test_noise_is_handled_quickly():
    noise = np.random.default_rng(3).integers(0, 255, (3000, 2400, 3), dtype=np.uint8)
    started = time.monotonic()
    prepare_page(noise)
    assert time.monotonic() - started < 15
