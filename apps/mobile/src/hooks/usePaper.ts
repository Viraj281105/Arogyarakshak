import { useEffect, useRef, useState } from 'react';
import { useNavigation } from '@react-navigation/native';
import { LetterReadError, RETRYABLE, type LetterProblemKind, type PatientReadOptions } from '../services/denialLetter';
import { discardPaper, paperError, paperProblem, photoPaper, type Paper } from '../services/paper';
import { pickPaper } from '../services/pickPaper';

export type Wait = { seconds: number; attempt: number; attempts: number };
export type PaperPhase<T> =
  | { name: 'idle' }
  | { name: 'reading'; wait: Wait | null }
  | { name: 'error'; error: LetterReadError; canRetry: boolean }
  | { name: 'done'; answer: T };

export interface PaperReading<T> {
  phase: PaperPhase<T>;
  choose: () => void;
  photograph: () => void;
  retry: () => void;
  reset: () => void;
}

/**
 * Choose or photograph one paper, send it, hold the answer. The paper is let go as soon as it was read or refused, and
 * when the person leaves; it is kept only while "Try again" can still use it.
 */
export function usePaper<T>(send: (paper: Paper, options: PatientReadOptions) => Promise<T>, sentences: Record<LetterProblemKind, string>, onRead?: (answer: T) => void): PaperReading<T> {
  const navigation = useNavigation<any>();
  const [phase, setPhase] = useState<PaperPhase<T>>({ name: 'idle' });
  const held = useRef<Paper | null>(null);
  const running = useRef<AbortController | null>(null);
  const left = useRef(false);

  const drop = () => {
    if (held.current) void discardPaper(held.current);
    held.current = null;
  };
  useEffect(() => {
    left.current = false;
    return () => {
      left.current = true;
      running.current?.abort();
      drop();
    };
  }, []);

  const read = async (paper: Paper) => {
    running.current?.abort();
    if (held.current !== paper) drop();
    held.current = paper;
    if (left.current) return drop();
    const problem = paperProblem(paper);
    if (problem) {
      drop();
      return setPhase({ name: 'error', error: paperError(problem, sentences), canRetry: false });
    }
    const controller = new AbortController();
    running.current = controller;
    setPhase({ name: 'reading', wait: null });
    try {
      const answer = await send(paper, {
        signal: controller.signal,
        onWait: (seconds, attempt, attempts) => setPhase({ name: 'reading', wait: { seconds, attempt, attempts } }),
      });
      if (controller.signal.aborted) return;
      drop();
      setPhase({ name: 'done', answer });
      onRead?.(answer);
    } catch (e) {
      if (controller.signal.aborted) return;
      const error = e instanceof LetterReadError ? e : paperError('other', sentences);
      const canRetry = RETRYABLE.includes(error.kind);
      if (!canRetry) drop();
      setPhase({ name: 'error', error, canRetry });
    }
  };

  return {
    phase,
    choose: () =>
      void pickPaper().then(
        (paper) => (paper ? read(paper) : undefined),
        () => setPhase({ name: 'error', error: paperError('other', sentences), canRetry: false }),
      ),
    photograph: () => navigation.navigate('CameraScan', { documentType: 'general', captureOnly: true, onCaptured: (photo: { uri: string; mimeType: string }) => void read(photoPaper(photo)) }),
    retry: () => {
      if (held.current) void read(held.current);
    },
    reset: () => {
      running.current?.abort();
      drop();
      setPhase({ name: 'idle' });
    },
  };
}
