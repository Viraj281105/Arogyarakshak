"""The other input documents, each with ground truth: bills, discharge summaries, prescriptions, pre-authorisation
requests, policy schedules, lab reports, insurer replies, pharmacy receipts, claim forms and income certificates."""

import json
import random
from datetime import date, timedelta
from pathlib import Path
from typing import Any, Dict, List

from . import people
from .letters import make_letter
from .text import fmt_date, indian, ocr_noise

NOTICE = "SYNTHETIC TEST DOCUMENT - NOT REAL - every name and number is invented"
_RATES = json.loads((Path(__file__).resolve().parents[2] / "packages" / "billnyay" / "billnyay" / "data" / "cghs_rates.json").read_text(encoding="utf-8"))["rates"]
RATE_ROWS = [(v["name"], float(v["benchmark_rate"]), v.get("bundled", False), v.get("billing_unit", "")) for v in _RATES.values() if v.get("benchmark_rate")]

CONDITIONS = [  # (ICD-10, name, procedure, days)
    ("K35.8", "Acute appendicitis", "Laparoscopic appendectomy", 3), ("E11.9", "Type 2 diabetes mellitus", "Glycaemic control and observation", 4),
    ("I21.9", "Acute myocardial infarction", "Coronary angiography with stenting", 5), ("J18.9", "Pneumonia", "IV antibiotics and oxygen", 5),
    ("N20.0", "Kidney stone", "Ureteroscopic lithotripsy", 2), ("O80", "Normal delivery", "Normal vaginal delivery", 3),
    ("S72.0", "Fracture of femoral neck", "Hemiarthroplasty", 7), ("K80.2", "Gallstones", "Laparoscopic cholecystectomy", 3),
    ("A91", "Dengue haemorrhagic fever", "Supportive care with platelet monitoring", 6), ("M17.1", "Osteoarthritis of knee", "Total knee replacement", 6),
    ("H25.9", "Senile cataract", "Phacoemulsification with IOL", 1), ("I10", "Essential hypertension", "Observation and medication titration", 2),
]
MEDS = [("Paracetamol", "650 mg", "tablet"), ("Amoxicillin", "500 mg", "capsule"), ("Metformin", "500 mg", "tablet"), ("Atorvastatin", "10 mg", "tablet"),
        ("Pantoprazole", "40 mg", "tablet"), ("Amlodipine", "5 mg", "tablet"), ("Cetirizine", "10 mg", "tablet"), ("Azithromycin", "500 mg", "tablet"),
        ("Ibuprofen", "400 mg", "tablet"), ("Losartan", "50 mg", "tablet"), ("Ondansetron", "4 mg", "tablet"), ("Aspirin", "75 mg", "tablet"),
        ("Insulin glargine", "100 IU/ml", "injection"), ("Salbutamol", "100 mcg", "inhaler"), ("Clopidogrel", "75 mg", "tablet")]
SHORTHAND = [("1-0-1", "twice a day"), ("1-1-1", "three times a day"), ("0-0-1", "at night"), ("1-0-0", "in the morning"), ("BD", "twice a day"), ("TDS", "three times a day"), ("OD", "once a day"), ("HS", "at bedtime"), ("SOS", "when needed")]
LAB_TESTS = [("Haemoglobin", "g/dL", 12.0, 16.0), ("WBC count", "/uL", 4000, 11000), ("Platelet count", "/uL", 150000, 410000), ("Fasting glucose", "mg/dL", 70, 100),
             ("HbA1c", "%", 4.0, 5.6), ("Serum creatinine", "mg/dL", 0.6, 1.3), ("Total cholesterol", "mg/dL", 125, 200), ("SGPT (ALT)", "U/L", 7, 56)]
EXCLUSIONS = ["Cosmetic or plastic surgery", "Dental treatment unless after accident", "Obesity and bariatric surgery", "Infertility treatment", "Hearing aids and spectacles"]


def _hdr(kind: str, hosp: Dict[str, str]) -> str:
    return f"{NOTICE}\n\n{hosp['name']}\n{hosp['address']}   Reg: {hosp['reg']}\n{kind}\n" + "=" * 52


def make_bill(rng: random.Random, p: Dict[str, Any], hosp: Dict[str, str], stay_days: int = 0, overcharge: float = 0.0) -> Dict[str, Any]:
    """Itemised hospital bill. `overcharge` in [0,1] is the share of lines priced above the CGHS benchmark."""
    stay = stay_days or rng.randint(1, 7)
    lines: List[Dict[str, Any]] = []
    for name, rate, bundled, unit in rng.sample(RATE_ROWS, k=min(len(RATE_ROWS), rng.randint(5, 14))):
        over = rng.random() < overcharge
        unit_price = round(rate * (rng.uniform(1.3, 3.2) if over else rng.uniform(0.7, 1.0)), 2)
        qty = stay if "day" in unit else rng.randint(1, 3)
        lines.append({"description": name, "qty": qty, "unit_price": unit_price, "amount": round(unit_price * qty, 2), "benchmark": rate, "over_benchmark": over, "bundled": bundled})
    for extra, amt in rng.sample([("PPE Kit", 900), ("Registration Charges", 500), ("Service Charge", 1500), ("Surgical Gloves", 420), ("Attendant Charges", 800)], k=rng.randint(0, 3)):
        lines.append({"description": extra, "qty": 1, "unit_price": amt, "amount": amt, "benchmark": 0, "over_benchmark": False, "bundled": True})
    total = round(sum(l["amount"] for l in lines), 2)
    admit = date(2026, 1, 1) + timedelta(days=rng.randint(0, 330))
    rows = "\n".join(f"{l['description']:<42}{l['qty']:>3} x {indian(l['unit_price'], True):>12} = {indian(l['amount'], True):>13}" for l in lines)
    text = (f"{_hdr('FINAL ITEMISED BILL', hosp)}\nPatient: {p['name_en']}   Age/Sex: {p['age']}/{p['sex']}\nAdmitted: {admit:%d-%m-%Y}   Discharged: {admit + timedelta(days=stay):%d-%m-%Y}\n"
            f"{'Description':<42}{'Qty':>3}   {'Rate':>12}   {'Amount':>13}\n{'-' * 76}\n{rows}\n{'-' * 76}\nTOTAL PAYABLE: Rs. {indian(total, True)}")
    return {"text": text, "truth": {"lines": lines, "total": total, "stay_days": stay, "over_benchmark_lines": sum(l["over_benchmark"] for l in lines)}}


def make_discharge(rng: random.Random, p: Dict[str, Any], hosp: Dict[str, str], condition=None) -> Dict[str, Any]:
    icd, dx, proc, days = condition or rng.choice(CONDITIONS)
    admit = date(2026, 1, 1) + timedelta(days=rng.randint(0, 330))
    meds = rng.sample(MEDS, k=rng.randint(2, 5))
    ped = rng.random() < 0.35
    text = (f"{_hdr('DISCHARGE SUMMARY', hosp)}\nPatient: {p['name_en']}   Age/Sex: {p['age']}/{p['sex']}\nDate of admission: {admit:%d/%m/%Y}   Date of discharge: {admit + timedelta(days=days):%d/%m/%Y}\n"
            f"Diagnosis: {dx} (ICD-10 {icd})\nProcedure: {proc}\nHistory: " + ("Known case of hypertension and diabetes for several years. " if ped else "No significant past history. ") +
            f"\nCondition at discharge: stable.\nMedicines on discharge:\n" + "\n".join(f"  {i + 1}. {m[0]} {m[1]} {m[2]} {rng.choice(SHORTHAND)[0]} x {rng.choice([3, 5, 7])} days" for i, m in enumerate(meds)) + f"\nTreating doctor: {people.doctor(rng)}")
    return {"text": text, "truth": {"icd10": icd, "diagnosis": dx, "procedure": proc, "stay_days": days, "pre_existing_mentioned": ped, "medicines": [m[0] for m in meds]}}


def make_prescription(rng: random.Random, p: Dict[str, Any], hosp: Dict[str, str]) -> Dict[str, Any]:
    meds = rng.sample(MEDS, k=rng.randint(2, 6))
    rows, truth = [], []
    for i, m in enumerate(meds):
        code, plain = rng.choice(SHORTHAND)
        days = rng.choice([3, 5, 7, 10, 30])
        rows.append(f"{i + 1}. Tab. {m[0]} {m[1]}  {code}  x {days} days" if m[2] == "tablet" else f"{i + 1}. {m[2].capitalize()} {m[0]} {m[1]}  {code}  x {days} days")
        truth.append({"name": m[0], "strength": m[1], "form": m[2], "frequency_code": code, "frequency_plain": plain, "days": days})
    text = f"{NOTICE}\n\n{people.doctor(rng)}\n{hosp['name']}\nRx    Patient: {p['name_en']}  Age: {p['age']}  Date: {date(2026, 1, 1) + timedelta(days=rng.randint(0, 340)):%d/%m/%Y}\n\n" + "\n".join(rows) + "\n\nReview after 1 week.   Sign: ______"
    return {"text": text, "truth": {"medicines": truth}}


def make_preauth(rng: random.Random, p: Dict[str, Any], hosp: Dict[str, str], ins: Dict[str, str]) -> Dict[str, Any]:
    icd, dx, proc, days = rng.choice(CONDITIONS)
    est = rng.choice([45, 62, 88, 120, 175, 240]) * 1000
    room = rng.choice(["General ward", "Semi-private", "Private", "Deluxe"])
    pol = f"{ins['code']}-{rng.choice(['HLT', 'FAM'])}-{rng.randint(2023, 2026)}-{rng.randint(100000, 999999)}"
    text = (f"{_hdr('CASHLESS PRE-AUTHORISATION REQUEST', hosp)}\nInsurer: {ins['en']}\nPolicy no: {pol}\nPatient: {p['name_en']}  Age/Sex: {p['age']}/{p['sex']}\n"
            f"Diagnosis: {dx} (ICD-10 {icd})\nProposed treatment: {proc}\nExpected stay: {days} days   Room: {room}\nEstimated cost: Rs. {indian(est)}\nPlanned admission: {date(2026, 1, 1) + timedelta(days=rng.randint(0, 330)):%d/%m/%Y}")
    return {"text": text, "truth": {"icd10": icd, "diagnosis": dx, "procedure": proc, "estimate": est, "room": room, "policy_number": pol, "stay_days": days}}


def make_policy(rng: random.Random, p: Dict[str, Any], ins: Dict[str, str]) -> Dict[str, Any]:
    si = rng.choice([3, 5, 10, 15, 25]) * 100000
    room_pct = rng.choice([1, 1, 2, "no cap"])
    wait = rng.choice([24, 36, 48])
    start = date(2020, 1, 1) + timedelta(days=rng.randint(0, 2300))
    pol = f"{ins['code']}-IND-{start.year}-{rng.randint(100000, 999999)}"
    text = (f"{NOTICE}\n\n{ins['en']}\nPOLICY SCHEDULE\nPolicy no: {pol}   Insured: {p['name_en']}   Age: {p['age']}\nPeriod: {start:%d/%m/%Y} to {start + timedelta(days=364):%d/%m/%Y}\n"
            f"Sum insured: Rs. {indian(si)}\nRoom rent limit: {room_pct if room_pct == 'no cap' else str(room_pct) + '% of sum insured per day'}\nPre-existing disease waiting period: {wait} months\nCo-payment: {rng.choice(['None', '10%', '20%'])}\n"
            "Exclusions:\n" + "\n".join(f"  - {e}" for e in rng.sample(EXCLUSIONS, k=3)) + f"\nGrievance officer: grievance@{ins['code'].lower()}.example.test")
    return {"text": text, "truth": {"policy_number": pol, "sum_insured": si, "room_rent_limit": room_pct, "ped_waiting_months": wait, "period_start": start.isoformat()}}


def make_lab(rng: random.Random, p: Dict[str, Any], hosp: Dict[str, str]) -> Dict[str, Any]:
    rows, truth = [], []
    for name, unit, lo, hi in rng.sample(LAB_TESTS, k=rng.randint(4, 8)):
        val = round(rng.uniform(lo * 0.7, hi * 1.3), 1)
        flag = "L" if val < lo else "H" if val > hi else ""
        rows.append(f"{name:<22}{val:>10} {unit:<8} ({lo}-{hi}) {flag}")
        truth.append({"test": name, "value": val, "unit": unit, "flag": flag})
    text = f"{_hdr('LABORATORY REPORT', hosp)}\nPatient: {p['name_en']}  Age/Sex: {p['age']}/{p['sex']}  Collected: {date(2026, 1, 1) + timedelta(days=rng.randint(0, 340)):%d/%m/%Y}\n\n" + "\n".join(rows)
    return {"text": text, "truth": {"results": truth}}


def make_insurer_reply(rng: random.Random, language: str, p: Dict[str, Any], ins: Dict[str, str]) -> Dict[str, Any]:
    kind = rng.choice(["REJECTED_AGAIN", "NEW_REASON", "PART_PAID"])
    lt = make_letter(rng, language, p, ins, variant={"part_pay": kind == "PART_PAID"})
    lt["truth"]["reply_kind"] = kind
    return lt


def make_pharmacy(rng: random.Random, p: Dict[str, Any]) -> Dict[str, Any]:
    items, truth, total = [], [], 0.0
    for m in rng.sample(MEDS, k=rng.randint(2, 7)):
        qty, price = rng.choice([10, 15, 30]), round(rng.uniform(1.5, 60), 2)
        amt = round(qty * price, 2)
        total += amt
        items.append(f"{m[0]} {m[1]:<10} {qty:>3} x {price:>7.2f} = {amt:>9.2f}")
        truth.append({"name": m[0], "strength": m[1], "qty": qty, "price_per_unit": price, "amount": amt})
    text = f"{NOTICE}\n\nSample Chemist & Druggist (Fictional)   GSTIN: SYNTHETIC\nCash memo   Patient: {p['name_en']}   Date: {date(2026, 1, 1) + timedelta(days=rng.randint(0, 340)):%d/%m/%Y}\n" + "\n".join(items) + f"\nTOTAL: Rs. {total:.2f}"
    return {"text": text, "truth": {"items": truth, "total": round(total, 2)}}


def make_claim_form(rng: random.Random, p: Dict[str, Any], ins: Dict[str, str]) -> Dict[str, Any]:
    pol = f"{ins['code']}-HLT-{rng.randint(2022, 2026)}-{rng.randint(100000, 999999)}"
    amt = rng.choice([40, 65, 90, 130, 210]) * 1000
    text = (f"{NOTICE}\n\n{ins['en']} - CLAIM FORM (Part A)\n1. Policy number: {pol}\n2. Name of insured: {p['name_en']}\n3. Age: {p['age']}   Sex: {p['sex']}\n4. Contact: {p['city']}, {p['state']}\n"
            f"5. Date of admission: {date(2026, 1, 1) + timedelta(days=rng.randint(0, 330)):%d/%m/%Y}\n6. Amount claimed: Rs. {indian(amt)}\n7. Bank details: ____ (not collected in this synthetic form)")
    return {"text": text, "truth": {"policy_number": pol, "claimed_amount": amt}}


def make_income_certificate(rng: random.Random, p: Dict[str, Any], language: str) -> Dict[str, Any]:
    income = rng.choice([48000, 90000, 120000, 180000, 250000, 480000, 900000])
    cat = rng.choice(["General", "OBC", "SC", "ST", "EWS"])
    text = f"{NOTICE}\n\nIncome Certificate (Tahsildar office, Fictional)\nThis is to certify that {p['name_en']}, resident of {p['city']}, {p['state']}, has an annual family income of Rs. {indian(income)}.\nCategory: {cat}\nIssued: {date(2026, 1, 1) + timedelta(days=rng.randint(0, 340)):%d/%m/%Y}"
    return {"text": text, "truth": {"annual_income": income, "category": cat, "state": p["state"]}}


KINDS = ["rejection_letter", "insurer_reply", "hospital_bill", "discharge_summary", "prescription", "preauth_request", "policy_schedule", "lab_report", "pharmacy_receipt", "claim_form", "income_certificate"]
