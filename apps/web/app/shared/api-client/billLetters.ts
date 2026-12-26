// GENERATED - do not edit; source: packages/api-client/src
/* eslint-disable */
// The two letters BillNyay keeps for a case (ADR-055): the appeal to the insurer, written from the documents, and the
// letter to the hospital, written from the bill audit. Only the second goes out of date with the audit.

export type LetterKind = "insurer_denial_appeal" | "hospital_bill_query";

export interface Letters<T> {
  appeal: T | null;
  hospital: T | null;
  /** How often the audit changed. An answer about a line can be saved while a letter is being written. */
  audits: number;
  /** Why the letter to the hospital was removed. */
  outdated: "audit" | "points" | null;
}

export type LettersAction<T> =
  | { type: "write"; hospital: boolean }
  | { type: "written"; letter: T; audits: number }
  | { type: "audit" }
  | { type: "points" }
  | { type: "reset" };

export const NO_LETTERS: Letters<never> = { appeal: null, hospital: null, audits: 0, outdated: null };

export function lettersReducer<T extends { letter_kind?: LetterKind }>(state: Letters<T>, action: LettersAction<T>): Letters<T> {
  const audits = state.audits + (action.type === "audit" ? 1 : 0);
  switch (action.type) {
    case "write":
      return action.hospital ? { ...state, hospital: null, outdated: null } : state;
    case "written":
      if (action.letter.letter_kind !== "hospital_bill_query") return { ...state, appeal: action.letter };
      if (action.audits !== state.audits) return { ...state, hospital: null, outdated: "audit" };
      return { ...state, hospital: action.letter, outdated: null };
    case "reset":
      return { ...NO_LETTERS, audits };
    default:
      return { ...state, audits, hospital: null, outdated: state.hospital ? action.type : state.outdated };
  }
}

/** The stored letter of one kind: its signed PDF, or the check that the PDF is unchanged. */
export const letterPath = (caseId: string, what: "pdf" | "verify", kind: LetterKind) =>
  `/api/v1/billnyay/cases/${encodeURIComponent(caseId)}/appeal/${what}?letter_kind=${kind}`;
