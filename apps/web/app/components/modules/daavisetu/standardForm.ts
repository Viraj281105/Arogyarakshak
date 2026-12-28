// The full standard cashless form on the web (ADR-074). The list of fields, their printed words and who fills them come from the
// server; this file only decides what to show and explains the family's fields in plain words.
import { msg } from "../../../i18n/format";
import type { Proposal } from "./sheetFields";

export interface FormField {
  id: string;
  part: number;
  ref: string;
  label: string;
  kind: string;
  who: "family" | "doctor" | "hospital" | "declaration";
  hint: string;
  options: string[];
  under: string | null;
  only_if_yes: string | null;
}
export interface StandardFormData {
  source: { circular: string };
  parts: { number: number; heading: string }[];
  questions: Record<string, string>;
  fields: FormField[];
  from_sheet: Record<string, string> | null;
  proposals: Record<string, Proposal[]>;
}
export type Answers = Record<string, string>;

/** The boxes the family sees: its own fields without those already on the sheet, and details only after a yes. */
export function familyFields(form: StandardFormData, answers: Answers): FormField[] {
  return form.fields.filter(
    (f) => f.who === "family" && !(f.id in (form.from_sheet ?? {})) && (!f.only_if_yes || answers[f.only_if_yes] === "Yes"),
  );
}

/** Only what was answered and is on screen. A field without an answer is left out, never sent as "No" or 0. */
export function answersToSend(form: StandardFormData, answers: Answers): Answers {
  const body: Answers = {};
  for (const f of familyFields(form, answers)) {
    const answer = (answers[f.id] ?? "").trim();
    if (answer) body[f.id] = answer;
  }
  return body;
}

/** The parts with fields that are not the family's, in the order of the form. */
export function othersFields(form: StandardFormData): { number: number; heading: string; fields: FormField[] }[] {
  return form.parts
    .map((p) => ({ ...p, fields: form.fields.filter((f) => f.part === p.number && f.who !== "family") }))
    .filter((p) => p.fields.length > 0);
}

export const FIELD_HELP: Record<string, string> = {
  tpa_or_insurer: msg("The company that handles your claims. Look for its name on your insurance card."),
  toll_free_phone: msg("The free phone number of that company. Look on your insurance card."),
  gender: msg("Of the patient."),
  age: msg("Of the patient. Years, or years/months, for example 44/3."),
  date_of_birth: msg("Of the patient."),
  contact_number: msg("A phone number of the patient."),
  relative_contact_number: msg("A phone number of the relative who is with the patient."),
  insured_card_id: msg("The ID number on the patient's insurance card."),
  employee_id: msg("Only if the insurance comes from an employer."),
  other_insurance: msg("Any second health policy for the patient."),
  other_insurance_company: msg("The name of the other insurance company."),
  other_insurance_details: msg("For example the number of the other policy."),
  family_physician: msg("A doctor the family usually goes to."),
  family_physician_name: msg("The name of that doctor."),
  family_physician_contact: msg("A phone number of that doctor, if you have it."),
  patient_address: msg("Where the patient lives now."),
  occupation: msg("The work the patient does."),
};

export const PART_HELP: Record<number, string> = {
  1: msg("Contact details that the hospital knows."),
  3: msg("The illness, the diagnosis and the treatment. Only the treating doctor can state these."),
  4: msg("The admission, past illnesses and the expected cost."),
  5: msg("The doctor's details, the hospital's seal and your signature. Sign on the hospital's own form."),
  6: msg("What the patient agrees to. Read it on the hospital's own form before you sign there."),
  7: msg("What the hospital agrees to."),
};

export const OPTION_WORDS: Record<string, string> = {
  Yes: msg("Yes"), No: msg("No"), Male: msg("Male"), Female: msg("Female"), "Third Gender": msg("Third gender"),
};

export const REASON_WORDS: Record<string, string> = {
  not_a_date: msg("This is not a possible date of birth."),
  not_an_age: msg("Type years, or years/months, for example 44/3."),
  age_and_birth_date_differ: msg("The age and the date of birth do not fit together. Correct one, or leave one empty."),
  too_long: msg("This is too long for the box."),
  cannot_be_printed: msg("The PDF cannot print some of these letters or signs."),
  not_found: msg("This did not come out as you entered it."),
};

export const OTHER_REASON = msg("Check this box.");
