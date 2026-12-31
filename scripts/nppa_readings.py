"""What a person decided while reading NPPA's orders, kept apart from the script that reads them (import_nppa_prices.py).

Nothing here is a price, except HAND_READ: one row of an order that is a scan, read from the picture of its page.
For the yearly reload see docs/operations/nppa-yearly-reload.md.
"""

READ_ON = "2026-12-29"
FOLDER = "2026-12-29/nppa"  # under data/official_downloads, as sha256.txt names it
SOURCE = "National Pharmaceutical Pricing Authority (NPPA), Government of India: price orders in the Gazette of India"


def order(so, rows, columns, *, date, effective_from, nlem=None, kind="ceilings", price_column=5, replaces_column=None, first_page=1):
    return {"so": so, "number": f"S.O. {so}(E)", "date": date, "effective_from": effective_from, "nlem": nlem, "kind": kind, "file": f"so-{so}.pdf",
            "rows": rows, "columns": columns, "price_column": price_column, "replaces_column": replaces_column, "first_page": first_page}


# Drafted by `import_nppa_prices.py <folder> --draft`, then compared with each PDF. `nlem` is the National List of Essential Medicines the order's rows belong
# to, as NPPA's price table states it. The later orders print no other start date than the date of the order itself.
ORDERS = [
    order("1575", 767, 7, date="2026-03-25", effective_from="2026-04-01", nlem="2022"),
    order("1581", 138, 7, date="2026-03-25", effective_from="2026-04-01", nlem="2015"),
    order("1582", 6, 7, date="2026-03-25", effective_from="2026-04-01", nlem="2011"),
    order("1587", 2, 4, date="2026-03-25", effective_from="2026-04-01", nlem="2015", price_column=4, first_page=3),
    order("1583", 8, 5, date="2026-03-25", effective_from="2026-04-01", kind="special packs"),
    order("1584", 4, 5, date="2026-03-25", effective_from="2026-04-01", kind="special packs"),
    order("1586", 6, 5, date="2026-03-25", effective_from="2026-04-01", kind="special packs"),
    order("1588", 2, 5, date="2026-03-25", effective_from="2026-04-01", kind="special packs"),
    order("1589", 2, 5, date="2026-03-25", effective_from="2026-04-01", kind="special packs"),
    order("3004", 2, 7, date="2026-06-11", effective_from=None, nlem="2022", kind="revision", replaces_column=6),
    order("3005", 2, 7, date="2026-06-11", effective_from=None, nlem="2022", kind="revision", replaces_column=6),
    order("3006", 3, 8, date="2026-06-11", effective_from=None, nlem="2022", kind="revision", price_column=6, replaces_column=8),
    order("3715", 1, 8, date="2026-07-08", effective_from=None, nlem="2022", kind="revision", price_column=6, replaces_column=8),
    order("6001", 1, 8, date="2026-11-02", effective_from=None, nlem="2022", kind="revision", price_column=6, replaces_column=8),
]

# The file is a scan without text. Page 3 (English) was read from its picture; page 2 (Hindi) has the same figures.
HAND_READ_ORDERS = [
    {"number": "S.O. 2681(E)", "date": "2026-05-27", "effective_from": None, "nlem": "2022", "file": "so-review-2026-06.pdf", "rows": 1},
]
HAND_READ = [
    {"order": "S.O. 2681(E)", "serial": 1, "page": 3, "name": "Benzathine benzylpenicillin", "form": "Powder for Injection", "strength": "6 lac units",
     "unit": "1 Vial", "price": "13.42", "replaces": {"order": "S.O. 1575(E)", "serial": 95}, "old_price": "11.97"},
]

# Orders that set no price that can be listed.
NO_PRICE = [
    {"order": "S.O. 2682(E)", "date": "2026-05-27", "file": "so-corrigendum-1584.pdf", "why": "Corrects two brand names in the list of manufacturers of S.O. 1584(E). No price changes."},
    {"order": "S.O. 5690(E)", "date": "2026-10-17", "file": "so-5690.pdf", "why": "Caps the trade margin at 30 percent for cancer medicines outside the list. The highest price follows from what each manufacturer charges, so the order prints none."},
    {"order": "S.O. 6222(E)", "date": "2026-11-13", "file": "so-6222.pdf", "why": "Prolongs the ceilings for knee implants, which are in an older order that is not saved here."},
]

# Words cut, joined or repeated by the printing of the table. Every entry is the same words with other spaces, a plain slip of a
# letter, the name without its repeat, or (the first two) a unit left out that NPPA's price table prints for the same order,
# strength and price: "GEL 2.5 %" at 3.70 and "DRY SYRUP 125/31.25 MG" at 2.10.
PRINT_FIXES = {
    "Gel 2.5": "Gel 2.5%",
    "Dry Syrup 125mg (A) + 31.25 (B)/5mL(p)": "Dry Syrup 125mg (A) + 31.25mg (B)/5mL(p)",
    "Amphotericin B(conventional) - Injection 50mg/vial": "Conventional Injection 50mg/vial",
    "Conventional/Effervescent/D ispersible/ Enteric coated Tablets 150 mg": "Conventional/Effervescent/Dispersible/ Enteric coated Tablets 150 mg",
    "Tablet 300mg(A)+150mg(B)+200m g (c)": "Tablet 300mg(A)+150mg(B)+200mg(C)",
    "Clomiphenecitrate": "Clomiphene citrate",
    "Salicylicacid": "Salicylic acid",
    "Irinotecan HCltrihydrate": "Irinotecan HCl trihydrate",
    "Human chorionic gonado tropin": "Human chorionic gonadotropin",
    "Ascorbic acid (VitaminC)": "Ascorbic acid (Vitamin C)",
    "1 Capusle": "1 Capsule",
    "Solid oral dosage form 60000 IU Sachet/Granuels/Powder": "Solid oral dosage form 60000 IU Sachet/Granules/Powder",
    "Solid oral dosage form 1000 IU Sachet/Granuels/Powder": "Solid oral dosage form 1000 IU Sachet/Granules/Powder",
}

# One row, one price, more than one strength: first those printed in the row, then those that a note under the table adds because
# the ratio is the same. Notes (h) and (i) of S.O. 1575(E). Only what a note names is added; no ratio is worked out here.
MORE_STRENGTHS = {
    ("1575", 287): (["Injection 40mg/0.4mL", "Injection 60mg/0.6 ml"], ["300mg/3ml", "80mg/0.8ml", "20mg/0.2ml"]),
    ("1575", 567): (["Injection 30 mg/5 mL", "Injection 100 mg/16.7 ml"], ["300mg/50ml", "260mg/43.4ml", "250mg/41.7ml", "200mg/33.4ml", "6mg/ml"]),
}

# How the matcher should read a name: the ingredient, and other names of it. Needed for a name with a second name, a remark or a
# salt beside it. Only names that an order itself or NPPA's price table (same order, same strength, same price) prints. A name
# that would also fit another product of the list or of the market is left out: "tenofovir" (two salts), "betamethasone" for
# the valerate cream, "hyoscine" for the butylbromide, "heparin" kinds.
_COTRIMOXAZOLE = ("Sulphamethoxazole (A) + Trimethoprim (B)", ["Co-trimoxazole"])
_MEDROXYPROGESTERONE = ("Medroxyprogesterone", ["Medroxyprogesterone acetate", "Medroxy progesterone acetate"])
_MESALAZINE = ("Mesalazine", ["5-aminosalicylic acid", "5-amino salicylic acid"])
_ORS = ("Oral Rehydration Salts", ["ORS"])
NAMES = {
    "5-amino salicylic Acid (Mesalazine/Mesalamine)": _MESALAZINE,
    "5-aminosalicylic Acid": _MESALAZINE,
    "Acetyl Salicylic Acid": ("Acetylsalicylic acid", ["Acetyl salicylic acid"]),
    "Ascorbic acid (Vitamin C)": ("Ascorbic acid", ["Vitamin C"]),
    "Bendamustine hydrochloride": ("Bendamustine", ["Bendamustine hydrochloride"]),
    "Cholecalciferol": ("Cholecalciferol", ["Vitamin D3"]),
    "Clomiphene citrate": ("Clomiphene", ["Clomiphene citrate"]),
    "Co-trimoxazole [Sulphamethoxazole (A) +Trimethoprim(B)]*": _COTRIMOXAZOLE,
    "Co-trimoxazole [Sulphamethoxazole (A)+Trimethoprim (B)]": _COTRIMOXAZOLE,
    "Co-trimoxazole [Sulphamethoxazole(A) +Trimethoprim(B)]*": _COTRIMOXAZOLE,
    "D-Penicillamine": ("Penicillamine", ["D-Penicillamine"]),
    "Dextrose (Glucose)": ("Glucose", []),
    "Diethylcarbamazine (DEC)": ("Diethylcarbamazine", ["DEC"]),
    "Disposable Pen containing Insulin Glargine": ("Insulin Glargine disposable pen", []),
    "Drug Eluting Stents (DES) including metallic DES and Bioresorbable Vascular Scaffold (BVS)/ Biodegradable Stents": ("Drug Eluting Stents", []),
    "Ethyl alcohol (Denatured)": ("Ethyl alcohol denatured", []),
    "Glycerin/glycerol (as mentioned in IP)": ("Glycerin", []),
    "Hydroxy propylmethyl cellulose": ("Hydroxy propylmethyl cellulose", ["Hydroxy propyl methyl cellulose"]),
    "Imatinib": ("Imatinib", ["Imatinib mesylate"]),
    "Insulin (Soluble)": ("Insulin soluble", []),
    "Insulin Intermediate Acting (NPH)": ("Insulin intermediate acting", ["Insulin NPH"]),
    "Irinotecan HCl trihydrate": ("Irinotecan", ["Irinotecan HCl trihydrate"]),
    "Leuprolide acetate": ("Leuprolide", ["Leuprolide acetate"]),
    "Medroxy Progesterone Acetate": _MEDROXYPROGESTERONE,
    "Medroxyprogesterone acetate": _MEDROXYPROGESTERONE,
    "Methylrosanilinium chloride (Gentian Violet)": ("Methylrosanilinium chloride", ["Gentian Violet"]),
    "Methylthioninium chloride (Methylene blue)": ("Methylthioninium chloride", ["Methylene blue"]),
    "N-acetylcysteine": ("Acetylcysteine", ["N-acetylcysteine"]),
    "Nicotine (for nicotine replacement therapy)": ("Nicotine", []),
    "Oral Rehydration Salts": _ORS,
    "Ormeloxifene (Centchroman)": ("Ormeloxifene", ["Centchroman"]),
    "Oxygen (in cylinder)": ("Oxygen in cylinder", []),
    "Phytomenadione (Vitamin K1)": ("Phytomenadione", ["Vitamin K1"]),
    "Pralidoxime chloride (2- PAM)": ("Pralidoxime", ["Pralidoxime chloride"]),
    "Premix Insulin 30:70 Injection (Regular:NPH)": ("Premix Insulin 30:70", []),
    "Protamine Sulphate": ("Protamine", ["Protamine sulphate"]),
    "Tenofovir Alafenamide Fumarate (TAF)": ("Tenofovir alafenamide fumarate", ["Tenofovir alafenamide"]),
    "Tenofovir Disproxil Fumarate (TDF)*": ("Tenofovir disproxil fumarate", []),
    "Thiamine": ("Thiamine", ["Vitamin B1"]),
    "Thiopentone": ("Thiopentone", ["Thiopentone sodium"]),
}

# One word for the same thing. The first word is in NPPA's price table or an order, the second in the order's row with the same
# strength and price (the row is named). Applied to what a person types as well.
SAME_WORDS = {
    "aciclovir": ("acyclovir", "S.O. 1575(E) Sl. No. 17"),
    "amoxycillin": ("amoxicillin", "S.O. 1575(E) Sl. No. 44"),
    "aspirin": ("acetylsalicylic", "S.O. 1575(E) Sl. No. 13"),
    "clomifene": ("clomiphene", "S.O. 1575(E) Sl. No. 194"),
    "daunorubicin": ("daunarubicin", "S.O. 1581(E) Sl. No. 33"),
    "dextrose": ("glucose", "S.O. 1586(E) Sl. No. 4"),
    "glycerol": ("glycerin", "S.O. 1575(E) Sl. No. 347"),
    "leuprorelin": ("leuprolide", "S.O. 1575(E) Sl. No. 427"),
    "lidocaine": ("lignocaine", "S.O. 1575(E) Sl. No. 455"),
    "mesalamine": ("mesalazine", "S.O. 1575(E) Sl. No. 1"),
    "norepinephrine": ("noradrenaline", "S.O. 1575(E) Sl. No. 546"),
    "riboflavine": ("riboflavin", "S.O. 1575(E) Sl. No. 648"),
    "thiopental": ("thiopentone", "S.O. 1575(E) Sl. No. 727"),
}
