# Source pack for the BimaNyay rules (plan item I1)

Every rule and deadline BimaNyay uses, the official text it comes from, and the clause and page where it stands.
All files were downloaded from the publisher's own site on **2026-12-27** over verified TLS and read that day.
**No insurance lawyer has reviewed this.** Reading the text is not the same as knowing how it is applied (plan item I9).

The files are not in git (`.gitignore`); this page and `sha256.txt` are. To get one again, use the link and compare the hash.
Page numbers are those of the PDF file, not the printed ones. `packages/bimanyay/tests/test_source_pack.py` fails if a rule has no row.

## Rules and deadlines

| Rule in the code | What it says, in our words | File | Where | Checked |
|---|---|---|---|---|
| `moratorium_60_months` | After 60 continuous months a policy or claim cannot be contested for non-disclosure, except for established fraud. A raised sum insured has its own 60 months | `irdai_products_regulations_2024.pdf`, `irdai_health_circular_2024_english.pdf` | Schedule III, clause 8, pages 37 and 38; circular, Chapter I, paragraph 13, page 8 | Agrees |
| `moratorium_eight_years` | The same with eight years, before 2024 | `irdai_exclusions_guidelines_2019.pdf` | Chapter VI, clause 3, page 17; dates on page 4 | Agrees |
| `settlement_of_claims_2024` | A committee approves every repudiation; the decision names the policy terms; the insurer collects papers from the hospital; one hour for a cashless request; the reply names the Ombudsman | `irdai_health_circular_2024_english.pdf` | Chapter I, paragraphs 15(b), 17(a) to (c) and 19, pages 9 and 10; in force at once, page 4 | Agrees |
| `delayed_intimation_2017` | Follow the 2011 guidance on late claims | `irdai_policyholders_circular_2024.pdf` | **Replaced on 5 September 2024:** Chapter IX, item 18, page 151 (the 2011 guidance: item 7, page 150; a 2016 circular: item 29, page 151) | **Was wrong:** the app cited it as still in force |
| `late_or_missing_papers_2024` | No claim may be rejected or closed because papers are missing or it was reported late | `irdai_policyholders_circular_2024.pdf` | Section I, Part B, item V.1(ii), page 120; Section II, Chapter V, item 22, page 146; Hindi on pages 27 and 51. The same sentence stands for life (page 107) and general insurance (page 133) | **New:** the app did not know it |
| `room_rent_deduction_2020` | Deductions in proportion to room rent only from related charges. Not used for a ground | `irdai_health_circular_2024_annexures.pdf` | Replaced: Annexure-6, item 19, page 44 | Agrees |
| `waiting_36_months` | The waiting period for listed diseases and for declared pre-existing ones is at most 36 months | `irdai_products_regulations_2024.pdf` | Schedule III, clauses 1.7 and 7, pages 36 and 37 | Agrees |
| `waiting_period_wording_2019` | Waiting periods do not apply after an accident; the first 30 days do not apply after twelve months of cover | `irdai_exclusions_guidelines_2019.pdf` | Chapter III, codes Excl01 to Excl03, pages 6 and 7 | Agrees |
| `grievance_two_weeks_2024` | The insurer resolves a complaint within 14 days of receiving it, and acknowledges it at once | `irdai_policyholders_circular_2024.pdf` | Section I, Part B, item VI.2(i), page 123; Schedule A, page 157 | Agrees |
| `grievance_officer` | The same period, in the deadline tracker | `irdai_policyholders_circular_2024.pdf` | The same item | Agrees |
| `bima_bharosa` | The insurer attends to a complaint registered on Bima Bharosa within two weeks. IRDAI gives no period for its own review | `irdai_grievance_page_2026-11-24.html` | Policyholder site, "Grievance Cell", section on Bima Bharosa | **Was wrong:** the app said 15 days, with no source |
| `ombudsman_filing` | Complain first to the insurer; then within one year of its answer, or of one month's silence; a late complaint may still be accepted | `ombudsman_rules_consolidated_2023.pdf` | Rule 14(3)(a), 14(3)(b) and 14(4), page 9 | Agrees |
| `ombudsman_award` | Up to 50 lakh rupees including expenses; binding on the insurer. A refused claim is rule 13(1)(b) | `ombudsman_rules_consolidated_2023.pdf`, `ombudsman_amendment_2023.pdf` | Rule 17(3)(ii) and 17(8), page 11; rule 13(1)(b), page 8 | Agrees |
| `ombudsman_conditions` | The office of the place where the person lives, or of the insurer's branch; a signed complaint by post, email or online, with the papers; not when a court, consumer forum or arbitrator has the matter | `ombudsman_rules_consolidated_2023.pdf` | Rule 14(1), 14(2) and 14(5), pages 9 and 10 | Agrees; read on 2026-12-29 |
| `ombudsman_offices` | 18 offices with address, phone, email and area | [The Council's page](<https://www.cioins.co.in/ombudsman>), read on screen on 2026-12-29, no file kept | The table of offices. Not the older list hidden in the page's source | Copied by hand. The two ward lists for Mumbai and Thane are linked, not read in full |

## Files

| File | Publisher's link |
|---|---|
| `irdai_policyholders_circular_2024.pdf` | [IRDAI/PP&GR/CIR/MISC/117/9/2024, version 5.1, 203 pages, Hindi then English](<https://irdai.gov.in/documents/37343/365525/%E0%A4%AA%E0%A4%BE%E0%A4%B2%E0%A4%BF%E0%A4%B8%E0%A5%80%E0%A4%A7%E0%A4%BE%E0%A4%B0%E0%A4%95%E0%A5%8B%E0%A4%82+%E0%A4%95%E0%A5%87+%E0%A4%B9%E0%A4%BF%E0%A4%A4%E0%A5%8B%E0%A4%82+%E0%A4%95%E0%A5%87+%E0%A4%B8%E0%A4%82%E0%A4%B0%E0%A4%95%E0%A5%8D%E0%A4%B7%E0%A4%A3+%E0%A4%B8%E0%A4%82%E0%A4%AC%E0%A4%82%E0%A4%A7%E0%A5%80+%E0%A4%AE%E0%A4%BE%E0%A4%B8%E0%A5%8D%E0%A4%9F%E0%A4%B0+%E0%A4%AA%E0%A4%B0%E0%A4%BF%E0%A4%AA%E0%A4%A4%E0%A5%8D%E0%A4%B0%2C+2024+_+Master+Circular+on+Protection+of+Policyholders%27+interests+2024.pdf/2bc6a186-5c96-461b-2946-89945b9d488c?version=5.1&t=1737118636654&download=true>) |
| `irdai_health_circular_2024_signed.pdf` | [IRDAI/HLT/CIR/PRO/84/5/2024, as signed](<https://irdai.gov.in/documents/37343/365525/%E0%A4%B8%E0%A5%8D%E0%A4%B5%E0%A4%BE%E0%A4%B8%E0%A5%8D%E0%A4%A5%E0%A5%8D%E0%A4%AF+%E0%A4%AC%E0%A5%80%E0%A4%AE%E0%A4%BE+%E0%A4%B5%E0%A5%8D%E0%A4%AF%E0%A4%B5%E0%A4%B8%E0%A4%BE%E0%A4%AF+%E0%A4%AA%E0%A4%B0+%E0%A4%AE%E0%A4%BE%E0%A4%B8%E0%A5%8D%E0%A4%9F%E0%A4%B0+%E0%A4%AA%E0%A4%B0%E0%A4%BF%E0%A4%AA%E0%A4%A4%E0%A5%8D%E0%A4%B0+_+Master+Circular+on+Health+Insurance+Business+29052024.pdf/5e707a91-b5de-1ec1-cf18-b66273a6839d?version=2.1&t=1719834812962&download=true>) |
| `irdai_health_circular_2024_english.pdf` | [the same circular, English text](<https://irdai.gov.in/documents/37343/991022/%E0%A4%B8%E0%A5%8D%E0%A4%B5%E0%A4%BE%E0%A4%B8%E0%A5%8D%E0%A4%A5%E0%A5%8D%E0%A4%AF+%E0%A4%AC%E0%A5%80%E0%A4%AE%E0%A4%BE+%E0%A4%B5%E0%A5%8D%E0%A4%AF%E0%A4%B5%E0%A4%B8%E0%A4%BE%E0%A4%AF+%E0%A4%AA%E0%A4%B0+%E0%A4%AE%E0%A4%BE%E0%A4%B8%E0%A5%8D%E0%A4%9F%E0%A4%B0+%E0%A4%AA%E0%A4%B0%E0%A4%BF%E0%A4%AA%E0%A4%A4%E0%A5%8D%E0%A4%B0-%E0%A4%85%E0%A4%82%E0%A4%97%E0%A5%8D%E0%A4%B0%E0%A5%87%E0%A4%9C%E0%A5%80+_+Master+Circular+on+Health+Insurance+Business+-English.pdf/08a32828-dc1d-116f-0549-6db86d448651?version=1.0&t=1719833433399&download=true>) |
| `irdai_health_circular_2024_annexures.pdf` | [Annexures 1 to 6](<https://irdai.gov.in/documents/37343/991022/%E0%A4%B8%E0%A5%8D%E0%A4%B5%E0%A4%BE%E0%A4%B8%E0%A5%8D%E0%A4%A5%E0%A5%8D%E0%A4%AF+%E0%A4%AC%E0%A5%80%E0%A4%AE%E0%A4%BE+%E0%A4%B5%E0%A5%8D%E0%A4%AF%E0%A4%B5%E0%A4%B8%E0%A4%BE%E0%A4%AF+%E0%A4%AA%E0%A4%B0+%E0%A4%AE%E0%A4%BE%E0%A4%B8%E0%A5%8D%E0%A4%9F%E0%A4%B0+%E0%A4%AA%E0%A4%B0%E0%A4%BF%E0%A4%AA%E0%A4%A4%E0%A5%8D%E0%A4%B0+29052024+%E0%A4%95%E0%A4%BE+%E0%A4%85%E0%A4%A8%E0%A5%81%E0%A4%AC%E0%A4%82%E0%A4%A7+_+Annexure+to+Master+circualr+on+Health+Insurance+Business+29052024.pdf/e65501d8-2731-6f5c-aaed-658f961289e1?version=2.0&t=1717051485494&download=true>) |
| `irdai_products_regulations_2024.pdf` | [Gazette copy](<https://irdai.gov.in/documents/37343/366405/%E0%A4%86%E0%A4%88%E0%A4%86%E0%A4%B0%E0%A4%A1%E0%A5%80%E0%A4%8F%E0%A4%86%E0%A4%88+%28%E0%A4%AC%E0%A5%80%E0%A4%AE%E0%A4%BE+%E0%A4%89%E0%A4%A4%E0%A5%8D%E0%A4%AA%E0%A4%BE%E0%A4%A6%29+%E0%A4%B5%E0%A4%BF%E0%A4%A8%E0%A4%BF%E0%A4%AF%E0%A4%AE%2C+2024+_+IRDAI+%28Insurance+Products%29+Regulations%2C+2024.pdf/eb55db8a-a617-d492-b313-f13cfb11afeb?version=1.2&t=1712320142367&download=true>) |
| `irdai_policyholders_regulations_2024.pdf` | [Gazette copy; the regulations behind 117/9/2024. Not cited](<https://irdai.gov.in/documents/37343/366405/%E0%A4%86%E0%A4%88%E0%A4%86%E0%A4%B0%E0%A4%A1%E0%A5%80%E0%A4%8F%E0%A4%86%E0%A4%88+%28%E0%A4%AA%E0%A4%BE%E0%A4%B2%E0%A4%BF%E0%A4%B8%E0%A5%80%E0%A4%A7%E0%A4%BE%E0%A4%B0%E0%A4%95%E0%A5%8B%E0%A4%82+%E0%A4%95%E0%A5%87+%E0%A4%B9%E0%A4%BF%E0%A4%A4%E0%A5%8B%E0%A4%82+%E0%A4%95%E0%A4%BE+%E0%A4%B8%E0%A4%82%E0%A4%B0%E0%A4%95%E0%A5%8D%E0%A4%B7%E0%A4%A3%2C+%E0%A4%AC%E0%A5%80%E0%A4%AE%E0%A4%BE%E0%A4%95%E0%A4%B0%E0%A5%8D%E0%A4%A4%E0%A4%BE%E0%A4%93%E0%A4%82+%E0%A4%95%E0%A5%87+%E0%A4%AA%E0%A4%B0%E0%A4%BF%E0%A4%9A%E0%A4%BE%E0%A4%B2%E0%A4%A8+%E0%A4%94%E0%A4%B0+%E0%A4%B8%E0%A4%82%E0%A4%AC%E0%A4%A6%E0%A5%8D%E0%A4%A7+%E0%A4%95%E0%A4%BE%E0%A4%B0%E0%A5%8D%E0%A4%AF%29+%E0%A4%B5%E0%A4%BF%E0%A4%A8%E0%A4%BF%E0%A4%AF%E0%A4%AE%2C+2024+_+IRDAI+%28Protection+of+Policyholder%27s+Interests%2C+operations+and+allied+matters+of+insurers%29+Regulations%2C+2024.pdf/330674c5-0adb-4eb7-a399-95d779246ff8?version=1.2&t=1712320815911&download=true>) |
| `irdai_exclusions_guidelines_2019.pdf` | [IRDAI/HLT/REG/CIR/177/09/2019](<https://irdai.gov.in/documents/37343/365525/Guidelines+on+Standardization+of+Exclusions+in+Health+Insurance+Contracts.pdf/39629f3a-a65b-7cea-f045-ca50f66ce6d0?version=1.1&t=1665918387659&download=true>) |
| `ombudsman_rules_consolidated_2023.pdf` | [Council for Insurance Ombudsmen, as amended to 9 November 2023](<https://www.cioins.co.in/notification/Insurance%20Ombudsman%20Rules,%202017(%20as%20amended%20till%2009.11.2023).pdf>) |
| `ombudsman_amendment_2023.pdf` | [G.S.R. 828(E)](<https://www.cioins.co.in/notification/Insurance%20Ombudsman(Amendment)%20Rules,%202023.pdf>) |
| `irdai_grievance_page_2026-11-24.html` | [Public archive copy: the site itself did not answer on 2026-12-27](<https://web.archive.org/web/20261124074012/https://policyholder.gov.in/web/guest/grievance-cell-cad>) |

## Still open

- **A newer health circular?** Two news articles of March and May 2026 speak of one, without a number. A guide that says it was corrected
  against IRDAI's documents on 25 November 2026 still names the circular of 29 May 2024, and IRDAI's own page for it was unchanged on
  7 December 2026 (public archive). IRDAI's current list of circulars could not be opened, so **look at it by hand before real use**.
- **Changes on the way:** a draft amendment of the Ombudsman Rules (reported as G.S.R. 864(E), 25 November 2025) would change the award
  rules. No final version was found; the Council's page still shows the 2023 text.
- **Not opened:** IRDAI's circular of 23 July 2026 on insurers' notes to the Ombudsman (<https://irdai.gov.in/document-detail?documentId=9681522>). It may change what an insurer must send before a hearing.
- The two delay circulars themselves are not saved: the 2017 one was read on irdai.gov.in on 2026-11-25, the 2011 one in a copy on
  taxguru.in. They matter only for letters before 5 September 2024. The room-rent circular of 2020 was read in a copy too.
- The circular of 5 September 2024 names no starting day. The app uses its date. A lawyer should confirm this.

## Read, but not used by the app yet

From `irdai_policyholders_circular_2024.pdf`, pages 120 to 124: a claim that is not cashless is settled within 15 days of being submitted
(item V.3(iii).6); a late payment earns interest at the bank rate plus 2 percent (item V.2(ii)); an insurer that does not pay an
Ombudsman award within 30 days owes 5,000 rupees for each day, unless it appeals (item VI.4). The first two belong to plan item I4. The last was left out of I6: the app does not mention it yet.
