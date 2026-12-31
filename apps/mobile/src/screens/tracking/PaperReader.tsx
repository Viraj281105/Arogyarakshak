import React, { useState } from 'react';
import { AccessibilityInfo, StyleSheet, View } from 'react-native';
import { Button, Card, Dot, Notice, PaperSource, Quote, Small, Strong, TickRow } from '../../components';
import { usePaper } from '../../hooks/usePaper';
import { useLanguage } from '../../hooks/useLanguage';
import {
  canBeKept, DIFFERENCE, FIELD_LABEL, notFound, PAPER_KINDS, PAPER_PROBLEMS, paperFacts, paperRows, readPaper, shownValue,
  type PaperKind, type PaperLine, type PaperRead, type PaperRow,
} from '../../services/casePaper';
import { saveClaimFacts } from '../../services/claimFacts';
import type { ClaimFact, ClaimFactInput } from '../../shared/api-client';
import { useTheme } from '../../theme';
import { tr } from '../../translations/tr';
import { Choice as Buttons } from '../bimanyay/RejectionQuestions';

/** `now` is every fact of the case after saving, `ticked` what the person just confirmed. */
type OnKept = (now: ClaimFact[], ticked: ClaimFactInput[]) => void;

/** "Read one of your papers" (plan item K4, ADR-077): the paper's words beside each value, and a tick before one is kept. */
export const PaperReader: React.FC<{ caseId: string; onKept: OnKept }> = ({ caseId, onKept }) => {
  useLanguage();
  const { spacing } = useTheme();
  const [kind, setKind] = useState<PaperKind | ''>('');
  const paper = usePaper<{ kind: PaperKind; read: PaperRead }>(
    async (file, options) => ({ kind: kind as PaperKind, read: await readPaper(caseId, kind as PaperKind, file, options) }),
    PAPER_PROBLEMS,
    () => AccessibilityInfo.announceForAccessibility(tr('What we read. Check it against your paper')),
  );
  const { phase } = paper;

  return (
    <Card style={{ marginBottom: spacing.md, gap: spacing.xs }}>
      <Strong header>{tr('Read one of your papers')}</Strong>
      <Small>{tr('Choose a policy schedule, a discharge summary or a printed prescription. We show what we can read, with the words it came from, and you check each value. Handwriting is not read.')}</Small>
      <Strong>{tr('Which paper is it?')}</Strong>
      <Buttons
        options={PAPER_KINDS.map((k) => [k.value, tr(k.label)])}
        value={kind}
        onPick={(value) => {
          if (phase.name === 'reading' || value === kind) return;
          setKind(value as PaperKind);
          if (phase.name === 'done') paper.reset();
        }}
      />
      <PaperSource paper={paper} reading={tr('Reading your paper. A long file or a photo can take a minute.')} promise={tr('We do not keep your paper. It is read and then discarded.')} disabled={!kind} />
      {phase.name === 'done' && (
        <>
          <Strong header>{tr('What we read. Check it against your paper')}</Strong>
          <PaperCheck caseId={caseId} kind={phase.answer.kind} read={phase.answer.read} onKept={onKept} />
        </>
      )}
    </Card>
  );
};

type Show = (value: string, kind: PaperRow['field']['kind']) => string;

/** How well the paper was read, and what on it does not match the case. */
export const PaperNotes: React.FC<{ read: PaperRead; show: Show }> = ({ read, show }) => {
  useLanguage();
  return (
    <>
      {read.note === 'partial' && (
        <Small tone="warning">{tr('We could read {read} of {total} pages. What we did not find may stand on a page we did not read.', { read: read.pages_read ?? 0, total: read.pages_total ?? 0 })}</Small>
      )}
      {read.note === 'low_quality' && <Small tone="warning">{tr('The photo was hard to read, so some words may be wrong. Compare each word with your paper.')}</Small>}
      {(read.disagreements ?? []).length > 0 && (
        <View>
          <Notice>{tr('Some details do not match. We do not know which one is right:')}</Notice>
          {read.disagreements!.map((d, i) => {
            const type = read.reading!.fields.find((f) => f.name === d.field)?.kind ?? 'text';
            return <Dot key={i} tone="plain">{tr(DIFFERENCE[d.kind], { field: tr(FIELD_LABEL[d.field]), paper: show(d.document_value, type), other: show(d.other_value, type) })}</Dot>;
          })}
        </View>
      )}
    </>
  );
};

/** The words a value was read from, and their page. */
export const PaperWords: React.FC<{ quote?: string | null; value?: string | null; page?: number | null }> = ({ quote, value, page }) => {
  useLanguage();
  return (
    <>
      {quote && quote !== value ? <Quote>{quote}</Quote> : null}
      {page != null && <Small>{tr('Page {page} of the file', { page })}</Small>}
    </>
  );
};

const PaperCheck: React.FC<{ caseId: string; kind: PaperKind; read: PaperRead; onKept: OnKept }> = ({ caseId, kind, read, onKept }) => {
  const { language } = useLanguage();
  const { colors, spacing } = useTheme();
  const [rows, setRows] = useState<PaperRow[]>(() => paperRows(read));
  const [saving, setSaving] = useState<'no' | 'busy' | 'done'>('no');
  const [error, setError] = useState<string | null>(null);
  if (!read.reading) return <Notice>{tr('We could not read this file. Try the PDF you were sent, or a clearer photo in good light.')}</Notice>;

  const show: Show = (value, type) => shownValue(value, type, `${language}-IN`);
  const change = (name: string, next: Partial<PaperRow>) => {
    setRows((all) => all.map((row) => (row.field.name === name ? { ...row, ...next } : row)));
    setSaving('no');
  };
  // Every case on the phone was started with the person's consent to keep its details.
  const keepable = rows.filter(canBeKept);
  const only = rows.filter((row) => !keepable.includes(row));
  const facts = paperFacts(kind, keepable);
  const lines = read.reading.lines ?? [];
  const missing = notFound(read).map((field) => tr(FIELD_LABEL[field.name]));
  if (kind === 'policy_schedule' && lines.length === 0) missing.push(tr('Limits for single treatments'));
  const keep = async () => {
    setSaving('busy');
    setError(null);
    try {
      onKept(await saveClaimFacts(caseId, facts), facts);
      setSaving('done');
    } catch (e) {
      setSaving('no');
      setError((e as { message?: string })?.message || tr('Something went wrong'));
    }
  };

  const words = (row: PaperRow) => <PaperWords quote={row.field.fact.quote} value={row.value} page={row.field.page} />;
  const box = [styles.box, { borderColor: colors.borderSubtle, gap: spacing.xs }];
  return (
    <>
      <PaperNotes read={read} show={show} />
      {rows.length === 0 && lines.length === 0 && <Notice>{tr('We found none of the details we look for. Check that you chose the right kind of paper.')}</Notice>}

      {keepable.map((row) => {
        const label = tr(FIELD_LABEL[row.field.name]);
        const several = row.field.fact.candidates ?? [];
        return (
          <View key={row.field.name} style={box}>
            <Small>{label}</Small>
            {row.value ? <Strong>{show(row.value, row.field.kind)}</Strong> : null}
            {several.length > 0 && (
              <>
                <Small tone="plain">{tr('The paper gives more than one. Which one is right?')}</Small>
                <Buttons options={several.map((value) => [value, show(value, row.field.kind)])} value={row.value} onPick={(value) => saving !== 'busy' && change(row.field.name, { value, ticked: true })} />
              </>
            )}
            {words(row)}
            {several.length === 0 && (
              <TickRow label={tr('This is what my paper says')} about={label} checked={row.ticked} disabled={saving === 'busy'} onChange={(ticked) => change(row.field.name, { ticked })} />
            )}
          </View>
        );
      })}
      {keepable.length > 0 && (
        <>
          <Small>{tr('Only the values you tick are saved with your case. A saved value replaces the one your case had; you can change or remove it under “Your claim details”.')}</Small>
          <Button title={saving === 'busy' ? tr('Saving…') : tr('Save the ticked values ({count})', { count: facts.length })} loading={saving === 'busy'} disabled={facts.length === 0 || saving !== 'no'} onPress={() => void keep()} />
          <View accessibilityLiveRegion="polite">
            {saving === 'done' && <Small>{tr('Saved with your case.')}</Small>}
            {error && <Notice tone="danger">{error}</Notice>}
          </View>
        </>
      )}

      {only.length > 0 && <Strong header>{keepable.length > 0 ? tr('Also on the paper. This is only shown, not saved') : tr('On the paper. This is only shown, not saved')}</Strong>}
      {only.map((row) => (
        <View key={row.field.name}>
          <Small>{tr(FIELD_LABEL[row.field.name])}</Small>
          <Strong>{row.value ? show(row.value, row.field.kind) : tr('The paper gives more than one: {values}', { values: (row.field.fact.candidates ?? []).map((v) => show(v, row.field.kind)).join(' / ') })}</Strong>
          {words(row)}
        </View>
      ))}
      <Lines kind={kind} lines={lines} more={read.reading.more_lines ?? 0} />
      {missing.length > 0 && <Small>{tr('Not found on this paper: {names}. That does not mean that it is missing; look yourself.', { names: missing.join(', ') })}</Small>}
    </>
  );
};

const Lines: React.FC<{ kind: PaperKind; lines: readonly PaperLine[]; more: number }> = ({ kind, lines, more }) => {
  useLanguage();
  const medicines = lines.filter((line) => line.kind === 'medicine');
  const limits = lines.filter((line) => line.kind === 'sub_limit');
  const unread = lines.filter((line) => line.kind === 'unread');
  if (lines.length === 0) return null;
  return (
    <>
      {limits.length > 0 && <Strong header>{tr('Limits for single treatments')}</Strong>}
      {limits.map((line, i) => <Dot key={i} tone="plain">{line.name && line.limit ? `${line.name}: ${line.limit}` : line.text}</Dot>)}
      {medicines.length > 0 && (
        <>
          <Strong header>{tr('Medicines, as printed')}</Strong>
          <Small>{tr('We only copy the paper. Ask your doctor or pharmacist what to take and how.')}</Small>
          {medicines.map((line, i) => (
            <View key={i}>
              <Strong>{line.name ?? line.text}</Strong>
              {(
                [
                  [tr('Strength'), line.strength],
                  [tr('Form'), line.form],
                  [tr('Instruction'), line.dose],
                ] as const
              ).map(([name, value]) => (value ? <Small key={name}>{`${name}: ${value}`}</Small> : null))}
            </View>
          ))}
        </>
      )}
      {unread.length > 0 && (
        <View>
          <Notice>{tr('These lines we could not read for certain, or they are about a medicine to stop. Read them on your paper:')}</Notice>
          {unread.map((line, i) => <Dot key={i} tone="plain">{line.text}</Dot>)}
        </View>
      )}
      {more > 0 && <Small tone="warning">{tr('{count} more lines are not shown here.', { count: more })}</Small>}
      {kind === 'prescription' && <Small>{tr('Nothing of a prescription is saved.')}</Small>}
    </>
  );
};

const styles = StyleSheet.create({
  box: { borderWidth: 1, borderRadius: 10, padding: 12 },
});
