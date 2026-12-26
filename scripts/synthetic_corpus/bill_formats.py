"""Invented hospital bills in the formats people upload, with the lines that are really on them.

Used by scripts/evaluate_bill_reading.py. Every page says that it is not real. `dev` bills are for improving the reader;
`heldout` bills use other names, other table layouts and other fonts. They were measured once for ADR-051 and are practice bills since then.
`unseen_2` bills (unseen_bills_2.py) were invented by someone who did not see the reader, for one measurement of the change for item codes.
"""

import io
import math
import random
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Tuple

import fitz as pymupdf  # the name that older versions have too
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from synthetic_corpus import unseen_bills_2

NOTICE = "SYNTHETIC TEST DOCUMENT - NOT REAL"
A4 = pymupdf.paper_rect("a4")

_NAMES = {
    "dev": [
        ("Room and Nursing", ["Private Ward Room Rent", "ICU Bed Charges", "Nursing Care", "Diet Charges", "Monitor Charges", "Resident Doctor Charges"]),
        ("Consultation", ["Dr Consultation Physician", "Surgeon Visit", "Anaesthetist Visit", "Dietician Consultation", "Emergency Consultation"]),
        ("Laboratory", ["Complete Blood Count", "Serum Creatinine", "Liver Function Test", "Blood Sugar Random", "Urine Routine", "HbA1c", "Lipid Profile",
                        "Serum Electrolytes", "Blood Grouping", "HIV I & II", "HBsAg", "Prothrombin Time (PT/INR)"]),
        ("Radiology", ["X Ray Chest PA View", "Ultrasound Whole Abdomen", "CT Scan Brain Plain", "2D Echo", "ECG"]),
        ("Procedure", ["Laparoscopic Appendectomy", "OT Charges", "Anaesthesia Charges", "Dressing Major", "Catheterisation"]),
        ("Pharmacy", ["Inj Pantoprazole 40mg", "Tab Paracetamol 500mg", "Inj Ceftriaxone 1gm", "IV Set", "NS 500ml", "Surgical Gloves 7.5", "Syringe 10ml",
                      "Cap Amoxicillin 500mg", "Foley Catheter 16Fr", "Inj Ondansetron 4mg/2ml", "Cannula 20G", "Micropore 3 inch"]),
    ],
    "heldout": [
        ("Ward", ["Semi Private Bed", "HDU Stay", "Duty Nurse Charges", "Patient Food", "Oxygen Supply", "RMO Fee"]),
        ("Doctors", ["Cardiologist Opinion", "Orthopaedic Review", "Physiotherapist Session", "Neurologist Visit"]),
        ("Investigations", ["Hemogram", "Serum Urea", "Thyroid Profile T3 T4 TSH", "C Reactive Protein", "Troponin I", "Blood Culture", "Serum Amylase",
                            "Vitamin B12", "D Dimer", "Anti HCV", "Stool Routine"]),
        ("Imaging", ["X Ray Knee AP/LAT", "MRI Spine Lumbar", "CT KUB", "Colour Doppler Venous", "Mammography"]),
        ("Theatre", ["Total Knee Replacement", "Theatre Usage", "Assistant Surgeon Fee", "Spinal Anaesthesia", "C-Arm Use"]),
        ("Medicines", ["Tab Metformin 500mg", "Inj Heparin 5000IU", "Inj Meropenem 1gm", "RL 500ml", "Tab Atorvastatin 20mg", "Crepe Bandage 6 inch",
                       "Suture Vicryl 2-0", "Urine Bag 2L", "Syp Lactulose 100ml", "Nebuliser Mask", "Inj Tramadol 50mg"]),
    ],
}
_PLACES = {
    "dev": [("Meadowbrook Hospital (Fictional)", "Plot 12, Sample Nagar, Pune 411001"), ("Neem Grove General Hospital (Fictional)", "7 Example Marg, Nagpur 440012")],
    "heldout": [("Silver Oak Medical Centre (Fictional)", "Near Test Chowk, Nashik - 422005"), ("Lotus Care Nursing Home (Fictional)", "18 Trial Road, Thane 400601")],
}
_PRICES = [40, 75, 120, 150, 230, 300, 350, 480, 650, 700, 900, 1200, 1500, 2200, 2750, 4500, 6500]
_BIG = {"Laparoscopic Appendectomy": 68000, "OT Charges": 18000, "Total Knee Replacement": 145000, "Theatre Usage": 22000, "MRI Spine Lumbar": 7800}


@dataclass
class Bill:
    place: Tuple[str, str]
    lines: List[Tuple[str, str, int, int]]  # section, name, quantity, rate
    layout: str
    font: str
    ruled: bool
    decimals: bool
    total: int = field(init=False)

    def __post_init__(self) -> None:
        self.total = sum(q * r for _, _, q, r in self.lines)

    @property
    def truth(self) -> List[Tuple[str, int]]:
        return [(name, q * r) for _, name, q, r in self.lines]


# layout -> [(heading, share of the width where the column starts or, for figures, ends, right aligned)]
LAYOUTS: Dict[str, List[Tuple[str, float, bool]]] = {
    "serial": [("S.No", 0.0, False), ("Particulars", 0.09, False), ("Qty", 0.66, True), ("Rate", 0.82, True), ("Amount (Rs)", 1.0, True)],
    "simple": [("Description", 0.0, False), ("Amount", 1.0, True)],
    "dated": [("Date", 0.0, False), ("Description", 0.17, False), ("Units", 0.70, True), ("Rate", 0.85, True), ("Amount", 1.0, True)],
    "coded": [("Code", 0.0, False), ("Service Name", 0.15, False), ("Rate", 0.70, True), ("Qty", 0.80, True), ("Net Amount", 1.0, True)],
    "serial_dated": [("Sr", 0.0, False), ("Date", 0.07, False), ("Item", 0.24, False), ("Qty", 0.70, True), ("Rate", 0.84, True), ("Total", 1.0, True)],
}
_LAYOUTS = {"dev": ["serial", "simple", "dated"], "heldout": ["coded", "serial_dated", "simple"]}
_FONTS = {"dev": ["helv", "cour"], "heldout": ["tiro", "helv"]}

_NAMES["unseen_2"] = unseen_bills_2.NAMES
_PLACES["unseen_2"] = unseen_bills_2.PLACES
_FONTS["unseen_2"] = unseen_bills_2.FONTS
_LAYOUTS["unseen_2"] = [k for k in unseen_bills_2.LAYOUTS if k not in unseen_bills_2.NARROW]
_BIG.update(unseen_bills_2.BIG)
LAYOUTS.update(unseen_bills_2.LAYOUTS)
# The layouts that fit twice beside each other on a page.
_NARROW = {"dev": ["simple"], "heldout": ["simple"], "unseen_2": unseen_bills_2.NARROW}


def make_bill(rng: random.Random, split: str, count: int, layout: str = "") -> Bill:
    pool = [(s, n) for s, names in _NAMES[split] for n in names]
    chosen = sorted(rng.sample(range(len(pool)), min(count, len(pool))))
    lines = [(*pool[i], rng.choice([1, 1, 1, 2, 3, 5]), _BIG.get(pool[i][1]) or rng.choice(_PRICES)) for i in chosen]
    return Bill(rng.choice(_PLACES[split]), lines, layout or rng.choice(_LAYOUTS[split]), rng.choice(_FONTS[split]), rng.random() < 0.5, rng.random() < 0.6)


def _money(value: int, decimals: bool) -> str:
    text = str(value)
    if len(text) > 3:
        head, tail = text[:-3], text[-3:]
        parts = []
        while head:
            parts.insert(0, head[-2:])
            head = head[:-2]
        text = ",".join([*parts, tail])
    return text + (".00" if decimals else "")


def _cells(bill: Bill, index: int) -> List[str]:
    _, name, qty, rate = bill.lines[index]
    amount, each, serial, day = _money(qty * rate, bill.decimals), _money(rate, bill.decimals), str(index + 1), f"{3 + index % 5:02d}/09/2026"
    if bill.layout in unseen_bills_2.LAYOUTS:
        return unseen_bills_2.cells(bill.layout, index, name, str(qty), each, amount)
    return {
        "serial": [serial, name, str(qty), each, amount], "simple": [name, amount], "dated": [day, name, str(qty), each, amount],
        "coded": [f"SR{1040 + index * 7}", name, each, str(qty), amount], "serial_dated": [serial, day, name, str(qty), each, amount],
    }[bill.layout]


def _row(page, bill: Bill, cells: List[str], y: float, left: float, width: float, size: float, bold: bool = False) -> None:
    font = {"helv": "hebo", "cour": "cobo", "tiro": "tibo"}[bill.font] if bold else bill.font
    for (_, share, right), cell in zip(LAYOUTS[bill.layout], cells):
        x = left + share * width - (pymupdf.get_text_length(cell, fontname=font, fontsize=size) if right else 0)
        page.insert_text((x, y), cell, fontname=font, fontsize=size)


def _head(page, bill: Bill, number: int, pages: int) -> float:
    page.insert_text((40, 45), bill.place[0], fontname="hebo", fontsize=14)
    page.insert_text((40, 60), bill.place[1], fontname=bill.font, fontsize=9)
    page.insert_text((40, 80), "FINAL IN-PATIENT BILL", fontname="hebo", fontsize=11)
    page.insert_text((40, 96), "Patient Name: Testpatient Asha Verne", fontname=bill.font, fontsize=9)
    page.insert_text((330, 96), "Bill No: SYN/2026/0417", fontname=bill.font, fontsize=9)
    page.insert_text((40, 110), "Admission: 03/09/2026", fontname=bill.font, fontsize=9)
    page.insert_text((330, 110), "Discharge: 09/09/2026", fontname=bill.font, fontsize=9)
    page.insert_text((40, A4.height - 30), f"{NOTICE}    Page {number} of {pages}", fontname="helv", fontsize=8)
    return 135


def _draw(bill: Bill, pages: int = 1, columns: int = 1) -> "pymupdf.Document":
    """The bill as a digital PDF. With two columns the second half of the lines stands beside the first."""
    doc = pymupdf.open()
    per_page = math.ceil(len(bill.lines) / pages)
    size, step = (7.5, 15) if columns == 2 else (9.5, 17)
    headings = [h for h, _, _ in LAYOUTS[bill.layout]]
    label_column = unseen_bills_2.NAME_COLUMN.get(bill.layout, 0 if len(headings) == 2 else 1)
    amount_only = lambda label, value: [label if i == label_column else "" for i in range(len(headings) - 1)] + [value]
    running = 0
    for number in range(pages):
        page = doc.new_page(width=A4.width, height=A4.height)
        top = _head(page, bill, number + 1, pages)
        mine = range(number * per_page, min((number + 1) * per_page, len(bill.lines)))
        half = math.ceil(len(mine) / columns)
        width = (A4.width - 80 - (columns - 1) * 24) / columns
        low = top
        for column in range(columns):
            left, y, section = 40 + column * (width + 24), top, None
            _row(page, bill, headings, y, left, width, size, bold=True)
            y += step
            if number and column == 0:
                _row(page, bill, amount_only("Brought forward", _money(running, bill.decimals)), y, left, width, size)
                y += step
            for i in mine[column * half:(column + 1) * half]:
                if bill.lines[i][0] != section:
                    section = bill.lines[i][0]
                    page.insert_text((left, y), section.upper(), fontname="hebo", fontsize=size)
                    y += step
                _row(page, bill, _cells(bill, i), y, left, width, size)
                if bill.ruled:
                    page.draw_line((left, y + step * 0.3), (left + width, y + step * 0.3), width=0.4)
                running += bill.lines[i][2] * bill.lines[i][3]
                y += step
            low = max(low, y)
        label = "Grand Total" if number == pages - 1 else "Carried forward"
        _row(page, bill, amount_only(label, _money(running, bill.decimals)), low + 8, 40, A4.width - 80, size, bold=True)
    return doc


# --- From paper to picture -------------------------------------------------------
def _picture(page, dpi: int) -> Image.Image:
    pix = page.get_pixmap(dpi=dpi, alpha=False)
    return Image.frombytes("RGB", (pix.width, pix.height), pix.samples)


def _speckle(rng: random.Random, image: Image.Image, amount: float) -> Image.Image:
    noise = np.random.default_rng(rng.randint(0, 2**31)).normal(0, amount, (image.height, image.width, 1))
    return Image.fromarray(np.clip(np.asarray(image, dtype=np.float32) + noise, 0, 255).astype(np.uint8))


def _scan(rng: random.Random, image: Image.Image) -> Image.Image:
    turned = image.rotate(rng.uniform(-1.3, 1.3), expand=True, fillcolor=(248, 248, 248), resample=Image.BICUBIC)
    return _speckle(rng, turned.filter(ImageFilter.GaussianBlur(0.5)), 7)


def _stamp(rng: random.Random, image: Image.Image) -> Image.Image:
    """A round rubber stamp and a signature, printed over the lines."""
    w, h = image.size
    ink = Image.new("RGB", image.size, (255, 255, 255))
    draw = ImageDraw.Draw(ink)
    r = int(w * 0.10)
    x, y = int(w * rng.uniform(0.45, 0.62)), int(h * rng.uniform(0.30, 0.42))
    for inset, thick in ((0, 6), (int(r * 0.28), 3)):
        draw.ellipse((x - r + inset, y - r + inset, x + r - inset, y + r - inset), outline=(96, 70, 190), width=thick)
    draw.text((x - r * 0.55, y - 12), "PAID", fill=(96, 70, 190), font_size=int(r * 0.45))
    points = [(int(w * (0.62 + 0.03 * i)), int(h * 0.55 + rng.uniform(-1, 1) * h * 0.02)) for i in range(9)]
    draw.line(points, fill=(40, 60, 160), width=5, joint="curve")
    return ImageChops.multiply(image, ink)


def _photo(rng: random.Random, image: Image.Image, dim: bool = False, curl: bool = False) -> Image.Image:
    """A page on a table, held by hand: perspective, uneven light, and for `curl` a page that does not lie flat."""
    if curl:
        bend = image.height * 0.012
        source = np.asarray(image)
        shift = (bend * np.sin(np.linspace(0, math.pi * 1.4, image.width))).astype(int)
        rows = (np.arange(image.height)[:, None] + shift[None, :]).clip(0, image.height - 1)
        image = Image.fromarray(source[rows, np.arange(image.width)[None, :]])
    margin = int(image.width * 0.07)
    table = Image.new("RGB", (image.width + 2 * margin, image.height + 2 * margin), (92, 70, 52))
    table.paste(image, (margin, margin))
    w, h = table.size

    def j() -> float:
        return rng.uniform(0, margin * (0.9 if dim else 0.6))

    warped = table.transform((w, h), Image.QUAD, (j(), j(), j(), h - j(), w - j(), h - j(), w - j(), j()), resample=Image.BICUBIC)
    across = np.linspace(1.0, 0.45 if dim else 0.72, w)[None, :, None]
    down = np.linspace(0.75 if dim else 1.0, 1.0, h)[:, None, None]
    pixels = np.asarray(warped, dtype=np.float32) * across * down
    if dim:  # the shadow of the hand holding the phone
        yy, xx = np.mgrid[0:h, 0:w]
        shadow = ((xx - w * rng.uniform(0.5, 0.8)) / (w * 0.35)) ** 2 + ((yy - h * 0.55) / (h * 0.25)) ** 2 < 1
        pixels *= np.asarray(Image.fromarray(np.where(shadow, 160, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(w * 0.03)))[:, :, None] / 255
    lit = Image.fromarray(np.clip(pixels, 0, 255).astype(np.uint8))
    return _speckle(rng, lit.filter(ImageFilter.GaussianBlur(1.1 if dim else 0.8)), 9 if dim else 4)


def _jpeg(image: Image.Image, quality: int = 78) -> bytes:
    out = io.BytesIO()
    image.save(out, "JPEG", quality=quality)
    return out.getvalue()


def _picture_pdf(images: List[Image.Image]) -> bytes:
    doc = pymupdf.open()
    for image in images:
        page = doc.new_page(width=A4.width, height=A4.height)
        page.insert_image(page.rect, stream=_jpeg(image))
    return doc.tobytes(deflate=True)


# format -> (lines on the bill, layout or "", how the file is made)
_Maker = Callable[[random.Random, Bill], Tuple[bytes, str]]
FORMATS: Dict[str, Tuple[int, str, _Maker]] = {
    "pdf": (14, "", lambda rng, b: (_draw(b).tobytes(), "bill.pdf")),
    "pdf, several pages": (36, "", lambda rng, b: (_draw(b, pages=3).tobytes(), "bill.pdf")),
    "pdf, two columns": (26, "simple", lambda rng, b: (_draw(b, columns=2).tobytes(), "bill.pdf")),
    "scan": (14, "", lambda rng, b: (_jpeg(_scan(rng, _picture(_draw(b)[0], 150))), "bill.jpg")),
    "scan, small print": (26, "", lambda rng, b: (_jpeg(_scan(rng, _picture(_draw(b)[0], 100))), "bill.jpg")),
    "scan, two columns": (24, "simple", lambda rng, b: (_jpeg(_scan(rng, _picture(_draw(b, columns=2)[0], 170))), "bill.jpg")),
    "scan, stamped": (18, "", lambda rng, b: (_jpeg(_scan(rng, _stamp(rng, _picture(_draw(b)[0], 150)))), "bill.jpg")),
    "scanned pdf, several pages": (30, "", lambda rng, b: (_picture_pdf([_scan(rng, _picture(p, 150)) for p in _draw(b, pages=3)]), "bill.pdf")),
    "photo": (16, "", lambda rng, b: (_jpeg(_photo(rng, _picture(_draw(b)[0], 160))), "bill.jpg")),
    "photo, dim with a shadow": (16, "", lambda rng, b: (_jpeg(_photo(rng, _picture(_draw(b)[0], 160), dim=True), 65), "bill.jpg")),
    "photo, page not flat": (16, "", lambda rng, b: (_jpeg(_photo(rng, _picture(_draw(b)[0], 160), curl=True)), "bill.jpg")),
    "photo, sideways": (16, "", lambda rng, b: (_jpeg(_photo(rng, _picture(_draw(b)[0], 160)).rotate(rng.choice([90, 270]), expand=True)), "bill.jpg")),
}


def make(kind: str, split: str, seed: int) -> Tuple[bytes, str, Bill]:
    """(file, file name, the bill that is printed on it). The same arguments always give the same bill."""
    count, layout, maker = FORMATS[kind]
    rng = random.Random(f"{kind}/{split}/{seed}")
    bill = make_bill(rng, split, count, rng.choice(_NARROW[split]) if layout and len(_NARROW[split]) > 1 else layout and _NARROW[split][0])
    data, name = maker(rng, bill)
    return data, name, bill
