# Viva preparation: known limits

For the 10 December 2026 oral. Matches the "Known limitations" slide (slide 75 of
`../presentations/ArogyaRakshak_BE_Exam_Backup_Slides.pptx`). Facts as recorded on 4-8 December 2026.
"Next step" means proposed work, not work in progress.

**Changed since the exam:** points 1 and 2 describe 8 December. Record numbers are now masked, the text sent to Groq is masked first, and the patient's name is read locally. Masking still misses details: 29% on 36 unseen invented documents (`docs/evaluation/masking.md`, 28 December 2026).

Answer rule: state the limit first, then what does work, then the next step. If you do not know, say so.

## 1. Record numbers are not redacted

**Q. Do you remove patient identifiers before storing anything?**

**A.** Only some. In the stored text excerpt we mask labelled names, addresses and contact details, and
Aadhaar, PAN, ABHA, mobile and email patterns. Bill, claim and admission numbers are not masked. UHID and
policy numbers have no rule of their own: they are masked only when the value happens to look like an
Aadhaar or mobile number, and often only partly. This is not anonymisation.

**Next step:** add labelled patterns for UHID, policy, bill, claim and admission numbers, with test values
in several formats.

**Do not say** "UHID and policy numbers are redacted". The test report says so, but its two test values
(`MH-2026-00481923`, `POL-8800123456`) pass only because of their digit shape. `UHID: 889900` and
`Policy No: 774411` come through unchanged (checked against `kadi/privacy/redaction.py` on 8 December).

## 2. Document text reaches Groq unmasked

**Q. Does patient data leave your system?**

**A.** Yes, if a Groq key is set. Entity extraction sends document text (up to the first 6,000 characters)
to Groq without masking identifiers, because the model currently reads the patient name from it. Masking
applies to the stored excerpt, not to this call. Without a key, extraction uses rules and Groq is not
called. The uploaded file itself is not kept.

**Next step:** mask the identifiers the model does not need (such as Aadhaar and phone numbers) before the
call, and read the name locally. A test already records this defect and is expected to fail until then.

**Take care:** the pre-implementation report and college-format deck state masking before model calls as a
design requirement. The code does not do it yet.

## 3. Hindi and Marathi are not reviewed

**Q. Who checked your Hindi and Marathi?**

**A.** No native speaker has. The text is machine-written. Automated checks cover things such as missing
strings and placeholders, not whether the wording is correct or natural.

**Next step:** one native Hindi and one native Marathi reviewer, starting with the appeal letters and the
terminology worksheet (`docs/evaluation/terminology-audit.md`).

## 4. Reference prices and denial outcomes are not reviewed

**Q. How do you know your rates and your denial advice are right?**

**A.** Each CGHS and NPPA row is dated and cited to its source, and the denial check returns one of three
outcomes (grounds found, more information needed, no ground found) with no score. But nobody independent
has reviewed the values, and no insurance-law practitioner has reviewed the rules. Treat the output as
something to verify, not as advice.

**Next step:** independent check of the price rows against the sources, and a practitioner review of the
denial rules (issue 185 stays open for this).

## 5. Evaluation is on synthetic data

**Q. What is your accuracy?**

**A.** On real documents, unknown. All our figures come from invented data made within the project, not
labelled by an independent party; some labels were revised by the AI coding assistant. No real patient
document has been evaluated. The figures show the software behaves as designed on those inputs and catch
regressions.

**Q. Then what do your 3,479 passing tests show?**

**A.** That the code does what we specified: 3,479 passed, 0 failed, 13 skipped out of 3,492 on
6 December, with 92.1% Python line and branch coverage. Passing tests are not accuracy on hospital
paperwork, and four of the skips are privacy defects we know about (limits 1 and 2).

**Next step:** consented, de-identified real bills with independent labels, after the redaction fixes and a
privacy notice.

## 6. Mobile app never run on a device

**Q. Can you show it on a phone?**

**A.** No. It passes the type check and 236 unit tests and has been looked at in a browser preview, but it
has never run on a device or emulator, and it is not on any app store.

**Next step:** run it on an Android phone or emulator and check camera upload and sign-in first.

## 7. Not deployed

**Q. Where is it hosted?**

**A.** Nowhere. It runs locally with Docker Compose. Kubernetes manifests are checked by tests but have not
been deployed. The API is designed to run as a single process (ADR-019).

**Next step:** before hosting, replace development secrets and database passwords, add TLS, backups with a
restore drill, a load test and a privacy policy.

## If asked "What is your biggest limitation?"

Small reference coverage and no evaluation on real documents or independent review. Lines outside the
reference data are reported as "not benchmarked" (see the "Present constraints" slide).

## Sources

`PROJECT_CONTEXT.md` (sections 2, 8, 11, 15), `docs/testing/test-report.md`,
`docs/evaluation/failure-register-2026-12-05.md`, `docs/evaluation/readiness-2026-12-04.md`,
`docs/architecture/decisions/ADR-033-denial-outcomes.md`, `tests/privacy/test_identifier_privacy.py`.
