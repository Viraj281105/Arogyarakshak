# DaaviSetu (दावे सेतु — "Claims Bridge")

`packages/daavisetu` is the **pre-claim application and cashless pre-authorization form automation module** for ArogyaRakshak.

---

## Capabilities & Architecture

DaaviSetu bridges the gap between patient hospital records and private insurer paperwork:
- **Pre-Authorization Form Generation (`daavisetu/generator.py`)**:
  - Makes a one-page information sheet for the hospital's insurance desk. It is not an official or insurer form.
  - Holds only values the person typed or said yes to (`sheet_progress.py`), and is read back before it is handed over (`sheet_readback.py`, ADR-069).
- **Questions from the insurer (`insurer_questions.py`)**:
  - Lists the confirmed details and papers that answer a question and drafts a reply. It makes no medical statement.
- **Limits of the policy, before admission (`coverage.py`, ADR-083)**:
  - Compares confirmed values of the policy schedule with the planned stay. Every finding quotes the policy, and none says that the insurer will pay.
- **Reimbursement Claim Packaging**:
  - Assembles itemized bill summaries, diagnostic reports, and patient identification into a submission-ready PDF package for manual upload to insurer portals.
- **Explicit Boundary**:
  - DaaviSetu governs the **pre-claim submission** phase. If an insurer repudiates or deducts from the claim, the confirmed details are handed to **BimaNyay** through the shared claim record.

---

## Directory Structure
```text
packages/daavisetu/
├── daavisetu/
│   ├── generator.py         # Claim form field pre-population engine
│   └── __init__.py
├── tests/
│   └── test_daavisetu.py    # Generator unit tests
├── pyproject.toml
└── README.md
```

---

## Installation & Testing

```bash
# Install as editable package
pip install -e .

# Run DaaviSetu unit tests
python -m pytest tests/
```
