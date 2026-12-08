"""Collect the deck's images into assets/.

Run from docs/academic: python presentations/college-format-source/prepare.py
Reads only; the source presentation is never saved.
"""
from pathlib import Path

import pymupdf
from PIL import Image
from pptx import Presentation

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"
ACADEMIC = HERE.parents[1]
ASSETS.mkdir(exist_ok=True)

# College logo, taken from the college template itself.
tpl = pymupdf.open(ACADEMIC / "PPT_Term_I.pdf")
pymupdf.Pixmap(tpl, tpl[0].get_images(full=True)[0][0]).save(ASSETS / "college_logo.png")

main = Presentation(ACADEMIC / "presentations" / "ArogyaRakshak_BE_Exam_Presentation.pptx")
logo = next(s.image for s in main.slides[0].shapes if s.shape_type == 13)
(ASSETS / "app_logo.png").write_bytes(logo.blob)

# Interface mockups with sample data, as used in the preliminary report. (name, rows cut from the top, rows kept)
for name, top, keep in [("landing", 0, 926), ("dashboard", 0, 971), ("case", 0, 971),
                        ("scheme", 0, 971), ("daavi", 0, 971), ("bima", 0, 971), ("reports", 40, 660), ("marathi", 0, 926),
                        ("bill", 0, 780), ("lines", 0, 520), ("dawa", 0, 971)]:
    im = Image.open(ACADEMIC / "exam" / "report-source" / "mockups" / f"s_{name}.png").convert("RGB")
    im.crop((0, top, im.width, min(im.height, top + keep))).save(ASSETS / f"screen_{name}.png")

print(sorted(p.name for p in ASSETS.iterdir()))
