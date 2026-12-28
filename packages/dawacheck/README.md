# DawaCheck (दवा चेक — "Medicine Check")

`packages/dawacheck` is the **medicine price benchmarking and generic alternative finder** for ArogyaRakshak.

---

## Capabilities & Architecture

DawaCheck compares a medicine price with a small in-code list of ceiling prices:

> **Reference data (updated 2026-11-25, ADR-032).** `reference_data.py` holds 11 formulations with the NPPA
> ceilings of S.O. 1575(E), effective 1 April 2026, read from NPPA's Ceiling Prices dashboard. Ceilings exclude GST:
> a price is flagged only above the ceiling plus 5 percent. Each strength has its own row and none is scaled;
> plain and slow-release products are never matched with each other. Results say when the next April revision is due.

- **NPPA Schedule-I Price Auditing (`dawacheck/checker.py`)**:
  - Benchmarks the Maximum Retail Price (MRP) printed on drug packaging against ceiling prices established by the **National Pharmaceutical Pricing Authority (NPPA)** under the Drugs (Prices Control) Order (DPCO).
  - Reports a per-unit price above the listed ceiling for the 11 listed formulations only; it is not a legal finding.
- **Exact matching (`matching.py`, ADR-067)**: ingredients, the strength of each, dosage form and release form must all agree with one row. A different fact gives no price and names the rows that exist; a missing one is asked for.
- **Whole-bill check (`bill_check.py`)**: `check_bill(lines)` returns per line at or under, above (by how much) or not compared (why), and a total that is the exact sum of the lines.
- **Brand-to-Generic Formulation Mapping**:
  - Resolves branded commercial formulations to their active pharmaceutical ingredients (API) and standardized dosage strengths.
  - Notes that a generic may be stocked in the **Pradhan Mantri Bhartiya Janaushadhi Pariyojana (PMBJP)** network. No price list, stock data or bioequivalence data is held, so none is quoted.

---

## Directory Structure
```text
packages/dawacheck/
├── dawacheck/
│   ├── checker.py           # One medicine: price check & generic suggestion
│   ├── bill_check.py        # Many lines: the whole-bill check
│   ├── matching.py          # Which row of the list a product is, or why none
│   ├── medicine_name.py     # Reads a printed name into separate facts
│   ├── medicine_words.py    # Dosage forms, release forms, neutral words
│   ├── strength.py          # Strengths as exact amounts, never converted between kinds
│   ├── price_basis.py       # What an amount paid for, and units bought
│   ├── reasons.py           # The sentence for every reason code
│   ├── reference_table.py   # Indexed table; loads rows from records
│   ├── reference_data.py    # The official prices
│   └── __init__.py
├── tests/
│   └── test_*.py            # invented_table.py holds invented rows, not prices
├── pyproject.toml
└── README.md
```

---

## Installation & Testing

```bash
# Install as editable package
pip install -e .

# Run DawaCheck unit tests
python -m pytest tests/
```
