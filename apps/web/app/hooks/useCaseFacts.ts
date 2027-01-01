"use client";

import { useEffect, useState } from "react";
import { loadClaimFacts } from "../lib/claimFactsApi";
import type { ClaimFact } from "../shared/api-client";

const NONE: readonly ClaimFact[] = [];

/** What the person confirmed for the open case, read when a form opens (ADR-041, ADR-084). Empty while it loads, without a case
 *  and when it cannot be loaded: every form also works by hand. */
export function useCaseFacts(caseId: string | null | undefined): readonly ClaimFact[] {
  const [held, setHeld] = useState<{ caseId: string; facts: ClaimFact[] } | null>(null);
  useEffect(() => {
    if (!caseId) return;
    let cancelled = false;
    loadClaimFacts(caseId).then(
      (facts) => !cancelled && setHeld({ caseId, facts }),
      () => undefined,
    );
    return () => {
      cancelled = true;
    };
  }, [caseId]);
  return held && held.caseId === caseId ? held.facts : NONE;
}
