import React from 'react';
import { Text, View } from 'react-native';
import { useTheme, font } from '../../theme';
import type { KindTotal, LineKind } from '../../shared/api-client';
import { msg, tr, useTranslation } from '../../translations/tr';

export const KIND_LABELS: Record<LineKind, string> = {
  room: msg('Room, nursing and food'),
  doctor: msg('Doctor visits'),
  treatment: msg('Operations and treatment'),
  tests: msg('Tests and scans'),
  medicines: msg('Medicines'),
  supplies: msg('Supplies and equipment'),
  implants: msg('Implants'),
  fees: msg('Registration, records and ambulance'),
  unsorted: msg('Not sorted'),
};

/** What each kind of charge adds up to. Nothing to show for a bill with one kind only. */
export const MoneyByKind: React.FC<{ groups?: KindTotal[] }> = ({ groups }) => {
  useTranslation();
  const { colors } = useTheme();
  if (!groups || groups.length < 2) return null;
  const small = [font('sans', '400'), { fontSize: 12, lineHeight: 18, color: colors.textSecondary }];
  const row = [font('sans', '500'), { fontSize: 13, lineHeight: 20, color: colors.textPrimary }];
  return (
    <View style={{ marginBottom: 10, gap: 4 }}>
      <Text accessibilityRole="header" style={[font('sans', '700'), { fontSize: 14, lineHeight: 20, color: colors.textPrimary }]}>
        {tr('Where the money went')}
      </Text>
      <Text style={small}>{tr('Sorted by the words on each line, so a line can be in the wrong group. No amount is changed.')}</Text>
      {groups.map((g) => (
        <View key={g.kind} accessible style={{ flexDirection: 'row', gap: 8 }}>
          <Text style={[row, { flex: 1 }]}>{tr(KIND_LABELS[g.kind])} ({g.lines})</Text>
          <Text style={row}>₹{g.amount.toLocaleString('en-IN')}</Text>
        </View>
      ))}
    </View>
  );
};
