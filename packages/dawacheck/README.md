# DawaCheck (दवा चेक — "Medicine Check")

`packages/dawacheck` is the **medicine price benchmarking and generic alternative finder** for ArogyaRakshak.

---

## Capabilities & Architecture

DawaCheck compares a medicine price with the ceiling prices of NPPA's general orders:

> **Reference data (updated 2026-12-29, ADR-072).** `data/nppa_ceilings.json` holds 913 ceilings and 22 for packs with
> special features, read from the orders of March to November 2026 by `scripts/import_nppa_prices.py`, each with its order,
> serial number and page. Never edit it by hand. 759 rows can be compared. Source: National Pharmaceutical Pricing Authority. Ceilings exclude GST:
> a price is flagged only above the ceiling plus 5 percent. Each strength has its own row and none is scaled;
> plain and slow-release products are never matched with each other. The list's own dates go into every answer (`prices_from`,
> `latest_order`), and from the next 1 April `reference_outdated` is true. Yearly reload: `docs/operations/nppa-yearly-reload.md` (ADR-080).

- **NPPA Schedule-I Price Auditing (`dawacheck/checker.py`)**:
  - Benchmarks the Maximum Retail Price (MRP) printed on drug packaging against ceiling prices established by the **National Pharmaceutical Pricing Authority (NPPA)** under the Drugs (Prices Control) Order (DPCO).
  - Reports a per-unit price above the listed ceiling for the listed products only; it is not a legal finding.
- **Exact matching (`matching.py`, ADR-067)**: ingredients, the strength of each, dosage form and release form must all agree with one row. A different fact gives no price and names the rows that exist; a missing one is asked for.
- **Salt names (`salt_names.py`, ADR-079)**: "Metformin Hydrochloride" is the list's "Metformin", but only in a pair written there. Esters, prodrugs, isomers and metoprolol succinate are refused. The answer names the salt (`salt_in_name`).
- **Slow release (`medicine_words.py`, ADR-079)**: a row that says "modified release" fits SR, ER, PR and CR. No other release word stands for another.
- **Whole-bill check (`bill_check.py`)**: `check_bill(lines)` returns per line at or under, above (by how much) or not compared (why), and a total that is the exact sum of the lines.
- **Lines from a photo (`photo_line.py`, ADR-078)**: puts the words Kadi read on a pack or prescription into a bill line. What the words do not say stays empty; the person confirms name, strength and price before the check.
- **Brand-to-Generic Formulation Mapping**:
  - Resolves branded commercial formulations to their active pharmaceutical ingredients (API) and standardized dosage strengths.
  - Says where to ask for a generic: the official app Jan Aushadhi Sugam and the shops of the **Pradhan Mantri Bhartiya Janaushadhi Pariyojana (PMBJP)**. No price list, shop list, stock or bioequivalence data is held, so none is quoted and nothing is called available (ADR-081).

---

## Directory Structure
```text
packages/dawacheck/
├── dawacheck/
│   ├── checker.py           # One medicine: price check & generic suggestion
│   ├── bill_check.py        # Many lines: the whole-bill check
│   ├── photo_line.py        # A bill line from the words of a photo
│   ├── matching.py          # Which row of the list a product is, or why none
│   ├── medicine_name.py     # Reads a printed name into separate facts
│   ├── medicine_words.py    # Dosage forms, release forms, neutral words
│   ├── salt_names.py        # Which salts belong to which medicine
│   ├── strength.py          # Strengths as exact amounts, never converted between kinds
│   ├── price_basis.py       # What an amount paid for, and units bought
│   ├── reasons.py           # The sentence for every reason code
│   ├── reference_table.py   # Indexed table; loads rows from records
│   ├── price_list.py        # Loads the list; the brand names we know
│   ├── reference_data.py    # Source, next revision date, GST
│   ├── data/nppa_ceilings.json  # The official prices, made by the import script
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
