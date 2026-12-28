"""INVENTED price rows for tests. The names are real medicines so that the reading is tested on real
words; every price, and which strengths exist, is made up. Nothing here is an official ceiling."""

from dawacheck.reference_table import table_from_records


def _row(name, form, strength, unit, price, **extra):
    return {"name": name, "form": form, "strength": strength, "unit": unit, "price": price, **extra}


INVENTED_ROWS = [
    _row("Paracetamol", "Tablet", "500 mg", "1 Tablet", "1.00", aliases=["inventol 500"]),
    _row("Paracetamol", "Tablet", "650mg", "1 Tablet", "2.00", aliases=["inventol 650"]),
    _row("Paracetamol", "Oral liquid", "120 mg/5ml", "1 ML", "0.50"),
    _row("Paracetamol", "Injection", "150mg/ml", "1 ML", "3.00"),
    _row("Paracetamol", "Suppository", "170 mg", "1 Suppository", "5.00"),
    _row("Metformin", "Tablet", "500 mg", "1 Tablet", "1.50", aliases=["inventomet 500"]),
    _row("Metformin", "Modified Release Tablet", "1000mg", "1 Tablet", "4.00"),
    _row("Metformin", "Sustained release Tablet", "500 mg", "1 Tablet", "2.50"),
    _row("Amoxicillin", "Capsule", "500 mg", "1 Capsule", "7.00"),
    _row("Amoxicillin (A) + Clavulanic acid (B)", "Tablet", "500 mg (A) + 125 mg (B)", "1 Tablet", "18.00", aliases=["inventoclav 625"]),
    _row("Amoxicillin (A) + Clavulanic acid (B)", "Tablet", "875 mg (A) + 125 mg (B)", "1 Tablet", "25.00"),
    _row("Amoxicillin (A) + Clavulanic acid (B)", "Oral liquid", "200 mg (A) + 28.5 mg (B)/5 mL(p)", "1 ML", "1.80"),
    _row("Levodopa (A) + Carbidopa (B)", "Tablet", "100 mg (A) + 25 mg (B)", "1 Tablet", "2.00"),
    _row("Ondansetron", "Injection", "2 mg/ml", "1 ML", "6.00"),
    _row("Meropenem", "Powder for Injection", "500 mg", "1 Vial", "700.00"),
    _row("Betamethasone valerate", "Cream", "0.1%", "1 GM", "1.10"),
    _row("Betamethasone valerate", "Cream", "0.05%", "1 GM", "0.70"),
    _row("Atropine", "Drops", "1%", "1 ML", "4.00"),
    _row("Proparacaine", "Eye Drops", "0.5%", "1 ML", "10.00"),
    _row("Budesonide", "Inhalation (MDI)", "100 mcg/dose", "1 Metered Dose", "1.40"),
    _row("Budesonide", "Inhalation (DPI)", "200 mcg/dose", "1 Dose", "3.40"),
    _row("Aspirin", "Enteric coated Tablet", "75 mg", "1 Tablet", "0.40"),
    _row("Aspirin", "Conventional/Effervescent/Dispersible/Enteric coated Tablets", "150 mg", "1 Tablet", "0.70"),
    _row("Levothyroxine", "Tablet", "50 mcg", "1 Tablet", "1.20"),
    _row("Prednisolone", "Tablet", "5 mg", "1 Tablet", "0.60"),
    _row("Insulin Glargine", "Injection", "100 IU/ml", "1 ML", "200.00"),
    _row("Dexamethasone", "Injection", "4mg/mL (Pack of 10ML)", "1 ML", "1.60"),
    _row("Dexamethasone", "Injection", "4mg/mL (Pack of 30ML)", "1 ML", "0.90"),
    _row("Sodium chloride", "Injection", "0.9%", "1 ML", "0.19"),
]
INVENTED = table_from_records(INVENTED_ROWS)
