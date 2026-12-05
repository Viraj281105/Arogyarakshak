#!/usr/bin/env python3
"""Realistic SYNTHETIC patient documents with ground truth, for end-to-end testing.

Every hospital, insurer, person, registration and number is invented, and every page says so.
Each document is written in three variants so the same content can be compared:

    pdf    digital PDF with a text layer, laid out as a real table
    scan   greyscale flatbed scan (slight skew, noise, JPEG)
    photo  phone photograph (perspective, uneven light, blur, colour cast)

Bills also get `plain`: the same charges as one "description amount" text line each, the
control that separates layout failures from audit failures.

    python scripts/synthetic_docs.py            # writes tests/e2e/fixtures/generated/

Output is deterministic for a given --seed. Needs reportlab, PyMuPDF and Pillow (dev only).
"""

import argparse
import json
import random
from datetime import date, timedelta
from pathlib import Path

import pymupdf
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ROOT = Path(__file__).resolve().parents[1]
NOTICE = "SYNTHETIC TEST DOCUMENT - NOT REAL - every name and number is invented"
STYLES = getSampleStyleSheet()

HOSPITALS = [
    ("Meadowbrook Multispeciality Hospital (Fictional)", "Plot 12, Sample Nagar, Pune 411000"),
    ("Blue Lantern Institute of Medical Sciences (Fictional)", "44 Placeholder Road, Nashik 422000"),
    ("Neem Grove Heart and General Hospital (Fictional)", "7 Example Marg, Nagpur 440000"),
]
INSURERS = ["Kite Shield Health Insurance (Fictional)", "Banyan Mutual Health Cover (Fictional)"]
PEOPLE = [
    ("Testpatient Asha Verne", 46, "F"),
    ("Testpatient Rohan Quill", 61, "M"),
    ("Testpatient Meera Nolan", 33, "F"),
    ("Testpatient Imran Sloane", 54, "M"),
]

# (description, quantity, unit rate, benchmark per unit or None, kind)
# benchmark: the CGHS figure in packages/billnyay/billnyay/data/cghs_rates.json for that line.
BILLS = {
    "appendix": ("K35.8", "Acute appendicitis", [
        ("Private Ward Room Rent (per day)", 3, 6500, 4500, "over"),
        ("Super Speciality Consultation", 4, 1800, 700, "over"),
        ("Ultrasound Whole Abdomen", 1, 2200, 800, "over"),
        ("Complete Blood Count", 2, 650, 300, "over"),
        ("X Ray Chest", 1, 700, 230, "over"),
        ("Laparoscopic Appendectomy", 1, 68000, 33000, "over"),
        ("Nursing Charges", 3, 1500, 0, "bundled"),
        ("PPE Kit", 6, 900, 0, "bundled"),
        ("Medical Records Processing Fee", 1, 750, None, "unbenchmarked"),
    ]),
    "stroke": ("I63.9", "Cerebral infarction", [
        ("ICU Day Charges", 2, 14500, 5400, "over"),
        ("General Ward (per day)", 4, 1500, 1500, "fair"),
        ("MRI Brain Without Contrast", 1, 12500, 2750, "over"),
        ("CT Scan Brain Without Contrast", 1, 4800, 1035, "over"),
        ("Inpatient Consultation", 6, 350, 350, "fair"),
        ("Infusion Pump", 6, 450, 0, "bundled"),
        ("Physiotherapy Session", 4, 800, None, "unbenchmarked"),
    ]),
    "dialysis": ("N18.5", "Chronic kidney disease, stage 5", [
        ("Haemodialysis Sero Negative", 3, 4200, 2500, "over"),
        ("Semi Private Ward (per day)", 2, 3000, 3000, "fair"),
        ("Complete Haemogram", 3, 300, 300, "fair"),
        ("Syringe Pump", 2, 600, 0, "bundled"),
    ]),
    "cataract": ("H25.9", "Senile cataract, right eye", [
        ("Phaco with Foldable IOL", 1, 41000, 17000, "over"),
        ("OPD Consultation", 2, 350, 350, "fair"),
        ("Registration Charges", 1, 500, None, "unbenchmarked"),
    ]),
}

# (brand as written, dose line, quantity, total billed, ceiling per tablet or None)
PRESCRIPTIONS = {
    "appendix": [("Tab Dolo 650", "1-0-1 x 5 days", 10, 48.00, 2.05),
                 ("Tab Amoxyclav 625", "1-0-1 x 5 days", 10, 262.00, 18.74)],
    "stroke": [("Tab Metformin 500", "1-0-1 x 15 days", 30, 62.00, 2.07),
               ("Tab Azithromycin 500", "1-0-0 x 3 days", 3, 150.00, 24.14)],
}


def money(value):
    return f"{value:,.2f}"


def _table(rows, widths, bold_last=False):
    style = [
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8e8e8")),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]
    if bold_last:
        style.append(("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"))
    return Table(rows, colWidths=widths, style=TableStyle(style), repeatRows=1)


def _footer(canvas, _doc):
    canvas.saveState()
    canvas.setFont("Helvetica-Bold", 8)
    canvas.setFillColor(colors.HexColor("#aa0000"))
    canvas.drawCentredString(A4[0] / 2, 24, NOTICE)
    canvas.restoreState()


def _build(path, flow):
    doc = SimpleDocTemplate(str(path), pagesize=A4, topMargin=36, bottomMargin=48, invariant=1)
    doc.build(flow, onFirstPage=_footer, onLaterPages=_footer)


def _head(title, org, address):
    return [Paragraph(org, STYLES["Title"]), Paragraph(address, STYLES["Normal"]),
            Spacer(1, 8), Paragraph(title, STYLES["Heading2"])]


def _meta(pairs):
    return _table([["Field", "Detail"]] + [[k, v] for k, v in pairs], [150, 350])


def _para(text):
    return Paragraph(text, STYLES["Normal"])


def make_case(rng, index, key, out):
    code, diagnosis, items = BILLS[key]
    name, age, sex = PEOPLE[index % len(PEOPLE)]
    hospital, address = HOSPITALS[index % len(HOSPITALS)]
    insurer = INSURERS[index % len(INSURERS)]
    admitted = date(2026, 9, 1) + timedelta(days=rng.randrange(0, 60))
    discharged = admitted + timedelta(days=rng.randrange(1, 7))
    number = f"SYN-{rng.randrange(10000, 99999)}"
    meta = [("Patient Name", name), ("Age / Sex", f"{age} / {sex}"), ("UHID", f"UH-{number}"),
            ("Admission Date", admitted.strftime("%d/%m/%Y")),
            ("Discharge Date", discharged.strftime("%d/%m/%Y")), ("Diagnosis", f"{code} {diagnosis}")]
    docs = []
    total = sum(q * r for _, q, r, _, _ in items)

    rows = [["S.No", "Particulars", "Qty", "Rate (Rs)", "Amount (Rs)"]]
    rows += [[str(i), d, str(q), money(r), money(q * r)] for i, (d, q, r, _, _) in enumerate(items, 1)]
    rows.append(["", "Grand Total", "", "", money(total)])
    docs.append(("bill", _head("FINAL IN-PATIENT BILL", hospital, address) + [
        _meta([("Bill No", f"{number}-B")] + meta), Spacer(1, 10),
        _table(rows, [34, 250, 34, 90, 92], bold_last=True), Spacer(1, 10),
        _para("Payment mode: pending insurance settlement. Authorised signatory: ______")],
        {"total": total, "items": [
            {"name": d, "qty": q, "rate": r, "amount": q * r, "benchmark": b, "kind": k}
            for d, q, r, b, k in items]}))

    docs.append(("discharge", _head("DISCHARGE SUMMARY", hospital, address) + [
        _meta(meta), Spacer(1, 10),
        _para("<b>Presenting complaint:</b> admitted through emergency for evaluation."),
        _para(f"<b>Final diagnosis:</b> {diagnosis} (ICD-10 {code})."),
        _para("<b>Course in hospital:</b> managed per treating team; recovery uneventful."),
        _para("<b>Condition at discharge:</b> haemodynamically stable. Review after 7 days.")],
        {"diagnosis_code": code}))

    docs.append(("denial", _head("CLAIM REPUDIATION LETTER", insurer, "Claims Department (Fictional)") + [
        _meta([("Claim No", f"{number}-C"), ("Policy No", f"POL-{number}"), ("Patient Name", name),
               ("Hospital", hospital), ("Claimed Amount (Rs)", money(total))]), Spacer(1, 10),
        _para("Dear Policyholder,"), Spacer(1, 6),
        _para("Your claim is repudiated under the pre-existing disease exclusion clause, on the ground "
              "that hypertension was not disclosed in the proposal form."),
        Spacer(1, 6),
        _para("You may represent to our Grievance Redressal Officer within 15 days of this letter.")],
        {"reason": "pre-existing disease", "claim_no": f"{number}-C"}))

    if key in PRESCRIPTIONS:
        rx = PRESCRIPTIONS[key]
        rows = [["Medicine", "Dosage", "Qty", "Amount (Rs)"]]
        rows += [[m, d, str(q), money(a)] for m, d, q, a, _ in rx]
        docs.append(("prescription", _head("PRESCRIPTION AND PHARMACY SLIP", hospital, address) + [
            _meta([("Patient Name", name), ("Prescriber", "Dr. Testdoctor Rao (Fictional)"),
                   ("Date", discharged.strftime("%d/%m/%Y"))]), Spacer(1, 10),
            _table(rows, [190, 150, 50, 110])],
            {"medicines": [{"brand": m, "qty": q, "amount": a, "ceiling": c,
                            "per_unit": round(a / q, 2)} for m, _, q, a, c in rx]}))

    entries = []
    for kind, flow, truth in docs:
        pdf = out / f"{key}_{kind}.pdf"
        _build(pdf, flow)
        page = render(pdf)
        scan, photo = out / f"{key}_{kind}_scan.jpg", out / f"{key}_{kind}_photo.jpg"
        as_scan(rng, page).save(scan, quality=70)
        as_photo(rng, page).save(photo, quality=82)
        variants = {"pdf": pdf.name, "scan": scan.name, "photo": photo.name}
        if kind == "bill":
            plain = out / f"{key}_{kind}_plain.txt"
            plain.write_text(plain_bill(hospital, diagnosis, code, items, total), encoding="utf-8", newline="\n")
            variants["plain"] = plain.name
        entries.append({"case": key, "kind": kind, "patient": name, "truth": truth, "variants": variants})
    return entries


def plain_bill(hospital, diagnosis, code, items, total):
    lines = [hospital, "FINAL IN-PATIENT BILL", f"Diagnosis: {code} {diagnosis}"]
    for name, qty, rate, _, _ in items:
        unit = "days" if "per day" in name.lower() or "ICU" in name or "Nursing" in name else (
            "visits" if "Consultation" in name else "sessions" if "Haemodialysis" in name else None)
        count = f" {qty} {unit}" if unit else ""
        lines.append(f"{name.replace(' (per day)', '')}{count} {qty * rate}")
    return "\n".join(lines + [f"Total: {total}", NOTICE]) + "\n"


def render(pdf, dpi=170):
    with pymupdf.open(pdf) as doc:
        pix = doc[0].get_pixmap(dpi=dpi, alpha=False)
    return Image.frombytes("RGB", (pix.width, pix.height), pix.samples)


def _noise(rng, size, amplitude):
    small = Image.frombytes("L", (size[0] // 2, size[1] // 2), rng.randbytes((size[0] // 2) * (size[1] // 2)))
    return small.resize(size).point(lambda v: 255 - (v * amplitude // 255))


def as_scan(rng, page):
    grey = page.convert("L").rotate(rng.uniform(-1.2, 1.2), expand=True, fillcolor=245,
                                    resample=Image.BICUBIC)
    return ImageChops.multiply(grey, _noise(rng, grey.size, 38)).filter(ImageFilter.GaussianBlur(0.4))


def as_photo(rng, page):
    w, h = page.size
    margin = int(w * 0.07)
    table = Image.new("RGB", (w + 2 * margin, h + 2 * margin), (92, 70, 52))
    table.paste(page, (margin, margin))
    W, H = table.size
    j = lambda: rng.uniform(0, margin * 0.6)
    # Source quadrilateral for each output corner (UL, LL, LR, UR): a hand-held perspective.
    quad = (j(), j(), j(), H - j(), W - j(), H - j(), W - j(), j())
    warped = table.transform((W, H), Image.QUAD, quad, resample=Image.BICUBIC)
    light = Image.new("L", (W, H), 255)
    draw = ImageDraw.Draw(light)
    for x in range(W):
        draw.line([(x, 0), (x, H)], fill=255 - int(70 * x / W))
    lit = ImageChops.multiply(warped, Image.merge("RGB", (light, light, light.point(lambda v: v * 95 // 100))))
    return lit.filter(ImageFilter.GaussianBlur(0.8))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=ROOT / "tests" / "e2e" / "fixtures" / "generated")
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    rng = random.Random(args.seed)
    entries = []
    for index, key in enumerate(BILLS):
        entries += make_case(rng, index, key, args.out)
    manifest = {"seed": args.seed, "notice": NOTICE, "documents": entries}
    (args.out / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"{len(entries)} documents x 3 variants in {args.out}")


if __name__ == "__main__":
    main()
