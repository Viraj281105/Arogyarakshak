"""PyTorch's default thread count collapses OCR speed on many-core machines (failure register O1)."""

import sys
import types

import pytest

from kadi.ocr import ocr_parser
from kadi.ocr.ocr_parser import DEFAULT_MAX_TORCH_THREADS, MAX_TORCH_THREADS, get_torch_threads


@pytest.fixture(autouse=True)
def _clean(monkeypatch):
    monkeypatch.delenv("OCR_TORCH_THREADS", raising=False)
    monkeypatch.setattr(ocr_parser, "_easyocr_readers", {})


def test_default_is_capped_below_the_processor_count(monkeypatch):
    monkeypatch.setattr(ocr_parser.os, "cpu_count", lambda: 24)
    assert get_torch_threads() == DEFAULT_MAX_TORCH_THREADS == 8


def test_default_never_exceeds_the_processors_available(monkeypatch):
    monkeypatch.setattr(ocr_parser.os, "cpu_count", lambda: 2)
    assert get_torch_threads() == 2
    monkeypatch.setattr(ocr_parser.os, "cpu_count", lambda: None)
    assert get_torch_threads() == 1


@pytest.mark.parametrize("raw,expected", [("4", 4), (" 12 ", 12), ("1", 1), (str(MAX_TORCH_THREADS), MAX_TORCH_THREADS)])
def test_environment_override_is_honoured(monkeypatch, raw, expected):
    monkeypatch.setattr(ocr_parser.os, "cpu_count", lambda: 24)
    monkeypatch.setenv("OCR_TORCH_THREADS", raw)
    assert get_torch_threads() == expected


@pytest.mark.parametrize("raw", ["0", "-3", "65", "many", "2.5"])
def test_invalid_override_falls_back_to_the_default_and_warns(monkeypatch, caplog, raw):
    monkeypatch.setattr(ocr_parser.os, "cpu_count", lambda: 24)
    monkeypatch.setenv("OCR_TORCH_THREADS", raw)
    with caplog.at_level("WARNING"):
        assert get_torch_threads() == 8
    assert "OCR_TORCH_THREADS" in caplog.text


def test_reader_construction_limits_threads_before_building_the_model(monkeypatch):
    calls = []
    fake_torch = types.ModuleType("torch")
    fake_torch.set_num_threads = lambda n: calls.append(("threads", n))
    fake_easyocr = types.ModuleType("easyocr")

    class Reader:
        def __init__(self, languages, **kwargs):
            calls.append(("reader", tuple(languages), kwargs["gpu"], kwargs["download_enabled"]))

    fake_easyocr.Reader = Reader
    monkeypatch.setitem(sys.modules, "torch", fake_torch)
    monkeypatch.setitem(sys.modules, "easyocr", fake_easyocr)
    monkeypatch.setenv("OCR_TORCH_THREADS", "6")
    ocr_parser._get_easyocr_reader(("en",))
    assert calls == [("threads", 6), ("reader", ("en",), False, False)]
    ocr_parser._get_easyocr_reader(("en",))  # cached: no second build
    assert len(calls) == 2


def test_a_failure_while_limiting_threads_does_not_stop_ocr(monkeypatch):
    fake_torch = types.ModuleType("torch")

    def boom(_n):
        raise RuntimeError("no")

    fake_torch.set_num_threads = boom
    monkeypatch.setitem(sys.modules, "torch", fake_torch)
    ocr_parser._limit_torch_threads()  # must not raise
