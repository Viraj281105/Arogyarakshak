// Rules for the cashless sheet on the phone (ADR-069): what the case proposes is not on the sheet until the person says yes.
// The web has the same rules (daavisetu/sheetFields.ts), and the server applies them again.
import { rupees, type components } from '../shared/api-client';
import { msg } from '../translations/tr';

export type FieldProgress = components['schemas']['FieldProgress'];
export type Proposal = components['schemas']['Proposal'];
export type SheetField = FieldProgress['field'];
export type FieldState = FieldProgress['state'];
export type Entered = Record<SheetField, string>;

export const SHEET_FIELDS: readonly SheetField[] = ['patient_name', 'policy_number', 'hospital_name', 'treatment_plan', 'diagnosis', 'estimated_cost'];
export type HospitalField = 'treatment_plan' | 'diagnosis' | 'estimated_cost';
/** What the hospital states on a cashless request, so the person may leave it to them. */
export const isForHospital = (field: SheetField): field is HospitalField => SHEET_FIELDS.indexOf(field) > 2;

export const NOTHING_ENTERED: Entered = {
  patient_name: '', policy_number: '', hospital_name: '', treatment_plan: '', diagnosis: '', estimated_cost: '',
};

/** Rupees as typed, or null. Zero is no estimate. The server takes at most a hundred crore. */
export function costOf(typed: string): number | null {
  const cost = rupees(typed);
  return cost && cost <= 1_000_000_000 ? cost : null;
}

const isFilled = (field: SheetField, entered: Entered) =>
  field === 'estimated_cost' ? costOf(entered[field]) !== null : entered[field].trim() !== '';

export function fieldState(field: SheetField, entered: Entered, left: readonly SheetField[], proposals: readonly Proposal[]): FieldState {
  if (isFilled(field, entered)) return 'filled';
  if (left.includes(field) && !entered[field].trim() && isForHospital(field)) return 'left_for_hospital';
  return proposals.length > 0 ? 'waiting' : 'missing';
}

export function sheetCounts(entered: Entered, left: readonly SheetField[], proposalsFor: (field: SheetField) => readonly Proposal[]): Record<FieldState, number> {
  const counts = { filled: 0, waiting: 0, missing: 0, left_for_hospital: 0 };
  for (const field of SHEET_FIELDS) counts[fieldState(field, entered, left, proposalsFor(field))] += 1;
  return counts;
}

/** Values the person confirmed for this sheet on an earlier visit. A proposal is never among them. */
export function confirmedBefore(fields: readonly FieldProgress[]): { entered: Partial<Entered>; left: SheetField[] } {
  const entered: Partial<Entered> = {};
  for (const f of fields) if (f.state === 'filled' && f.value) entered[f.field] = f.value;
  return { entered, left: fields.filter((f) => f.state === 'left_for_hospital').map((f) => f.field) };
}

/** Puts them only where nothing was typed meanwhile. */
export function withoutOverwriting(typed: Entered, confirmed: Partial<Entered>): Entered {
  const next = { ...typed };
  for (const f of SHEET_FIELDS) next[f] = next[f].trim() ? next[f] : confirmed[f] ?? next[f];
  return next;
}

export type ClaimBody = Partial<Record<Exclude<SheetField, 'estimated_cost'>, string>> & { estimated_cost?: number; left_for_hospital?: HospitalField[] };

/** Only what is filled in, and what is left to the hospital on purpose. */
export function claimBody(entered: Entered, left: readonly SheetField[]): ClaimBody {
  const body: ClaimBody = {};
  for (const f of SHEET_FIELDS) {
    if (!isFilled(f, entered)) continue;
    if (f === 'estimated_cost') body[f] = costOf(entered[f]) ?? undefined;
    else body[f] = entered[f].trim();
  }
  const forHospital = left.filter(isForHospital).filter((f) => !(f in body));
  return forHospital.length > 0 ? { ...body, left_for_hospital: forHospital } : body;
}

export interface RefusedFields {
  unconfirmed: SheetField[];
  missing: SheetField[];
  failed: { field: SheetField; reason: string }[];
}

const known = (value: unknown): SheetField[] => (Array.isArray(value) ? value.filter((f) => SHEET_FIELDS.includes(f)) : []);

/** The boxes a 422 names, or null when it names none this app knows. */
export function refusedFields(error: unknown): RefusedFields | null {
  const { statusCode, detail } = (error ?? {}) as { statusCode?: number; detail?: string };
  if (statusCode !== 422 || !detail) return null;
  try {
    const said = JSON.parse(detail) ?? {};
    const failed = (Array.isArray(said.failed_fields) ? said.failed_fields : []).filter((f: { field?: SheetField }) => known([f?.field]).length > 0);
    const fields = { unconfirmed: known(said.unconfirmed_fields), missing: known(said.missing_fields), failed };
    return fields.unconfirmed.length + fields.missing.length + failed.length > 0 ? fields : null;
  } catch {
    return null;
  }
}

/** Why a value cannot be on the PDF (daavisetu.sheet_readback). */
export const FAILED_BECAUSE: Record<string, string> = {
  cannot_be_printed: msg('{field}: this has letters or signs the PDF cannot print. Write it in another way.'),
  too_long: msg('{field}: this is too long for the sheet. Make it shorter.'),
  cut_off: msg('{field}: this is too long for the sheet. Make it shorter.'),
  not_found: msg('{field}: this did not come out on the PDF as you entered it. Write it in another way.'),
};

/** The boxes of a sheet that waited on this phone. The person typed or confirmed every value in it. */
export function enteredFrom(body: unknown): { entered: Partial<Entered>; left: SheetField[] } {
  const sent = (body ?? {}) as Record<string, unknown>;
  const entered: Partial<Entered> = {};
  for (const f of SHEET_FIELDS) {
    const value = sent[f];
    if (typeof value === 'string' || typeof value === 'number') entered[f] = String(value);
  }
  return { entered, left: known(sent.left_for_hospital) };
}
