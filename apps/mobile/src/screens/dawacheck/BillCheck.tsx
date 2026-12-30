import React, { useRef, useState } from 'react';
import { AccessibilityInfo, View } from 'react-native';
import { api, type ApiError } from '../../api';
import { Button, Card, CardTitle, Notice, Small, TickRow } from '../../components';
import {
  draftFromDocument, draftFromPhoto, edited, emptyLine, isBlank, lineProblem, MAX_BILL_LINES, toPayload, type BillCheckResult, type DraftLine, type PhotoMedicine,
} from '../../services/medicineBill';
import { useTheme } from '../../theme';
import { tr, useTranslation } from '../../translations/tr';
import { BillAnswer } from './BillAnswer';
import { BillLine } from './BillLine';
import { PhotoReader } from './PhotoReader';

type Filled = { added: number; unsettled: number; noRoom: number };
const said = (e: unknown) => (e as ApiError).detail || (e as Error).message || tr('Something went wrong');

/**
 * A whole bill at once (ADR-067). Lines are typed, or filled from the case's documents, and then confirmed by the
 * person: any change to a line clears the confirmation and the old answer. Nothing typed is kept or sent later.
 */
export const BillCheck: React.FC<{ caseId?: string | null; ready: boolean }> = ({ caseId, ready: caseIsRead }) => {
  useTranslation();
  const { spacing } = useTheme();
  const nextId = useRef(2);
  const [lines, setLines] = useState<DraftLine[]>([emptyLine(1)]);
  const [confirmed, setConfirmed] = useState(false);
  const [busy, setBusy] = useState<'no' | 'filling' | 'checking'>('no');
  const [filled, setFilled] = useState<Filled | null>(null);
  const [fillError, setFillError] = useState<string | null>(null);
  const [result, setResult] = useState<BillCheckResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  const change = (update: (lines: DraftLine[]) => DraftLine[]) => {
    setLines(update);
    setConfirmed(false);
    setResult(null);
    setError(null);
  };

  const fill = async () => {
    if (!caseId) return;
    setBusy('filling');
    setFillError(null);
    try {
      const rows = await api.dawacheck.caseBenchmark(caseId);
      const read = rows.flatMap((r) => (r.bill_line ? [r.bill_line] : []));
      const typed = lines.filter((l) => !isBlank(l));
      const taken = read.slice(0, MAX_BILL_LINES - typed.length).map((l) => draftFromDocument(nextId.current++, l));
      if (taken.length > 0) change(() => [...typed, ...taken]);
      setFilled({ added: taken.length, unsettled: rows.length - read.length, noRoom: read.length - taken.length });
    } catch (e) {
      setFillError(said(e));
    } finally {
      setBusy('no');
    }
  };

  const addFromPhoto = (read: readonly PhotoMedicine[]): number => {
    const typed = lines.filter((l) => !isBlank(l));
    const taken = read.slice(0, MAX_BILL_LINES - typed.length).map((m) => draftFromPhoto(nextId.current++, m));
    if (taken.length > 0) change(() => [...typed, ...taken]);
    return taken.length;
  };

  const used = lines.filter((l) => !isBlank(l));
  const complete = used.length > 0 && used.every((l) => !lineProblem(l));
  const locked = busy !== 'no';
  const check = async () => {
    if (!complete || !confirmed || locked) return;
    setLines(used); // so the numbers in the answer are the numbers of the lines above it
    setBusy('checking');
    setResult(null);
    setError(null);
    try {
      setResult(await api.dawacheck.checkBill(used.map(toPayload)));
      AccessibilityInfo.announceForAccessibility(tr('What the check found'));
    } catch (e) {
      setError(said(e));
    } finally {
      setBusy('no');
    }
  };

  return (
    <>
      <Card style={{ marginBottom: spacing.md }}>
        <CardTitle>{tr('Check a whole bill')}</CardTitle>
        <Small>{tr('Enter each medicine as the bill and the pack print it. Leave out what you do not know: the check then says what is missing. It never takes a price from another strength or form.')}</Small>
        <View style={{ gap: spacing.sm, marginTop: spacing.sm }}>
          <PhotoReader disabled={locked} onRead={addFromPhoto} />
          {caseId && caseIsRead && (
            <Button title={busy === 'filling' ? tr('Reading your documents…') : tr('Fill in from your documents')} variant="secondary" disabled={locked || filled !== null} onPress={() => void fill()} />
          )}
          {fillError && <Notice tone="danger">{tr('Could not read the medicines of this case: {error}', { error: fillError })}</Notice>}
          {filled && (
            <Notice tone={filled.unsettled + filled.noRoom > 0 ? 'warning' : 'info'}>
              {tr('Lines filled in: {count}. Compare each one with your bill and correct it.', { count: filled.added })}
              {filled.unsettled > 0 && ` ${tr('Medicines left out because their reading is not settled: {count}. Add them by hand from the bill.', { count: filled.unsettled })}`}
              {filled.noRoom > 0 && ` ${tr('Medicines left out because one check takes {max} lines: {count}.', { max: MAX_BILL_LINES, count: filled.noRoom })}`}
            </Notice>
          )}
          <View>
            {lines.map((line, i) => (
              <BillLine
                key={line.id}
                line={line}
                number={i + 1}
                disabled={locked}
                onChange={(c) => change((all) => all.map((l) => (l.id === line.id ? edited(l, c) : l)))}
                onRemove={() => change((all) => (all.length > 1 ? all.filter((l) => l.id !== line.id) : [emptyLine(nextId.current++)]))}
              />
            ))}
          </View>
          <Button title={tr('Add a medicine')} variant="secondary" disabled={locked || lines.length >= MAX_BILL_LINES} onPress={() => change((all) => [...all, emptyLine(nextId.current++)])} />
          <Button
            title={tr('Clear all lines')}
            variant="outline"
            disabled={locked}
            onPress={() => {
              change(() => [emptyLine(nextId.current++)]);
              setFilled(null);
              setFillError(null);
            }}
          />
          <TickRow label={tr('I have compared these lines with my bill or pack and they are right.')} checked={confirmed} disabled={!complete || locked} onChange={setConfirmed} />
          <Button title={busy === 'checking' ? tr('Checking…') : tr('Compare with the ceilings')} disabled={locked || !complete || !confirmed} onPress={() => void check()} />
          {!complete && <Small>{tr('Enter at least one medicine, and settle the notes beside the lines.')}</Small>}
          {error && <Notice tone="danger">{tr('Could not check the bill: {error}', { error })}</Notice>}
        </View>
      </Card>
      {result && <BillAnswer result={result} />}
    </>
  );
};
