import React from 'react';
import { StyleSheet, View } from 'react-native';
import { Badge, Card, CardTitle, Dot, Notice, Small, Strong } from '../../components';
import { reasonText, rupeeText, saltNote, unitLabel, type BillCheckResult, type BillLineResult } from '../../services/medicineBill';
import { useTheme } from '../../theme';
import { tr, useTranslation } from '../../translations/tr';

const Amount: React.FC<{ label: string; value: string }> = ({ label, value }) => (
  <View style={styles.amount}>
    <View style={styles.fill}>
      <Small>{label}</Small>
    </View>
    <Strong>{value}</Strong>
  </View>
);

const Compared: React.FC<{ line: BillLineResult }> = ({ line }) => {
  useTranslation();
  const { colors } = useTheme();
  const above = line.status === 'ABOVE';
  return (
    <View style={[styles.line, { borderColor: colors.borderSubtle }]}>
      <Strong>{`${line.line}. ${line.name}`}</Strong>
      <View style={styles.badge}>
        <Badge label={above ? tr('Above ceiling') : tr('At or under the ceiling')} variant={above ? 'danger' : 'success'} />
      </View>
      <Amount label={tr('You paid')} value={rupeeText(line.amount_paid)} />
      <Amount label={tr('Ceiling, before tax')} value={rupeeText(line.ceiling_for_line)} />
      <Small>{tr('{units} × {price} per {unit}', { units: line.units ?? '', price: rupeeText(line.ceiling_per_unit), unit: unitLabel(line.ceiling_unit, tr) })}</Small>
      <Amount label={tr('Ceiling plus 5% for tax')} value={rupeeText(line.allowed_with_tax)} />
      <Amount label={tr('Above by')} value={rupeeText(line.above_by)} />
      {line.listed_as && <Small>{tr('Listed as: {row}', { row: `${line.listed_as.name}, ${line.listed_as.strength}, ${line.listed_as.form}` })}</Small>}
      {line.salt_in_name && <Small>{saltNote(line, tr)}</Small>}
      {line.notification && <Small>{line.notification}</Small>}
      {line.special_pack_order && (
        <Small>{tr('Some packs of this medicine with special features, for example a dual chamber bag, have a higher ceiling of their own ({order}). It is not used here, so check the pack.', { order: line.special_pack_order })}</Small>
      )}
    </View>
  );
};

/** The total, the lines it is the sum of, and after it every line that was left out and why. */
export const BillAnswer: React.FC<{ result: BillCheckResult }> = ({ result }) => {
  useTranslation();
  const { colors, spacing } = useTheme();
  const compared = result.lines.filter((l) => l.status !== 'NOT_COMPARED');
  const left = result.lines.filter((l) => l.status === 'NOT_COMPARED');

  return (
    <Card style={{ marginBottom: spacing.md }}>
      <CardTitle>{tr('What the check found')}</CardTitle>
      <Amount label={tr('Paid above the ceilings, in total')} value={compared.length > 0 ? rupeeText(result.total_above) : tr('No line could be compared')} />
      <Amount label={tr('Lines not compared')} value={tr('{count} of {total}', { count: result.lines_not_compared, total: result.lines.length })} />
      {compared.length > 0 && left.length > 0 && <Notice>{tr('The total leaves out the lines that were not compared. It says nothing about them.')}</Notice>}
      {compared.map((line) => <Compared key={line.line} line={line} />)}

      {left.length > 0 && (
        <View style={[styles.line, { borderColor: colors.borderSubtle }]}>
          <Strong header>{tr('Not compared, and what would settle it')}</Strong>
          {left.map((line) => (
            <View key={line.line} style={styles.left}>
              <Strong>{`${line.line}. ${line.name}`}</Strong>
              <Small>{reasonText(line, tr)}</Small>
              {line.salt_in_name && <Small>{saltNote(line, tr)}</Small>}
              {(line.official_rows ?? []).length > 0 && (
                <>
                  <Small>{tr('In the list:')}</Small>
                  {(line.official_rows ?? []).map((r) => <Dot key={`${r.name}|${r.strength}|${r.form}|${r.unit}`}>{[r.name, r.strength, r.form, r.unit].filter(Boolean).join(', ')}</Dot>)}
                </>
              )}
            </View>
          ))}
        </View>
      )}

      {result.reference_outdated && <Notice>{tr('The price list used here is out of date. NPPA has probably published newer ceilings.')}</Notice>}
      <Small>{tr('The list has {count} ceilings: those effective 1 April 2026, a few of them changed by later orders up to 2 November 2026. An older bill had other ceilings. They do not include tax, so a line is called above only when it is more than the ceiling plus 5%.', { count: result.reference_entry_count })}</Small>
      <Small>{tr('Above the ceiling is a difference in price, not a finding of wrongdoing. Check the price on Pharma Sahi Daam and ask the seller to explain it first.')}</Small>
    </Card>
  );
};

const styles = StyleSheet.create({
  amount: { flexDirection: 'row', alignItems: 'center', gap: 12 },
  fill: { flex: 1 },
  badge: { flexDirection: 'row', marginVertical: 4 },
  line: { borderTopWidth: 1, paddingTop: 10, marginTop: 10, marginBottom: 6 },
  left: { marginTop: 8 },
});
