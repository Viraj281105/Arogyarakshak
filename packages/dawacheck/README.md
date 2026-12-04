# DawaCheck (दवा चेक — "Medicine Check")

`packages/dawacheck` is the **medicine price benchmarking and generic alternative finder** for ArogyaRakshak.

---

## Capabilities & Architecture

DawaCheck compares a medicine price with a small in-code list of ceiling prices:

> **Reference data (updated 2026-11-25, ADR-032).** `reference_data.py` holds 11 formulations with the NPPA
> ceilings of S.O. 1575(E), effective 1 April 2026, read from NPPA's Ceiling Prices dashboard. Ceilings exclude GST:
> a price is flagged only above the ceiling plus 5 percent. Each strength has its own row and none is scaled;
> modified-release tablets are not compared. Results say when the next April revision is due.

- **NPPA Schedule-I Price Auditing (`dawacheck/checker.py`)**:
  - Benchmarks the Maximum Retail Price (MRP) printed on drug packaging against ceiling prices established by the **National Pharmaceutical Pricing Authority (NPPA)** under the Drugs (Prices Control) Order (DPCO).
  - Reports a per-unit price above the listed ceiling for the 11 listed formulations only; it is not a legal finding.
- **Brand-to-Generic Formulation Mapping**:
  - Resolves branded commercial formulations to their active pharmaceutical ingredients (API) and standardized dosage strengths.
  - Notes that a generic may be stocked in the **Pradhan Mantri Bhartiya Janaushadhi Pariyojana (PMBJP)** network. No price list, stock data or bioequivalence data is held, so none is quoted.

---

## Directory Structure
```text
packages/dawacheck/
├── dawacheck/
│   ├── checker.py           # NPPA price verification & generic suggestion logic
│   └── __init__.py
├── tests/
│   └── test_dawacheck.py    # Price check test suite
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
