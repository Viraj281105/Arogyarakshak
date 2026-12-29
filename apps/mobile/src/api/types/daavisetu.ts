/** DaaviSetu: the cashless sheet and what follows it. The shapes come from the API contract (docs/api/openapi.json). */
import type { components } from '../../shared/api-client';

type Schemas = components['schemas'];

export type DaaviSetuSheetProgress = Schemas['SheetProgress'];
export type InsurerQuestionRequest = Schemas['InsurerQuestion'];
export type InsurerQuestionReply = Schemas['QuestionReply'];
export type RefusedRequest = Schemas['RefusedRequest'];
export type RefusalHandedOver = Schemas['RefusalHandedOver'];

export interface DaaviSetuFormData {
  policy_number: string;
  patient_name: string;
  hospital_name: string;
  /** Empty, or null for the cost, when the person left it for the hospital. */
  diagnosis: string;
  estimated_cost: number | null;
  treatment_plan: string;
}

export interface DaaviSetuClaimResponse {
  claim_id: string;
  form_data: DaaviSetuFormData;
  form_filled_pdf_path: string | null;
  status: string;
}
