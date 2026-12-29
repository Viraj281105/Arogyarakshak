import React from 'react';
import { AccessibilityInfo, StyleSheet, Text, TextInput, View } from 'react-native';
import { Button, TickRow } from '../../components';
import { isForHospital, type FieldState, type Proposal, type SheetField } from '../../services/sheetFields';
import { useTheme, font } from '../../theme';
import { msg, tr, useTranslation } from '../../translations/tr';

const STATE: Record<FieldState, string> = {
  filled: msg('filled'),
  waiting: msg('waiting for your yes'),
  missing: msg('missing'),
  left_for_hospital: msg('left for the hospital'),
};

function whereFrom({ source, document }: Proposal): string {
  if (source === 'case_fact') return tr('Details you confirmed for this case');
  if (source === 'bill_total') return tr('Total of the lines read from your bill');
  return document ? tr('Read from {document}', { document }) : tr('Read from your document');
}

interface Props {
  field: SheetField;
  label: string;
  value: string;
  state: FieldState;
  proposals: readonly Proposal[];
  onChange: (value: string) => void;
  onLeave: (left: boolean) => void;
}

/** One box of the sheet. What the case proposes stays beside the box until the person says yes. */
export const SheetBox: React.FC<Props> = ({ field, label, value, state, proposals, onChange, onLeave }) => {
  useTranslation();
  const { colors, spacing } = useTheme();
  const isCost = field === 'estimated_cost';
  const show = (p: Proposal) => (isCost ? `₹${Number(p.value).toLocaleString('en-IN')}` : p.value);
  const small = [font('sans', '400'), { fontSize: 12, lineHeight: 18, color: colors.textSecondary }];
  const open = state === 'waiting' || state === 'missing';

  // The proposals go away with the yes, and nothing else would tell a screen-reader user.
  const accept = (p: Proposal) => {
    onChange(p.value);
    AccessibilityInfo.announceForAccessibility(`${label}, ${show(p)}: ${tr(STATE.filled)}`);
  };

  return (
    <View style={{ marginBottom: spacing.md }}>
      <View style={styles.head}>
        <Text style={[font('sans', '600'), styles.label, { color: colors.textPrimary }]}>{label}</Text>
        <Text style={[font('sans', open ? '700' : '400'), { fontSize: 12, lineHeight: 18, color: open ? colors.statusWarning : colors.textSecondary }]}>{tr(STATE[state])}</Text>
      </View>
      <TextInput
        style={[styles.input, { color: colors.textPrimary, borderColor: colors.borderSubtle }]}
        accessibilityLabel={`${label}, ${tr(STATE[state])}`}
        keyboardType={isCost ? 'decimal-pad' : undefined}
        value={value}
        onChangeText={onChange}
      />
      {state === 'waiting' &&
        proposals.map((p) => (
          <View key={`${p.source}-${p.value}`} style={[styles.proposal, { borderColor: colors.borderSubtle }]}>
            <View style={{ flex: 1 }}>
              <Text style={[font('sans', '600'), { fontSize: 14, lineHeight: 20, color: colors.textPrimary }]}>{show(p)}</Text>
              <Text style={small}>{whereFrom(p)}</Text>
            </View>
            <Button title={tr('Yes, use this')} size="sm" variant="secondary" onPress={() => accept(p)} accessibilityLabel={tr('Yes, use {value} for {label}', { value: show(p), label })} />
          </View>
        ))}
      {isForHospital(field) && state !== 'filled' && (
        <TickRow label={tr('Leave this for the hospital to fill in')} about={label} checked={state === 'left_for_hospital'} disabled={!!value.trim()} onChange={onLeave} />
      )}
    </View>
  );
};

const styles = StyleSheet.create({
  head: { flexDirection: 'row', flexWrap: 'wrap', justifyContent: 'space-between', columnGap: 8, marginBottom: 4 },
  label: { fontSize: 14, lineHeight: 20 },
  input: { borderWidth: 1, borderRadius: 8, padding: 10, fontSize: 14, minHeight: 44 },
  proposal: { flexDirection: 'row', alignItems: 'center', gap: 8, borderLeftWidth: 3, paddingLeft: 10, marginTop: 8 },
});
