// Rules for the DaaviSetu sheet on the web (ADR-069): what the case proposes is not on the sheet until the person says yes.
// The server applies the same rules again and refuses a sheet that is not complete.

export const SHEET_FIELDS = ["patient_name", "policy_number", "hospital_name", "treatment_plan", "diagnosis", "estimated_cost"] as const;
export type SheetField = (typeof SHEET_FIELDS)[number];
export const HOSPITAL_FIELDS: readonly SheetField[] = ["treatment_plan", "diagnosis", "estimated_cost"];

export interface Proposal {
  value: string;
  source: "case_fact" | "document" | "bill_total";
  document: string | null;
}
export interface FieldProgress {
  field: SheetField;
  state: FieldState;
  value: string | null;
  proposals: Proposal[];
}
export type FieldState = "filled" | "waiting" | "missing" | "left_for_hospital";
export type Entered = Record<SheetField, string>;

export const NOTHING_ENTERED: Entered = {
  patient_name: "", policy_number: "", hospital_name: "", treatment_plan: "", diagnosis: "", estimated_cost: "",
};

/** Rupees as typed, or null. Zero is no estimate. */
export function costOf(typed: string): number | null {
  const plain = typed.trim().replace(/,/g, "");
  if (!/^\d+(\.\d{1,2})?$/.test(plain)) return null;
  const cost = Number(plain);
  return cost > 0 ? cost : null;
}

export function fieldState(field: SheetField, entered: Entered, left: readonly SheetField[], proposals: readonly Proposal[]): FieldState {
  const typed = entered[field].trim();
  if (field === "estimated_cost" ? costOf(typed) !== null : typed) return "filled";
  if (left.includes(field) && !typed && HOSPITAL_FIELDS.includes(field)) return "left_for_hospital";
  return proposals.length > 0 ? "waiting" : "missing";
}

/** Values the person confirmed for this sheet on an earlier visit. A proposal is never among them. */
export function confirmedBefore(fields: readonly FieldProgress[]): { entered: Partial<Entered>; left: SheetField[] } {
  const entered: Partial<Entered> = {};
  for (const f of fields) if (f.state === "filled" && f.value) entered[f.field] = f.value;
  return { entered, left: fields.filter((f) => f.state === "left_for_hospital").map((f) => f.field) };
}

/** Puts them only where nothing was typed meanwhile. */
export function withoutOverwriting(typed: Entered, confirmed: Partial<Entered>): Entered {
  const next = { ...typed };
  for (const f of SHEET_FIELDS) if (!next[f].trim() && confirmed[f]) next[f] = confirmed[f];
  return next;
}

export function claimBody(entered: Entered, left: readonly SheetField[]): Record<string, unknown> {
  const body: Record<string, unknown> = {};
  for (const f of SHEET_FIELDS) {
    if (f === "estimated_cost" ? costOf(entered[f]) === null : !entered[f].trim()) continue;
    body[f] = f === "estimated_cost" ? costOf(entered[f]) : entered[f].trim();
  }
  const forHospital = left.filter((f) => HOSPITAL_FIELDS.includes(f) && !(f in body));
  return forHospital.length > 0 ? { ...body, left_for_hospital: forHospital } : body;
}
