"""Reading a page's text boxes in parallel (failure register O1).

On a processor EasyOCR reads boxes one at a time, and giving every tiny read many PyTorch threads is
what made a scan take minutes. Boxes are therefore read several at a time, one thread each. The readers
here are fakes: no model is loaded.
"""

import sys
import threading
import time
import types

import numpy as np
import pytest

from kadi.ocr import ocr_parser
from kadi.ocr.ocr_parser import (
    DEFAULT_MAX_BOX_WORKERS,
    MAX_BOX_WORKERS,
    _read_text,
    get_box_workers,
    get_torch_threads,
    parse_document,
)

PAGE = np.zeros((40, 60, 3), dtype=np.uint8)


def _horizontal(n):
    """n horizontal boxes in EasyOCR's [x_min, x_max, y_min, y_max] form, one per row."""
    return [[0, 50, 10 * i, 10 * i + 8] for i in range(n)]


def _free():
    return [[(0, 0), (30, 4), (30, 12), (0, 8)]]


def _quad(box):
    """Four corners for either kind of box (horizontal [x0, x1, y0, y1], or free: already corners)."""
    if isinstance(box[0], tuple):
        return list(box)
    x0, x1, y0, y1 = box
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


class BoxReader:
    """The slice of easyocr.Reader the parallel path uses: detect() then recognize() per box."""

    def __init__(self, horizontal=8, free=True, delay=0.0, fail_on=None):
        self.horizontal = _horizontal(horizontal)
        self.free = _free() if free else []
        self.delay = delay
        self.fail_on = fail_on
        self.lock = threading.Lock()
        self.active = 0
        self.max_active = 0
        self.threads = set()
        self.calls = []
        self.readtext_calls = 0

    def detect(self, image, **kwargs):
        return [self.horizontal], [self.free]

    def recognize(self, grey, horizontal_list=None, free_list=None, reformat=True, **kwargs):
        with self.lock:
            self.active += 1
            self.max_active = max(self.max_active, self.active)
            self.threads.add(threading.get_ident())
            self.calls.append((grey.ndim, reformat, len(horizontal_list or []), len(free_list or [])))
        try:
            boxes = list(horizontal_list or []) + list(free_list or [])
            if self.fail_on is not None and self.fail_on in boxes:
                raise RuntimeError("one box failed")
            # Earlier boxes take longer, so completion order differs from detection order.
            time.sleep(self.delay * (1 + len(self.horizontal) - self._index(boxes[0])))
            return [(_quad(box), f"text {self._index(box)}", 0.9) for box in boxes]
        finally:
            with self.lock:
                self.active -= 1

    def _index(self, box):
        everything = self.horizontal + self.free
        return everything.index(box)

    def readtext(self, image):
        self.readtext_calls += 1
        raise AssertionError("the parallel path must not fall back to readtext")


@pytest.fixture(autouse=True)
def _clean(monkeypatch):
    for name in ("OCR_BOX_WORKERS", "OCR_TORCH_THREADS"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(ocr_parser, "_easyocr_readers", {})
    monkeypatch.setattr(ocr_parser.os, "cpu_count", lambda: 24)


# --- how many boxes are read at once ---------------------------------------------------------------


def test_default_is_capped_below_the_processor_count():
    assert get_box_workers() == DEFAULT_MAX_BOX_WORKERS == 8


def test_default_never_exceeds_the_processors_available(monkeypatch):
    monkeypatch.setattr(ocr_parser.os, "cpu_count", lambda: 2)
    assert get_box_workers() == 2
    monkeypatch.setattr(ocr_parser.os, "cpu_count", lambda: None)
    assert get_box_workers() == 1


@pytest.mark.parametrize("raw,expected", [("1", 1), (" 4 ", 4), (str(MAX_BOX_WORKERS), MAX_BOX_WORKERS)])
def test_environment_override_is_honoured(monkeypatch, raw, expected):
    monkeypatch.setenv("OCR_BOX_WORKERS", raw)
    assert get_box_workers() == expected


@pytest.mark.parametrize("raw", ["0", "-2", str(MAX_BOX_WORKERS + 1), "lots", "2.5"])
def test_invalid_override_falls_back_to_the_default_and_warns(monkeypatch, caplog, raw):
    monkeypatch.setenv("OCR_BOX_WORKERS", raw)
    with caplog.at_level("WARNING"):
        assert get_box_workers() == 8
    assert "OCR_BOX_WORKERS" in caplog.text


# --- reading the boxes -------------------------------------------------------------------------------


def test_boxes_come_back_in_detection_order_whichever_finishes_first():
    reader = BoxReader(horizontal=8, delay=0.01)
    results = _read_text(reader, PAGE)
    assert [text for _, text, _ in results] == [f"text {i}" for i in range(9)]  # 8 horizontal, then 1 free
    assert reader.readtext_calls == 0


def test_boxes_are_read_at_the_same_time_but_never_beyond_the_worker_count(monkeypatch):
    monkeypatch.setenv("OCR_BOX_WORKERS", "4")
    reader = BoxReader(horizontal=12, delay=0.01)
    _read_text(reader, PAGE)
    assert 2 <= reader.max_active <= 4
    assert len(reader.threads) <= 4


def test_every_box_is_read_on_its_own_with_the_grey_page_and_no_second_reformat():
    reader = BoxReader(horizontal=5)
    _read_text(reader, PAGE)
    assert len(reader.calls) == 6
    assert all(ndim == 2 and reformat is False for ndim, reformat, _, _ in reader.calls)
    assert sorted((h, f) for _, _, h, f in reader.calls) == [(0, 1)] + [(1, 0)] * 5


def test_a_page_with_no_boxes_reads_nothing():
    reader = BoxReader(horizontal=0, free=False)
    assert _read_text(reader, PAGE) == []


def test_one_worker_uses_the_readers_own_readtext(monkeypatch):
    monkeypatch.setenv("OCR_BOX_WORKERS", "1")

    class Serial(BoxReader):
        def readtext(self, image):
            self.readtext_calls += 1
            return ["whole page"]

    reader = Serial()
    assert _read_text(reader, PAGE) == ["whole page"]
    assert reader.calls == []


def test_a_reader_without_detect_and_recognize_uses_readtext():
    class Plain:
        def readtext(self, image):
            return ["whole page"]

    assert _read_text(Plain(), PAGE) == ["whole page"]


# --- PyTorch threads --------------------------------------------------------------------------------


def _fake_torch(monkeypatch):
    calls = []
    fake = types.ModuleType("torch")
    fake.set_num_threads = lambda n: calls.append(n)
    monkeypatch.setitem(sys.modules, "torch", fake)
    return calls


def test_boxes_are_read_with_one_torch_thread_each_and_the_cap_is_restored(monkeypatch):
    calls = _fake_torch(monkeypatch)
    _read_text(BoxReader(horizontal=6), PAGE)
    assert calls[0] == 1
    assert set(calls) == {1, get_torch_threads()}
    assert calls[-1] == get_torch_threads()


def test_a_failing_box_raises_and_still_restores_the_cap(monkeypatch):
    calls = _fake_torch(monkeypatch)
    reader = BoxReader(horizontal=6)
    reader.fail_on = reader.horizontal[3]
    with pytest.raises(RuntimeError, match="one box failed"):
        _read_text(reader, PAGE)
    assert calls[-1] == get_torch_threads()


def test_a_failure_while_setting_threads_does_not_stop_reading(monkeypatch):
    fake = types.ModuleType("torch")

    def boom(_n):
        raise RuntimeError("no")

    fake.set_num_threads = boom
    monkeypatch.setitem(sys.modules, "torch", fake)
    assert len(_read_text(BoxReader(horizontal=3), PAGE)) == 4


# --- through the parser ------------------------------------------------------------------------------


def test_an_uploaded_image_is_read_through_the_parallel_path(monkeypatch):
    cv2 = pytest.importorskip("cv2")
    reader = BoxReader(horizontal=3, free=False)
    monkeypatch.setattr(ocr_parser, "_easyocr_readers", {("en",): reader})
    ok, png = cv2.imencode(".png", np.full((40, 60, 3), 255, dtype=np.uint8))
    assert ok
    result = parse_document(png.tobytes(), "scan.png")
    assert result["extraction_ok"] is True
    assert result["full_text_content"].splitlines() == ["text 0", "text 1", "text 2"]
    assert [segment["text"] for segment in result["ocr_segments"]] == ["text 0", "text 1", "text 2"]
    assert reader.readtext_calls == 0


# --- the real engine ---------------------------------------------------------------------------------


def test_parallel_reading_gives_the_same_boxes_as_the_engines_own_readtext():
    """Model-dependent: skipped cleanly when the EasyOCR weights are not available."""
    fitz = pytest.importorskip("fitz")
    pytest.importorskip("easyocr")
    try:
        reader = ocr_parser._get_easyocr_reader(("en",))
    except ocr_parser.OCRModelsUnavailableError:
        pytest.skip("EasyOCR weights not available")
    doc = fitz.open()
    page = doc.new_page()
    for i, line in enumerate(["ROOM RENT 1500", "NURSING CHARGES 800", "MEDICINES 2450", "TOTAL 4750"]):
        page.insert_text((40, 80 + 60 * i), line, fontsize=28)
    pix = page.get_pixmap(dpi=150, colorspace=fitz.csRGB, alpha=False)
    rgb = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
    image = np.ascontiguousarray(rgb[:, :, ::-1])

    serial = reader.readtext(image)
    parallel = _read_text(reader, image)
    assert len(serial) >= 4
    assert [(r[1], round(float(r[2]), 4)) for r in parallel] == [(r[1], round(float(r[2]), 4)) for r in serial]
    assert [[tuple(map(float, p)) for p in r[0]] for r in parallel] == [[tuple(map(float, p)) for p in r[0]] for r in serial]
