# BimaNyay (बीमा न्याय — "Insurance Justice")

`packages/bimanyay` is the **insurance claim denial audit, IRDAI appeals, and grievance SLA tracking module** for ArogyaRakshak.

---

## Capabilities & Architecture

> **Limits.** The rules state a ground in only a few situations (ADR-033, ADR-045, ADR-046) and have **not** been reviewed by an
> insurance-law practitioner. Most denials answer "needs more information". The reason text is not read, and no
> outcome data exists.

- **Denial check (`bimanyay/clause_auditor.py`)** returns `GROUNDS_FOUND`, `NEEDS_MORE_INFORMATION` or
  `NO_GROUNDS_FOUND`, with the facts still needed and questions to put to the insurer in writing. `NO_GROUNDS_FOUND` is reached only when no rule covers the category (for example `OTHER`, the forms' "Another reason (not listed)"), so its wording says the rules do not cover this kind of rejection.
  - Ground 1: the 60-month moratorium (paragraph 13), only when fraud is not alleged.
  - Ground 2: the letter points to no specific policy term (paragraph 17(b)).
  - Ground 3: a waiting period that should have ended, that does not apply after an accident, or that is the first 30 days after more than a
    year (ADR-045).
  - Ground 4: the insurer refused for papers that the hospital keeps (paragraph 17(c)).
  - Ground 5: the insurer deducted more than the only reason it gave, a sub-limit or co-payment, can explain (paragraph 17(b), ADR-046).
  - A refused cashless request is not a refused claim, so paragraph 17 is not cited for it (ADR-046).
  - Charges called too high, deducted non-payable items, pre-existing disease under 60 months, investigation-only, room-rent and delayed-intimation denials state no
    ground by themselves.
- **Clinical flag (`bimanyay/clinical_triggers.py`)**: says whether the denial turns on clinical judgment.
- **3-tier drafts (`bimanyay/drafter.py`)**: Grievance Redressal Officer letter, Bima Bharosa text (under 2,000
  characters) and Insurance Ombudsman statement. They allege nothing unless a ground was found.
- **Deadline tracker (`bimanyay/tracker.py`)**: GRO, Bima Bharosa and Ombudsman dates counted from a date the
  user gives. Its day counts are not verified against a primary source.

---

## Directory Structure
```text
packages/bimanyay/
├── bimanyay/
│   ├── clause_auditor.py    # Three-outcome denial check
│   ├── catalogue.py         # Wording and cited provisions (en/hi/mr; hi/mr unreviewed)
│   ├── clinical_triggers.py # Does the denial turn on clinical judgment?
│   ├── drafter.py           # 3-tier drafts
│   ├── tracker.py           # Grievance deadline dates
│   ├── models.py            # Pydantic schemas
│   └── __init__.py
├── tests/
├── pyproject.toml
└── README.md
```

---

## Installation & Testing

```bash
# Install as editable package
pip install -e .

# Run unit tests
python -m pytest tests/
```
