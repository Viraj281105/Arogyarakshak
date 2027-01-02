# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### Changed
- The five most complex functions were taken apart into small ones, with the same answers: the rejection check, the health-record import, the plausibility check, the medicine price basis and the PDF text check (K8).

### Fixed
- **A number such as `1e999` or `NaN` in a request is refused as invalid input.** The medicine and scheme checks answered with a server error, or went on without the number.
- **Two different things with alike names are no longer joined in a case** (ADR-086). Dysphagia and dysphasia, colostomy and colotomy, Type 1 and Type II diabetes, or Patil and Patel Hospital were taken for one. Such pairs are asked about now, so there are a few more questions.
- "Paracetamol 500 mg" no longer disappears into an entry that already holds "Paracetamol 650 mg", and "Dolo 650" finds "Dolo 650 mg" also when "Dolo 500" is in the case.

### Added
- **SchemeSetu shows where each answer comes from** (ADR-085), on web and phone: what the official page says in plain words, the link with its page, and the day we last looked.
  When a page has changed since we read it, is gone, or was not looked at for 180 days, the answer says so and tells you to ask the desk. The mark is on the page for the help desk too.
- For maintainers: `scripts/check_scheme_pages.py` compares the cited pages with how they were when they were read. It runs only by hand. A changed page stops a release. Steps in `docs/operations/scheme-pages.md`. Not yet run against the real sites.
- API: `page_warning`, `last_looked_on` and `in_our_words` in the sources of the `/schemesetu` answers.
- **What you told one module is not asked again by another** (ADR-084), on web and phone. Your state, the day you sent the complaint, the insurer, the letter's date and reason, the policy limit, the day of admission and the answer about an accident now stand in the next form, marked "from your case". You can change each of them, and remove them from the case.
- The day of the complaint and the state are now kept with the open case. The texts that said otherwise are changed.
- API: the case facts `complaint_sent_on` and `home_state`.
- **DaaviSetu warns before admission what your policy may not pay** (ADR-083), on web and phone. It reads the policy schedule, you tick what is right and type your plan, and it compares the policy period, sum insured, room limit, co-payment, limits for single treatments and waiting periods.
  Each warning shows the words of your policy. It never promises that the insurer pays, and names what it did not compare. Tried on invented policies only.
- API: `POST /daavisetu/coverage/check`. Nothing is stored.
- **SchemeSetu asks about the Antyodaya ration card** (ADR-082), on web and phone, only where it counts: a family in Maharashtra with a ration card from there. The state's order of 28 July 2023 counts these families as PM-JAY families.
  Until now such a family heard "you do not qualify" when it had been told it is not on the official list.
- API: `has_antyodaya_ration_card` in `POST /schemesetu/household-check`, `antyodaya_ration_card` in the `/schemesetu/eligibility` routes.
- **DawaCheck says where to look for a cheaper generic** (ADR-081): for every medicine, on web and phone, the government's app Jan Aushadhi Sugam, its toll-free number, and the government's own dated figure on savings. The app holds no Jan Aushadhi prices, stock or shops, and says so.
- The phone's single medicine check now shows what the server had to assume, and says when a medicine was only matched by similar spelling. Until now only the web did.
- **Ready for NPPA's new prices in April 2027** (ADR-080). From 1 April a warning stands before the prices wherever a ceiling is shown, on web and phone, in the read-aloud summary and in the download pack: a price called above the ceiling may be within the new one.
  The dates and the size of the list now come from the list itself, so an installed phone app needs no update when the server gets the new prices.
- Loading the new orders is scripted: a draft of the table of orders, checks that stop on last year's notes, and a page with every price that did not move with the others. Steps in `docs/operations/nppa-yearly-reload.md`. Tried with the orders of 2026 and invented ones, not with a real second year.
- API: `prices_from` and `latest_order` in the answers of `/dawacheck/benchmark`, `/dawacheck/check-bill` and the case's medicines.
- **DawaCheck knows salt names** (ADR-079), on web and phone. "Metformin Hydrochloride" or "Amlodipine Besylate", as printed on the strip, is now found as "Metformin" or "Amlodipine", for 122 medicines. The answer names the salt and says which of two printed amounts to use.
  It follows the report of the National List of Essential Medicines 2022: salts are included, isomers and prodrugs are not. So S-amlodipine and cefuroxime axetil are still refused, and so is metoprolol succinate. No pharmacist has checked the list of salts.
- **DawaCheck: "modified release" in the price list also fits SR, ER, PR and CR on a pack** (ADR-079), as the national list defines it. "Metformin SR 1000 mg" now gets its price. Delayed release and enteric coating stay apart.
- API: `salt_in_name` on a line of `POST /dawacheck/check-bill`.
- **Fill the medicine bill from a photo** (ADR-078), in DawaCheck on web and phone. Photograph one strip, box or bottle, or a printed prescription. The name, strength and printed price are shown beside the words of the photo, and nothing is compared until you tick each one.
  If one ingredient cannot be read, no name is filled in, because half of a combination is another medicine. Handwriting is not read, and the photo is not stored. The phone's "Scan strip" button, which opened the prescription scanner, is gone.
- On two sets of 22 unseen invented packs it read 77% to 86% of the values, but filled in a wrong name or strength on 3 to 5 packs, more than the limit set before (none for typed text, one for pictures). Those faults are fixed, and not measured again on unseen packs. No real strip was tried.
- API: `POST /dawacheck/medicines/read`.
- **The phone has the four screens it was missing.** Check a whole medicine bill in DawaCheck; find the cited clause in your own policy; follow the whole dispute up to the Ombudsman and the hearing; and read a policy schedule, discharge summary or printed prescription.
  They ask the same questions and give the same answers as the web. Not yet tried on a real phone; the Hindi and Marathi wording is unreviewed.
- **On the phone, a rejection letter, policy or paper can be a file** (PDF, photo or text), not only a photo of one page.
- **Read your policy schedule, discharge summary or printed prescription** (ADR-077, on the case page of the web and in BimaNyay on the phone). Each value is shown beside the words of the paper, and is saved with your case only after you tick it. What does not match your case is
  named, for example a policy of another year. Medicines are copied as printed; a line that cannot be read, or a medicine to stop, is shown apart. Handwriting is not read, and the paper is not stored.
- On 21 unseen invented papers it read 78% of the values of policy schedules, 71% of discharge summaries and 93% of prescriptions. One medicine line was left out; that is fixed, and not measured again on unseen papers.
- "Your claim details" can hold the days of the stay and the policy period, and says which paper a value came from.
- API: `POST /kadi/cases/{case_id}/papers/read`; four new facts and two new sources for `/facts`. Migration `0009_facts_from_papers`.
- **DawaCheck knows NPPA's full price list** (ADR-072), on web and phone: 913 ceilings from the general orders in force, 11 before. Each result names the order, its date and the serial number. 759 of them can be compared; for the rest it says why not.
  When a name fits several products, such as amoxicillin 500 mg as a capsule and as an injection, it asks which one. Brand names are still known for 11 products only, so type the ingredient printed on the pack.
- API: `special_pack_order` on a line of `POST /dawacheck/check-bill`; `/dawacheck/benchmark` asks for the form of anything that is not a tablet or capsule.
- **BimaNyay follows the whole dispute** (ADR-076). After your first complaint, say what the insurer answered. You get one next step with its date, the letter for it and the papers to attach. A new reason is answered beside the first one.
- **Can the Insurance Ombudsman take the case?** Each condition is shown with its rule, then your statement, the right office for your state from the official list, and a page of notes to print for the hearing. Nothing of this is saved.
- API: `POST /bimanyay/dispute`. `/bimanyay/follow-up` stays and takes the new answer `ASKED_FOR_PAPERS`.
- **BimaNyay finds the cited clause in your own policy** (ADR-066). Give it the policy as a PDF, photo or text, and it shows the clause word for word with its page, beside what the insurer wrote. If the number
  stands in several places, or number and title do not belong together, it shows that and picks nothing. The policy is not stored.
- **DawaCheck checks a whole medicine bill** (ADR-067). Type the lines or take them from your documents, confirm them, and see the sum paid above the price ceilings, with every line that was not compared and why.
- **DaaviSetu shows where each value comes from and waits for your yes** (ADR-069), on web and phone. It says what is still missing, and the diagnosis, treatment and cost can be left for the hospital.
- **The full standard cashless form** with all 92 fields (ADR-074, web), on our own paper. You fill only the family's part. The 2019 version is used; we could not confirm that it is still in force.
- **After the cashless request** (ADR-069), on web and phone: a draft reply when the insurer asks a question, and a refused request goes to BimaNyay with the details you confirmed.
- **SchemeSetu asks one question at a time** (ADR-068) and gives one clear answer for each scheme: you qualify, you do not, or the one step that decides it. It adds what to carry, what to ask, a page to print, and what to do when refused.
- **A scorecard for every module** (ADR-071), `docs/evaluation/scorecard.md`: what is covered, what was measured, and how old each reference list is. A release stops when a list is past the date for another look.
- API: `POST /bimanyay/policy-clause/find`, `POST /dawacheck/check-bill`, `POST /schemesetu/household-check`; under `/daavisetu/cases/{id}/claim`: `/progress`, `/question`, `/refused`, `/standard-form`.
- **SchemeSetu follows the Maharashtra order itself** (ADR-073), read page by page. A ration card of any colour counts; without one it names the certificate to bring. It asks about the special groups, says that a family
  is in one scheme only and is checked for PM-JAY first, and names the complaint committees after a refusal.
- **Look for a treatment in Maharashtra's list** of 2,399 (web), in English, Hindi or Marathi. It shows the closest entries as printed, with number and page. An entry is not an approval, and the list has no amounts.
- **The phone app asks the scheme questions one at a time**, gives the same answers as the web, and can share a page for the help desk.
- API: `POST /schemesetu/treatment-search`; `in_maharashtra_special_group`, new steps, papers and places in the household check; `maharashtra_special_group` in `/eligibility`.
- **BimaNyay works out a part payment from your policy's limits** (ADR-061), on web and phone. Write the room limit, the days and the co-payment, and it shows step by step what they would cut from your bill, next to
  what the insurer cut. Policies differ in which charges a room limit lowers, so each way is shown. The lines come sorted from BillNyay, and you can change a group.
- The part-payment panel also works out a deductible, a limit on the claim, a limit on one item, and two rooms at different rates (ADR-062). Before, two rooms were added together, which could hide one above the limit.
- The rejection-letter reader finds the insurer's name, the letter's date and the policy clause more often, and mixes them up less with a third-party administrator, the Ombudsman's office or the dates of other events. On 36 unseen invented letters it read 87% of these three facts, 55% before.
- It also finds the claimed, paid and refused amounts in more letters (ADR-063): rows such as "Estimated cost", totals in a table, and more sentences. On 36 other unseen invented letters it read 86.2% of the amounts, 43.1% before.
- It reads the claimed amount in more wordings: "bills amounting to", a cashless request or estimate in Hindi and Marathi, numbered forms, and a total row such as "TOTAL (Rs.)". Not yet measured on unseen letters.
- It picks the insurer's stated reason much better (ADR-064), and the sentences offered to choose from come in a better order. On 36 more unseen invented letters the reason was right in 30, wrong in 3 and left to you in 3; before, 11, 5 and 20.
- **More personal details are masked** before text is stored or sent to the language model (ADR-065): names, record numbers, phones and home addresses that have no usual label. On 36 unseen invented documents 29% of the personal details still passed, 70% before. Masking lowers what is sent; it is not anonymisation.
- API: `limit` and `days` on a bill line, `deductible` and `claim_limit` in `policy`; `line_days`, `room_days_found` and `round_sum` in the answer, and more figures in each step.
- API: `kind` and `group` on a bill line and `policy` in `POST /bimanyay/deductions/match`; `calculations`, `groups`, `room_check` and `whole_percent` in its answer.
- **BimaNyay asks for one missing fact at a time** (ADR-060), on web and phone. After a check it asks only what can still change the result, puts your answer in the form and checks again. "I am not sure" goes to the
  next question. When no answer in the app can change the result, it says so, and says what to find out next.
- API: `open_questions` in the denial check.
- **BimaNyay uses what the rejection letter says, once you confirm it** (ADR-059), on web and phone. The amount paid and the clause now count: a part payment stops the "refused in full" grounds, amounts that do not
  add up are asked about, and the clause is printed in the letter to the insurer. The check screen also proposes answers (which waiting period, which limit and its size, whether the hospital keeps the missing papers,
  whether fraud is alleged), each with its sentence. Nothing is used until you say it is right.
- If the insurer's words point to another type of rejection than the one chosen, the app asks you to check the type.
- API: `answers` in the letter-reading response; optional `paid_amount` and `policy_clause_text` in the denial check.
- **A claim refused for a late report or for missing papers now gets a ground** (ADR-058). Since 5 September 2024 IRDAI says no claim may be rejected or closed for either reason. It is used only if nothing was paid
  and the insurer's letter is from that day or later.
- `data/legal_sources/`: for every BimaNyay rule and deadline, the official text, its link, the clause and the page.

### Changed
- On the phone, the dispute path replaces the old follow-up letter. `POST /bimanyay/follow-up` stays for phones with an older version.
- **DaaviSetu no longer fills empty boxes by itself** (ADR-069). `POST /daavisetu/cases/{id}/claim` refuses a sheet with a value nobody confirmed. **Release the server and the phone app together:** phones with an older version
  get a refusal for the cashless sheet. Sheets made before must be checked once more before they can be downloaded.
- **Every DaaviSetu PDF is read back before you get it.** If a value came out wrong, cut off or not at all, there is no file, and the message names the box.
- **DawaCheck gives a price only when ingredients, strength, form and release form all agree** (ADR-067). A combination is no longer priced as one of its parts, so more medicines are asked about or not compared.
- On the phone all requests that wait for a connection share one queue. A cashless sheet the server refuses is shown, not dropped, and its values can be put back. The Android bundle is about 216 KB smaller (ADR-070).
- **Every number in an AI-drafted letter must have a source** (ADR-056). Before, only numbers next to a known word such as Rs, days or Section were checked. An attachment that does not
  exist, an unnamed study and an unnamed guideline now also stop a draft. The person then gets the standard letter.
- **The letter to the hospital is compared with the audit line by line** (ADR-056). If a figure differs, no letter is handed over.
- **A hospital bill alone no longer gets an appeal against an insurer.** With a model key set, the model wrote one against a rejection nobody had made. The person now gets the letter with
  questions for the hospital. A rejection letter without a treatment or a reason gets the standard letter.
- A BimaNyay check without a case keeps one saved record for each policy number, not one for every check.

### Fixed
- **Uploads from the phone app work again.** Scanning a document and reading a rejection letter failed on every phone since 1.0.0-rc.3, 1.2.0 included: the app's network code refused the file before anything was sent. Phones need a new version of the app.
- The phone app checks a denial only when the eight details the web asks for are there, and names what is empty. Before, a missing policy age was sent as 0 years, and a missing reason or treatment left a gap in the letter.
- In the dispute path on the web, an amount that cannot be read is refused instead of the earlier amount being sent silently, and a plan is shown only for the answers it was made for.
- The name of a medicine that is not in the price list was written to the server log. The log now keeps only the route and the status.
- A refused form on the web showed raw code instead of the sentence for the person.
- On the phone, an amount typed with commas ("1,20,000") was sent as 1. It is now read whole, and text that is not an amount is refused with a message.
- **Letters about a late claim quoted a circular that was replaced in 2024.** It is now used only for letters from before 5 September 2024.
- The Bima Bharosa date was counted with 15 days, which no source supports. IRDAI gives the insurer two weeks, so it is 14 days, and the text no longer calls it a review by IRDAI. The web page also showed 15 days for the grievance officer until a date was entered; that is 14 too.
- The letter to the hospital keeps the paise. ₹899.75 on the bill was written as ₹900.
- Most AI drafts were refused because they ended with "[Your Name]". The closing is now written by code.
- **Hindi and Marathi PDFs showed black squares instead of text**, and "₹" was a square in every language (ADR-057). BillNyay letters and DaaviSetu's information sheet now use a bundled font, and their text can be copied and read aloud. The page number no
  longer overlaps the footer note.
- The diagnosis check called "Appendicectomy", "Lap Chole", "LSCS" and "PTCA" a possible inconsistency. It now reads them as the operations they are.
- AI letters in Hindi and Marathi could state an IRDAI rule backwards ("must not be clear"). The rule is now quoted in English.
- Correct Hindi and Marathi drafts were never approved, because the judge looked for English headings only.

## [1.2.0] - 2026-12-26

A person can read an insurer's rejection letter and check a whole hospital bill, on web and phone. This release contains
everything in 1.2.0-rc.1 (the rejected-claim flow, listed below it) plus the changes here.

**Before upgrading:** back up the database. The API applies the new migrations, up to `0008_two_billnyay_letters`.

**Limits:** every result is measured on synthetic or team-written documents; no real bill or letter has been tried. The legal
wording and the denial rules have not been reviewed by a practitioner, the Hindi and Marathi text has not been checked by a
native speaker, and the newest phone screens have not been run on a real phone. Do not use it for real patients yet.

### Changed
- **The home page tells its story in pictures** (ADR-052). It is now four screens instead of eleven on a desktop, and under 300 words instead of 1,404: one
  rejection letter followed through four steps, then five papers to choose from. The reference counts and the language notes moved to Help.
- **Platform, How it works, Security, About and Help are now one page, Help and privacy** (ADR-052). It starts with a search box, shows where your data goes
  as a picture, and keeps every limit, control and source that was published before. The menu has two links, My cases and Help and privacy. Old addresses
  still work and lead to the right part.
- **My cases shows your cases first** (ADR-052), each as a card with a ring for the days left before it is erased. A new case starts from the same five papers as
  the home page, with the upload box beside the picture. Cases that end within 14 days are marked and always listed. The grid of tools is gone.
- **The footer is a short strip**: one row of links, one note and the legal line. It listed four links twice and was as tall as a screen.

### Fixed
- **Writing the letter to the hospital replaced a saved appeal to the insurer**, and the claim pack then called it an AI-written appeal. A case now keeps both letters, each
  with its own PDF, its own file in the claim pack (`07_letter_to_hospital.txt`) and its own place in the timeline and reports. Needs migration
  `0008_two_billnyay_letters` (ADR-055).
- **A letter to the hospital could stay on screen after the audit had changed.** It is now removed when you run the audit again, answer a question about a line or
  change a tick (ADR-054).
- **Bills with a code beside each item mostly got no CGHS rate.** "SR1040 Serum Urea" is now read as "Serum Urea", and a tax code (HSN, SAC) behind the name is
  left out too. Names that only look like a code stay, such as "CA125" or "Dolo 650". Bills added earlier must be added again (ADR-053).
- **On bills that print the rate before the quantity, the two were swapped**, so an overcharge could look fair. The heading of the table now decides, and when it does
  not tell, the app asks (ADR-053).
- **"RBS 100" and "HIV 400" were left out of a bill without a word**, because short names counted as noise. Twelve common tests with three letters are now read on
  bills (ADR-053).
- **Many bill lines with a date in front got no CGHS rate.** "ECG" was compared and "06/09/2026 ECG" was not. The date is now left out when the rate is
  looked up, and stays in the name you see (ADR-051).
- **Totals carried from page to page, and page numbers, could count as charges.** "Carried forward 1500" and "Page 2 of 3" are now left out. On a badly
  read scan a carried total can still be counted. Bills added
  earlier must be added again (ADR-051).
- **The PIN code of the hospital was counted as a charge.** "City Hospital, Pune 411001" added ₹4,11,001 to the bill, because only addresses with a word
  such as "road" or "nagar" were recognised. City and state names, and "hospital" or "clinic", are now recognised too. Bills added earlier must be added again.
- **Two X-rays on one line could be called an overcharge for one.** "Chest X-Ray PA view 2 nos" was compared with the rate for a single X-ray. Counts
  such as "2 nos", "2 films" and "2 units" now multiply the rate.
- **The follow-up letter could say that nothing had changed when you had added a new detail**, such as more years of coverage. It now says that you
  are giving details that were not in the earlier letter. On the phone you can now also change the type of rejection in the follow-up.
- **The follow-up letter gave up a good argument when the insurer only changed its reason.** It now keeps that point as the answer to the earlier
  reason, and gives it up only when your new facts no longer support it.
- **"Rs. 6.75 lakh" in a rejection letter was read as 6.75.** The letter reader now applies thousand, lakh and crore units in
  English, Hindi and Marathi, and leaves the amount blank when the unit is unclear ("6.75 L", "4-5 lakh"). "10 lakh, 50 thousand" is read as one amount.
- **AI-drafted BillNyay letters can no longer carry invented details** (ADR-040). Every amount, number, date, law,
  court case, doctor's opinion and concession must come from the document or from verified law; otherwise the draft is
  discarded and a standard letter is used, with a notice. Only verified law reaches the model, and a failed AI call no
  longer invents the insurer's reason ("DEN-999").
- **The Ombudsman statement cited the wrong rule.** It is now rule 13(1)(b), read from the official text. The insurer's
  reply period is 14 days, not 15, and a missed year now explains that a late complaint may still be accepted (rule 14(4)).
- **Names and contact details reached the AI service.** Masking now covers "Dear Mr. ...", "Policyholder:", "Member
  Name:", address blocks, dates of birth, spaced phone numbers and more, in three languages.
- **Consent now says what happens**: Groq, the United States and 90 days. Without consent no text leaves the server.
- **A rejection letter was added to the hospital bill total**, and the total was printed as the disputed amount.
- **Deadlines and dispute letters never reached the claim pack.** Both apps now link them to the open case.
- **Two uploads at once** could mark the first as failed although it was saved.
- Stand-alone dispute records now expire like cases; original file names are no longer stored; medicine names,
  denied procedures and database values no longer reach the logs.
- **The DaaviSetu PDF was titled as an IRDAI standard form.** It is now an information sheet that says it is not one.
- The demo safety rules missed plurals ("seizures").

### Added
- **The bill result starts with what to ask the hospital** (ADR-054). The biggest amount comes first, each point has one plain question and a tick box, and the letter
  asks only about the points you tick. You can also tick a line that has no CGHS rate and ask what it covers. No AI is used for this letter. All lines are shown in
  three groups: above the CGHS rate, compared and not above it, and not compared. Web and phone, in three languages; the Hindi and Marathi need a native speaker's check.
- **Scanned PDFs, bills with two lists side by side, and poor phone photos are read** (ADR-051). A scanned PDF gave no lines before; now up to 6 of its pages
  are read (`OCR_MAX_PAGES`, 3 before) and the app says how many were not. A photo is cut to the page, evenly lit, turned the right way up and levelled first,
  in memory only. On 48 unseen invented bills, 73% of the lines are read (31% before) and wrong amounts fell from 28 to 5: 94% on
  digital PDFs, 63% on scans and photos. No real bill has been tried. Handwriting is not read. Bills added earlier must be added again.
- **BillNyay puts an operation next to what was billed with it** (ADR-050). The CGHS rate for an operation is one price for the whole stay, so the app now
  adds the theatre, anaesthesia, room, medicines and other lines that price counts in, and compares the sum. Implants, tests and personal items are
  listed apart. The letter asks the hospital what its price includes. Web, phone and claim pack, in three languages.
- **Bills written in Hindi or Marathi are read** (ADR-049). Their lines were dropped before. They now get the same comparison, kinds and questions as
  English lines, and the app shows how it read each one. A line with a word it does not know is not compared. The word list has not been checked by a
  native speaker. Bills added earlier must be added again.
- **BillNyay shows where the money went**: each bill line gets a kind (room, doctor visits, treatment, tests, medicines, supplies, implants, fees) and
  the audit adds up each kind. A line that cannot be told is "not sorted". Web, phone and claim pack, in three languages (ADR-048).
- **A section total is no longer counted as one more charge** when it equals the lines above it ("Lab Total 1500"). Bills added earlier keep it until
  they are added again (ADR-048).
- **BillNyay asks about problems that need no rate list**: the same line twice, lines that do not add up to the total, more days than the stay, and
  care billed next to a package. Each is worded as a question, with the lines and the sum, and the app says when it could not check something. The
  questions are also in the claim pack and in the letter to the hospital that is written without AI. Web and phone, in three languages (ADR-047).
- **BimaNyay has rules for three more types of rejection**: a waiting period, missing documents and items called non-payable. It asks up to two
  extra questions and says when a waiting period should have ended, when it does not apply after an accident, and when the insurer had to collect
  the papers from the hospital. For non-payable items it only asks questions, because no list still in force was found. The letter reader suggests
  these types. Web and phone, in three languages (ADR-045). Not reviewed by a lawyer.
- **BimaNyay covers a refused cashless request, charges called too high, and a sub-limit or co-payment.** For a limit it works out the largest
  deduction that limit can explain, and says so when the insurer took more without giving another reason. For a refused cashless request the
  letters no longer call it a refused claim, and the app asks about a claim for repayment. For high charges it only asks questions, and warns
  against sending the CGHS comparison. Web and phone, in three languages (ADR-046). Not reviewed by a lawyer.
- **BillNyay uses the CGHS rate for your hospital.** It asks for the city, the type of hospital and the ward ("I don't know" is allowed) and
  uses the government's own rate for them. What you do not say is assumed and marked as assumed, on screen, in the letter and in the claim
  pack. Web and phone, in three languages (ADR-044).
- **BillNyay asks how many visits, days or eyes a bill line covers** when the CGHS rate needs it and the bill does not say. The number can be
  changed or removed, and the letter and claim pack say it came from you. Web and phone, in three languages.
- **BillNyay compares bills with the full CGHS list**, 1,998 rows instead of 48 names. When a line could mean several rows the app shows
  them and asks; you can pick one, say none fits, or change your answer later. Every result, the letter and the claim pack name the row and its
  code. Web and phone, in three languages (ADR-043). CGHS rates still do not cap private hospitals.
- **BimaNyay uses each rule only for letters it was in force for.** The 60-month protection needs a letter from October 2024 or later, and the
  rule about naming policy terms one from 29 May 2024. Without the letter's date the app asks for it instead of stating a ground (ADR-042).
- **Your claim details come back.** What you confirm from a letter or type into BimaNyay or DaaviSetu is saved with your case and
  fills in the forms next time, on web and phone. You can see, change and remove each one, and it is deleted with the case. The
  follow-up letter can now be written days later. The consent text names the policy number and the illness (ADR-041).
- **You can pick the insurer's reason from the letter.** When several sentences could be the reason, the app shows up to
  three and asks, instead of naming one and often being wrong. The suggested rejection type follows the sentence you pick.
  Web and phone, in three languages.
- Download, print and an optional name (kept on the device) for the three BimaNyay letters on the web.
- A fixed line to call 108 or 112 beside every upload.

### Fixed (earlier)
- **The part-payment panel could show an old answer** after the refused amount changed, or when a reply arrived
  after the bill had been edited. An answer is now shown only while its inputs are still on screen.
- **A bill row kept its serial number in the item name** when the description opened with a single
  letter ("5 X Ray Chest"). "X Ray", "C Arm" and "C Section" rows now drop it; "2 D Echo" keeps its number.
- **CHIEF-02: "Paracetamol IV" was read as a procedure.** A drug name followed by a route (IV, IM, SC)
  is now a medicine, so DawaCheck no longer reports "no medicine in the case". A leading route
  ("IV Cannulation") is still a procedure.
- **The offline hospital-bill query was judged as a denial appeal.** The Judge scored it against a
  denial code, a clinical section and a statutory section it has no reason to carry, so a correct letter
  could show "Automated check suggests revision". `run_judge_agent` takes `letter_kind`; the bill query
  is now checked for itemised amounts, a request for a written explanation, the CGHS "reference, not a
  cap" statement, leftover placeholders and stray denial wording. The default is unchanged.
- **CHIEF-05: amounts on the case overview had no rupee sign** ("Potential savings 46750"). Rupee
  amounts in a stored check summary now show as ₹. The appeal download button no longer says "signed":
  the PDF carries a tamper-check code, not a legal signature. (The API already refuses to start in
  production with the default signing secret.)
- **REG-03: the 5 percent above the NPPA ceiling is now explained.** It is an allowance for GST, not an
  NPPA rule, and the explanation says where the rate comes from and that it has not been checked
  against the notification.
- **REG-02: letters no longer call 30 days an IRDAI mandate.** The offline letters (English, Hindi,
  Marathi) and the drafting prompt ask for a written reply within 30 days of the letter instead. The
  rule's source (regulation 27 of the 2016 Regulations) was repealed in 2024 and is unverified.

## [1.2.0-rc.1] - 2026-12-14 (candidate, not released)

The rejected-claim flow, end to end. Everything below is measured on synthetic or team-written data. The legal
wording and the 14 new denial rules still need a practitioner's review (`docs/validation/denial-rules-review.md`);
Hindi and Marathi text is machine-translated and unreviewed.

### Added
- **Read the rejection letter** (`POST /api/v1/bimanyay/denial-letter/read`): the insurer's letter (PDF, photo or text) is
  read in memory and discarded. Each value (policy and claim number, letter date, amounts, stated reason, clause) is shown
  with the words it came from; nothing reaches an appeal until the person confirms or corrects it (ADR-038).
  An optional model pass can only add an exact quotation from the letter, after names and numbers are masked.
- **Web and mobile screens** to upload or photograph the letter and check what was read.
- **New denial paths:** not medically necessary, and exclusion clause, with an **evidence checklist** of documents that may
  help and who can supply each.
- **Deadlines:** English, Hindi and Marathi timeline; India-time dates; a calendar (`.ics`) file on the web; local phone
  reminders on mobile (`expo-notifications`); a "What to do today" card on the web.
- **Follow-up letter** (`POST /api/v1/bimanyay/follow-up`): says what changed after the insurer's reply and repeats no
  ground the new facts do not support. Stateless.
- **Mobile action tracker** on the BimaNyay screen, as on the web.
- Landing page, README and demo guide lead with the rejected-claim flow; `docs/operations/hosting-options.md`
  compares three single-server options (nothing bought).

### Changed
- Claim number and letter date now flow into all three appeal drafts. API additions are additive (`docs/api/openapi.json`).

### Not verified
See `docs/planning/week-2026-12-14-review.md`.

## [1.1.0] - 2026-12-11

Fixes from a read-only audit of 1.0.0 (report: `docs/evaluation/audit-2026-12-11/`). No new
features. Every result is still measured on synthetic or team-written data, and the legal
citations have not yet been reviewed by a qualified practitioner.

### Fixed
- **The Ombudsman deadline could be later than the real one.** BimaNyay counted the Insurance
  Ombudsman's one-year limit from the dispute start date, and the web and mobile apps always sent
  today. Rule 14(3)(b) of the Insurance Ombudsman Rules, 2017 counts it from the insurer's reply.
  `POST /api/v1/bimanyay/timeline` takes an optional `insurer_reply_date`, both apps ask for it,
  and without it the result says the real deadline may be earlier. A passed limit is shown as
  overdue at any stage.
- **The ICD-10 check called a bill "consistent" when only one procedure matched.** An
  appendicitis bill that also billed a cholecystectomy read as consistent. The check now reports
  `mixed` and names the procedure the reference expects for a different diagnosis.
- **Impossible figures produced appeal letters.** A tenure that was not a number gave a "grounds
  found" letter saying "nan years", and a denied amount larger than the claim went into the letter
  unchecked. `/bimanyay/analyze` now refuses them (422).
- **Free-text denial categories** such as "pre-existing disease" now reach the moratorium rule
  instead of "no grounds found".
- **Unreadable dates no longer become today.** `/bimanyay/timeline` refuses an unreadable or
  impossible date, a future reply date and an unknown stage (422).
- **The Bima Bharosa portal text** shortens the quoted insurer reason instead of cutting off the
  request at the 2,000-character limit.
- **Two different operations are no longer offered as duplicates** (for example appendectomy and
  cholecystectomy), which could drop a bill line from the audit. Entity-resolution evaluation:
  zero false merges, merge precision and recall unchanged.
- **The offline bill-query letter** no longer asks the patient to fill in insurer-denial details
  (`letter_kind` on the appeal response).
- **Mobile:** a refused form is shown to the user instead of being queued for offline retry.

### Changed
- The moratorium ground states the patient's tenure and "no fraud alleged" answer as the
  patient's own reading of their documents, not as established fact (English, Hindi, Marathi).
- The appeal grounding check now reads "paragraph N" citations, so an invented paragraph number
  is flagged.
- API compatibility: additive fields and the new 422 rules are listed in
  `docs/api/compatibility.md`. Hindi and Marathi strings added in this release are machine
  translated and unreviewed.

## [1.0.0] - 2026-12-11

First stable release. It contains everything in 1.0.0-rc.1, rc.2 and rc.3, plus the
changes listed here. It is the first release under AGPL-3.0-only; up to 1.0.0-rc.3 the project was MIT.
Every result the system reports is measured on synthetic or team-written data; no clinician,
lawyer or native-speaker review has been done yet (see `docs/evaluation/`).

### Security
- **The security workflow now audits everything the API image installs**, not just
  `apps/api/requirements.txt`: the six domain packages, the `kadi[semantic]` extra and the CPU
  constraints, from a freeze so that `torch 2.7.1+cpu` and setuptools are not skipped. It is
  blocking, and nothing is ignored.
- **torch 2.7.1 → 2.14.1, torchvision 0.22.1 → 0.29.1** (CPU builds, `constraints-cpu.txt`). This
  clears nine torch advisories, among them PYSEC-2026-2286 (`weights_only` unpickler bypass).
  EasyOCR reads the same text from the four sample documents on both versions (identical text
  and segment counts; mean confidence within 0.001), and the kadi and package tests pass in the
  new image.
- **setuptools raised to >= 84.1.0** in the API image. `python -m venv` seeded 79.0.1 into the
  venv (PYSEC-2026-3447, GHSA-xmj3-9gf7-h52w).

### Changed
- **Licence: MIT → AGPL-3.0-only** for versions after 1.0.0-rc.3 (ADR-037). Root and package
  `LICENSE` files, package metadata, the image label, READMEs and the web app's footer and
  disclaimer are updated; a root `NOTICE` records the copyright and licence history. Releases up
  to 1.0.0-rc.3 remain available under MIT. This also aligns the project with PyMuPDF, a `kadi`
  runtime dependency licensed AGPL-3.0.

## [1.0.0-rc.3] - 2026-12-10

Third release candidate. The release of 1.0.0-rc.2 stopped at the web image's scan gate before it
was signed or tagged: the `node:20-alpine` base image ships npm 10.8.2, which bundles
cross-spawn 7.0.3 (CVE-2026-137199) and tar 6.2.1 (CVE-2026-59873), both critical. The app's own
dependencies were not affected (cross-spawn 7.1.2).

### Security
- The web runtime image no longer contains npm, npx, corepack or yarn. It starts with
  `node node_modules/next/dist/bin/next start -p 47100 --hostname 0.0.0.0` (same as
  `npm run start`); `docker-compose.demo.yml` and `docker-compose.stack.yml` use the same command.
  The development compose file runs the build stage, which keeps npm.

### Release workflow
- Both images are scanned in every run (`fail-fast: false`); in rc.2 the API image job was cancelled
  before its scan. Nothing is tagged unless both pass.

Everything else is as in 1.0.0-rc.2 and 1.0.0-rc.1 below.

## [1.0.0-rc.2] - 2026-12-10

Second release candidate. The release of 1.0.0-rc.1 stopped at its scan gate before anything was
signed, tagged or published: the API image carried sentence-transformers 4.1.0, which has a
critical remote code execution vulnerability (CVE-2026-68770, fixed in 5.6.0).

### Security
- `kadi[semantic]` now requires `sentence-transformers>=5.6.0,<7.0.0` (was `>=4.1.0,<5.0.0`). The
  optional IndicSBERT signal stays off unless `KADI_SEMANTIC_MATCHING=true`. Its tests with a fake
  encoder pass on 6.3.0; the tests against the real model (opt-in) were not run.

Everything else is as in 1.0.0-rc.1 below.

## [1.0.0-rc.1] - 2026-12-10

First release candidate, and the first run of the release workflow. Everything since 0.2.0 is
below. A student project: no practitioner, clinician, legal or native-speaker review has been
done yet, so nothing here is medical, legal or financial advice.

- **Installing:** the Python packages are now `arogyarakshak-kadi`, `arogyarakshak-billnyay`,
  `arogyarakshak-daavisetu`, `arogyarakshak-bimanyay`, `arogyarakshak-schemesetu` and
  `arogyarakshak-dawacheck` (imports unchanged). Images: `ghcr.io/viraj281105/arogyarakshak/api`
  and `.../web`. Verify any file or image with `gh attestation verify` (see `docs/development/releasing.md`).
- This candidate is not published to PyPI or npm.

### Tagged releases (2026-12-10, ADR-036, branch `release/publishing`)

- `release.yml` (replaces `supply-chain.yml`): a release tag on `main` with green CI builds, scans,
  signs and attests the API and web images, builds the Python and npm packages and an optional
  test-signed APK, and creates a GitHub Release. PyPI and npm publishing are opt-in. Actions are
  SHA-pinned. How to release: `docs/development/releasing.md`.
- **Breaking for installers:** Python distributions are renamed `arogyarakshak-<module>`
  (`pip install -e packages/kadi` still works; imports are unchanged).
- billnyay declares `reportlab` and ships its data files; kadi stops shipping its OCR tests; every
  package carries its MIT LICENSE.
- npm manifests for `@arogyarakshak/design-tokens`, `api-client` and `i18n`.
- Web: `NEXT_PUBLIC_API_URL=same-origin`.

### BimaNyay denial outcomes (2026-11-25, ADR-033, branch `phase/stabilization`)

- **Breaking:** `is_wrongful_denial`, `reversal_probability_score` and `probability_basis` are gone. The result
  has an `outcome` (grounds found, more information needed, no ground found), `information_needed` and
  `questions_for_insurer`; the request accepts `fraud_alleged` and `policy_clause_cited`.
- A ground is stated only for the 60-month moratorium with no fraud alleged, or a letter that names no policy
  term. Provisions cited were read from irdai.gov.in.
- Drafts allege nothing without a ground, and no longer claim a missed deadline, demand a 15-day window or ask
  for penal interest.
- Web, mobile, read-aloud and public page updated. Migration `0005_denial_outcome`. Evaluation scores fell
  against unchanged gold labels; baseline rewritten. No practitioner review.

### Dated reference prices (2026-11-25, ADR-032, branch `phase/stabilization`)

- BillNyay uses CGHS rates effective 13 October 2025 (NABH, Tier I), each row cited. Vague names are no longer
  compared; procedure results say implants are extra; the hardcoded fallback rates were removed.
- DawaCheck uses the NPPA ceilings of S.O. 1575(E), effective 1 April 2026 (11 formulations). Flags only above
  the ceiling plus 5% GST; no strength scaling; modified-release and oral pantoprazole are not compared; stored
  brand mappings no longer supply prices. New response fields `max_price_with_gst`, `notification`,
  `reference_outdated`.
- Web, mobile, claim pack, public pages and the demo bill updated; unsupported generic-dispensing and
  bioequivalence statements removed from mobile. Evaluation sets relabelled and the baseline rewritten.

### Stabilization, accuracy disclosures and cleanup (2026-11-25, branch `phase/stabilization`)

- Bill audit results (web, mobile, claim pack) now say the CGHS rows predate the 13 October 2025 revision and do
  not cap what private hospitals charge other patients. Medicine price results say the ceilings are undated and
  partly older than the April 2026 NPPA revision. The values themselves are unchanged.
- Removed unsourced Jan Aushadhi prices and savings percentages from DawaCheck results.
- The denial result no longer reads as odds or a finding of illegality in English, Hindi or Marathi, including
  read-aloud; mobile shows the rule score out of 100.
- Added a link to the Bima Bharosa portal beside the second-tier appeal draft (web and mobile).
- Kubernetes manifests accept the optional Gmail secrets.
- Removed superseded web components and styles, three one-off issue scripts and the unused
  `@shopify/flash-list` mobile dependency.
- Corrected stale statements in current documents. Added the business strategy
  (`docs/business/BUSINESS_STRATEGY_2026-11-25.md`) and the cleanup record
  (`docs/operations/cleanup-and-stabilization-2026-11-25.md`).

### Dependency security updates (2026-11-25, branch `security/dependency-triage`)

- Mobile build tooling: `shell-quote`, `node-forge`, `@xmldom/xmldom` (override), `brace-expansion`, `undici`, `compression`.
- Root and web development tools: `basic-ftp` proxy chain, `typescript-eslint`, `zod`.
- Still open: 17 mobile advisories that need an Expo SDK upgrade (`docs/operations/dependency-triage-2026-11-25.md`).

### Wave 3, Milestones 3 and 4: public site, workspace and sign-in (2026-11-24, branch `wave3/m3m4-integration`)

Both milestones were signed off by the maintainer. Handoffs: `docs/superpowers/handoff/wave3-m3-public.md`, `wave3-m4-workspace.md`.

#### Added
- **Public site:**
  - a new landing page ("Healthcare deserves transparency.");
  - `/platform` and six `/platform/<module>` pages (static, `dynamicParams = false`);
  - `/how-it-works`, `/security` (implemented controls only, each with its source), `/about`, and `/help` (a searchable FAQ);
  - copy in `components/public/copy`, with Hindi and Marathi as UNREVIEWED stubs.
- **Sign-in:**
  - pages `/login`, `/register`, `/forgot-password`, `/reset-password` and `/verify`; reset and verify read `#token=` and strip it from the address bar;
  - an account menu in the header, loaded on first use;
  - `lib/apiFetch.ts`, which sends the session cookie, and an SSE stream with `withCredentials` for owned cases.
- **Workspace:**
  - the `/app` case desk: the server list for accounts, `sessionStorage` guest cases (D2) and "Keep in my account";
  - `/app/case` with insights, timeline, an SVG evidence graph with a table alternative, and the documents kept;
  - `/app/case/<module>` and `/app/case/reports`;
  - `/app/settings`, with change password, delete account and reduced motion.
- `packages/api-client`: `accounts.ts` and a `credentials` option.

#### Changed
- The header switches to the drawer below 1280 px. Public routes have one source, `components/public/publicRoutes.ts`.
- `HomeWorkspace.tsx` and `useCaseSession.ts` were replaced by the new workspace files.
- Every web route is now under 170 KB, and `KNOWN_VIOLATIONS` is empty (`/app` went from 182.84 to 166.27 KB).
- `docker-compose.yml` passes `CORS_ORIGINS`, `AUTH_TRUSTED_ORIGINS` and `SESSION_COOKIE_SECURE` to the API.
- The registration response no longer suggests a password reset, which needs email the server cannot send yet.

#### Not done / open
- Mobile sign-in and owned-case downloads (M7).
- Native-speaker Hindi and Marathi.
- A screen-reader pass, and every page checked at every width.
- D1a and the email channel.

### Wave 3, Milestones 1, 2 and MA: UX architecture, design foundation, user accounts (2026-11-24, branch `wave3/integration`)

Plan `docs/superpowers/plans/2026-11-23-wave3.md`; audit and screen inventory `docs/design/wave3-ux-architecture.md`.
Checks on the merged tree: 2,369 passed, 9 skipped, 0 failed (one pytest run); 6/6 import contracts; web 256 tests,
mobile 215 tests and root 75 tests pass; the web build and both bundle budgets pass.

#### Added
- **User accounts (ADR-026)**
  - Register, login and logout; `me`; password change; verification and reset flows (mail transport `disabled`); account deletion that erases owned cases.
  - `GET /api/v1/kadi/cases` and guest-case claim.
  - Sessions: scrypt hashes; DB-stored hashed sessions; an httpOnly `__Host-` cookie with an Origin check for web; Bearer for mobile.
  - Login throttle per account and IP; atomic claim and single-use tokens.
  - Migration `0003_accounts`.
- Web foundation:
  - Navy/teal design tokens with AA contrast tests in both themes, and eight evidence-state tokens.
  - `lucide-react` icon map.
  - Component primitives: EvidenceBadge, DataTable, SVG charts with table alternatives, drawers and dialogs, state components, and a Ctrl/Cmd+K command palette.
  - A dev-only `/primitives` gallery.
- Mobile foundation: native primitives with the same evidence vocabulary, a contrast test over every shared-component colour pair, a glyph icon map and a dev-only gallery.
- ADR-027: Kadi redaction lives in the dependency-free `kadi.privacy` package; a new import-linter contract and layering tests.

#### Changed
- The case workspace moved from `/` to `/app`, and `/clinical-review` to `/review` (permanent redirect).
- The web bundle budget measures what module browsers download (`noModule` polyfills excluded).
- `next` and `eslint-config-next` upgraded from 16.4.2 to 16.4.6 (seven moderate advisories).
- Mobile filled buttons, the language switch and the offline banner meet AA contrast.
- A case created while signed in is owned and returns `access_token: null`; owned cases refuse case tokens.
- `kadi.parse_document` is loaded lazily.

#### Not done / open
- D1a: whether derived figures may outlive the 90-day purge.
- The email delivery channel; email squatting stays possible until it exists.
- The M3–M9 UI work, including sign-in pages and authenticated downloads for owned cases.
- Hindi and Marathi copy for the new labels.
- No device testing for mobile.

### Wave 2: Devanagari OCR, retrieval, context metrics, localised letters, platform tests, matcher fixes (2026-11-22, branch `wave2/integration`)

Plan `docs/superpowers/plans/2026-11-21-wave2.md`. Combined suite: first combined run on the integrated branch: 2,237 passed, 1 failed, 9 skipped; the one failure was a test expectation changed by stream G's intended 500-handling fix, since updated (its file now passes, 5 passed); a full re-run was started and is not yet reported here.

#### Added
- Kadi: `pdf_text_quality.assess_text_layer` (clean / corrupted / not_devanagari), `OCR_LANGUAGES` (default `en`), a bounded OCR path for corrupted PDF pages (one job at a time, page cap, time budget, raster limits), `scripts/fetch_ocr_models.py` and `scripts/devanagari_ocr_baseline.py`; `kadi.retrieval` (BM25, chunking, per-case in-memory index); `kadi.injection` v2 (confusable folding, invisible-character handling, bounded patterns).
- SchemeSetu: `ranking`, `citations` (`verify_citation`), `explain_i18n` (hi/mr, UNREVIEWED). BimaNyay: `catalogue` (en/hi/mr grounds and violation text). BillNyay: `matching` (whole-word, modifier/ambiguity refusal, synonym table).
- API: `services/case_context.load_case_entities`, `telemetry/context_metrics`, evaluation harnesses `retrieval` and `context_reuse` (gate: DPR and counts), 507 for a full disk during upload.
- Platform: k6 scripts, chaos tests, Kyverno/Rego/Python policies with a shared fixture corpus, `supply-chain.yml` (semver tags on `main` only), `load-test.yml`, `policy-test.yml`, `terminology-audit` CI job, `.github/dependabot.yml`, ADR-025 (PROPOSED).
- Datasets (all SYNTHETIC): `retrieval_*`, `context_reuse_synthetic`, `injection_redteam_synthetic`.

#### Changed
- A PDF page whose text layer is corrupted is no longer trusted; under the default `en` it is skipped and reported (`partial`), and ingestion shows partial documents in the case warnings and final status.
- OCR readers never download weights at request time; the API image bakes them at build time (`OCR_BAKE_LANGUAGES`, default `en`).
- Hindi/Marathi appeal letters no longer contain English grounds text (English output unchanged, golden-tested).
- Injection detector returns pattern names instead of matched text; extraction warnings and logs carry no document text.
- Unhandled 500s now carry `X-Request-ID` and hardening headers; 500/429 payloads include `message`; the 500 log line names only the exception type.
- BillNyay line matching refuses ambiguous or qualified lines instead of guessing; DawaCheck refuses combination products it cannot price.
- Test database is per process (`test_temp_<pid>.db`).

#### Fixed
- Injection-detector regexes were quadratic (20.5 s for 96k characters, introduced with the earlier multilingual QA work and already on `main`): now bounded.
- The regression-gate baseline was regenerated: it now also covers retrieval and context reuse and records the matcher and letter improvements.

#### Known issues
- Not run on GitHub CI; k6, cosign and syft were never executed. OPA 1.22.4 and Kyverno CLI v1.19.0 were run locally against the official images (all fixtures pass); Kyverno 1.20 removed the legacy ClusterPolicy type the policies use, so migrate to ValidatingPolicy before upgrading.
- No WER/CER for Devanagari OCR; no native-speaker review of any Hindi/Marathi text; retrieval numbers are optimistic (synthetic, self-written, tuned).
- `supply-chain.yml` actions are mutable tags until a maintainer SHA-pins them.

### WS0 Foundation: shared tokens, client, i18n, motion, fonts and CI budgets (2026-11-15, branch `ws0/foundation`)

Spec `docs/superpowers/specs/2026-11-06-foundation-design.md`; shared code is vendored into each app (ADR-022).

#### Added
- Root tooling (`package.json`, no workspaces): `npm run generate`, `npm run check:generated`, `npm test`, `npm run check:web-budget`, `npm run check:mobile-budget`; scripts in `scripts/` (`sync-shared.mjs`, `run-checks.mjs`, `run-tests.mjs`, `generate.mjs`, `generators/`, `checks/`, `build-checks/`, `measure-baseline.mjs`).
- `packages/design-tokens` (`tokens.json` -> `apps/web/app/generated/tokens.css`, `apps/mobile/src/generated/tokens.ts`), `packages/api-client` (typed client generated from `docs/api/openapi.json`) and `packages/i18n` (`Language` type and a `common` namespace of 25 keys), vendored into `apps/web/app/{generated,shared}` and `apps/mobile/src/{generated,shared}`. Never hand-edit those directories.
- Web motion system `apps/web/app/motion/` (`Reveal`, `Parallax`, `ScrollScrub`, `CountUp`, `Magnetic`, `SmoothScroll`, view-transition helper, `useReducedMotion`) and a dev-only `/motion-lab` page (404 in production). New deps `motion` and `lenis`.
- Mobile motion system `apps/mobile/src/motion/` (`Reveal`, `Parallax`, `Pressable`, `CountUp`, `haptics.tap`, `useReducedMotion`). New deps `react-native-reanimated`, `react-native-gesture-handler` (installed, not imported), `@shopify/flash-list`, `expo-haptics`.
- CI: new `foundation-checks` job (root tooling tests and the generated/vendored freshness check, on Node 20); `web-ci` gains the web initial-JS budget (KNOWN_VIOLATIONS ratchet) and a Lighthouse LCP/CLS step on Node 22; `mobile-ci` gains an `expo export` and the Hermes bundle budget of 2,900,000 B. Budgets: `docs/development/performance-budgets.md`; baseline: `docs/development/performance-baseline.md`.
- `.gitattributes` forces LF in the vendored directories.

#### Changed
- Mobile adopts generated design tokens: `apps/mobile/src/theme/colors.ts`, `spacing.ts` derive from `src/generated/tokens.ts`; no hex literals remain in `colors.ts`. Export names and the `ColorPalette` type are unchanged; `radii` gains `xl` (20).
- Mobile colour values aligned to the web value (only one differed): light theme `textMuted` `#8C948E` -> `#6F7771` (darker, better contrast). Dark theme: no differences.
- Fonts are self-hosted and Google Fonts is removed: web uses `@fontsource-variable/*`, mobile uses `@expo-google-fonts/*` with `expo-font` and `expo-splash-screen`. Web font stacks now lead with the `'<Family> Variable'` names and keep a Devanagari fallback (`'Noto Sans Devanagari', 'Nirmala UI', Mangal`). No requests go to Google. Mobile loads the fonts but no component applies them yet.
- Mobile API transport (`apps/mobile/src/api/client.ts`) now delegates to the shared client. A request timeout now reports `status` 0 instead of 408 (no consumer depended on 408).
- Web `fetchDemoStatus` (`apps/web/app/lib/demo.ts`) now uses the shared client: it rejects with an `ApiError` object (not a plain `Error`) and has a 30 s default timeout.
- The 25 `common` i18n keys (appName, `resolution.*`, shared BimaNyay/SchemeSetu/DawaCheck strings) moved verbatim into `packages/i18n`; both catalogues spread them. No wording changed and no Hindi/Marathi text was invented.

#### Known issues
- Every web route's initial JS is above the 170 KB budget (`/` 255 KB gzip ceiling); recorded as KNOWN_VIOLATIONS for WS4 to reduce.
- Landing page CLS is 0.096 against a 0.1 limit (baseline 0), caused by the self-hosted font swap; the Lighthouse CI step may be red on its first CI runs.
- Not run on GitHub yet (workflow, Lighthouse step), not run on a device (mobile motion, fonts). See `PROJECT_CONTEXT.md` section 9 and the handoff.

### Not-found and error pages, page 10 of the per-page design pass (2026-10-21)

#### Added
- `app/not-found.tsx`: a designed 404 (real 404 status, `noindex`, the saved theme) with links home, to the upload and to the reviewer workspace, and an honest note that a case in progress cannot be reopened from a new page load (its access key lives only in the original tab's memory).
- `app/error.tsx`: route error boundary using Next 16's `retry` prop; shows only the server digest as a log reference, never the error message.
- `app/global-error.tsx`: replaces the root layout when it fails; brings its own document, `globals.css` and the pre-paint theme script.
- `components/StatusPage.tsx`: shared layout with the landing page's paper-bill illustration ("No matching row — so nothing is guessed").
- `tests/status_pages.test.ts`.

### Demo banner and controls, page 9 of the per-page design pass (2026-10-21)

#### Fixed
- The DEMO MODE banner was `position: sticky; top: 0` under a sticky header; on phones it slid beneath the header and covered page content. It now scrolls with the page, and a small "Demo" pill (`DemoPill`) stays in the header of `/` and `/clinical-review`, linking back to the banner (tucked under the emblem below 560 px).
- Safety escalation card: the "Urgent" label ran into the rule title in the text ("URGENTPossible…"); a real space now separates them.

#### Changed
- `DemoBanner`: the server's banner text shown verbatim; "What is simulated?" groups the server's list into Simulated and Real.
- `DemoControls`: operator key as a labelled field ("kept in memory only"), scenario cards with the server's title and module, reset as a destructive outline button, one-time credentials as persona cards (tokens are copy-only, never displayed), a hint while no key is entered. Request, confirmation and one-at-a-time logic unchanged.

### Clinical reviewer workspace redesign, page 8 of the per-page design pass (2026-10-21)

#### Changed
- `/clinical-review`: sticky header (back link, signed-in reviewer, SVG theme toggle), display-type hero, two-column sign-in (credential | registration with a self-declared notice), a profile card with the reviewer ID and verification limits, and descriptive section tabs.
- The "Medical Adjudication Portal" badge is gone — reviewers write attributed statements; nothing on this page adjudicates a claim.
- The one-time credential panel gains a copy button and says no retrievable copy is kept.
- Assigned reviews: queue | open review split view (queue sticky on desktop), a placeholder until a review is chosen, the audit trail as a timeline.
- `types.ts` `panel` inline-style object removed in favour of the shared `case-panel` class; the unused aurora / dot-matrix background CSS removed.

### DawaCheck tab redesign, page 7 of the per-page design pass (2026-10-21)

#### Fixed (unverified or overstated claims)
- Removed the "DPCO 2013 Provision" box that stated charging above the ceiling "is an offence under the Essential Commodities Act" and that pharmacies "must mandatorily display generic bio-equivalents". The project's `law_library.json` marks DPCO Para 14(1) as unverified and no source for the display rule exists in the repo. It is replaced by a "Legal basis" note saying the Order's text has not been verified.
- EN copy: "Verifies pharmacy bill prices against … Schedule-I ceilings" → compares per-unit price against a curated subset; "Compliant with NPPA Cap" / "Overcharged vs Statutory Cap" / "Billed MRP" reworded; the generic-alternative line now says it comes from DawaCheck's reference data.

#### Added
- `modules/dawacheck/PriceBar`: paid-per-unit price against the NPPA ceiling marker on one scale, used by the manual check and by each medicine from the case; it draws a paid bar only when the server made the comparison.
- The manual result now shows where the price basis came from (`basisNote`), which only the case panel showed before.
- `tests/dawacheck_view.test.ts`.

#### Changed
- `DawaCheckView`: labelled fields instead of placeholder-only inputs, `StatePanel` errors with retry, result card coloured by verdict, shorthand translator as a token → meaning list.
- `clinical/CaseMedicineTrustPanel` and `clinical/TranscriptionPanel`: shared panel shell and token styling; logic, wording and requests unchanged.

### SchemeSetu tab redesign, page 6 of the per-page design pass (2026-10-21)

#### Fixed
- The state `<select>` started at `""` with no empty option, so it displayed "Maharashtra" while the check button stayed disabled. It now opens on "Choose your state or union territory" and lists all 28 states and 8 UTs (the engine normalises names itself).
- The pre-check "example" cards claimed MJPJAY covers "1,356 medical/surgical procedures" (no source in the repo) and showed a green "State Scheme" badge. Replaced by a "What SchemeSetu checks" explainer stating only what `schemesetu/thresholds.py` cites, with its source.
- Medical need was required although the engine lists it as an unused input; category defaulted to "General" and was sent as the person's answer. Both are now optional and marked "not used to decide"; category is sent only when chosen.
- EN copy: "Intelligent eligibility assessment across … State healthcare programs" (only MJPJAY is covered) and "Eligible Government Health Schemes" (heading results that are mostly "verification needed") reworded.

#### Changed
- Each result shows its decision basis in three columns — decided by / recorded but not deciding / not checked — plus whether its rule cites an official source or an official restatement; sources are links; errors and the opt-in save use `StatePanel`.

#### Added
- `tests/schemesetu_view.test.ts`.

### BimaNyay tab redesign, page 5 of the per-page design pass (2026-10-21)

#### Fixed (overstated presentation)
- The rule score (a fixed constant per denial category in `bimanyay/clause_auditor.py`, 0.50–0.95) was the headline "Reversal Likelihood Probability: 95%". It is now "Rule-based starting estimate: 95 / 100" with a hatched (not solid) bar and the heuristic disclosure always shown. Regression test: `tests/bimanyay_view.test.ts`.
- Deadlines are computed from the day you press the button (`date_initiated` = today); the tracker now says so ("Counted from today…, assuming you send the step-1 appeal today. Calendar days; holidays are not applied.") and shows "in N days" per deadline.
- EN labels: "Insurance Denial & Grievance Engine" → "Insurance Denial Appeals"; "Wrongful Repudiation Ground Detected" → "Grounds to contest found"; "Statutory & Regulatory Violations" → "Rules this denial may conflict with"; "ACTIVE"/"PENDING" → "Start here"/"Later step".

#### Added
- Each rule conflict now shows its `legal_remedy` (returned by the API but never displayed).
- The form shows the denied share of the claim from the two amounts you entered, and warns if the denied amount exceeds the claim.
- Whether the dispute is linked to your case is stated on the form.

#### Changed
- `BimaNyayView`: grouped form (policy / money / denial) with required marks and an "N fields still empty" hint; errors via `StatePanel` with retry.
- `bimanyay/AppealDrafts`: real `tablist` for the three escalation steps with a line on when to use each; letter on paper; copy reports failure.
- `bimanyay/SlaTimeline`, `DisputeSummary`, `ClinicalSection`: token styling, timeline markers, statement-load errors surfaced.

### DaaviSetu tab redesign, page 4 of the per-page design pass (2026-10-21)

#### Fixed (wrong or overstated labels)
- "Download Form VI / Pre-Auth PDF" -> "Download pre-authorisation PDF": Form VI is the Insurance Ombudsman complaint form; the PDF is a pre-authorisation request laid out after IRDAI Annexure-B (`daavisetu/generator.py`).
- Green "IRDAI Standard Annexure-B" badge -> neutral "Annexure-B layout"; "Network Provider" -> "Hospital"; "Clinical Protocol" -> "Treatment plan"; EN module description no longer claims "conforming to standardized IRDAI claim formats".
- The no-case placeholder that mirrored typed fields under a "Generated Pre-Auth Package" heading is replaced by an empty state.
- Structured API refusals (`{message, missing_fields}`) were shown as raw JSON; `normalizeErrorDetail` now renders the message and the missing fields (test added).

#### Added
- Optional "Estimated cost" field: the API already accepted `estimated_cost`, and without it a document with no bill total ended in a 422 the user could not fix from the UI.

#### Changed
- `DaaviSetuView`: three-step flow (readiness → fill the form → review & download) with required/optional field marks, a disabled-state hint, `StatePanel` errors with retry, a definition-list summary, and copy feedback. Download, encryption and unlock logic unchanged.
- `clinical/PreauthReadinessPanel`: found / needs a doctor / not found meter and legend, per-item status marks; wording and requests unchanged.

### BillNyay tab redesign, page 3 of the per-page design pass (2026-10-21)

#### Changed
- `BillNyayView`: module header, three action tiles (CGHS audit, appeal draft, plausibility) shown only with a case, an empty state that links to the upload, and results ordered audit → appeal → plausibility → clinical review. Audit errors now use `StatePanel` with a retry.
- `billnyay/AuditResults`: the "Forensic Benchmark Coverage" bar (it divided by the whole bill, unmatched lines included, and labelled the result "% Inflation Flagged") is replaced by a composition chart built from each line's status (within / above / usually included elsewhere / not benchmarked) — a line billed below its reference no longer hides another billed above one. The table became a line list with a bar, reference marker, basis and status per line, which also works at 375 px.
- `billnyay/AppealLetterCard`: letter shown as a paper document; disclosures as notices; copy button now confirms and reports clipboard failures.
- `billnyay/PlausibilityCard` and the shared `clinical/ClinicalReviewPanel` shell: token styling, facts as a definition list; no wording or logic changed.

#### Added
- `tests/billnyay_audit_view.test.ts` for the composition (`composeAudit`).

### Case workspace redesign, page 2 of the per-page design pass (2026-10-21)

#### Changed
- `/`: everything that appears once a document is uploaded now lives in one "Your case" workspace (`#case-desk`): title that reflects the real state (reading / read / stopped), the file name, and the add-document and delete-case actions in its header; processing, safety, duplicate questions and the Claim Pack in the main column; the case history beside them.
- `AgentStreamVisualizer`: stage rail driven only by the status stream; the active stage shows an indeterminate bar instead of a made-up 65% width.
- `CaseTimeline`: vertical history with actor markers (software / human reviewer / you) and `<time>` elements; same states (loading, empty, failure, retry).
- `SafetyEscalationBanner`, `EntityResolutionReview`, `ClaimPackPanel`: token-based styling for every state (hardcoded `#ef4444`/`#fca5a5` removed); errors use `StatePanel`. The Claim Pack lists the sections `claim_pack.py` can actually write.
- Client log messages no longer say "multi-agent SSE status stream" or "Kadi layer".

#### Removed
- The unused `.stream-bar` / `.stream-step` styles.

### Landing page redesign, page 1 of the per-page design pass (2026-10-21)

#### Removed (fabricated or unbacked claims from the 2026-10-20 pass)
- `ForensicStoryteller.tsx` (deleted): an invented clinician and MCI registration number, "WASM SHA256" / "100% Client-Side Engine" (documents are uploaded to the API), invented scenario figures and circular clause numbers, and a "Form VI Legal Petition" button that only printed a success message.
- Hero stat grid ("₹14.8 Cr+ reclaimed", "0.00 Bytes retained", "1,840+ NPPA tariffs" — the NPPA reference holds 7 formulations) and the "Client-Side AES-256 Enclave" compliance banner.
- Uploader badges "Max 60MB" (the API limit is 10 MB) and "Devanagari / English OCR" (EasyOCR runs English only); footer badge "DPDP Act 2023 Compliant".

#### Added
- `apps/web/app/components/landing/`: hero with an animated SVG bill illustration, a four-step case journey with a scroll-driven connector, a worked example (made-up bill, real CGHS rows, statuses by the same rule as `services/billnyay_audit.py`), module cards that open the real tab, and a reference-coverage chart.
- `app/lib/referenceSnapshot.ts` + `tests/reference_snapshot.test.ts`: every reference count shown on the page is checked against `billnyay/data/*.json` and `dawacheck/reference_data.py`.
- `app/hooks/useScrollMotion.ts`: scroll reveal and scroll progress; content stays visible without JS and under reduced motion.
- Real drag-and-drop on the dropzone (the copy already said "drag & drop" but there was no drop handler).

#### Changed
- Light theme is now the default unless the OS prefers dark; `useTheme` reads the pre-paint `data-theme` attribute through `useSyncExternalStore`, removing a hydration mismatch on the toggle icon.
- Light `--text-muted` darkened to `#6F7771` (was 3.1:1 on white); new tokens `--font-display` (Fraunces), `--accent-gold`, `--tint-*`, `--chart-*`, `--paper-*`.
- Header shows the real tagline, SVG theme icons, and stays one row at 375 px.

### Design Refinement: Sovereign Editorial & System-Wide Light Mode Overhaul (2026-10-20)

#### Added
- Stitch MCP Design System refinement: updated `assets/14841168233921936765` in project `projects/10088274222863233022` to *ArogyaRakshak Sovereign Editorial & Human Trust* and generated flagship editorial screen `88d1182e3aee4c08a06e1b5762442414`.
- Sovereign Editorial Light & Dark Palettes: Warm ivory canvas (`#F7F6F2`), primary surface (`#FFFFFF`), soft sage wash (`#E9EEE7`), deep forest green (`#244C3A`), graphite text (`#252A27`), secondary text (`#69716B`), muted architectural border (`#E2E5DF`), restrained brass (`#A58A57`), and terracotta status danger (`#B85D43`) in light mode; and deep forest-black (`#151B18`), elevated moss-slate (`#1D2520`), secondary forest shadow (`#252F28`), soft sage accent (`#A7BBA6`), clean linen text (`#F0F1EB`), mineral secondary text (`#B0B8B0`), subtle border (`#354139`), and muted brass (`#C2AD7D`) in dark mode.
- Synchronous blocking `<script>` in `apps/web/app/layout.tsx` to restore `arogyarakshak_theme` from `localStorage` before layout paint, preventing FOUC and keeping themes consistent across all routes.
- Theme switching toggle and `useTheme()` synchronization in `/clinical-review` workspace header (`apps/web/app/clinical-review/page.tsx`).
- High-contrast `.nested-surface-box` class for child cards and citations across all modules in both light and dark themes.

#### Changed
- `apps/web/app/globals.css`: Eliminated neon emerald halos, cyber cyan/indigo gradients, and glowing card borders; replaced futuristic ambient orbs with warm organic forest illumination; refined buttons, tabs, tables, inputs, and modals with true light-mode tokens.
- `apps/web/app/components/Header.tsx`: Replaced fixed green SVG emblem with dynamic `currentColor` rendering (restrained brass in dark mode, crisp clean white in light mode within deep forest badge).
- `apps/web/app/components/DocumentUploader.tsx`: Removed glowing cyan dropzone ring; updated to deep forest and soft sage styling.
- `apps/web/app/components/AgentStreamVisualizer.tsx`: Converted dark hardcoded terminal window to semantic `var(--bg-terminal)` and replaced neon progress bars with forest green and brass.
- `apps/web/app/components/ForensicStoryteller.tsx`: Converted hardcoded dark backgrounds (`rgba(3, 7, 18, 0.7)`) to semantic tokens, resolving black-on-black contrast bugs in light mode.
- `apps/web/app/components/modules/billnyay/AuditResults.tsx`: Converted progress bars to semantic emerald/terracotta tokens and eliminated dark glass leaks.
- `apps/mobile/src/theme/colors.ts` & `apps/mobile/src/screens/HomeScreen.tsx`: Replaced neon colors with Sovereign Editorial tokens (`brandForest`, `brandBrass`, `brandSage`, `statusDanger`).

### Sovereign UI/UX Transformation & Cinematic Scroll Storytelling (2026-10-20)

#### Added
- Stitch MCP design system `ArogyaRakshak Sovereign Health Glass` (`assets/14841168233921936765`) and screen `906bc2f99ad24ea595765a574f7df11e` (*ArogyaRakshak — Sovereign Healthcare Intelligence Landing & Storytelling Experience*).
- `apps/web/app/components/ForensicStoryteller.tsx`: 4-Phase Cinematic Forensic Lifecycle narrative (*Raw Chaos* → *Translucent Lens* → *Benchmark Sync* → *Statutory Remedy*).
- Master Interactive Adjudication Console with multi-scenario switching (Scenarios A, B, C), live line-item discrepancy waterfall, statutory citation box, and recoverable clawback total banners.
- Statutory Foundations & Telemetry Bento Grid: Section 45 Incontestability Rule, MCI/FRCS Clinical Governance Council, IRDAI 2024 1-Hour Cashless Decision Rule, and DawaCheck 85% Jan Aushadhi generic arbitrage.
- Desktop pointer-responsive dynamic specular lighting (`--pointer-x`, `--pointer-y`) on `.interactive-specular` and `.glass-specular` surfaces.
- Visual Discrepancy Waterfall & Benchmark Gauge in `apps/web/app/components/modules/billnyay/AuditResults.tsx`.
- 4-Stage forensic narrative summary chips and statutory precedent tags in `apps/mobile/src/screens/HomeScreen.tsx`.
- Production-grade multi-layer auroral ambient canvas (`.living-bg-container`) and Devanagari ambient watermark (`आरोग्यम् परमं भाग्यम्`).

#### Changed
- `apps/web/app/page.tsx`: Elevated hero section with editorial typography, statutory enclave badge, verified stat micro-grid, and smooth intake scroll link.
- `apps/web/app/components/Header.tsx`: glowing emerald shield emblem, live pulse indicator, quick reviewer console chip, and trilingual language switcher.
- `apps/web/app/components/DocumentUploader.tsx`: radar pulse scanner card, supported format tags (PDF, Devanagari OCR, Max 60MB), and specular border styling.
- `apps/web/app/components/AgentStreamVisualizer.tsx`: glowing terminal log pane, stage micro-badges, and live progress bar.
- `apps/web/app/components/ModuleTabs.tsx`: statutory authority pills (`CGHS`, `Pre-Auth`, `IRDAI`, `PMJAY`, `NPPA`) and glass tab pills.
- `apps/mobile/src/theme/colors.ts` & `Card.tsx`: dark Stitch obsidian palette (`#030712`), elevated card borders, and layered elevation shadows.

### Codebase restructuring and module modularization (2026-10-19)

#### Added
- Modular route packages composing sub-routers: `apps/api/app/api/v1/endpoints/kadi/` (`abdm`, `cases`, `insights`, `loaders`, `resolution`, `schemas`), `clinical_review/` (`registry`, `reviewer`, `case_holder`, `schemas`), and `daavisetu/` (`claims`, `readiness`).
- `apps/api/app/services/billnyay_llm.py` (Groq client adapter and deterministic fallback letters) and `services/billnyay_appeal.py` (appeal/grievance orchestration, signed-PDF generation, and appeal record lookup).
- `apps/api/app/models/` package organizing ORM models by owning domain (`kadi`, `clinical_review`, `billnyay`, `bimanyay`, `daavisetu`, `dawacheck`, `schemesetu`, `safety`, `transcription`), all re-exported by `__init__.py`.
- Modularized Web components: `apps/web/app/clinical-review/components/` (workspace tabs and panels), `components/modules/billnyay/`, `components/modules/bimanyay/`, `components/ModuleTabs.tsx`, and `hooks/useCaseSession.ts`.
- Modularized Mobile components: `apps/mobile/src/screens/camera/` (`styles`, `useScanUpload`, `ScanOverlays`, `PermissionGate`), `screens/billnyay/`, and domain types package in `src/api/types/`.
- Single API base constant across web client: `apps/web/app/lib/apiBase.ts`.
- Restructuring audit report: `docs/architecture/restructuring-2026-10.md`.

#### Changed
- `apps/api/app/clinical/service.py`: streamlined into a thin facade over focused internal services (`case_reviews`, `reviewer_reviews`, `statements`, `facts`, `review_common`).
- Thin HTTP routes: `apps/api/app/api/v1/endpoints/billnyay.py` reduced from 743 to 233 lines by delegating business logic to `app.services`.
- Large production files: all routing, model, and screen files > 500 lines broken down into cohesive units; only 7 files remain > 500 lines (static translation dictionaries, CSS styles, and cohesive domain engines).

#### Removed
- Dead code: removed unwired `packages/kadi/kadi/vector_store.py` (`KadiVectorStore`), unused `apps/mobile/src/hooks/index.ts` barrel, uncalled `document_jobs.job_view`, and unused `httpx` runtime dependency in `apps/api/requirements.txt`.
- Purged 19 unused imports and variables across production modules.

#### Fixed
- Fixed SQLite test fixture isolation in `apps/api/tests/conftest.py` ensuring database file persistence across sessions and preventing premature deletion during async request teardown (commit `3e154d7`).

### Engineering foundation pass (2026-10-19, ADR-018 – ADR-021)

#### Added
- `apps/api/app/services/` application layer and `.importlinter` architecture contracts, run in CI (`lint-imports`) and backed by `test_architecture.py` (ADR-018).
- Alembic migrations (`apps/api/alembic.ini`, `migrations/`), `SCHEMA_MANAGEMENT=migrate|none|create_all`, automatic adoption of databases created by the old `create_all` start-up (ADR-020).
- `kadi_document_jobs`: persisted document processing state; jobs in flight at a restart become `interrupted` and the progress stream tells the user to re-upload (ADR-019).
- `/health/live` and `/health/ready`; `X-Request-ID` on every response; `LOG_FORMAT=json`; hardening headers (`nosniff`, `DENY`, `no-referrer`, `no-store`, CORP).
- OpenAPI contract snapshot (`docs/api/openapi.json`, `scripts/export_openapi.py`, `test_openapi_contract.py`).
- `infrastructure/kubernetes/` (kustomize, single-replica API, hardened pods) with policy tests in `tests/infrastructure/` (ADR-021). Not deployed anywhere.
- `.github/workflows/security.yml`: gitleaks, pip-audit, npm audit, Trivy image report and CycloneDX SBOM.

#### Changed
- `APP_ENV=production` now refuses to start with the default/short signing secret, default database credentials, wildcard CORS, `create_all` or demo mode; `/docs` and `/redoc` are off in production.
- FastAPI 0.115.12 → 0.148.0, Starlette → 1.9.0 (pinned), python-multipart 0.0.12 → 0.0.32, Next.js 16.3.4 → 16.4.2; known advisories on the API and web production dependencies cleared.
- API and web images are multi-stage; uvicorn access log disabled in favour of route-template access logs; compose web bound to 127.0.0.1.
- CI: least-privilege permissions; Alembic upgrade + `alembic check` and a migration round trip on PostgreSQL 16; kustomize render.

#### Fixed
- Logs no longer contain case ids from URLs, submitted validation values or uploaded file names.
- `scripts/evaluate_latency.py` had been reporting PASS with zero samples (every upload was a 401).
- Web image build copied the host's `node_modules` over the Linux install (missing `.dockerignore`).

### "Why am I seeing this?" explanation trail (2026-10-19, ADR-017)

#### Added
- **Deterministic explanation per finding** — `kadi.explanation.Explanation` (evidence + provenance class, exact rule/reference row, trust state, what could not be determined, derived `not_recorded`), built by the owning package next to each decision: `dawacheck.explain`, `billnyay.explain`, `daavisetu.readiness.explain_item`, `bimanyay.tracker`. No LLM call.
- Additive `explanation` field on BillNyay `audit_items[]`, DawaCheck case medicines and manual `/benchmark`, DaaviSetu readiness `items[]` and BimaNyay `timeline_events[]`; same per-case authorization as the findings (ADR-009). Existing fields unchanged.
- Web: collapsed, accessible `ExplainTrail` disclosure under each finding (en; hi/mr labels flagged `NEEDS NATIVE-SPEAKER QA`). Mobile: plain-text `ExplainToggle` on BillNyay lines, case medicines and BimaNyay deadlines.
- `kadi.clinical_review.medicine_trust.name_provenance_class`; DaaviSetu readiness evidence now carries the source document name when recorded.
- Tests: per-builder (incl. the "not recorded" paths), API (`test_explanations_api.py`), web and mobile.

#### Changed
- BillNyay audit: explanations reuse the existing `_match_cghs_key` (no matching change).

### Read-aloud and simple language (2026-10-19)

#### Added
- **On-device read-aloud (ADR-016).** "Listen" / "Stop" on four result summaries (BimaNyay deadlines and appeal, DaaviSetu document check, DawaCheck price result) in English, Hindi and Marathi. Uses only the browser's `speechSynthesis` with voices that report `localService === true`; where no on-device voice exists (common for Marathi) the buttons are replaced by an honest message instead of falling back to a cloud voice. No speech recognition, no third-party TTS, nothing leaves the device. Playback never starts by itself.
- **Simple language** switch: short plain-sentence variant of the same summaries, from curated static strings (no LLM, no runtime translation). Hindi/Marathi strings are flagged `NEEDS NATIVE-SPEAKER QA`.
- `apps/web/app/lib/{speech,listenCopy,listenSummaries}.ts`, `hooks/useListen.ts`, `components/{ListenSummary,SimpleLanguageToggle}.tsx`, `tests/listen.test.ts` (23 tests), `docs/development/accessibility-read-aloud.md`.
- Not verified: actual audio output with a real local voice.

### Claim Pack (2026-10-19)

#### Added
- **Claim Pack (ADR-015)** — `GET /api/v1/kadi/cases/{case_id}/claim-pack`: one in-memory ZIP with a cover sheet, the DaaviSetu documentation checklist, the BimaNyay deadline timeline, the BillNyay audit and appeal draft (only if they exist), DawaCheck rows, the pre-auth form (only if submitted) and a manifest of what is and is not included with provenance classes. Missing parts say "Not available for this case". Web: `ClaimPackPanel` with the optional browser-side password protection from ADR-014. Mobile: not added.

### Phase-4 evaluation harnesses (2026-10-19)

#### Added
- **Evaluation harnesses** (`apps/api/app/evaluation/`, run with `scripts/evaluate_phase4.py`, offline, no Groq key): BMA (bill line → CGHS key), PEA (procedure extraction), billing-anomaly precision/recall/F1, CRMA (claim-rejection mapping), OCR WER/CER utility, DawaCheck price-mapping accuracy.
- Six **SYNTHETIC**, hand-written labelled datasets in `data/evaluation/` (the loader rejects any file not flagged synthetic) and 24 tests with hand-computed expected values.
- `docs/evaluation/phase4-harnesses.md` — measured results, including failures, and limitations. Numbers are development-set figures, not real-world accuracy.

#### Changed
- `billnyay` endpoint: extracted `_match_cghs_key` and the pure `audit_billing_lines` (no behaviour change) so the harness scores production logic.

### Mobile Expo SDK pin (2026-10-15)

#### Fixed
- `apps/mobile`: reverted the accidental `expo ~57` bump from dependabot commit fe4b773 back to SDK 52 (`npm ci` and `npm ls` were failing/invalid; dependabot PR #148 failed mobile CI). The postcss security bump is kept through an `overrides` entry.

### Independent-task pass (2026-10-15)

#### Added
- **Client-side password protection for DaaviSetu downloads (#101, ADR-014)** — optional AES-256-GCM (PBKDF2-SHA256) encryption in the browser; `.arenc` files unlock in the same panel. The password never leaves the device.
- **Mobile SLA reminder planner** (`apps/mobile/src/services/slaReminders.ts`) with tests; delivery via `expo-notifications` is not wired (see `docs/development/mobile-sla-reminders.md`).
- **`docker-compose.demo.yml`** and `docs/development/deployment.md` — local demo deployment (ADR-013, #40).
- Scenario E in `scripts/demo_runtime_smoke.py` (58/58 on SQLite).
- Appeal PDFs carry a quiet provenance footer (page number; states it is not a digital signature certificate).

#### Changed
- `DOCUMENT_SIGNING_SECRET` documented in `.env.example` and the environment reference.

### Diabetes admission demo scenario (2026-09-30)

#### Added
- **Demo Scenario E — diabetes admission, documentation readiness (paperwork only).** A synthetic admission note (`demo/documents/E_diabetes_admission_note.txt`) runs through the real upload pipeline, then DaaviSetu's readiness check with a second demo playbook ("Diabetes-related admission — documentation checklist (demo)": HbA1c report, blood glucose report, renal function report, diabetes treatment history as a doctor-confirmed clinical fact). The note deliberately omits the renal function report so the output names one missing document. No clinical value is interpreted and no approval is predicted. The playbook wording is illustrative and unsourced; it needs clinical-lead review before being presented as realistic.
- `POST /kadi/clinical-demo/scenarios/{A-E}`; the demo seed returns `diabetes_playbook_id` beside `playbook_id`.
- Scenario script `demo/scenarios/E_diabetes_admission_readiness.md`; test `test_scenario_e_diabetes_admission_readiness_with_one_missing_document`.

#### Changed
- Web: Demo controls list the Scenario E playbook ID after a reset; loading Scenario E opens the DaaviSetu tab.

### Release-candidate pass (2026-09-27)

#### Fixed — correctness
- **DawaCheck price basis (ADR-012)**: strip/pack/line totals were compared with per-tablet NPPA ceilings ("Dolo 650: ₹33" → +1,335%). Prices are now resolved to a per-unit price from a declared basis, the bill line ("Strip of 15", "15's", "Qty 10") or a "Rate per tablet" heading — or reported as **Cannot compare reliably** with no percentage. Dosage-form mismatches and contradictions are refused. LLM-normalised medicine names keep their source line's quantity facts (Kadi grounding).
- **BillNyay rate basis (ADR-012)**: per-day/visit/session/shift/bottle CGHS rates were compared with whole line totals (Scenario A's "Room Rent 3 days" showed +200%). Recurring rates now need a stated count; lines without one are not benchmarked, with the reason.
- **Postgres-only 500**: requesting a doctor's fact confirmation (DaaviSetu, Scenario B) violated a foreign key on Postgres (fact rows flushed before their review). Fixed; the SQLite test engine now enforces foreign keys so this class of bug fails in tests.
- The web file picker hid `.txt`/`.csv`, which the API accepts (demo documents could not be chosen).

#### Added
- Demo kit controls: `GET /kadi/clinical-demo/status`, `POST .../reset`, `POST .../scenarios/{A-D}`; web DEMO MODE banner, "What is simulated?" panel, Demo controls (reset, load scenario, one-time persona credentials). Scenario A loads the bill and the discharge summary into one case.
- `APP_ENV` (the API refuses to start with `CLINICAL_DEMO_MODE=true` under `production`) and `DEMO_DOCUMENTS_DIR`; the API image ships the synthetic demo documents.
- Case timeline (`GET /kadi/cases/{id}/timeline`, `kadi.timeline`, web "What has happened to this case") built only from persisted records.
- "Add another document to this case" on the web.
- `scripts/demo_runtime_smoke.py` — Scenarios A–D over HTTP (49 checks); passed on PostgreSQL 16 and on the full docker-compose stack.
- Tests: price basis (package, pipeline, web, mobile), rate basis, demo control (guards, idempotency, concurrent resets), timeline, review transitions (duplicate accept/finalize, reviewer swap, one person as both readers, duplicate ingest), FK enforcement guard.

#### Changed — honesty and UX
- Removed invented example figures (BillNyay totals that did not add up; DawaCheck pack prices with per-pack "ceilings"; a green "✓" DaaviSetu example).
- "PROD" / "v1.0 Production" branding → "PROTOTYPE" / "Release candidate (academic prototype)"; "DPDP Act 2023 Compliant" → design intent; "nothing is stored" / "zero data retained after the session" corrected (extracted details and a redacted excerpt are kept until deletion or the 90-day TTL).
- BillNyay no longer calls CGHS rates a "mandated cap" or cites Supreme Court violations; verdicts read "Above / Within CGHS reference".
- Raw enums/IDs removed from remaining UI paths (fact decisions, confirmation requests, SLA tiers, statement status, DaaviSetu status, case id in the processing header).
- Mobile quick samples declare what their price buys; the manual form requires a basis. Dead `USE_MOCK_DATA` flag removed.
- hi/mr replacements for corrected strings are marked `NEEDS NATIVE-SPEAKER QA`.

### Added
- Human clinical review, safety governance and human OCR resolution layer (ADR-011, `docs/architecture/clinical-review.md`): attributable clinical statements with mandatory conflict-of-interest disclosure and honest verification status; institution-private DaaviSetu preauth readiness playbooks; bounded BillNyay clinical plausibility review; versioned, independently approved clinical safety escalation rules; blind two-reader transcription of uncertain OCR medication text; provenance classes (`AI_DERIVED`, `HUMAN_REVIEWED`, `HUMAN_AUTHORED`, `EXTERNAL_SOURCE`, `PATIENT_PROVIDED`); web reviewer workspace at `/clinical-review`; mobile patient-side cards.

### Fixed (ADR-011 audit)
- OCR transcription tasks no longer flood on letterheads/"Rx"/"Tab.", never forward prescriber names, link only by whole tokens to one medicine, and apply a reading by replacing only the uncertain token.
- A withdrawn, superseded or cancelled clinician statement is removed from the stored signed appeal PDF.
- The insurer-facing appeal PDF no longer carries a "no clinician statement" notice; that notice is patient-facing only.
- Plausibility no longer treats room/nursing lines as interventions and discloses billed items it did not assess.
- Safety rules now check each document's full text at upload; readiness discloses its 1,000-character search scope.
- Only independently verified reviewers are listed publicly; others are assigned by shared ID. Demo reviewers are locked out outside demo mode.
- Safety-rule approvals are tied to a submission round.
- Safety-check failures are shown explicitly. Mobile DaaviSetu now receives its scanned case; mobile screens wait for processing before reading it.

### Fixed (second ADR-011 audit)
- The per-document OCR task cap now counts linked tasks only; letterhead noise at the top of a page could previously use it up so the medicine lines were never flagged.
- A whole uncertain OCR line naming a medicine (e.g. "Tab Augmntn 625mg 1-0-1") now links to that medicine; a leading "Tab."/"Cap." no longer prevents a human reading from being applied.
- A human reading that cannot be placed into the extracted entry is recorded as `NOT_APPLIED`; DawaCheck no longer falls back to benchmarking the uncertain OCR text, and a later partial reading cannot clear that state (a whole-entry flag can).
- A red flag found in a document's full text is no longer lost when the safety rule is re-versioned; it carries forward to the active version while that version still lists the term.
- Plausibility coverage is PARTIAL (not FULL) when a diagnosis could not be assessed.
- Reviewer-facing review responses no longer include the patient's case id.

### Added (demo-hardening pass, 2026-09-27)
- One medicine trust gate (`kadi.clinical_review.medicine_trust`) used by DawaCheck and reviewer evidence; DawaCheck rows carry `trust` (state, label, reasons).
- Uncertain OCR readings that cannot be linked to exactly one medicine are no longer dropped: the medicine(s) they may concern are held back as `ocr_uncertainty` (`AMBIGUOUS`, `POSSIBLE_MATCH`, `OVER_CAP`, `UNGROUNDED`) and are not benchmarked until a whole-entry human reading settles them.
- Deterministic demo kit (`demo/`): synthetic documents, Scenarios A–D with expected output, and a demo-mode-only OCR replay for the Scenario C prescription image (`app/clinical/demo_ocr.py`). Each scenario is an automated test.
- Web DawaCheck shows the case's own medicines with their trust decision and an "Ask for a human reading" action.
- Mobile: processing lifecycle state machine (`services/caseProcessing.ts`) with a 90 s inactivity timeout ("Processing is taking longer than expected." + "Refresh status"), shared active case across tabs, case-medicines card.
- SSE stream emits `idle` at once when nothing is being processed for the case.

### Fixed (demo-hardening pass, 2026-09-27)
- Readings linking to no medicine, to several medicines, or beyond the task cap let the medicine be benchmarked as `AI_DERIVED`; LLM-normalised names ("Amoxycilin" → "Amoxicillin") lost the OCR uncertainty.
- A human reading of only a marker could produce names like "Tab. 40"; results that name no drug are now refused.
- An agreed transcription of a whole uncertain line that is exactly the entry ("Tab Augmntn 625mg 1-0-1 x 5 days") was always `NOT_APPLIED`; it is now placed. A later whole-entry reading overrides an earlier escalation only if it is later; partial readings never clear held-back states.
- Entity resolution auto-merged combination products into their base drug ("Pan-D" into "Pan 40"); a one-sided variant letter is now a conflict for medicines (evaluation unchanged: 0 false merges).
- Plausibility returned PLAUSIBLE when one intervention matched and another is expected for an undocumented diagnosis; now CLINICAL_REVIEW_RECOMMENDED with `conflicting_items`. More administrative lines are excluded; the summary says unassessed diagnoses are not treated as compatible.
- A failing safety evaluation surfaces as `status: UNAVAILABLE` ("Safety check unavailable"), never as "no rules active"; plausibility survives it and recommends review.
- One board member could retire a safety rule alone; retirement is now request + independent confirmation.
- Mobile screens read the case before processing was established (first-render race), BillNyay audited straight after the upload 202, a stale response could overwrite newer state, and tabs did not share the scanned case (DaaviSetu was unreachable for a scanned bill).
- Web module views computed on a half-built case during processing; a dropped/silent stream showed nothing.
- "Judge-Approved Draft" (an automated scorer) relabelled "Passed automated quality check" (web + mobile; Hindi/Marathi rewording needs native-speaker QA). "Audit Completed" after extraction relabelled "Extraction complete".

### Changed
- BillNyay appeals now append finalized clinician statements verbatim (or state that none exists); the Barrister prompt forbids implying a clinician's opinion; the offline appeal template no longer asserts that physician records prove necessity.
- Kadi OCR now returns EasyOCR per-segment confidence; low-confidence readings become human transcription tasks.
- DawaCheck no longer benchmarks a medicine whose uncertain reading is unresolved.

### Added (earlier)
- Comprehensive repository-wide documentation overhaul, including structured `/docs` architecture, ADRs, and contributor manuals.
- Scoped AI coding agent manuals (`AGENTS.md`, `apps/api/AGENTS.md`, `apps/web/AGENTS.md`, `packages/kadi/AGENTS.md`, `.github/AGENTS.md`).
- Architectural specification for `BimaNyay` (insurance claim denial dispute analysis & IRDAI 3-tier grievance escalation engine).
- Architectural roadmap for cross-platform mobile application (`apps/mobile`) in React Native / Expo.
- Dedicated GitHub issue templates (Bug Report, Feature Request) and PR Template.
- Open-source governance files (`CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, `.gitattributes`).

### Changed
- **SchemeSetu no longer decides eligibility from income thresholds.** The PMJAY ₹2,50,000 and MJPJAY ₹1,50,000 limits were unverified heuristics; the official sources now cited in `packages/schemesetu/schemesetu/thresholds.py` (PIB releases 2116209 and 2053883; Government of Maharashtra restatements of the GR dated 28 July 2023) define no income ceiling. Income is reported as non-determinative, PMJAY is reported `ambiguous` with verification steps, MJPJAY follows state of residence, and every result cites its sources.
- **API:** `SchemeResult.confidence_score` removed; `non_determinative_factors`, `criteria_provenance` and `sources` added. The income-profile trigger now returns `FIRE` | `NO_CHANGE` | `INSUFFICIENT_EVIDENCE` with `schemes_applicable`, `newly_applicable` and `income_role` (replacing `NO_THRESHOLD_CROSSED`, `*_within_threshold` and `threshold_provenance`). Web and mobile clients render `ambiguous` as "Verification needed" instead of "Not Eligible".

### Removed
- `packages/schemesetu/schemesetu/embeddings.py` (`OfflineEmbedder`): an unwired scaffold that nothing imported. Its fallback built vectors from Python's per-process-salted `hash()`, so they were not reproducible. Domain modules may not ship their own embedding layer; cross-lingual embeddings belong to Kadi's optional IndicSBERT signal (`kadi/resolution/semantic.py`, ADR-006).

---

## [0.2.0] - 2026-08-20

### Added
- **Phase 1 Foundations**:
  - Implemented Kadi core extraction engine (`packages/kadi/kadi/extraction.py`) and vector store indexer (`packages/kadi/kadi/vector_store.py`).
  - Added shared OCR parser (`packages/kadi/kadi/ocr/ocr_parser.py`).
  - Integrated SchemeSetu rule-based eligibility agent (`packages/schemesetu/schemesetu/agent.py`). *(Corrected: this entry originally claimed a RAG agent and an ONNX embedding fallback. Neither existed — `embeddings.py` was an unwired SentenceTransformer scaffold with no ONNX code, since removed.)*
  - Implemented DawaCheck NPPA Schedule-I ceiling price benchmarking (`packages/dawacheck/dawacheck/checker.py`).
  - Implemented DaaviSetu cashless pre-authorization form generator (`packages/daavisetu/daavisetu/generator.py`).
  - Built BillNyay 5-agent auditing chain (`auditor.py`, `clinician.py`, `regulatory.py`, `barrister.py`, `judge.py`).
  - Added real-time Server-Sent Events (SSE) patient document processing status stream (`/api/v1/kadi/cases/{case_id}/stream`).
  - Implemented PostgreSQL database models with pgvector support (`apps/api/app/models.py`).
  - Ingested raw datasets under `data/raw` (CGHS rate PDFs, handwritten prescriptions, invoice OCRs, synthetic claims).
- **CI / Testing**:
  - Configured GitHub Actions CI workflow running PostgreSQL 16 + pgvector (`.github/workflows/ci.yml`).
  - Added unit test suites across all packages and API endpoints (`test_api.py`, `test_agents.py`, `test_ocr.py`, `test_schemesetu.py`, `test_dawacheck.py`, `test_daavisetu.py`).

### Fixed
- Added missing test and serialization dependencies (`httpx`, `aiosqlite`, `python-multipart`) to ensure seamless CI execution.

---

## [0.1.0] - 2026-07-15

### Added
- Initial monorepo scaffolding (`apps/api`, `apps/web`, `packages/kadi`, `packages/billnyay`, `packages/schemesetu`, `packages/dawacheck`, `packages/daavisetu`).
- Docker Compose configuration for multi-container development (PostgreSQL + pgvector, FastAPI, Next.js).
- Technical documentation, SPPU project brief, and atomized task backlog in `docs/`.
