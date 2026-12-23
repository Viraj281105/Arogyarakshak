# BillNyay (बिल न्याय — "Bill Justice")

`packages/billnyay` is the **hospital bill auditing and overcharging dispute module** for ArogyaRakshak.

---

## Capabilities & Architecture

BillNyay compares itemized hospital bills with the **Central Government Health Scheme (CGHS)** rates and drafts a letter using a 5-agent pipeline.

> **Reference data (updated 2026-11-25, ADR-032).** `billnyay/data/cghs_rates.json` holds selected rows of the
> CGHS rates effective 13 October 2025 (`data/raw/cghs_rates.pdf`), NABH, Tier I; each row cites its code or page.
> `billnyay/data/cghs_full_tier1.json` holds all 1,998 Tier I rows (ADR-043) and is used after the selected ones. When several rows
> could fit, the person chooses, and the person can say how many visits or days a line covers; nothing is guessed.
> `billnyay/hospital.py` picks the rate for the hospital's city, accreditation and ward (ADR-044); `cghs_other_cities.json` holds the
> Tier II and Tier III rates. Until the person answers, an NABH hospital in a Tier I city is assumed. Implants are extra to
> procedure rates. CGHS rates are set for CGHS-empanelled hospitals and beneficiaries; they are not a legal cap on
> other private patients' bills. Results say so.

1. **Document Auditor (`billnyay/agents/auditor.py`)**:
   - Parses line items, classifies charges into room rent, ICU, procedures, consultations, and consumables.
   - Compares charged rates with the CGHS rows. The rate depends on the city, accreditation and ward.
2. **Clinical Reviewer (`billnyay/agents/clinician.py`)**:
   - Drafts medical-justification points with a language model; it does not verify medical necessity.
3. **Regulatory Advisor (`billnyay/agents/regulatory.py`)**:
   - Retrieves provisions from a curated law library whose entries carry a verification status.
4. **Appeal Drafter / Barrister (`billnyay/agents/barrister.py`)**:
   - Drafts a formal, evidence-backed overcharge representation letter addressed to hospital management.
5. **QA Judge (`billnyay/agents/judge.py`)**:
   - Checks the draft against the other agents' structured output before PDF generation.

---

## Directory Structure
```text
packages/billnyay/
├── billnyay/
│   ├── agents/
│   │   ├── auditor.py       # Line-item audit vs CGHS rates
│   │   ├── clinician.py     # Medical necessity validation
│   │   ├── regulatory.py    # Regulatory compliance evaluation
│   │   ├── barrister.py     # Dispute representation letter drafter
│   │   └── judge.py         # QA consensus judge
│   ├── data/                # CGHS rate schedules and reference tables
│   ├── tools/               # Procedural code lookup and math helpers
│   └── __init__.py
├── tests/
│   └── test_agents.py       # Multi-agent unit tests
├── pyproject.toml
└── README.md
```

---

## Installation & Testing

```bash
# Install as editable package
pip install -e .

# Run BillNyay unit tests
python -m pytest tests/
```
