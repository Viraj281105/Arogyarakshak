import React, { useEffect, useState } from 'react';
import { AccessibilityInfo, StyleSheet, Text, TextInput, View } from 'react-native';
import type { BimaNyayAnalysisResponse } from '../../api';
import { Button, Card } from '../../components';
import { useLanguage } from '../../hooks/useLanguage';
import { answerChoices, ANSWER_PROBLEM, LIMIT_EXAMPLE, questionWords } from '../../services/rejectionWords';
import {
  answerProblem, askSkippedAgain, currentQuestion, questionInput, stillUnsure,
  type AnswerProblem, type Asked, type AskedFacts, type OpenQuestion, type QuestionKey,
} from '../../shared/api-client';
import { useTheme } from '../../theme';
import { tr } from '../../translations/tr';
import { localToday } from './LetterReader';

interface Props {
  result: BimaNyayAnalysisResponse;
  form: AskedFacts;
  asked: Asked;
  busy: boolean;
  /** Why checking again failed, or null. */
  error: string | null;
  categoryLabels: Record<string, string>;
  onAnswer: (key: QuestionKey, value: string) => void;
  onSkip: (key: QuestionKey) => void;
  onAsked: (asked: Asked) => void;
  onRetry: () => void;
}

/** Asks for one missing fact at a time, only while an answer can still change the result (ADR-060). It never says which
 *  answer would help: the answers go into a letter, so they must be true, not useful. */
export const NextQuestion: React.FC<Props> = ({ result, form, asked, busy, error, categoryLabels, onAnswer, onSkip, onAsked, onRetry }) => {
  const { colors, spacing, typography } = useTheme();
  useLanguage();
  // After a failed check the questions belong to an older result: the one thing to do is to try again.
  const question = error ? null : currentQuestion(result.open_questions, asked);
  const unsure = stillUnsure(result.open_questions, asked);
  const steps = asked.answered.length + asked.skipped.length;
  const small = { color: colors.textSecondary, fontSize: typography.sizes.sm, marginBottom: spacing.xs };
  const strong = { color: colors.textPrimary, fontWeight: '600' as const, fontSize: 14, marginBottom: spacing.xs };

  // The next question replaces the one just answered, and nothing else would tell a screen-reader user.
  const nothingLeft = unsure ? tr('The facts you were not sure about could still change this result. Try to find them out, then answer them.') : tr('No other answer here can change this result.');
  const spoken = question ? tr(questionWords(question.key).ask) : nothingLeft;
  useEffect(() => {
    if (steps > 0 && !busy && !error) AccessibilityInfo.announceForAccessibility(spoken);
  }, [steps, busy, error, spoken]);

  if (!question && result.outcome !== 'NEEDS_MORE_INFORMATION' && steps === 0) return null;

  return (
    <Card style={{ marginBottom: spacing.md }}>
      <Text accessibilityRole="header" style={strong}>{question || error || unsure ? tr('One fact at a time') : tr('Nothing more to answer here')}</Text>
      {error && (
        <View accessibilityRole="alert">
          <Text style={[small, { color: colors.statusDanger }]}>{tr('Could not check again. Your answer is kept in the form. {error}', { error })}</Text>
          <Button title={tr('Try again')} size="sm" variant="secondary" disabled={busy} onPress={onRetry} style={{ marginBottom: spacing.sm }} />
        </View>
      )}
      {busy && <Text style={small}>{tr('Checking again…')}</Text>}
      {!busy && !error && asked.answered.length > 0 && <Text style={small}>{tr('Checked again with your answer.')}</Text>}

      {question && (
        <Question key={question.key} {...{ question, form, categoryLabels, onAnswer, onSkip }} disabled={busy} />
      )}
      {!question && !error && (
        <>
          <Text style={[small, { color: colors.textPrimary }]}>{nothingLeft}</Text>
          {result.outcome === 'NEEDS_MORE_INFORMATION' && result.information_needed.length > 0 && (
            <>
              <Text style={strong}>{tr('Find this out next')}</Text>
              <Text style={small}>{result.information_needed[0]}</Text>
            </>
          )}
          {unsure && (
            <Button title={tr('Ask me again what I was not sure about')} size="sm" variant="secondary" disabled={busy} onPress={() => onAsked(askSkippedAgain(asked))} />
          )}
        </>
      )}
    </Card>
  );
};

type QuestionProps = Pick<Props, 'form' | 'categoryLabels' | 'onAnswer' | 'onSkip'> & { question: OpenQuestion; disabled: boolean };

const Question: React.FC<QuestionProps> = ({ question, form, categoryLabels, disabled, onAnswer, onSkip }) => {
  const { colors, spacing, typography } = useTheme();
  useLanguage();
  const [value, setValue] = useState('');
  const [problem, setProblem] = useState<AnswerProblem | null>(null);
  const { ask, hint } = questionWords(question.key);
  const input = questionInput(question.key);
  const small = { color: colors.textSecondary, fontSize: typography.sizes.sm, marginBottom: spacing.xs };
  const gap = { marginRight: spacing.xs, marginBottom: spacing.xs };

  const use = () => {
    const wrong = answerProblem(form, question.key, value, localToday());
    setProblem(wrong);
    if (!wrong) onAnswer(question.key, value);
  };

  return (
    <>
      <Text style={{ color: colors.textPrimary, fontSize: 14, marginBottom: spacing.xs }}>{tr(ask)}</Text>
      <Text style={small}>{tr(hint)}</Text>
      {input !== 'choice' && (
        <TextInput
          style={[styles.input, { color: colors.textPrimary, borderColor: colors.borderSubtle, marginBottom: spacing.sm }]}
          accessibilityLabel={tr(ask)}
          accessibilityHint={tr(hint)}
          placeholder={input === 'date' ? tr('Year-month-day, for example 2026-11-04') : question.key === 'policy_limit_value' ? tr(LIMIT_EXAMPLE) : undefined}
          placeholderTextColor={colors.textMuted}
          keyboardType={input === 'date' ? 'numbers-and-punctuation' : 'decimal-pad'}
          value={value}
          onChangeText={setValue}
        />
      )}
      {problem && <Text style={[small, { color: colors.statusDanger }]} accessibilityRole="alert">{tr(ANSWER_PROBLEM[problem])}</Text>}
      <View style={styles.row}>
        {input === 'choice' ? (
          answerChoices(question, categoryLabels).map(([choice, name]) => (
            <Button key={choice} title={name} size="sm" variant="secondary" disabled={disabled} onPress={() => onAnswer(question.key, choice)} accessibilityLabel={`${tr(ask)} ${name}`} style={gap} />
          ))
        ) : (
          <Button title={tr('Use this answer')} size="sm" disabled={disabled} onPress={use} style={gap} />
        )}
        <Button title={tr('I am not sure')} size="sm" variant="secondary" disabled={disabled} onPress={() => onSkip(question.key)} style={gap} />
      </View>
      <Text style={small}>{tr('Your answer is added to the form above and the check runs again. It may be used in your letters, so answer only what you know.')}</Text>
    </>
  );
};

const styles = StyleSheet.create({
  row: { flexDirection: 'row', flexWrap: 'wrap' },
  input: { borderWidth: 1, borderRadius: 8, padding: 10, minHeight: 44 },
});
