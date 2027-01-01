import { useEffect, useRef, useState } from 'react';
import { useIsFocused } from '@react-navigation/native';
import { factLoads } from '../services/factLoads';
import { loadClaimFacts, removeClaimFact, saveClaimFacts } from '../services/claimFacts';
import type { ClaimFact, ClaimFactInput, FactKey } from '../shared/api-client';

/**
 * The confirmed facts of the open case (ADR-041). `fill` runs once they are loaded; `replace` is true when another case
 * was open on this screen before, so none of its values may stay. `handedOver` changes when another module put new facts into
 * the same case; they are then loaded again and `fill` is told so. The screens of the tabs stay open, so a screen that comes back
 * into view reads the facts again, and `fill` gets only those that changed meanwhile (ADR-084). A failure never stops the screen.
 */
export function useClaimFacts(caseId: string | null, fill?: (facts: ClaimFact[], replace: boolean, isNew: boolean) => void, handedOver = 0) {
  const [saved, setSaved] = useState<ClaimFact[]>([]);
  const [saveState, setSaveState] = useState<'saved' | 'failed' | null>(null);
  const [loads] = useState(factLoads);
  const focused = useIsFocused();
  const now = useRef({ fill, saved });
  useEffect(() => {
    now.current = { fill, saved };
  });

  useEffect(() => {
    if (!caseId || !focused) return;
    loads.start(caseId, handedOver);
    let cancelled = false;
    const use = (facts: ClaimFact[] | null) => {
      if (cancelled) return;
      const taken = loads.finish(caseId, facts, now.current.saved);
      if (facts || taken) setSaved(facts ?? []);
      if (!taken) return;
      setSaveState(null);
      now.current.fill?.(taken.facts, taken.replace, taken.isNew);
    };
    loadClaimFacts(caseId).then(use, () => use(null));
    return () => {
      cancelled = true;
    };
  }, [caseId, handedOver, focused, loads]);

  const keep = async (facts: ClaimFactInput[], cleared: FactKey[] = []) => {
    if (!caseId || facts.length === 0) return;
    try {
      for (const key of cleared) await removeClaimFact(caseId, key);
      const kept = await saveClaimFacts(caseId, facts);
      if (!loads.isOpen(caseId)) return;
      setSaved(kept);
      setSaveState('saved');
    } catch {
      if (loads.isOpen(caseId)) setSaveState('failed');
    }
  };

  return { saved, setSaved, saveState, keep };
}
