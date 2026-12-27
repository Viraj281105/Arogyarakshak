import React, { useState } from 'react';
import { Text, View } from 'react-native';
import { Button } from '../../components';
import { useLanguage } from '../../hooks/useLanguage';
import { calculationTitle, fitText, GROUP_LABEL, policyNotes, STEP_LABEL } from '../../services/partPaymentWords';
import { CHARGE_GROUPS, inRupees, stepSum, type BillLine, type ChargeGroup, type DeductionResult } from '../../shared/api-client';
import { useTheme } from '../../theme';
import { tr } from '../../translations/tr';

interface Props {
  result: DeductionResult;
  /** The lines the result is for, in the order they were sent. */
  lines: BillLine[];
  onGroup: (description: string, group: ChargeGroup) => void;
}

/** What the person's own policy facts would cut, step by step, beside what the insurer cut (ADR-061). */
export const PolicyCalculations: React.FC<Props> = ({ result, lines, onGroup }) => {
  const { colors, spacing, typography } = useTheme();
  useLanguage();
  const [checking, setChecking] = useState(false);
  const [open, setOpen] = useState<number | null>(null);
  const calculations = result.calculations ?? [];

  const fine = { fontSize: typography.sizes.sm, color: colors.textMuted, marginTop: spacing.xs };
  const body = { fontSize: typography.sizes.md, color: colors.textPrimary, marginTop: spacing.xs };
  const strong = { ...body, fontWeight: typography.weights.semibold };

  return (
    <View>
      {policyNotes(result).map((note) => <Text key={note.key} style={body}>{tr(note.key, note.vars)}</Text>)}
      {calculations.length > 0 && (
        <>
          <Text accessibilityRole="header" style={strong}>{tr('Worked out from what your policy says')}</Text>
          <Text style={fine}>{tr('Bill total: {total}. Not paid: {cut}.', { total: inRupees(result.bill_total), cut: inRupees(result.deducted_amount) })}</Text>
          {result.room_check === 'above_limit' && (
            <Text style={fine}>{tr('Policies differ in which charges a room limit also cuts, so each way is worked out. The words of your own policy decide.')}</Text>
          )}
        </>
      )}
      {calculations.map((c) => (
        <View key={c.room_method ?? 'co_payment'} style={{ marginTop: spacing.sm, paddingLeft: spacing.sm, borderLeftWidth: 2, borderLeftColor: colors.borderSubtle }}>
          <Text accessibilityRole="header" style={strong}>{tr(calculationTitle(c))}</Text>
          {c.steps.map((step, i) => (
            <Text key={step.rule} style={body}>{`${i + 1}. ${tr(STEP_LABEL[step.rule])}: ${stepSum(c, i, result.policy ?? {})}`}</Text>
          ))}
          {fitText(c).map((w) => <Text key={w.key} style={body}>{tr(w.key, w.vars)}</Text>)}
          {(c.item_sets ?? []).map((set) => (
            <View key={set.line_indexes.join('-')} style={{ marginTop: spacing.xs }}>
              {set.line_indexes.map((index) => (
                <Text key={index} style={fine}>{`• ${lines[index]?.description}: ${inRupees(lines[index]?.amount ?? 0)}`}</Text>
              ))}
            </View>
          ))}
        </View>
      ))}
      {result.room_check !== 'not_asked' && (
        <>
          <Button title={tr('Check how each line was grouped')} variant="ghost" size="sm" accessibilityState={{ expanded: checking }} aria-expanded={checking}
            onPress={() => setChecking(!checking)} style={{ marginTop: spacing.sm }} />
          {checking && (
            <Text style={fine}>{tr('The groups come from the words on each line and can be wrong. Change one and the sums are worked out again. Intensive care is left out of the room, because it often has its own limit.')}</Text>
          )}
          {checking && lines.map((line, i) => {
            const own = result.groups?.[i] ?? 'other';
            return (
              <View key={i} style={{ marginTop: spacing.xs }}>
                <Button title={`${line.description}: ${inRupees(line.amount)} · ${tr(GROUP_LABEL[own])}`} variant="ghost" size="sm"
                  accessibilityState={{ expanded: open === i }} aria-expanded={open === i} onPress={() => setOpen(open === i ? null : i)} />
                {open === i && (
                  <View accessibilityRole="radiogroup">
                    {CHARGE_GROUPS.map((group) => (
                      <Button key={group} title={tr(GROUP_LABEL[group])} size="sm" variant={group === own ? 'primary' : 'secondary'}
                        accessibilityRole="radio" accessibilityState={{ checked: group === own }} aria-checked={group === own}
                        onPress={() => onGroup(line.description, group)} style={{ marginTop: spacing.xs }} />
                    ))}
                  </View>
                )}
              </View>
            );
          })}
        </>
      )}
    </View>
  );
};
