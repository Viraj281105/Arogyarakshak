import React, { useState } from 'react';
import { View, Text, TextInput, StyleSheet, Share } from 'react-native';
import { useTheme } from '../../theme';
import { Card, Button } from '../../components';
import { tr, msg } from '../../translations/tr';
import { useLanguage } from '../../hooks/useLanguage';
import { api } from '../../api';
import type { BimaNyayAnalysisRequest, FollowUpResult } from '../../api/types';
import { followUpBase, followUpGap, type AppealFacts, type ClaimFact, type FollowUpGap } from '../../shared/api-client';
import { rejectionTypeNames } from '../../services/rejectionWords';
import { Choice, RejectionQuestions } from './RejectionQuestions';
import { buildFollowUpBody, followUpProblem, initialEdits, type FollowUpEdits, type FollowUpProblem, type ReplyKind } from '../../services/followUp';

const KINDS: [ReplyKind, string][] = [
  ['REJECTED_AGAIN', msg('The insurer kept its decision')],
  ['NEW_REASON', msg('The insurer gave a different reason')],
  ['PART_PAID', msg('The insurer paid part of the claim')],
  ['NO_REPLY', msg('I have had no reply')],
];
const ANSWERS: [string, string][] = [['unknown', msg('Not sure')], ['yes', msg('Yes')], ['no', msg('No')]];
const PROBLEM: Record<FollowUpProblem, string> = {
  DATE_INVALID: msg('Write dates as year-month-day, for example 2026-11-04.'),
  AMOUNT_INVALID: msg('Write the amount as a number, for example 1500.'),
  REASON_REQUIRED: msg("Write the reason the insurer's newest letter gives."),
};

const GAP: Record<FollowUpGap, string> = {
  FIRST_DATE: msg('Your saved details changed after the first time. Enter the date you sent your first appeal, so the letter compares with what you said then.'),
  FIRST_FRAUD: msg("Say whether the insurer's first letter alleged fraud too, so the letter does not call it new when it is not."),
};

interface Props {
  /** The facts saved with the case, with the values they replaced (ADR-041). */
  saved: ClaimFact[];
  /** The facts checked on this visit, or null when the person came back for the insurer's reply. */
  checkedNow: BimaNyayAnalysisRequest | null;
  language: string;
}

/**
 * "The insurer replied": a second letter that says what changed and repeats no claim the new facts do not support
 * (week plan 5.5; the web app has the same screen). It starts from what the person entered the first time.
 */
export const FollowUpLetter: React.FC<Props> = ({ saved, checkedNow, language }) => {
  const { colors, spacing, typography } = useTheme();
  const { t } = useLanguage();
  const [open, setOpen] = useState(false);
  const checked = checkedNow as AppealFacts | null;
  const [edits, setEdits] = useState<FollowUpEdits | null>(() => {
    const start = followUpBase(saved, checked, '');
    return start && initialEdits(start.current);
  });
  const [fraudFirst, setFraudFirst] = useState('unknown');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<FollowUpResult | null>(null);
  const set = <K extends keyof FollowUpEdits>(k: K, v: FollowUpEdits[K]) => setEdits((p) => p && { ...p, [k]: v });
  const base = edits && followUpBase(saved, checked, edits.firstAppealDate);
  if (!edits || !base) return null;
  const noReply = edits.replyKind === 'NO_REPLY';
  const askFirstFraud = base.fromSaved && !noReply && edits.fraud === 'yes';

  const submit = async () => {
    const problem = followUpProblem(edits);
    if (problem) {
      setError(tr(PROBLEM[problem]));
      return;
    }
    const missing = followUpGap(base, noReply ? 'unknown' : edits.fraud, fraudFirst);
    if (missing) {
      setError(tr(GAP[missing]));
      return;
    }
    const earlier = askFirstFraud ? { ...base.earlier, fraud_alleged: fraudFirst === 'yes' } : base.earlier;
    setBusy(true);
    setError(null);
    try {
      setResult(await api.bimanyay.followUp(buildFollowUpBody(earlier, edits, base.current), language));
    } catch (e) {
      setError(tr('Could not write the follow-up: {error}', { error: (e as { message?: string })?.message || tr('Something went wrong') }));
    } finally {
      setBusy(false);
    }
  };

  const input = [styles.input, { color: colors.textPrimary, borderColor: colors.borderSubtle }];
  const chips = (items: [string, string][], value: string, onPick: (v: string) => void) => (
    <View style={[styles.row, { marginBottom: spacing.sm }]}>
      {items.map(([v, label]) => (
        <Button key={v} title={tr(label)} size="sm" variant={value === v ? 'primary' : 'secondary'} onPress={() => onPick(v)} style={{ marginRight: spacing.xs, marginBottom: spacing.xs }} />
      ))}
    </View>
  );

  return (
    <Card style={{ marginBottom: spacing.md }}>
      <Text style={[{ fontSize: typography.sizes.lg, fontWeight: typography.weights.semibold, color: colors.textPrimary }]} accessibilityRole="header">{tr('The insurer replied? Write a follow-up')}</Text>
      <Text style={[{ fontSize: typography.sizes.sm }, { color: colors.textMuted, marginVertical: spacing.xs }]}>
        {tr("Starts from what you entered the first time. Change only what the insurer's newest letter says differently. The letter says what changed and does not repeat anything the new facts no longer support.")}
      </Text>
      {!open ? (
        <Button title={tr('Write a follow-up letter')} variant="secondary" onPress={() => setOpen(true)} />
      ) : (
        <View>
          <Text style={[{ fontSize: typography.sizes.sm, fontWeight: typography.weights.semibold }, { color: colors.textPrimary }]}>{tr('What happened since your first appeal?')}</Text>
          {chips(KINDS, edits.replyKind, (v) => set('replyKind', v as ReplyKind))}
          <TextInput style={input} placeholder={tr('Date you sent your first appeal (YYYY-MM-DD, optional)')} placeholderTextColor={colors.textMuted} value={edits.firstAppealDate} onChangeText={(v) => set('firstAppealDate', v)} keyboardType="numbers-and-punctuation" accessibilityLabel={tr('Date you sent your first appeal (YYYY-MM-DD, optional)')} />
          {!noReply && (
            <>
              <TextInput style={input} placeholder={tr("Date of the insurer's reply (YYYY-MM-DD, optional)")} placeholderTextColor={colors.textMuted} value={edits.replyDate} onChangeText={(v) => set('replyDate', v)} keyboardType="numbers-and-punctuation" accessibilityLabel={tr("Date of the insurer's reply (YYYY-MM-DD, optional)")} />
              <TextInput style={input} placeholder={tr('Reason given in the newest letter')} placeholderTextColor={colors.textMuted} value={edits.reason} onChangeText={(v) => set('reason', v)} multiline accessibilityLabel={tr('Reason given in the newest letter')} />
              <TextInput style={input} placeholder={tr('Amount still refused or deducted (₹)')} placeholderTextColor={colors.textMuted} value={edits.denied} onChangeText={(v) => set('denied', v)} keyboardType="numeric" accessibilityLabel={tr('Amount still refused or deducted (₹)')} />
              <Text style={[{ fontSize: typography.sizes.sm, fontWeight: typography.weights.semibold }, { color: colors.textPrimary }]}>{t.modules.bimanyay.denialCategoryLabel}</Text>
              <Choice options={Object.entries(rejectionTypeNames(t.modules.bimanyay))} value={edits.category} onPick={(v) => set('category', v)} />
              <RejectionQuestions type={edits.category} answers={edits.rejection} onChange={(v) => set('rejection', v)} />
              <Text style={[{ fontSize: typography.sizes.sm, fontWeight: typography.weights.semibold }, { color: colors.textPrimary }]}>{tr('Does the newest letter allege fraud?')}</Text>
              {chips(ANSWERS, edits.fraud, (v) => set('fraud', v))}
              <Text style={[{ fontSize: typography.sizes.sm, fontWeight: typography.weights.semibold }, { color: colors.textPrimary }]}>{tr('Does it point to specific policy terms?')}</Text>
              {chips(ANSWERS, edits.clause, (v) => set('clause', v))}
              {askFirstFraud && (
                <>
                  <Text style={[{ fontSize: typography.sizes.sm, fontWeight: typography.weights.semibold }, { color: colors.textPrimary }]}>{tr("Did the insurer's first letter allege fraud too?")}</Text>
                  {chips(ANSWERS.slice(1), fraudFirst, setFraudFirst)}
                </>
              )}
            </>
          )}
          <Button title={busy ? tr('Writing…') : tr('Write the follow-up letter')} onPress={() => void submit()} loading={busy} disabled={busy} />
        </View>
      )}
      {error && <Text style={[{ fontSize: typography.sizes.sm }, { color: colors.statusDanger, marginTop: spacing.sm }]} accessibilityRole="alert">{error}</Text>}
      {result && (
        <View style={{ marginTop: spacing.md }} accessibilityLiveRegion="polite">
          <Text style={[{ fontSize: typography.sizes.sm, fontWeight: typography.weights.semibold }, { color: colors.textPrimary }]}>{tr('What changed since your first appeal')}</Text>
          {result.changes.length > 0 ? (
            result.changes.map((c) => <Text key={c} style={[{ fontSize: typography.sizes.sm }, { color: colors.textPrimary }]}>{`• ${c}`}</Text>)
          ) : (
            <Text style={[{ fontSize: typography.sizes.sm }, { color: colors.textMuted }]}>{tr('Nothing you entered is different from the first time.')}</Text>
          )}
          {result.no_longer_relied_on.length > 0 && (
            <>
              <Text style={[{ fontSize: typography.sizes.sm, fontWeight: typography.weights.semibold }, { color: colors.textPrimary, marginTop: spacing.sm }]}>{tr('Points from your first appeal that the letter drops')}</Text>
              <Text style={[{ fontSize: typography.sizes.sm }, { color: colors.textMuted }]}>{tr('The facts you now have do not support these, so the letter does not repeat them.')}</Text>
              {result.no_longer_relied_on.map((c) => <Text key={c} style={[{ fontSize: typography.sizes.sm }, { color: colors.textPrimary }]}>{`• ${c}`}</Text>)}
            </>
          )}
          <Text selectable style={[styles.letter, { fontSize: typography.sizes.md }, { color: colors.textPrimary, borderColor: colors.borderSubtle }]}>{result.letter}</Text>
          <Button title={tr('Share the letter')} variant="secondary" size="sm" onPress={() => void Share.share({ message: result.letter })} />
          <Text style={[{ fontSize: typography.sizes.sm }, { color: colors.textMuted, marginTop: spacing.xs }]}>{tr('Drafted by software from what you entered. Review and edit before sending; this is not legal advice.')}</Text>
        </View>
      )}
    </Card>
  );
};

const styles = StyleSheet.create({
  row: { flexDirection: 'row', flexWrap: 'wrap' },
  input: { borderWidth: 1, borderRadius: 8, padding: 10, marginBottom: 8, minHeight: 44 },
  letter: { borderWidth: 1, borderRadius: 8, padding: 12, marginVertical: 10 },
});
