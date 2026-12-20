// The confirmed claim facts of a case (ADR-041). The session cookie authorizes each call.
import { claimFactPaths, type ClaimFact, type ClaimFactInput, type ClaimFactList, type FactKey } from "../shared/api-client";
import { apiErrorMessage, apiFetch } from "./apiFetch";

/** A case whose owner did not agree to keep details has none: that is an answer, not a failure. */
export async function loadClaimFacts(caseId: string): Promise<ClaimFact[]> {
  const res = await apiFetch(claimFactPaths.list(caseId), { headers: { Accept: "application/json" } });
  if (res.status === 403) return [];
  if (!res.ok) throw new Error(await apiErrorMessage(res));
  return ((await res.json()) as ClaimFactList).facts;
}

/** Saves facts the person confirmed or typed, and returns everything now saved. */
export async function saveClaimFacts(caseId: string, facts: ClaimFactInput[]): Promise<ClaimFact[]> {
  const res = await apiFetch(claimFactPaths.list(caseId), {
    method: "PUT",
    headers: { Accept: "application/json", "Content-Type": "application/json" },
    body: JSON.stringify({ facts }),
  });
  if (!res.ok) throw new Error(await apiErrorMessage(res));
  return ((await res.json()) as ClaimFactList).facts;
}

/** Removes the fact and its earlier values. 404 counts as done. */
export async function removeClaimFact(caseId: string, key: FactKey): Promise<void> {
  const res = await apiFetch(claimFactPaths.one(caseId, key), { method: "DELETE" });
  if (!res.ok && res.status !== 404) throw new Error(await apiErrorMessage(res));
}
