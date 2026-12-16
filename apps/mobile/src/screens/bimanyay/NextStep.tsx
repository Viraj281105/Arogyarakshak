import React from 'react';
import { View, Text } from 'react-native';
import { useTheme } from '../../theme';
import { Card } from '../../components';
import { tr } from '../../translations/tr';
import { useLanguage } from '../../hooks/useLanguage';
import type { GrievanceTimelineEvent } from '../../api/types';
import { nextStep } from '../../services/nextStep';
import { localToday } from './LetterReader';

/** "What to do today": one next step and its date, from the deadlines already calculated (week plan 5.6). */
export const NextStep: React.FC<{ events: GrievanceTimelineEvent[] | undefined }> = ({ events }) => {
  const { colors, spacing, typography } = useTheme();
  useLanguage();
  const step = events && events.length > 0 ? nextStep(events, localToday()) : null;
  if (!step) return null;

  const what =
    step.kind === 'APPEAL_TO_INSURER'
      ? tr("Send your appeal to the insurer's grievance officer, with the insurer's letter and your documents.")
      : step.kind === 'BIMA_BHAROSA'
        ? tr("The insurer's reply window has ended. If you have no answer, or you are not satisfied with it, you can complain on the Bima Bharosa portal.")
        : step.kind === 'OMBUDSMAN'
          ? tr('The Bima Bharosa window has ended. If it is still not settled, you can complain to the Insurance Ombudsman.')
          : tr('The one-year limit, counted from the dates you entered, has passed. Check it against your own records. An Insurance Ombudsman\'s office or a legal aid centre can tell you whether anything can still be done.');
  const d = step.daysLeft;
  const when =
    d > 1 ? tr('in {days} days', { days: d }) : d === 1 ? tr('in 1 day') : d === 0 ? tr('today') : d === -1 ? tr('1 day ago') : tr('{days} days ago', { days: -d });
  const line = step.kind === 'LIMIT_PASSED' ? tr('The limit ended on {date}', { date: step.date }) : tr('Do this by {date}', { date: step.date });

  return (
    <Card style={{ marginBottom: spacing.md }} accessibilityRole="summary">
      <View accessible accessibilityLabel={`${tr('What to do today')}. ${what} ${line} (${when}).`}>
        <Text style={[{ fontSize: typography.sizes.lg, fontWeight: typography.weights.semibold, color: step.kind === 'LIMIT_PASSED' ? colors.statusWarning : colors.textPrimary }]} accessibilityRole="header">
          {tr('What to do today')}
        </Text>
        <Text style={[{ fontSize: typography.sizes.md }, { color: colors.textPrimary, marginTop: spacing.xs }]}>{what}</Text>
        <Text style={[{ fontSize: typography.sizes.sm }, { color: colors.textMuted, marginTop: spacing.xs }]}>
          {line} ({when}). {tr('These dates are counted from the dates you entered. Check them against your own records.')}
        </Text>
      </View>
    </Card>
  );
};
