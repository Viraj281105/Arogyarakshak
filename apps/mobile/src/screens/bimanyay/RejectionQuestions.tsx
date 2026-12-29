import React from 'react';
import { StyleSheet, Text, TextInput, View } from 'react-native';
import { Button } from '../../components';
import { useLanguage } from '../../hooks/useLanguage';
import { LIMIT_EXAMPLE, LIMIT_PROBLEM, REJECTION_QUESTION, rejectionOptions } from '../../services/rejectionWords';
import { changeAnswer, limitIsUnusable, questionsFor, type RejectionAnswers } from '../../shared/api-client';
import { useTheme } from '../../theme';
import { tr } from '../../translations/tr';

interface ChoiceProps {
  options: [string, string][];
  value: string;
  onPick: (value: string) => void;
}

/** One answer out of a few, as buttons. The names are already in the person's language. */
export const Choice: React.FC<ChoiceProps> = ({ options, value, onPick }) => {
  const { spacing } = useTheme();
  return (
    <View style={[styles.row, { marginBottom: spacing.sm }]}>
      {options.map(([option, name]) => (
        <Button
          key={option}
          title={name}
          size="sm"
          variant={value === option ? 'primary' : 'secondary'}
          accessibilityState={{ selected: value === option }}
          onPress={() => onPick(option)}
          style={{ marginRight: spacing.xs, marginBottom: spacing.xs }}
        />
      ))}
    </View>
  );
};

interface Props {
  type: string;
  answers: RejectionAnswers;
  onChange: (answers: RejectionAnswers) => void;
}

/** The questions the rules for this type of rejection need (ADR-045, ADR-046). "Not sure" is always an answer; the limit can be left empty. */
export const RejectionQuestions: React.FC<Props> = ({ type, answers, onChange }) => {
  const { colors, spacing, typography } = useTheme();
  useLanguage();
  const small = { color: colors.textSecondary, fontSize: typography.sizes.sm, marginBottom: spacing.xs };
  return (
    <>
      {questionsFor(type, answers).map((question) => (
        <View key={question}>
          <Text style={[small, { color: colors.textPrimary }]}>{tr(REJECTION_QUESTION[question].ask)}</Text>
          <Text style={small}>{tr(REJECTION_QUESTION[question].hint)}</Text>
          {question === 'limitValue' ? (
            <TextInput
              style={[styles.input, { color: colors.textPrimary, borderColor: colors.borderSubtle, marginBottom: spacing.sm }]}
              accessibilityLabel={tr(REJECTION_QUESTION[question].ask)}
              placeholder={tr(LIMIT_EXAMPLE)}
              placeholderTextColor={colors.textMuted}
              keyboardType="decimal-pad"
              value={answers.limitValue === 'unknown' ? '' : answers.limitValue}
              onChangeText={(value) => onChange(changeAnswer(answers, question, value))}
            />
          ) : (
            <Choice options={rejectionOptions(question)} value={answers[question]} onPick={(value) => onChange(changeAnswer(answers, question, value))} />
          )}
          {question === 'limitValue' && limitIsUnusable(answers) && (
            <Text style={[small, { color: colors.statusDanger }]} accessibilityRole="alert">{tr(LIMIT_PROBLEM)}</Text>
          )}
        </View>
      ))}
    </>
  );
};

const styles = StyleSheet.create({
  row: { flexDirection: 'row', flexWrap: 'wrap' },
  input: { borderWidth: 1, borderRadius: 8, padding: 10, minHeight: 44 },
});
