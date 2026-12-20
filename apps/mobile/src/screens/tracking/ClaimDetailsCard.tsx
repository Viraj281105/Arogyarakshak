import React, { useState } from 'react';
import { Alert, Text, View } from 'react-native';
import { useTheme } from '../../theme';
import { Button, Card } from '../../components';
import { useLanguage } from '../../hooks/useLanguage';
import { FACT_LABEL, factText, removeClaimFact } from '../../services/claimFacts';
import type { ClaimFact } from '../../shared/api-client';
import { tr } from '../../translations/tr';

interface Props {
  caseId: string;
  facts: ClaimFact[];
  categoryLabels: Record<string, string>;
  onChange: (facts: ClaimFact[]) => void;
}

/** The facts the person confirmed for this case (ADR-041). They are corrected in the form and removed here. */
export const ClaimDetailsCard: React.FC<Props> = ({ caseId, facts, categoryLabels, onChange }) => {
  const { colors, spacing, typography } = useTheme();
  useLanguage();
  const [error, setError] = useState<string | null>(null);
  if (facts.length === 0) return null;

  const remove = (fact: ClaimFact) => {
    const name = tr(FACT_LABEL[fact.key]);
    Alert.alert(
      tr('Remove this detail?'),
      tr('“{name}” and its earlier values are erased from this case. This cannot be undone. Letters you already drafted do not change.', { name }),
      [
        { text: tr('Cancel'), style: 'cancel' },
        {
          text: tr('Remove'),
          style: 'destructive',
          onPress: () => {
            removeClaimFact(caseId, fact.key).then(
              () => {
                setError(null);
                onChange(facts.filter((f) => f.key !== fact.key));
              },
              (e: { message?: string }) => setError(e?.message || tr('Something went wrong')),
            );
          },
        },
      ],
    );
  };

  return (
    <Card style={{ marginBottom: spacing.md }}>
      <Text style={{ fontSize: typography.sizes.lg, fontWeight: typography.weights.semibold, color: colors.textPrimary }} accessibilityRole="header">
        {tr('Your claim details')}
      </Text>
      <Text style={{ fontSize: typography.sizes.sm, color: colors.textMuted, marginVertical: spacing.xs }}>
        {tr("What you confirmed or typed for this claim. It fills in the forms so you do not type it twice. It is deleted with the case: when you delete it, or 90 days after you started it. The patient's name is not in this list.")}
      </Text>
      {facts.map((fact) => (
        <View key={fact.key} style={{ flexDirection: 'row', alignItems: 'center', gap: spacing.sm, marginBottom: spacing.sm }}>
          <View style={{ flex: 1 }}>
            <Text style={{ fontSize: typography.sizes.sm, color: colors.textSecondary }}>{tr(FACT_LABEL[fact.key])}</Text>
            <Text style={{ fontSize: typography.sizes.md, color: colors.textPrimary }}>{factText(fact.key, fact.value, categoryLabels)}</Text>
            {fact.earlier.length > 0 && (
              <Text style={{ fontSize: typography.sizes.sm, color: colors.textMuted }}>
                {tr('Before: {values}', { values: fact.earlier.map((e) => factText(fact.key, e.value, categoryLabels)).join(' · ') })}
              </Text>
            )}
          </View>
          <Button
            title={tr('Remove')}
            size="sm"
            variant="secondary"
            onPress={() => remove(fact)}
            accessibilityLabel={tr('Remove: {name}', { name: tr(FACT_LABEL[fact.key]) })}
          />
        </View>
      ))}
      {error && <Text style={{ fontSize: typography.sizes.sm, color: colors.statusDanger }} accessibilityRole="alert">{error}</Text>}
    </Card>
  );
};
