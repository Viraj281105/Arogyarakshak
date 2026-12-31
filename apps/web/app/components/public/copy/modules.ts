// English copy for the six capabilities, shown in closed rows on /help (Limits and sources). Every statement here was checked
// against the code named in `references[].location` or in the comment above it (2026-11-24).
// Worked examples are SYNTHETIC: made-up documents run through the real rules by hand; the
// reference figures they quote are the real rows in the repository's data files.
import { CGHS_FULL_LIST_ROWS, CGHS_TOTAL_ROWS, CGHS_VERSION, LAW_LIBRARY, NPPA_CEILINGS, NPPA_COMPARABLE_CEILINGS } from "../../../lib/referenceSnapshot";
import { ILLUSTRATIVE_LINES, composeBill, formatINR } from "../../../lib/illustrativeBill";
import { WORKSPACE_PATH, moduleHref } from "../../../shell/nav";
import type { PublicModuleId } from "../publicNav";
import type { ModuleCopy } from "./types";

const bill = composeBill(ILLUSTRATIVE_LINES);
const line = (id: string) => {
  const l = ILLUSTRATIVE_LINES.find((x) => x.id === id);
  if (!l) throw new Error(`illustrative line ${id} missing`);
  return l;
};
const ward = line("ward");
const cbc = line("cbc");
const xray = line("xray");
const nursing = line("nursing");
const kit = line("kit");

export const MODULES_EN: Record<PublicModuleId, ModuleCopy> = {
  kadi: {
    id: "kadi",
    name: "Kadi",
    native: "कड़ी",
    meaning: "Link",
    role: "The shared document layer",
    against: "Your own documents",
    does: [
      "Reads the text of a PDF, or recognises the text in a scan or photo, and records how confident the recognition was for each image segment.",
      "Extracts structured details: hospital, diagnosis, procedures, bill lines with amounts, medicines and total. A language model does this when the deployment has a Groq key; otherwise local rules do.",
      "Removes direct identifiers (names, phone numbers, email addresses, Aadhaar, PAN and ABHA numbers, addresses) from the excerpt it keeps. The patient name is used in memory for the request and never stored.",
      "Links mentions of the same thing across documents (\"Dolo 650\" and \"Paracetamol 650 mg\"), and asks you when it is not sure instead of merging silently.",
      "Tells each check whether the case has enough context to run, and whether you consented to share it across checks.",
    ],
    evidence: ["ai-generated", "rule-engine", "user-provided", "unevaluated"],
    example: {
      title: "A discharge summary becomes a case",
      intro: "A made-up two-page discharge summary, uploaded as a PDF.",
      rows: [
        { label: "Patient name", value: "Read in memory, not stored", note: "Removed from the kept excerpt" },
        { label: "Hospital", value: "Sunrise Multispeciality Hospital (made up)", evidence: "ai-generated" },
        { label: "Diagnosis", value: "Acute appendicitis", evidence: "ai-generated" },
        { label: "Procedure", value: "Laparoscopic appendectomy", evidence: "ai-generated" },
        { label: "Medicine", value: "\"Pantoprazole 40mg\" (page 1) and \"Pantoprazole 40 mg tab\" (page 2) linked as one", evidence: "rule-engine", note: "An uncertain match would be put to you instead" },
        { label: "Original PDF", value: "Discarded after reading; digest kept", evidence: "rule-engine" },
        { label: "SchemeSetu readiness", value: "NOT_READY: no income profile saved", evidence: "rule-engine" },
        { label: "DaaviSetu readiness", value: "READY, but waits for you: it never runs automatically", evidence: "rule-engine" },
      ],
      conclusion: "Every check in the case now reads these details. Nothing was uploaded twice, and the file itself no longer exists on the server.",
    },
    limitations: [
      "Text recognition is English by default. Devanagari reading must be switched on by the deployment, and handwriting is read poorly.",
      "Redaction removes direct identifiers by pattern. It is not anonymisation: a diagnosis plus a hospital name can still point to a person.",
      "When a language model is used, the first 6,000 characters of the document text go to Groq in the United States, with names and numbers masked where found. Without it, extraction is rule-based and finds less.",
      "Prompt-injection checks are heuristics. Reworded or translated attacks can get through; that is why extracted totals are cross-checked independently.",
      "Cross-lingual semantic matching (IndicSBERT) is optional and off by default. There is no vector index and no live ABDM gateway pull.",
    ],
    references: [
      { name: "Redaction rules", detail: "Labelled fields and free-standing patterns for names, phone, email, Aadhaar, PAN, ABHA, address", date: "Not a dataset; current with the code", location: "packages/kadi/kadi/privacy/redaction.py" },
      { name: "Text recognition languages", detail: "OCR_LANGUAGES setting, default English only; Hindi and Marathi supported", date: "Not a dataset", location: "packages/kadi/kadi/ocr/ocr_parser.py" },
    ],
    cta: { label: "Add a document", href: `${WORKSPACE_PATH}#intake-dropzone` },
  },

  billnyay: {
    id: "billnyay",
    name: "BillNyay",
    native: "बिल न्याय",
    meaning: "Bill justice",
    role: "Hospital bill audit",
    against: "CGHS reference rates",
    does: [
      `Matches each bill line to ${CGHS_TOTAL_ROWS} hand-picked CGHS names, then to the full CGHS list of ${CGHS_FULL_LIST_ROWS.toLocaleString("en-IN")} rows. When several rows could fit, it asks you to choose.`,
      "Establishes the billing unit first. A per-day rate is compared only when the line states how many days; otherwise the line is not compared.",
      "Gives each line one status: above reference, within reference, usually included elsewhere (bundled), or not compared.",
      "On request, drafts an appeal letter in English, Hindi or Marathi, citing provisions that carry their own verification status, and compiles it into a PDF signed so that later changes can be detected.",
      "Also drafts a grievance, audits procedure codes and checks clinical plausibility. The dispute-outcome estimate gives no number unless a real, non-synthetic outcome dataset is registered, and none ships with this build.",
    ],
    evidence: ["external", "rule-engine", "unevaluated", "ai-generated", "verified", "provisional"],
    example: {
      title: `A ${formatINR(bill.billed)} inpatient bill`,
      intro: `A made-up bill with five lines, checked against the real ${CGHS_VERSION} rows that BillNyay uses.`,
      rows: [
        { label: `${ward.label}, ${ward.quantity}`, value: `${formatINR(ward.billed)} against ${formatINR(ward.reference ?? 0)}: above reference by ${formatINR(ward.billed - (ward.reference ?? 0))}`, evidence: "rule-engine", note: `CGHS row "${ward.rate?.name}", ${formatINR(ward.rate?.rate ?? 0)} per day` },
        { label: `${cbc.label}, ${cbc.quantity}`, value: `${formatINR(cbc.billed)} against ${formatINR(cbc.reference ?? 0)}: above reference`, evidence: "rule-engine" },
        { label: `${xray.label}, ${xray.quantity}`, value: `${formatINR(xray.billed)} against ${formatINR(xray.reference ?? 0)}: within reference`, evidence: "rule-engine" },
        { label: `${nursing.label}, ${nursing.quantity}`, value: `${formatINR(nursing.billed)}: usually included in the room charge`, evidence: "external", note: "Raised as a question, not a verdict" },
        { label: `${kit.label}, ${kit.quantity}`, value: `${formatINR(kit.billed)}: not compared, no matching row`, evidence: "unevaluated" },
      ],
      conclusion: `${formatINR(bill.aboveReference)} sits above the reference, ${formatINR(bill.bundled)} is worth asking about, and ${formatINR(bill.notCompared)} could not be checked. The tool says so instead of guessing.`,
    },
    limitations: [
      `Many lines on a real bill, such as room rent, medicines and hospital-specific names, will still be "not compared".`,
      "Rates depend on the city, the hospital's accreditation and the ward. BillNyay asks for all three. Until you answer, it assumes a Tier I city, an NABH hospital and a semi-private ward, and says so.",
      "Only a line that matches one exact row, or a row you choose, is compared. The matching words were written by engineers and have not been checked by a clinician.",
      "A CGHS rate is a public reference point, not proof that a private hospital's charge is unlawful.",
      `Of the ${LAW_LIBRARY.total} legal provisions an appeal may cite, ${LAW_LIBRARY.verified} has been checked against a primary source. The others are marked unverified wherever they appear.`,
      "When a Groq key is configured the appeal letter is written by a language model and checked by a reviewing agent. It is a draft: read and edit it before sending.",
    ],
    references: [
      { name: "CGHS reference rates", detail: `Full list for all three city tiers, ${CGHS_FULL_LIST_ROWS.toLocaleString("en-IN")} rows, each with a billing unit`, date: `${CGHS_VERSION}; effective 13 October 2025, each row cites its code or page`, location: "packages/billnyay/billnyay/data/cghs_rates.json" },
      { name: "Law library", detail: `${LAW_LIBRARY.total} provisions with verification status`, date: `${LAW_LIBRARY.verified} verified on 2026-09-13; ${LAW_LIBRARY.total - LAW_LIBRARY.verified} not yet verified`, location: "packages/billnyay/billnyay/data/law_library.json" },
    ],
    cta: { label: "Audit a bill", href: moduleHref("billnyay") },
  },

  daavisetu: {
    id: "daavisetu",
    name: "DaaviSetu",
    native: "दावे सेतु",
    meaning: "Claims bridge",
    role: "Cashless pre-authorisation",
    against: "What insurers usually ask for before admission",
    does: [
      "Builds a readiness checklist of the kinds of documentation commonly requested, and marks each found or missing from the case's own evidence.",
      "Keeps every clinical fact at \"needs clinical confirmation\" until a named reviewer confirms it. Software never marks a clinical fact as satisfied.",
      "Puts the case and the policy details you enter on an information sheet (PDF) for the hospital's insurance desk. It is not an official form.",
      "Prints the full standard cashless form on our own paper: you fill your part, and the boxes of the doctor and the hospital stay empty. It is not an official form, and you sign on the hospital's own.",
      "Compares the estimated cost with the sum insured you declare, and says nothing about the limit if you declare none.",
      "Fills your insurer's own fillable PDF if you supply it, and builds a ZIP with a manifest that lists what is not included.",
      "Lets you password-protect the PDF or ZIP in your browser before saving it.",
    ],
    evidence: ["rule-engine", "user-provided", "unevaluated", "insufficient-evidence"],
    example: {
      title: "A planned knee replacement",
      intro: "A made-up case with a doctor's estimate and two reports, before a cashless request.",
      rows: [
        { label: "Estimated cost against sum insured", value: "₹2,40,000 against ₹3,00,000: within the declared limit", evidence: "user-provided" },
        { label: "Doctor's estimate", value: "Found (extracted entities)", evidence: "rule-engine" },
        { label: "Investigation reports", value: "Found by keyword in redacted text (weaker evidence)", evidence: "rule-engine" },
        { label: "Previous treatment history", value: "Missing", evidence: "insufficient-evidence" },
        { label: "Indication for surgery", value: "Needs clinical confirmation", evidence: "unevaluated" },
        { label: "Package", value: "PDF + ZIP ready; your scanned bill is not included", evidence: "rule-engine" },
      ],
      conclusion: "You know what to collect before the insurer asks for it. Submitting the request stays with you and the hospital desk.",
    },
    limitations: [
      "Nothing is sent to an insurer or TPA. There is no insurer integration.",
      "No real insurer's proprietary template ships with the project; the filler works on a fillable PDF you supply.",
      "The package never contains your original documents, because they are not kept. The manifest tells you to attach them yourself.",
      "Readiness is completeness, not approval. Nothing here predicts or improves the chance of approval.",
      "Password protection covers DaaviSetu downloads only, on the web only. A forgotten password cannot be recovered.",
    ],
    references: [
      { name: "Pre-authorisation form layout", detail: "A short sheet designed by this project. The insurer's own form is longer and is usually filled in by the hospital.", date: "The generator records no form version date", location: "packages/daavisetu/daavisetu/generator.py" },
      { name: "Readiness playbooks", detail: "Checklists of commonly requested documentation, versioned and activated by an institution", date: "Versioned per playbook", location: "packages/daavisetu/daavisetu/readiness.py" },
    ],
    cta: { label: "Prepare a request", href: moduleHref("daavisetu") },
  },

  bimanyay: {
    id: "bimanyay",
    name: "BimaNyay",
    native: "बीमा न्याय",
    meaning: "Insurance justice",
    role: "Claim denial review",
    against: "IRDAI rules and timelines",
    does: [
      "Says one of three things: grounds to contest found, more information needed, or that these rules do not cover this kind of rejection. It gives a ground only where a published IRDAI rule that was in force on the date of the letter supports it.",
      "Lists the facts that would change the answer and the questions to ask the insurer in writing.",
      "Can look for the clause the insurer names in your own policy, and shows its exact words and page beside the insurer's. It says so when the clause is not found or fits more than one place.",
      "Drafts a letter to the insurer's Grievance Redressal Officer, a summary of up to 2,000 characters for the Bima Bharosa portal, and an Ombudsman statement. These are templates, not language-model output.",
      "Writes the drafts in English, Hindi or Marathi.",
      "Computes the deadlines: 14 days for the grievance officer, 14 more for the insurer to answer on Bima Bharosa, and one year for an Ombudsman complaint, in calendar days.",
    ],
    evidence: ["rule-engine", "external", "provisional", "user-provided"],
    example: {
      title: "A pre-existing-disease denial",
      intro: "A made-up rejection citing non-disclosure of a pre-existing disease, on a policy renewed for six continuous years. Dispute started 5 January 2026.",
      rows: [
        { label: "Outcome", value: "Grounds to contest found: 60-month moratorium (6 years of coverage, no fraud alleged)", evidence: "rule-engine" },
        { label: "Cited provision", value: "IRDAI/HLT/CIR/PRO/84/5/2024, Chapter I, paragraph 13", evidence: "external" },
        { label: "Grievance officer deadline", value: "19 January 2026 (start + 14 days)", evidence: "rule-engine" },
        { label: "Bima Bharosa answer due", value: "2 February 2026 (+14 days)", evidence: "rule-engine" },
        { label: "Ombudsman limitation", value: "5 January 2027 (start + 365 days)", evidence: "rule-engine" },
      ],
      conclusion: "You have the outcome, the questions, three drafts and the dates in one place. Sending each letter is your decision.",
    },
    limitations: [
      "Many rejections get no ground. Investigation-only, room-rent, medical-necessity and exclusion denials are answered with what to find out, unless the letter names no policy term.",
      "The rules have not been reviewed by an insurance lawyer.",
      "No provision on room-rent proportionate deduction has been verified against a primary source, so none is cited.",
      "Deadlines are calendar days. Holidays and working-day rules are not applied.",
      "The Hindi and Marathi wording of grounds and drafts has not been reviewed by a native speaker.",
      "Nothing is filed for you. The drafts are starting points to check and edit.",
    ],
    references: [
      { name: "IRDAI Master Circular", detail: "IRDAI/HLT/CIR/PRO/84/5/2024: moratorium and claim-handling rules", date: "Issued 29 May 2024; paragraphs 13 and 17 read 2026-11-25", location: "packages/bimanyay/bimanyay/clause_auditor.py" },
      { name: "IRDAI Policyholders' Circular", detail: "IRDAI/PP&GR/CIR/MISC/117/9/2024: late claims, missing papers and the 14 days for a grievance", date: "Issued 5 September 2024; read 2026-12-27", location: "data/legal_sources/README.md" },
      { name: "Insurance Ombudsman Rules, 2017", detail: "Rule 14(3)(b): one-year limitation", date: "Verified 2026-09-13 against the consolidated text", location: "packages/bimanyay/bimanyay/tracker.py" },
    ],
    cta: { label: "Review a denial", href: moduleHref("bimanyay") },
  },

  schemesetu: {
    id: "schemesetu",
    name: "SchemeSetu",
    native: "योजना सेतु",
    meaning: "Scheme bridge",
    role: "Government scheme eligibility",
    against: "PM-JAY and MJPJAY published criteria",
    does: [
      "Applies deterministic rules and gives each scheme one of three answers: you qualify, you do not, or one step can decide it. MJPJAY is decided by your state and a ration card issued by Maharashtra, or a domicile certificate without one. In the states that take part, PM-JAY covers you if someone is 70 or above, if the family includes an ASHA or Anganwadi worker or helper, or if you were told that you are on the official list, which the app cannot look at itself.",
      "Records income, social category and medical need, and reports them as not evaluated: neither scheme defines an annual income ceiling in the cited sources, and category and need are not criteria in them.",
      "Says what to carry to the help desk, what to ask there and what to get in writing if you are refused, on one page you can print.",
      "Looks for a treatment in Maharashtra's list of 2,399 and shows the closest entries as printed, with their page. An entry is not an approval.",
      "Shows a step-by-step reasoning trace. Each sentence carries a citation status, mapped to an evidence badge.",
      "Explains what changes when a family moves between PM-JAY and MJPJAY, and keeps an income profile on the case only if you save one; you can delete it.",
    ],
    evidence: ["provisional", "verified", "unevaluated", "external", "user-provided"],
    example: {
      title: "A family in Pune",
      intro: "Made-up inputs: state typed as \"Pune\", a ration card from Maharashtra, general category, annual income ₹1,80,000, planned knee surgery.",
      rows: [
        { label: "State", value: "\"Pune\" interpreted as Maharashtra (city name)", evidence: "rule-engine", note: "Residence is not verified against documents" },
        { label: "MJPJAY", value: "Eligible (provisional): the family lives in Maharashtra and has a ration card from there", evidence: "provisional" },
        { label: "PM-JAY", value: "Ambiguous: no one is 70 or above or an ASHA or Anganwadi worker, and the beneficiary list is not checked", evidence: "unevaluated" },
        { label: "Income ₹1,80,000", value: "Recorded, not used to decide", evidence: "user-provided" },
        { label: "Next step", value: "Ask the Arogya Mitra desk at an empanelled hospital", evidence: "external" },
      ],
      conclusion: "The family knows which scheme to ask about first and what proof the desk will want. No official decision is implied.",
    },
    limitations: [
      "Every result is provisional. It is not an official eligibility decision.",
      "Only two schemes are covered: PM-JAY and MJPJAY.",
      "PM-JAY needs verification unless someone is 70 or above or in an ASHA or Anganwadi family, because the beneficiary list is not checked.",
      "The MJPJAY order (GR of 28 July 2023) does not say whether a family with a Maharashtra ration card that lives in another state is covered, so that answer stays open.",
      "The Maharashtra list of treatments prints no amounts, a newer order may exist, and our everyday words for looking in it have not been reviewed by a clinician.",
      "There is no empanelled-hospital directory.",
    ],
    references: [
      { name: "PM-JAY criteria", detail: "PIB releases 2116209 and 2053883", date: "Released 28 Mar 2025 and 11 Sep 2024; retrieved 2026-09-13", location: "packages/schemesetu/schemesetu/thresholds.py" },
      { name: "MJPJAY criteria", detail: "Maharashtra orders (GR) of 28 July 2023 and 4 November 2025", date: "Read 2026-12-29", location: "packages/schemesetu/schemesetu/thresholds.py" },
    ],
    cta: { label: "Check eligibility", href: moduleHref("schemesetu") },
  },

  dawacheck: {
    id: "dawacheck",
    name: "DawaCheck",
    native: "दवा चेक",
    meaning: "Medicine check",
    role: "Medicine ceiling prices",
    against: "NPPA ceiling prices",
    does: [
      `Finds the one row of its ${NPPA_CEILINGS} NPPA ceiling prices that is the same medicine, strength and form; each strength has its own ceiling, and none is worked out from another.`,
      "Establishes the price basis (per unit, per strip, per pack or line total) from your declaration or from what the document states, and converts to a price per unit only when the number of units is stated.",
      "Otherwise reports \"cannot compare\" with a plain reason.",
      "Checks a whole medicine bill at once: it adds up what was paid above the ceilings, and lists every line it could not compare and why.",
      "Checks the medicines Kadi extracted from a case, or one you type in, and expands prescription shorthand (TDS, BD, HS) into plain language.",
    ],
    evidence: ["external", "rule-engine", "user-provided", "unevaluated"],
    example: {
      title: "A strip of paracetamol",
      intro: "A made-up receipt line: \"Dolo 650, strip of 15, ₹31.50\".",
      rows: [
        { label: "Formulation", value: "Paracetamol 650 mg (alias \"Dolo 650\")", evidence: "rule-engine" },
        { label: "Price basis", value: "Per strip of 15, stated on the line", evidence: "user-provided" },
        { label: "Price per tablet", value: "₹31.50 ÷ 15 = ₹2.10", evidence: "rule-engine" },
        { label: "NPPA ceiling", value: "₹2.05 per tablet before GST, up to ₹2.15 with GST", evidence: "external" },
        { label: "Result", value: "Within the ceiling plus GST", evidence: "rule-engine" },
      ],
      conclusion: "Compared per tablet, the price is within the ceiling. Compared per strip, it would have looked fifteen times too high.",
    },
    limitations: [
      `The list has ${NPPA_CEILINGS} ceiling prices, of which ${NPPA_COMPARABLE_CEILINGS} can be compared with a bill. A medicine missing from it is not necessarily uncontrolled.`,
      "Ceilings are those effective 1 April 2026, with later orders up to 2 November 2026, and exclude GST. NPPA revises them every April.",
      "It holds no Jan Aushadhi prices, stock or shops. It points to the government's own app and helpline.",
      "Shorthand expansion covers a small fixed set of abbreviations; anything else is left as written.",
    ],
    references: [
      { name: "NPPA ceiling prices, general orders", detail: `${NPPA_CEILINGS} ceiling prices, each with its order, serial number and page; brand names of 11 products`, date: "Orders of 25 March 2026, effective 1 April 2026, and later ones up to 2 November 2026; read on 29 December 2026", location: "packages/dawacheck/dawacheck/data/nppa_ceilings.json" },
      { name: "Price basis rules", detail: "Per unit, strip, pack and line-total conversion; refuses to guess", date: "Not a dataset (ADR-012)", location: "packages/dawacheck/dawacheck/price_basis.py" },
    ],
    cta: { label: "Check a medicine", href: moduleHref("dawacheck") },
  },
};
