import React, { useState } from 'react';
import { Text, TextInput, View } from 'react-native';
import { Button } from '../../components';
import { useLanguage } from '../../hooks/useLanguage';
import { calculationTitle, fitText, GROUP_LABEL, LINE_FACT_LABEL, LINE_FACT_PROBLEM, orderMatters, policyNotes, STEP_LABEL } from '../../services/partPaymentWords';
import {
  CHARGE_GROUPS, inRupees, lineFact, lineKey, stepSum, type BillLine, type ChargeGroup, type DeductionResult, type LineFact, type LineFacts,
} from '../../shared/api-client';
import { useTheme } from '../../theme';
import { tr } from '../../translations/tr';

interface Props {
  result: DeductionResult;
  /** The lines the result is for, in the order they were sent. */
  lines: BillLine[];
  /** What the person wrote for single lines, by line key. */
  facts: LineFacts;
  onGroup: (description: string, group: ChargeGroup) => void;
  onFact: (key: string, fact: LineFact, value: number | null) => void;
}

/** What the person's own policy facts would cut, step by step, beside what the insurer cut (ADR-061, ADR-062). */
export const PolicyCalculations: React.FC<Props> = ({ result, lines, facts, onGroup, onFact }) => {
  const { colors, spacing, typography } = useTheme();
  useLanguage();
  const [checking, setChecking] = useState(false);
  const [open, setOpen] = useState<number | null>(null);
  const calculations = result.calculations ?? [];
  const asked = result.room_check !== 'not_asked';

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
      {orderMatters(calculations) && (
        <Text style={fine}>{tr('Policies also differ in which comes first: a deductible, a limit on the claim or a co-payment. We take them in that order, and show another order only if it alone fits.')}</Text>
      )}
      {calculations.map((c) => (
        <View key={c.room_method ?? 'co_payment'} style={{ marginTop: spacing.sm, paddingLeft: spacing.sm, borderLeftWidth: 2, borderLeftColor: colors.borderSubtle }}>
          <Text accessibilityRole="header" style={strong}>{tr(calculationTitle(c))}</Text>
          {c.steps.map((step, i) => (
            <Text key={i} style={body}>{`${i + 1}. ${tr(STEP_LABEL[step.rule])}${step.line_index != null ? ` (${lines[step.line_index]?.description})` : ''}: ${stepSum(c, i, result.policy ?? {})}`}</Text>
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
      <Button title={tr('Check each line, or add a limit for one item')} variant="ghost" size="sm" accessibilityState={{ expanded: checking }} aria-expanded={checking}
        onPress={() => setChecking(!checking)} style={{ marginTop: spacing.sm }} />
      {checking && asked && (
        <>
          <Text style={fine}>{tr('The groups come from the words on each line and can be wrong. Change one and the sums are worked out again. Intensive care is left out of the room, because it often has its own limit.')}</Text>
          <Text style={fine}>{tr('If you were in more than one room, write the days for each. Leave the days empty for a charge that is for the whole stay.')}</Text>
        </>
      )}
      {checking && (
        <Text style={fine}>{tr('If your policy limits one item, such as an ambulance or intensive care, write the most it pays for that item. For a daily limit, multiply it by the days. That item is then not cut again by the room share.')}</Text>
      )}
      {checking && lines.map((line, i) => {
        const own = result.groups?.[i] ?? 'other';
        const fact: LineFact | null = own !== 'room' ? 'limit' : asked ? 'days' : null;
        const name = `${line.description}: ${inRupees(line.amount)}`;
        return (
          <View key={i} style={{ marginTop: spacing.xs }}>
            <Button title={asked ? `${name} · ${tr(GROUP_LABEL[own])}` : name} variant="ghost" size="sm"
              accessibilityState={{ expanded: open === i }} aria-expanded={open === i} onPress={() => setOpen(open === i ? null : i)} />
            {open === i && asked && (
              <View accessibilityRole="radiogroup">
                {CHARGE_GROUPS.map((group) => (
                  <Button key={group} title={tr(GROUP_LABEL[group])} size="sm" variant={group === own ? 'primary' : 'secondary'}
                    accessibilityRole="radio" accessibilityState={{ checked: group === own }} aria-checked={group === own}
                    onPress={() => onGroup(line.description, group)} style={{ marginTop: spacing.xs }} />
                ))}
              </View>
            )}
            {open === i && fact && (
              <LineNumber key={fact} name={name} fact={fact} used={fact === 'days' ? result.line_days?.[i] ?? null : facts[lineKey(lines, i)]?.limit ?? null}
                onCommit={(value) => onFact(lineKey(lines, i), fact, value)} />
            )}
          </View>
        );
      })}
    </View>
  );
};

/** One number for one line. It counts when the person leaves the field, not at every key. */
const LineNumber: React.FC<{ name: string; fact: LineFact; used: number | null; onCommit: (value: number | null) => void }> = ({ name, fact, used, onCommit }) => {
  const { colors, spacing, typography } = useTheme();
  useLanguage();
  const [text, setText] = useState(used === null ? '' : String(used));
  const [sent, setSent] = useState(used);
  const value = lineFact(fact, text);
  const commit = () => {
    if (value === undefined || value === sent) return;
    setSent(value);
    onCommit(value);
  };
  const fine = { fontSize: typography.sizes.sm, color: colors.textMuted, marginTop: spacing.xs };
  return (
    <View>
      <Text style={fine}>{tr(LINE_FACT_LABEL[fact])}</Text>
      <TextInput value={text} onChangeText={setText} onBlur={commit} keyboardType="decimal-pad" accessibilityLabel={`${name}. ${tr(LINE_FACT_LABEL[fact])}`}
        style={{ borderWidth: 1, borderRadius: 8, padding: 10, minHeight: 44, color: colors.textPrimary, borderColor: value === undefined ? colors.statusDanger : colors.borderSubtle }} />
      {value === undefined && <Text accessibilityLiveRegion="polite" style={{ ...fine, color: colors.statusDanger }}>{tr(LINE_FACT_PROBLEM[fact])}</Text>}
    </View>
  );
};
