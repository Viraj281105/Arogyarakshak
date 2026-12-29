/** SchemeSetu: income profile (#92). The household check uses the generated types. Mirrors the FastAPI schemas in apps/api. */

// --- SchemeSetu consent-bounded income profile (#92) ---
export interface IncomeProfileRequest {
  annual_income_inr: number;
  state: string;
}

export interface IncomeProfileResponse {
  case_id: string;
  annual_income_inr: number;
  state: string;
  trigger: {
    status: 'FIRE' | 'NO_CHANGE' | 'INSUFFICIENT_EVIDENCE';
    reason: string;
    /** Income alone never triggers a run: no evaluated scheme defines an income ceiling. */
    income_role: 'NON_DETERMINATIVE';
  };
  background_eligibility: 'queued' | 'not_ready' | 'not_triggered';
  missing_context: string[];
}
