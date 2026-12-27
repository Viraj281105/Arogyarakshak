import React, { useEffect, useRef, useState } from 'react';
import { View, Text, TextInput, Switch, StyleSheet, AccessibilityInfo } from 'react-native';
import * as FileSystem from 'expo-file-system/legacy';
import { useNavigation } from '@react-navigation/native';
import { useTheme } from '../../theme';
import { Card, Button, Badge } from '../../components';
import { tr, msg } from '../../translations/tr';
import { useLanguage } from '../../hooks/useLanguage';
import { LetterReadError, RETRYABLE, SENTENCES, letterNoteKey, readDenialLetterPatiently, type DenialLetterRead } from '../../services/denialLetter';
import {
  TYPED,
  actionRows,
  amountWarnings,
  letterCategory,
  letterRows,
  picksAnotherReason,
  chooseCandidate,
  collectFacts,
  collectPatch,
  confirmedCount,
  dateIsOverAYearOld,
  editRow,
  isReady,
  rowProblem,
  rowStatus,
  tickRow,
  type ConfirmedLetter,
  type RowState,
} from '../../services/confirmFacts';
import { REJECTION_QUESTION, rejectionAnswerText } from '../../services/rejectionWords';
import { acceptedAnswers, answerRows, answersPending, decide, limitInWords, shownAnswers, type AnswerRow, type ClaimFactInput } from '../../shared/api-client';

/** Today as YYYY-MM-DD in the person's own calendar (not UTC), which is the day on their letter. */
export function localToday(): string {
  const d = new Date();
  const p = (n: number) => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}`;
}

const FIELD_LABELS: Record<string, string> = {
  insurer_name: msg('Insurer'),
  policy_number: msg('Policy number'),
  claim_number: msg('Claim number (optional)'),
  letter_date: msg('Date of this letter'),
  claimed_amount: msg('Amount you claimed'),
  paid_amount: msg('Amount the insurer paid'),
  denied_amount: msg('Amount refused'),
  stated_reason: msg("The insurer's reason"),
  clause_cited: msg('Clause the insurer cites'),
};

interface Props {
  /** Names for the categories the form offers, in the person's language. */
  categoryLabels: Record<string, string>;
  /** Called once with the confirmed values only. The ONLY way a letter's value reaches the form. */
  onApply: (letter: ConfirmedLetter, facts: ClaimFactInput[]) => void;
}

/**
 * Photograph the rejection letter, then check what was read (ADR-038). The reader only proposes: a value reaches the
 * form only from a row the person has ticked, edited or chosen. The photo is deleted from the device as soon as the
 * upload ends, whether or not it worked.
 */
export const LetterReader: React.FC<Props> = ({ categoryLabels, onApply }) => {
  const { colors, spacing, typography } = useTheme();
  useLanguage(); // redraw the sentences when the language changes
  const navigation = useNavigation<any>();
  const [busy, setBusy] = useState(false);
  // Set while the reader is busy and we are waiting to try again by ourselves.
  const [waiting, setWaiting] = useState<{ seconds: number; attempt: number; attempts: number } | null>(null);
  const abortRef = useRef<AbortController | null>(null);
  useEffect(() => () => abortRef.current?.abort(), []); // leaving the screen ends any wait
  const [problem, setProblem] = useState<LetterReadError | null>(null);
  const [result, setResult] = useState<DenialLetterRead | null>(null);
  const [rows, setRows] = useState<RowState[]>([]);
  const [categoryChoice, setCategoryChoice] = useState<string | null>(null);
  // Answers the letter seems to give to the questions of the agreed type (ADR-059): used only once the person says so.
  const [answers, setAnswers] = useState<AnswerRow[]>([]);
  const [lastPhoto, setLastPhoto] = useState<{ uri: string; mimeType: string } | null>(null);

  const deletePhoto = async (uri: string) => {
    try {
      await FileSystem.deleteAsync(uri, { idempotent: true });
    } catch {
      // Nothing more can be done; the cache is cleared by the OS.
    }
  };

  const read = async (photo: { uri: string; mimeType: string }) => {
    setBusy(true);
    setProblem(null);
    setWaiting(null);
    const controller = new AbortController();
    abortRef.current = controller;
    try {
      const got = await readDenialLetterPatiently(photo, {
        signal: controller.signal,
        onWait: (seconds, attempt, attempts) => setWaiting({ seconds, attempt, attempts }),
      });
      setResult(got);
      // A screen-reader user is told the check screen has opened (nothing else moves their focus).
      AccessibilityInfo.announceForAccessibility(tr('Check what we read from your letter'));
      setRows(letterRows(got));
      setAnswers(answerRows(got.answers));
      setCategoryChoice(null);
      setLastPhoto(null);
      await deletePhoto(photo.uri);
    } catch (e) {
      if ((e as Error)?.name === 'AbortError') {
        // The screen was left: the photo is still deleted, nothing is shown.
        await deletePhoto(photo.uri);
        return;
      }
      const err = e instanceof LetterReadError ? e : new LetterReadError('other', SENTENCES.other);
      setProblem(err);
      if (RETRYABLE.includes(err.kind)) setLastPhoto(photo);
      else {
        setLastPhoto(null);
        await deletePhoto(photo.uri);
      }
    } finally {
      setBusy(false);
      setWaiting(null);
    }
  };

  const photograph = () =>
    navigation.navigate('CameraScan', { documentType: 'denial', captureOnly: true, onCaptured: read });

  const today = localToday();
  const update = (next: RowState) => {
    // The type was agreed for the reason picked before: a new reason needs a new answer.
    if (picksAnotherReason(rows, next)) setCategoryChoice(null);
    setRows((all) => all.map((r) => (r.spec.field === next.spec.field ? next : r)));
  };

  const input = (r: RowState, label: string) => (
    <TextInput
      style={[styles.input, { color: colors.textPrimary, borderColor: colors.borderSubtle }]}
      value={r.value}
      onChangeText={(v) => update(editRow(r, v))}
      accessibilityLabel={label}
      multiline={r.spec.kind === 'long'}
      keyboardType={r.spec.kind === 'amount' ? 'decimal-pad' : r.spec.kind === 'date' ? 'numbers-and-punctuation' : 'default'}
      placeholder={r.spec.kind === 'date' ? tr('Year-month-day, for example 2026-11-04') : undefined}
      placeholderTextColor={colors.textMuted}
    />
  );

  const renderRow = (r: RowState) => {
    const f = r.spec.field;
    const label = tr(FIELD_LABELS[f]);
    const status = rowStatus(r, today);
    const problemText = rowProblem(r, today);
    const isDate = r.spec.kind === 'date';
    const stateText =
      r.fact.state === 'found' ? tr('Found in your letter') : r.fact.state === 'unclear' ? (f !== 'stated_reason' ? tr('The letter shows more than one') : status !== 'done' ? tr('Pick the reason') : r.choice === TYPED ? tr('Not found') : tr('Found in your letter')) : tr('Not found');
    return (
      <View key={f} style={[styles.fact, { borderColor: status === 'problem' ? colors.statusDanger : colors.borderSubtle }]}>
        <Text style={{ color: colors.textPrimary, fontWeight: '600', fontSize: 14 }}>{label}</Text>
        <View style={styles.badges}>
          <Badge label={stateText} variant={r.fact.state === 'found' ? 'success' : r.fact.state === 'unclear' ? 'warning' : 'brand'} />
          {status === 'needs_action' && <Badge label={tr('Needs your check')} variant="warning" />}
          {status === 'problem' && <Badge label={tr('Cannot be used as it is')} variant="danger" />}
          {status === 'done' && r.fact.state !== 'not_found' && <Badge label={tr('Confirmed')} variant="success" />}
          {r.fact.source === 'model' && <Badge label={tr('Suggested by an AI model. Check this one carefully.')} variant="info" />}
        </View>

        {r.fact.state === 'unclear' && (
          <View style={{ marginTop: spacing.xs }}>
            {f === 'stated_reason' && (
              <Text style={{ color: colors.textSecondary, fontSize: 12, marginBottom: 4 }}>
                {tr('Pick the sentence that says why they refused or cut the claim. If several do, pick the main one.')}
              </Text>
            )}
            {(r.fact.candidates ?? []).map((c) => (
              <Button
                key={c}
                title={c}
                size="sm"
                variant={r.choice === c ? 'primary' : 'secondary'}
                onPress={() => update(chooseCandidate(r, c))}
                accessibilityState={{ selected: r.choice === c }}
                style={{ marginBottom: spacing.xs }}
              />
            ))}
            <Button
              title={tr('None of these, I will type it')}
              size="sm"
              variant={r.choice === TYPED ? 'primary' : 'secondary'}
              onPress={() => update(chooseCandidate(r, TYPED))}
              accessibilityState={{ selected: r.choice === TYPED }}
            />
            {r.choice === TYPED && <View style={{ marginTop: spacing.xs }}>{input(r, label)}</View>}
          </View>
        )}

        {r.fact.state === 'not_found' && (
          <View style={{ marginTop: spacing.xs }}>
            <Text style={{ color: colors.textSecondary, fontSize: 12, marginBottom: 4 }}>
              {tr('We could not find this in your letter.')} {r.spec.optional ? tr('You can leave it empty.') : tr('Type it here or in the form below.')}
            </Text>
            {input(r, label)}
          </View>
        )}

        {r.fact.state === 'found' && (
          <View style={{ marginTop: spacing.xs }}>
            {input(r, label)}
            {!!r.fact.quote && (
              <Text style={{ color: colors.textSecondary, fontSize: 12, marginBottom: 4 }}>
                {tr('From your letter:')} {r.fact.quote}
              </Text>
            )}
            <View style={styles.tick}>
              <Switch
                value={r.confirmed}
                onValueChange={(v) => update(tickRow(r, v))}
                accessibilityLabel={isDate ? tr('I checked this date against my letter') : tr('This is correct')}
              />
              <Text style={{ color: colors.textPrimary, fontSize: 13, flex: 1, marginLeft: spacing.xs }}>
                {isDate ? tr('I checked this date against my letter') : tr('This is correct')}
              </Text>
            </View>
          </View>
        )}

        {isDate && r.fact.state !== 'not_found' && (
          <Text style={[styles.warn, { color: colors.textSecondary }]}>{tr('This date sets your deadlines. Check it twice.')}</Text>
        )}
        {isDate && !!r.value && !problemText && dateIsOverAYearOld(r.value, today) && (
          <Text style={[styles.warn, { color: colors.textSecondary }]}>
            {tr("This letter is more than a year old. The Ombudsman's one-year limit may have passed.")}
          </Text>
        )}
        {!!problemText && (
          <Text accessibilityRole="alert" style={[styles.warn, { color: colors.statusDanger }]}>
            {tr(problemText)}
          </Text>
        )}
      </View>
    );
  };

  const renderAnswer = (row: AnswerRow) => {
    const ask = tr(row.question ? REJECTION_QUESTION[row.question].ask : "Does the insurer's letter allege fraud?");
    const said = row.question === 'limitValue' ? limitInWords(answers, row.value) : rejectionAnswerText(row.value);
    return (
      <View key={row.key} style={[styles.fact, { borderColor: colors.borderSubtle }]}>
        <Text style={{ color: colors.textPrimary, fontWeight: '600', fontSize: 14 }}>{ask}</Text>
        <View style={styles.badges}>
          <Badge label={row.accepted === null ? tr('Needs your check') : tr('Checked')} variant={row.accepted === null ? 'warning' : 'success'} />
        </View>
        <Text style={{ color: colors.textPrimary, fontSize: 13, marginTop: 4 }}>
          {tr('Your letter seems to say:')} <Text style={{ fontWeight: '600' }}>{said}</Text>
        </Text>
        <Text style={{ color: colors.textSecondary, fontSize: 12, marginVertical: 4 }}>
          {tr('From your letter:')} {row.quote}
        </Text>
        {([[true, tr('Yes, that is right')], [false, tr('No, I will answer it myself')]] as const).map(([value, label]) => (
          <Button
            key={label}
            title={label}
            size="sm"
            variant={row.accepted === value ? 'primary' : 'secondary'}
            onPress={() => setAnswers((all) => all.map((a) => (a.key === row.key ? decide(a, value) : a)))}
            accessibilityLabel={`${ask} ${label}`}
            accessibilityState={{ selected: row.accepted === value }}
            style={{ marginBottom: spacing.xs }}
          />
        ))}
      </View>
    );
  };

  if (!result) {
    return (
      <Card style={{ marginBottom: spacing.md }}>
        <Text style={[styles.title, { color: colors.textPrimary }]}>{tr('Start from your rejection letter')}</Text>
        <Text style={{ color: colors.textSecondary, fontSize: typography.sizes.sm, marginVertical: spacing.xs }}>
          {tr('Photograph the letter and we will read the details for you to check. Nothing is filled in until you confirm it, and the photo is not kept.')}
        </Text>
        {problem && (
          <Text accessibilityRole="alert" style={{ color: colors.statusDanger, fontSize: 13, marginBottom: spacing.xs }}>
            {tr(problem.message)}
          </Text>
        )}
        {busy ? (
          <Text accessibilityLiveRegion="polite" style={{ color: colors.textSecondary }}>
            {waiting
              ? tr('The letter reader is busy with another letter. Trying again in {seconds} seconds (attempt {attempt} of {attempts}).', waiting)
              : tr('Reading your letter…')}
          </Text>
        ) : (
          <>
            {lastPhoto && <Button title={tr('Try again')} onPress={() => read(lastPhoto)} variant="primary" style={{ marginBottom: spacing.xs }} />}
            <Button title={tr('Photograph the letter')} onPress={photograph} variant={lastPhoto ? 'secondary' : 'primary'} />
          </>
        )}
      </Card>
    );
  }

  const category = letterCategory(result, rows);
  const shown = shownAnswers(answers, categoryChoice);
  const waitingAnswers = answersPending(answers, categoryChoice);
  const ready = isReady(rows, today) && waitingAnswers === 0;
  const warnings = amountWarnings(rows, today);
  const reasonRow = rows.find((r) => r.spec.field === 'stated_reason');
  const reasonQuote = reasonRow?.fact.state === 'found' ? reasonRow.fact.quote : reasonRow?.choice !== TYPED ? reasonRow?.choice : null;

  return (
    <Card style={{ marginBottom: spacing.md }}>
      <Text accessibilityRole="header" style={[styles.title, { color: colors.textPrimary }]}>{tr('Check what we read from your letter')}</Text>
      <Text style={{ color: colors.textSecondary, fontSize: 12, marginVertical: spacing.xs }}>
        {tr('We read this from your letter. Check each one against the letter, and correct anything that is wrong. Nothing is used in your appeal until you confirm it.')}
      </Text>
      {letterNoteKey(result) && (
        <Text style={[styles.warn, { color: colors.textSecondary }]}>{tr(letterNoteKey(result)!)}</Text>
      )}
      <Text accessibilityLiveRegion="polite" style={{ color: colors.textSecondary, fontSize: 12, marginBottom: spacing.xs }}>
        {tr('{done} of {total} confirmed', { done: confirmedCount(rows, today) + shown.length - waitingAnswers, total: actionRows(rows).length + shown.length })}
      </Text>

      {rows.map(renderRow)}

      {warnings.map((w) => (
        <Text key={w} style={[styles.warn, { color: colors.textSecondary }]}>
          {tr(w)} {tr('Check them against your letter.')}
        </Text>
      ))}

      <View style={[styles.fact, { borderColor: colors.borderSubtle }]}>
        <Text style={{ color: colors.textPrimary, fontWeight: '600', fontSize: 14 }}>{tr('Type of denial')}</Text>
        {category.kind === 'waiting' && (
          <Text style={{ color: colors.textSecondary, fontSize: 12, marginTop: 4 }}>
            {tr("Pick the insurer's reason above first. We will then suggest the type.")}
          </Text>
        )}
        {category.kind === 'suggested' && (
          <>
            <Text style={{ color: colors.textPrimary, marginTop: 4 }}>
              {tr('We think this is:')} {categoryLabels[category.category] ?? category.category}
            </Text>
            {!!reasonQuote && (
              <Text style={{ color: colors.textSecondary, fontSize: 12, marginVertical: 4 }}>
                {tr('Because your letter says:')} {reasonQuote}
              </Text>
            )}
            <View style={styles.tick}>
              <Switch
                value={categoryChoice === category.category}
                onValueChange={(v) => setCategoryChoice(v ? category.category : null)}
                accessibilityLabel={tr('I agree')}
              />
              <Text style={{ color: colors.textPrimary, fontSize: 13, marginLeft: spacing.xs }}>{tr('I agree')}</Text>
            </View>
          </>
        )}
        {category.kind === 'unclear' && category.candidates.length > 0 && (
          <View style={{ marginTop: 4 }}>
            <Text style={{ color: colors.textSecondary, fontSize: 12, marginBottom: 4 }}>
              {tr('The letter points to more than one type. Pick the one that fits, or leave it and choose in the form.')}
            </Text>
            {category.candidates.map((c) => (
              <Button
                key={c}
                title={categoryLabels[c] ?? c}
                size="sm"
                variant={categoryChoice === c ? 'primary' : 'secondary'}
                onPress={() => setCategoryChoice(c)}
                accessibilityState={{ selected: categoryChoice === c }}
                style={{ marginBottom: spacing.xs }}
              />
            ))}
          </View>
        )}
        {category.kind === 'unavailable' && (
          <Text style={{ color: colors.textSecondary, fontSize: 12, marginTop: 4 }}>
            {tr("Your letter's reason looks like a policy exclusion. Check that against the letter, then choose “Policy exclusion” or “Another reason (not listed)” in the form.")}
          </Text>
        )}
        {(category.kind === 'none' || (category.kind === 'unclear' && category.candidates.length === 0)) && (
          <Text style={{ color: colors.textSecondary, fontSize: 12, marginTop: 4 }}>
            {tr('We could not tell the type of denial from the reason.')}{' '}
            {category.kind === 'none' && category.unsupported
              ? tr("Your insurer's reason is a type these rules do not check yet. Choose “Another reason (not listed)” in the form.")
              : tr('Choose it in the form.')}
          </Text>
        )}
      </View>

      {shown.map(renderAnswer)}

      {!ready && (
        <Text accessibilityLiveRegion="polite" style={{ color: colors.textSecondary, fontSize: 12, marginBottom: spacing.xs }}>
          {tr('Confirm the rows marked “Needs your check” to continue.')}
        </Text>
      )}
      <Button
        title={tr('Use these in my appeal')}
        variant="primary"
        disabled={!ready}
        onPress={() => {
          if (!ready) return;
          const { facts, ...accepted } = acceptedAnswers(answers, categoryChoice);
          onApply({ ...collectPatch(rows, today, categoryChoice), ...accepted }, [...collectFacts(rows, today, categoryChoice), ...facts]);
          setResult(null);
          setRows([]);
        }}
      />
      <Button
        title={tr('Not now')}
        variant="secondary"
        style={{ marginTop: spacing.xs }}
        onPress={() => {
          setResult(null);
          setRows([]);
        }}
      />
    </Card>
  );
};

const styles = StyleSheet.create({
  title: { fontWeight: '600', fontSize: 16 },
  input: { borderWidth: 1, borderRadius: 8, padding: 10, fontSize: 14, marginBottom: 6 },
  fact: { borderWidth: 1, borderRadius: 8, padding: 10, marginBottom: 8 },
  badges: { flexDirection: 'row', flexWrap: 'wrap', gap: 4, marginTop: 4 },
  tick: { flexDirection: 'row', alignItems: 'center', marginTop: 4 },
  warn: { fontSize: 12, marginTop: 4 },
});
