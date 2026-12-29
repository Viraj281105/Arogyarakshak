import React from 'react';
import { StyleSheet, Text, View } from 'react-native';
import { Button } from '../../components';
import type { QuestionKey } from '../../services/household';
import { QUESTIONS, STATES } from '../../services/schemeWords';
import { useTheme, font } from '../../theme';
import { tr, useTranslation } from '../../translations/tr';

interface Props {
  question: QuestionKey;
  busy: boolean;
  /** null means "I don't know". */
  onAnswer: (value: string | null) => void;
}

/** One question. "I don't know" comes first in the long list of states, so nobody has to look for it at the end. */
export const OneQuestion: React.FC<Props> = ({ question, busy, onAnswer }) => {
  useTranslation();
  const { colors, spacing } = useTheme();
  const { ask, hint } = QUESTIONS[question];
  const choices: (readonly [string, string])[] = question === 'location_state' ? STATES.map((s) => [s, tr(s)]) : [['yes', tr('Yes')], ['no', tr('No')]];
  const unsure = <Button key="unsure" title={tr("I don't know")} size="sm" variant="outline" disabled={busy} accessibilityLabel={`${tr(ask)} ${tr("I don't know")}`} onPress={() => onAnswer(null)} />;

  return (
    <View style={{ marginBottom: spacing.sm }}>
      <Text style={[font('sans', '600'), styles.ask, { color: colors.textPrimary }]}>{tr(ask)}</Text>
      <Text style={[font('sans', '400'), styles.hint, { color: colors.textSecondary }]}>{tr(hint)}</Text>
      <View style={styles.row}>
        {question === 'location_state' && unsure}
        {choices.map(([value, name]) => (
          <Button key={value} title={name} size="sm" variant="secondary" disabled={busy} accessibilityLabel={`${tr(ask)} ${name}`} onPress={() => onAnswer(value)} />
        ))}
        {question !== 'location_state' && unsure}
      </View>
    </View>
  );
};

const styles = StyleSheet.create({
  ask: { fontSize: 16, lineHeight: 23, marginBottom: 4 },
  hint: { fontSize: 13, lineHeight: 19, marginBottom: 8 },
  row: { flexDirection: 'row', flexWrap: 'wrap', gap: 8 },
});
