# ADR-032: Reference prices are dated, cited and never inferred

- **Status:** Accepted (2026-11-25). Covers issues #183 and #184.
- **Context:** BillNyay's CGHS rows predated the revision of 13 October 2025 and several differed from
  it. DawaCheck's ceilings carried no notification or date, differed from the April 2026 values, and
  scaled one strength's ceiling to other strengths. Either could tell a patient a legal price was too
  high.
- **Decision:**
  1. Every row records its source. CGHS rows give the procedure code and PDF page, or a quoted line,
     from `data/raw/cghs_rates.pdf`; a test reads the PDF and compares. NPPA rows give the S.O.
     number, its date and the effective date.
  2. CGHS: NABH rates for Tier I cities (maintainer's choice).
  3. CGHS: only a name that identifies one official rate is compared (maintainer's choice). "MRI",
     "Consultation" or "Dialysis" alone are not compared. A row may list words that refuse it
     ("bilateral", "revision"). Where implants are charged in addition, the result says so.
  4. NPPA: each strength and release form needs its own notified row. No ceiling is scaled.
  5. NPPA ceilings exclude tax. A price is flagged only above the ceiling plus 5 percent, the highest
     GST understood to apply to these medicines since 22 September 2025 (secondary sources; some
     medicines are exempt, so a small excess on an exempt one is not flagged).
  6. A stored brand mapping may identify a generic but never supplies a price.
  7. No fallback figures: if the table cannot be read, nothing is compared.
- **Consequences:** Fewer lines are compared. Many ordinary bill lines now show "not compared".
  Pantoprazole 40 mg tablets are no longer checked: the 2026 list has no oral ceiling for them.
  A result says when a newer April revision is due (from 1 April 2027).
- **Not covered:** other CGHS city tiers and hospital types, the ward adjustment of package rates,
  the full CGHS and NPPA lists (#13), ceilings that applied on the date of an older bill, and an
  independent check of the transcribed values and of the evaluation relabelling.
