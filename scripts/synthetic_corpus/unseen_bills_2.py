"""Invented hospital and pharmacy bills for one measurement of the bill reader. Nothing here is real.

Used once, on 2026-12-26 (docs/evaluation/bill-reading.md). It was written by an agent that did not see the reader, its
tests or its documentation, only the maker of the bills (bill_formats.py), and stayed closed until the measurement was made.
"""

import zlib
from typing import Dict, List, Tuple

NAMES: List[Tuple[str, List[str]]] = [
    ("Accommodation", ["Twin Sharing Room Rent", "NICU Incubator Bed", "Isolation Room Charges", "MICU Stay per Day", "Attendant Bed Charges",
                       "Biomedical Waste Charges", "MRD File Charges"]),
    ("Professional Fees", ["Gastroenterologist Visit", "Paediatrician Round", "Intensivist Fee", "OBG Consultation", "ENT Surgeon Opinion"]),
    ("Pathology", ["ABG Analysis", "CBC with ESR", "KFT Extended Panel", "25 OH Vitamin D", "FT3 FT4 Ultrasensitive", "Dengue NS1 Antigen", "CA 125",
                   "24 Hr Urine Protein", "Widal Slide Test", "Procalcitonin", "RA Factor Quantitative"]),
    ("Imaging Services", ["HRCT Thorax", "NCCT Head", "USG Pelvis", "MRCP with Contrast", "X Ray LS Spine AP", "3D CT Facial Bones", "PET CT Whole Body"]),
    ("Procedures", ["PTCA Single Vessel", "LSCS Delivery", "TURP Procedure", "ERCP with Stenting", "Haemodialysis Session", "Central Line Insertion",
                    "Blood Transfusion 1 Unit"]),
    ("Drugs", ["5% Dextrose 500ml", "DNS 1000ml", "Inj Piperacillin 4.5gm", "Tab Aspirin 75mg", "Inj Furosemide 20mg/2ml", "Cap Omeprazole 20mg",
               "Tab Azithromycin 500mg", "0.9% Saline 100ml", "Inj Enoxaparin 60mg", "Syp Paracetamol 125mg/5ml"]),
    ("Consumables", ["3 Way Stopcock", "N95 Face Mask", "Ryles Tube 14Fr", "Disposable Needle 23G", "BT Set", "2-0 Prolene Suture", "6 inch Plaster Roll",
                     "ECG Electrodes", "Oxygen Nasal Prongs"]),
]
PLACES: List[Tuple[str, str]] = [
    ("Banyan Tree Multispeciality Hospital (Fictional)", "Survey No 0, Specimen Road, Kolhapur 416003"),
    ("Blue Kingfisher Hospital & Pharmacy (Fictional)", "44 Placeholder Street, Indore - 452001"),
    ("Tamarind Lane Health Centre (Fictional)", "Opp. Mock Bus Stand, Hubballi 580020"),
]
FONTS: List[str] = ["tiro", "helv", "cour"]
BIG: Dict[str, int] = {
    "PTCA Single Vessel": 165000, "LSCS Delivery": 62000, "TURP Procedure": 54000, "ERCP with Stenting": 38500, "PET CT Whole Body": 18500,
    "MRCP with Contrast": 9200, "MICU Stay per Day": 11500, "NICU Incubator Bed": 8400,
}
# layout -> [(heading, share of the width where the column starts or, for figures, ends, right aligned)]
LAYOUTS: Dict[str, List[Tuple[str, float, bool]]] = {
    "u2_gst": [("S.No", 0.0, False), ("Description of Services", 0.07, False), ("HSN/SAC", 0.42, False), ("Qty", 0.60, True), ("Rate", 0.78, True),
               ("Amount", 1.0, True)],
    "u2_department": [("Service Code", 0.0, False), ("Service Description", 0.17, False), ("Units", 0.60, True), ("Unit Price", 0.78, True),
                      ("Amount (INR)", 1.0, True)],
    "u2_tariff": [("Sr", 0.0, False), ("Tariff Code", 0.06, False), ("Particulars", 0.21, False), ("Rate", 0.72, True), ("Qty", 0.80, True),
                  ("Amount", 1.0, True)],
    "u2_item_id": [("Date", 0.0, False), ("Item ID", 0.14, False), ("Item Name", 0.25, False), ("Qty", 0.64, True), ("Rate", 0.80, True),
                   ("Net Amount", 1.0, True)],
    "u2_discount": [("Particulars", 0.0, False), ("Rate", 0.52, True), ("Qty", 0.60, True), ("Disc", 0.73, True), ("Net Payable", 1.0, True)],
    "u2_date_after": [("Sl No", 0.0, False), ("Details of Charges", 0.08, False), ("Date", 0.44, False), ("Qty", 0.63, True), ("Unit Rate", 0.80, True),
                      ("Amount Rs.", 1.0, True)],
    "u2_narrow_code": [("Code", 0.0, False), ("Item Name", 0.13, False), ("Amount", 1.0, True)],
    "u2_narrow_qty": [("Description", 0.0, False), ("Qty", 0.66, True), ("Amount", 1.0, True)],
}
NAME_COLUMN: Dict[str, int] = {
    "u2_gst": 1, "u2_department": 1, "u2_tariff": 2, "u2_item_id": 2, "u2_discount": 0, "u2_date_after": 1, "u2_narrow_code": 1, "u2_narrow_qty": 0,
}
NARROW: List[str] = ["u2_narrow_code", "u2_narrow_qty"]

_SECTION = {name: section for section, names in NAMES for name in names}
_DEPARTMENT = {"Accommodation": "WRD", "Professional Fees": "DOC", "Pathology": "LAB", "Imaging Services": "RAD", "Procedures": "PRC", "Drugs": "PHA",
               "Consumables": "CSM"}
_SHORT = {"Accommodation": "W", "Professional Fees": "D", "Pathology": "L", "Imaging Services": "R", "Procedures": "T", "Drugs": "M", "Consumables": "C"}
_GOODS = {"Drugs": ["30049099", "30042019", "30045039"], "Consumables": ["90183990", "90189099", "30051090"]}


def _number(name: str, low: int, high: int) -> int:
    """A number that is always the same for a name, from low up to but not including high."""
    return low + zlib.crc32(name.encode()) % (high - low)


def _gst_code(name: str) -> str:
    """Goods carry an eight digit HSN code, services a six digit SAC code."""
    section = _SECTION[name]
    if section in _GOODS:
        return _GOODS[section][_number(name, 0, 3)]
    return {"Accommodation": "999311", "Professional Fees": "999312", "Procedures": "999311"}.get(section, "999316")


def cells(layout: str, index: int, name: str, qty: str, rate: str, amount: str) -> List[str]:
    serial, day, section = str(index + 1), 3 + index // 6, _SECTION[name]
    if layout == "u2_gst":
        return [serial, name, _gst_code(name), qty, rate, amount]
    if layout == "u2_department":
        return [f"{_DEPARTMENT[section]}{_number(name, 1, 1000):04d}", name, qty, rate, amount]
    if layout == "u2_tariff":
        return [serial, str(_number(name, 10100, 69900)), name, rate, qty, amount]
    if layout == "u2_item_id":
        return [f"{day:02d}-09-2026", f"{_DEPARTMENT[section][:2]}/{_number(name, 1000, 9999)}", name, qty, rate, amount]
    if layout == "u2_discount":
        return [name, rate, qty, "0.00" if "." in rate else "0", amount]
    if layout == "u2_date_after":
        return [serial, name, f"{day:02d}/09/26", qty, rate, amount]
    if layout == "u2_narrow_code":
        return [f"{_SHORT[section]}-{_number(name, 100, 1000)}", name, amount]
    if layout == "u2_narrow_qty":
        return [name, qty, amount]
    raise KeyError(layout)
