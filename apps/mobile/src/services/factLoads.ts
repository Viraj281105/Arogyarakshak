import type { ClaimFact } from '../shared/api-client';

/** What the form takes: `replace` when another case was open before, `isNew` when the facts changed since the form was filled. */
export interface Fill {
  facts: ClaimFact[];
  replace: boolean;
  isNew: boolean;
}

/**
 * Which case one form belongs to, and what it still has to take from it (ADR-041, ADR-084). A reading can be cut off when the person
 * leaves the screen; what it was for stays due until one is finished.
 */
export function factLoads() {
  let open: string | null = null;
  let loaded: string | null = null;
  let lastHandedOver = 0;
  let replace = false;
  let isNew = false;
  return {
    isOpen: (caseId: string) => open === caseId,
    start(caseId: string, handedOver: number): void {
      replace ||= open !== null && open !== caseId;
      isNew ||= lastHandedOver !== handedOver;
      open = caseId;
      lastHandedOver = handedOver;
    },
    /** `facts` is null when they could not be loaded, `before` is what was shown until now. Null: leave the form as it is. */
    finish(caseId: string, facts: ClaimFact[] | null, before: readonly ClaimFact[]): Fill | null {
      if (!facts && !replace) return null;
      const back = loaded === caseId && !replace && !isNew;
      const taken = (facts ?? []).filter((f) => !back || !before.some((b) => b.key === f.key && b.value === f.value));
      const fill = back && taken.length === 0 ? null : { facts: taken, replace, isNew: isNew || back };
      loaded = facts ? caseId : null;
      replace = false;
      isNew = false;
      return fill;
    },
  };
}
