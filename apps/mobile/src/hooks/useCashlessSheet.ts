import { useEffect, useRef, useState } from 'react';
import { api } from '../api';
import {
  NOTHING_ENTERED, confirmedBefore, withoutOverwriting,
  type Entered, type FieldProgress, type SheetField,
} from '../services/sheetFields';

/**
 * The boxes of the cashless sheet, and what the open case proposes for them (ADR-069). Only values the person confirmed
 * for this sheet before come back into the boxes by themselves. Nothing here is stored on the phone.
 */
export function useCashlessSheet(caseId: string | null, ready: boolean) {
  const [entered, setEntered] = useState<Entered>(NOTHING_ENTERED);
  const [left, setLeft] = useState<SheetField[]>([]);
  const [progress, setProgress] = useState<FieldProgress[]>([]);
  const [failed, setFailed] = useState(false);
  const [asked, setAsked] = useState(0);
  const lastCase = useRef<string | null>(null);
  const filledFor = useRef<string | null>(null);

  const clear = () => {
    setEntered(NOTHING_ENTERED);
    setLeft([]);
    setProgress([]);
    setFailed(false);
    filledFor.current = null;
  };

  // Another case: none of the values of the one before may stay.
  useEffect(() => {
    if (!caseId) return;
    if (lastCase.current !== null && lastCase.current !== caseId) clear();
    lastCase.current = caseId;
  }, [caseId]);

  useEffect(() => {
    if (!caseId || !ready) return;
    let cancelled = false;
    api.daavisetu.sheetProgress(caseId).then(
      ({ fields }) => {
        if (cancelled) return;
        setProgress(fields);
        setFailed(false);
        // Once for each case: after that the boxes are the person's.
        if (filledFor.current === caseId) return;
        filledFor.current = caseId;
        const before = confirmedBefore(fields);
        setEntered((typed) => withoutOverwriting(typed, before.entered));
        setLeft((now) => (now.length > 0 ? now : before.left));
      },
      () => {
        if (!cancelled) setFailed(true);
      },
    );
    return () => {
      cancelled = true;
    };
  }, [caseId, ready, asked]);

  return {
    entered,
    left,
    failed,
    clear,
    proposalsFor: (field: SheetField) => progress.find((f) => f.field === field)?.proposals ?? [],
    enter: (field: SheetField, value: string) => setEntered((now) => ({ ...now, [field]: value })),
    leave: (field: SheetField, on: boolean) => setLeft((now) => [...now.filter((f) => f !== field), ...(on ? [field] : [])]),
    /** Puts values back only where a box is empty. */
    putBack: (values: { entered: Partial<Entered>; left: SheetField[] }) => {
      setEntered((typed) => withoutOverwriting(typed, values.entered));
      setLeft((now) => [...new Set([...now, ...values.left])]);
    },
    reload: () => setAsked((n) => n + 1),
  };
}
