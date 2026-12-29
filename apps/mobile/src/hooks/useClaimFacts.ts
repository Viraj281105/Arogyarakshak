import { useEffect, useRef, useState } from 'react';
import { loadClaimFacts, removeClaimFact, saveClaimFacts } from '../services/claimFacts';
import type { ClaimFact, ClaimFactInput, FactKey } from '../shared/api-client';

/**
 * The confirmed facts of the open case (ADR-041). `fill` runs once they are loaded; `replace` is true when another case
 * was open on this screen before, so none of its values may stay. `handedOver` changes when another module put new facts into
 * the same case; they are then loaded again and `fill` is told so. A failure to load or save never stops the screen.
 */
export function useClaimFacts(caseId: string | null, fill: (facts: ClaimFact[], replace: boolean, isNew: boolean) => void, handedOver = 0) {
  const [saved, setSaved] = useState<ClaimFact[]>([]);
  const [saveState, setSaveState] = useState<'saved' | 'failed' | null>(null);
  const lastCase = useRef<string | null>(null);
  const lastHandedOver = useRef(0);
  const fillRef = useRef(fill);
  useEffect(() => {
    fillRef.current = fill;
  });

  useEffect(() => {
    if (!caseId) return;
    const replace = lastCase.current !== null && lastCase.current !== caseId;
    lastCase.current = caseId;
    const isNew = lastHandedOver.current !== handedOver;
    lastHandedOver.current = handedOver;
    let cancelled = false;
    const use = (facts: ClaimFact[]) => {
      setSaved(facts);
      setSaveState(null);
      fillRef.current(facts, replace, isNew);
    };
    loadClaimFacts(caseId).then(
      (facts) => {
        if (!cancelled) use(facts);
      },
      () => {
        if (!cancelled && replace) use([]);
      },
    );
    return () => {
      cancelled = true;
    };
  }, [caseId, handedOver]);

  const keep = async (facts: ClaimFactInput[], cleared: FactKey[] = []) => {
    if (!caseId || facts.length === 0) return;
    try {
      for (const key of cleared) await removeClaimFact(caseId, key);
      const now = await saveClaimFacts(caseId, facts);
      if (lastCase.current !== caseId) return;
      setSaved(now);
      setSaveState('saved');
    } catch {
      if (lastCase.current === caseId) setSaveState('failed');
    }
  };

  return { saved, setSaved, saveState, keep };
}
