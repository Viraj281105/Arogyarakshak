import React from 'react';
import { ScrollView } from 'react-native';
import { ModuleHeader } from '../components/ModuleHeader';
import { useLanguage } from '../hooks/useLanguage';
import { useTheme } from '../theme';
import { HouseholdCheck } from './schemesetu/HouseholdCheck';

/** The older form asked for income, which decides nothing, and gave MJPJAY on the state alone. It is gone, so that the phone
 *  has one answer (ADR-068). */
export const SchemeSetuScreen: React.FC = () => {
  const { colors, spacing } = useTheme();
  const { t } = useLanguage();
  const m = t.modules.schemesetu;
  return (
    <ScrollView style={{ flex: 1, backgroundColor: colors.bgBase }} contentContainerStyle={{ padding: spacing.md, paddingBottom: 40 }}>
      <ModuleHeader module="schemesetu" title={m.title} badge={m.statutory} variant="success" description={m.desc} />
      <HouseholdCheck />
    </ScrollView>
  );
};
