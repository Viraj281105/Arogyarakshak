import React, { useEffect, useState } from 'react';
import { AccessibilityInfo, Share, Text, View } from 'react-native';
import { api, type ApiError } from '../../api';
import { Button, Card, Notice } from '../../components';
import { CardTitle } from '../../components/Notice';
import { useActiveCaseId } from '../../hooks/useActiveCase';
import { useClaimFacts } from '../../hooks/useClaimFacts';
import {
  answerWords, checkBody, deskText, nextQuestion, QUESTION_ORDER, withAnswer,
  type Household, type HouseholdCheckResult, type QuestionKey,
} from '../../services/household';
import { NEWER_THAN_APP, OUTCOME, QUESTIONS, SCHEME, wordFor } from '../../services/schemeWords';
import { factValue } from '../../shared/api-client';
import { useTheme, font } from '../../theme';
import { tr, useTranslation } from '../../translations/tr';
import { localToday } from '../bimanyay/LetterReader';
import { DeskVisit } from './DeskVisit';
import { OneQuestion } from './OneQuestion';
import { SchemeAnswers } from './SchemeAnswers';

const NOTHING_SAID: { household: Household; skipped: readonly QuestionKey[]; changing: QuestionKey | null; checked: { result: HouseholdCheckResult; on: string } | null } = {
  household: {}, skipped: [], changing: null, checked: null,
};

/** A few questions, one at a time, and one clear answer for each scheme (ADR-068, ADR-073). The server says which questions can still
 *  change a result. The answers live on this screen only, except the state, which is kept with the
 *  case (ADR-084). A failed check does not wait in the queue. */
export const HouseholdCheck: React.FC = () => {
  useTranslation();
  const { colors, spacing } = useTheme();
  const [{ household, skipped, changing, checked }, setSaid] = useState(NOTHING_SAID);
  const { saved, saveState, keep } = useClaimFacts(useActiveCaseId());
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [steps, setSteps] = useState(0);
  const small = [font('sans', '400'), { fontSize: 13, lineHeight: 19, color: colors.textSecondary, marginBottom: spacing.xs }];

  const run = async (next: Household) => {
    setBusy(true);
    setError(null);
    try {
      const result = await api.schemesetu.householdCheck(checkBody(next));
      setSaid((now) => ({ ...now, checked: { result, on: localToday() } }));
    } catch (e) {
      // The last result was for other answers, so it does not stay on the screen as if it were current.
      setSaid((now) => ({ ...now, checked: null }));
      setError((e as ApiError).detail || tr('Something went wrong'));
    } finally {
      setBusy(false);
    }
  };

  const answer = (key: QuestionKey, value: string | null) => {
    const next = withAnswer(household, key, value);
    setSaid({ household: next, changing: null, checked, skipped: value === null ? [...skipped, key] : skipped.filter((k) => k !== key) });
    setSteps(steps + 1);
    if (key === 'location_state' && value && value !== factValue(saved, 'home_state')) void keep([{ key: 'home_state', value, source: 'typed' }]);
    void run(next);
  };

  const open = checked?.result.open_questions;
  const next = nextQuestion(open, household, skipped);
  const question = changing ?? (error ? null : next);
  const unsure = open?.some((key) => skipped.includes(key)) ?? false;
  const given = QUESTION_ORDER.filter((key) => household[key] !== undefined);
  const title = question || !checked ? tr('Do we qualify? A few questions') : unsure ? tr('Some facts are still open') : tr('No other answer here can change the result');

  // After an answer the next question replaces this one, and nothing else would tell a screen-reader user.
  const spoken = question
    ? tr(QUESTIONS[question].ask)
    : [title, ...(checked?.result.schemes ?? []).map((s) => `${tr(wordFor(SCHEME, s.key) ?? s.scheme_name)}: ${tr(wordFor(OUTCOME, s.outcome)?.label ?? NEWER_THAN_APP)}`)].join('. ');
  useEffect(() => {
    if (steps > 0 && !busy && !error) AccessibilityInfo.announceForAccessibility(spoken);
  }, [steps, busy, error, spoken]);

  return (
    <>
      <Card style={{ marginBottom: spacing.md }}>
        <CardTitle>{title}</CardTitle>
        {steps === 0 && <Text style={small}>{tr("At most six questions. “I don't know” is always fine and never counts against you. This check asks for no name and no card number. If a case is open, your state is kept with it; nothing else is stored.")}</Text>}
        {question && <OneQuestion key={question} question={question} knownState={factValue(saved, 'home_state')} busy={busy} onAnswer={(value) => answer(question, value)} />}
        {busy && <Text style={small}>{tr('Checking your answer…')}</Text>}
        {saveState === 'failed' && <Text style={small}>{tr('These details could not be saved with your case. You may have to type them again next time.')}</Text>}
        {error && (
          <View style={{ marginBottom: spacing.sm }}>
            <Notice tone="danger">{tr('Could not check. Your answers are kept. {error}', { error })}</Notice>
            <Button title={tr('Try again')} size="sm" variant="secondary" disabled={busy} onPress={() => void run(household)} />
          </View>
        )}
        {!question && !busy && unsure && (
          <Button title={tr('Ask me again what I did not know')} size="sm" variant="secondary" onPress={() => { setSaid({ household, changing, checked, skipped: [] }); setSteps(steps + 1); }} />
        )}
        {given.map((key) => (
          <View key={key} style={{ flexDirection: 'row', alignItems: 'center', gap: 8, marginTop: spacing.xs }}>
            <Text style={[font('sans', '400'), { flex: 1, fontSize: 14, lineHeight: 20, color: colors.textPrimary }]}>
              {tr(QUESTIONS[key].short)}: <Text style={font('sans', '700')}>{answerWords(household, key, tr)}</Text>
            </Text>
            <Button
              title={tr('Change')}
              size="sm"
              variant="outline"
              disabled={busy}
              accessibilityLabel={tr('Change the answer: {question}', { question: tr(QUESTIONS[key].short) })}
              onPress={() => { setSaid({ household, skipped, checked, changing: key }); setSteps(steps + 1); }}
            />
          </View>
        ))}
        {steps > 0 && (
          <Button title={tr('Clear my answers')} size="sm" variant="outline" disabled={busy} style={{ marginTop: spacing.sm }} onPress={() => { setSaid(NOTHING_SAID); setError(null); setSteps(0); }} />
        )}
      </Card>

      {checked && !busy && (
        <>
          <CardTitle>{next ? tr('The answer so far') : tr('The answer')}</CardTitle>
          <SchemeAnswers schemes={checked.result.schemes} />
          <Notice>{tr("This rests on what you told us and on official sources, the oldest of them read on {date}. Only the scheme's own desk can confirm it.", { date: checked.result.rules_read_on })}</Notice>
          <DeskVisit check={checked.result} />
          <Button title={tr('Share a page for the help desk')} onPress={() => void Share.share({ message: deskText(household, checked.result, checked.on, tr) }).catch(() => {})} />
          <Text style={[small, { marginTop: spacing.xs }]}>{tr('It has your answers, but no names and no card numbers.')}</Text>
        </>
      )}
    </>
  );
};
