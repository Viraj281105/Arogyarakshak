"""Turn document text into the formats the app receives: plain text, a text-layer PDF, a scan or a phone photo.

Latin text becomes a real text-layer PDF. Devanagari is shaped by PyMuPDF's HTML box and rasterised, so hi/mr PDFs
are image-only (like a scanned form) and exercise the OCR path. Output is deterministic for a given Random.
"""

import io
import random
from typing import Tuple

import numpy as np
import pymupdf
from PIL import Image, ImageEnhance, ImageFilter

_PAGE = pymupdf.paper_rect("a4")


def _has_devanagari(text: str) -> bool:
    return any("ऀ" <= ch <= "ॿ" for ch in text)


def _html(text: str) -> str:
    esc = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\n", "<br>")
    return f"<div style='font-size:10.5pt; line-height:1.25; font-family:monospace'>{esc}</div>"


def _page_pixmap(text: str, dpi: int) -> "pymupdf.Pixmap":
    doc = pymupdf.open()
    page = doc.new_page(width=_PAGE.width, height=_PAGE.height)
    page.insert_htmlbox(pymupdf.Rect(36, 36, _PAGE.width - 36, _PAGE.height - 36), _html(text))
    return page.get_pixmap(dpi=dpi)


def to_text_pdf(text: str) -> bytes:
    doc = pymupdf.open()
    lines = text.split("\n")
    per_page = 62
    for start in range(0, max(len(lines), 1), per_page):
        page = doc.new_page(width=_PAGE.width, height=_PAGE.height)
        page.insert_text((40, 50), "\n".join(lines[start:start + per_page]), fontname="cour", fontsize=9, lineheight=1.15)
    return doc.tobytes(deflate=True, garbage=3)


def _scan_image(text: str, rng: random.Random, photo: bool, dpi: int = 110) -> Image.Image:
    pm = _page_pixmap(text, dpi)
    img = Image.frombytes("RGB", (pm.width, pm.height), pm.samples).convert("L")
    img = img.rotate(rng.uniform(-1.6, 1.6), expand=True, fillcolor=255, resample=Image.BICUBIC)
    arr = np.asarray(img, dtype=np.float32)
    arr += np.random.default_rng(rng.randint(0, 2**31)).normal(0, rng.uniform(3, 14), arr.shape)
    if photo:
        h, w = arr.shape
        gx = np.linspace(rng.uniform(0.75, 0.95), 1.05, w)[None, :]
        gy = np.linspace(1.0, rng.uniform(0.8, 1.0), h)[:, None]
        arr = arr * gx * gy
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    if rng.random() < 0.5:
        img = img.filter(ImageFilter.GaussianBlur(rng.uniform(0.3, 1.1)))
    img = ImageEnhance.Contrast(img).enhance(rng.uniform(0.8, 1.15))
    return img.convert("RGB") if photo else img


def to_scan(text: str, rng: random.Random, photo: bool = False) -> bytes:
    buf = io.BytesIO()
    _scan_image(text, rng, photo).save(buf, "JPEG", quality=rng.randint(55, 85))
    return buf.getvalue()


def to_image_pdf(text: str, rng: random.Random) -> bytes:
    """A PDF whose only content is the page image (a scanned form)."""
    jpeg = to_scan(text, rng)
    doc = pymupdf.open()
    page = doc.new_page(width=_PAGE.width, height=_PAGE.height)
    page.insert_image(page.rect, stream=jpeg)
    return doc.tobytes(deflate=True)


def render(text: str, variant: str, rng: random.Random) -> Tuple[bytes, str, str]:
    """(bytes, extension, mime). `variant` is txt, pdf, scan or photo."""
    if variant == "txt":
        return text.encode("utf-8"), "txt", "text/plain"
    if variant == "pdf":
        if _has_devanagari(text):
            return to_image_pdf(text, rng), "pdf", "application/pdf"
        return to_text_pdf(text), "pdf", "application/pdf"
    if variant in ("scan", "photo"):
        return to_scan(text, rng, photo=variant == "photo"), "jpg", "image/jpeg"
    raise ValueError(f"unknown variant {variant!r}")
