import React from 'react';
import { StyleSheet, Text, View } from 'react-native';
import { useTheme, font, textStyleFor } from '../../theme';
import { useLanguage } from '../../hooks/useLanguage';
import { Card, ExplainToggle } from '../../components';
import { Icon } from '../../components/ui/Icon';
import { BillNyayAuditResponse } from '../../api';
import { linesToChoose, linesToCount } from '../../shared/api-client';
import { tr } from '../../translations/tr';
import { OperationPackage } from './OperationPackage';
import { BillQuestions } from './BillQuestions';
import { CghsRowPicker, SaveChoice } from './CghsRowPicker';
import { HospitalDetails, SaveHospital } from './HospitalDetails';
import { LineCountForm, SaveCount } from './LineCount';
import { KIND_LABELS, MoneyByKind } from './MoneyByKind';

/** CGHS audit totals, the coverage notice and each line with its explanation trail. An
 *  item with no CGHS counterpart is unverified, never "fair". */
export const AuditResultsCard: React.FC<{
  auditResult: BillNyayAuditResponse;
  onChoose: SaveChoice;
  onCount: SaveCount;
  onHospital: SaveHospital;
}> = ({ auditResult, onChoose, onCount, onHospital }) => {
  const { colors, spacing, radii } = useTheme();
  const m = useLanguage().t.modules.billnyay;
  const toChoose = linesToChoose(auditResult.audit_items).length;
  const toCount = linesToCount(auditResult.audit_items).length;

  const stats: { label: string; value: string; color: string }[] = [
    { label: m.charged, value: `₹${auditResult.total_charged.toLocaleString('en-IN')}`, color: colors.textPrimary },
    { label: m.cghsCap, value: `₹${auditResult.total_benchmark.toLocaleString('en-IN')}`, color: colors.statusInfo },
    { label: m.flagged, value: String(auditResult.deviations_count), color: colors.statusDanger },
  ];

  return (
    <Card style={{ marginVertical: spacing.sm }}>
      <Text
        accessibilityRole="header"
        style={[textStyleFor({ ...font('headline', '700'), fontSize: 18, lineHeight: 24 }, m.auditResults, '700'), { color: colors.textPrimary, marginBottom: spacing.sm }]}
      >
        {m.auditResults}
      </Text>

      <View style={styles.statsRow}>
        {stats.map((s) => (
          <View key={s.label} style={[styles.stat, { backgroundColor: colors.bgSurfaceElevated, borderColor: colors.borderSubtle, borderRadius: radii.lg }]}>
            <Text style={[font('sans', '500'), styles.statLabel, { color: colors.textSecondary }]}>{s.label}</Text>
            <Text style={[font('display', '800'), styles.statValue, { color: s.color }]}>{s.value}</Text>
          </View>
        ))}
      </View>

      <Text style={[font('sans', '400'), styles.note, { color: colors.textSecondary }]}>
        {tr('Compared with CGHS rates effective 13 October 2025. Only lines that match one exact row, or a row you choose, are compared, and implants are extra. CGHS rates apply to CGHS beneficiaries at empanelled hospitals; for other patients they do not cap what a private hospital may charge.')}
      </Text>

      {auditResult.hospital && <HospitalDetails hospital={auditResult.hospital} onSave={onHospital} />}

      {auditResult.unmatched_count > 0 && (
        <View style={[styles.notice, { backgroundColor: colors.evidenceProvisionalBg, borderColor: colors.evidenceProvisionalBorder, borderRadius: radii.md }]}>
          <Icon name={{ image: 'warning' }} size={16} color={colors.evidenceProvisionalFg} />
          <Text style={[font('sans', '500'), styles.noticeText, { color: colors.evidenceProvisionalFg }]}>
            {m.unmatchedNotice
              .replace('{count}', String(auditResult.unmatched_count))
              .replace('{amount}', auditResult.unmatched_amount.toLocaleString('en-IN'))}
          </Text>
        </View>
      )}

      {toChoose > 0 && (
        <Text style={[font('sans', '600'), styles.note, { color: colors.textPrimary }]}>
          {tr('{count} line(s) could mean more than one CGHS row. Open each one below and choose, so it can be compared.', { count: toChoose })}
        </Text>
      )}

      {toCount > 0 && (
        <Text style={[font('sans', '600'), styles.note, { color: colors.textPrimary }]}>
          {tr('Lines that need a number the bill does not state, such as days or visits: {count}. Add it below each one to compare it.', { count: toCount })}
        </Text>
      )}

      <MoneyByKind groups={auditResult.by_kind} />
      <OperationPackage views={auditResult.packages} />
      {auditResult.audit_items.length > 0 && <BillQuestions checks={auditResult.bill_checks} />}

      {auditResult.audit_items.map((item, idx) => {
        // An item with no CGHS counterpart is unverified, not fair.
        const benchmarked = item.benchmarked && item.cghs_benchmark !== null;
        const tone = !benchmarked ? 'warning' : item.is_deviation ? 'error' : 'success';
        const accent = tone === 'warning' ? colors.statusWarning : tone === 'error' ? colors.statusDanger : colors.statusSuccess;
        const detail = benchmarked
          ? item.benchmark_basis
          : item.count
            ? tr('The bill does not say how many this line covers, so it is not compared yet.')
            : item.not_benchmarked_reason && tr(item.not_benchmarked_reason);
        return (
          <View
            key={item.line_id ?? idx}
            style={[styles.item, { borderColor: colors.borderSubtle, borderLeftColor: accent, backgroundColor: colors.bgSurfaceElevated, borderRadius: radii.md }]}
          >
            <View style={styles.itemHead}>
              <Icon name={{ image: tone }} size={16} color={accent} />
              <Text style={[font('sans', '700'), styles.itemName, { color: colors.textPrimary }]}>{item.item_name}</Text>
            </View>
            <Text style={[font('sans', '500'), styles.itemLine, { color: colors.textSecondary }]}>
              {m.charged}: ₹{item.charged}
              {benchmarked
                ? ` | ${m.cghsCap}: ₹${item.cghs_benchmark}${
                    item.is_deviation ? ` | +${item.deviation_percentage}%` : ` | ${m.fair}`
                  }`
                : ` | ${m.notBenchmarked}`}
            </Text>
            {item.kind && item.kind !== 'unsorted' ? (
              <Text style={[font('sans', '400'), styles.itemLine, { color: colors.textMuted }]}>{tr(KIND_LABELS[item.kind])}</Text>
            ) : null}
            {detail ? <Text style={[font('sans', '400'), styles.itemLine, { color: colors.textMuted }]}>{detail}</Text> : null}
            {item.read_as ? (
              <Text style={[font('sans', '400'), styles.itemLine, { color: colors.textMuted }]}>
                {tr('We read this line as “{text}” in English. If that is wrong, do not rely on what we say about this line.', { text: item.read_as })}
              </Text>
            ) : null}
            {item.cghs_row ? (
              <Text style={[font('sans', '400'), styles.itemLine, { color: colors.textMuted }]}>
                {tr('CGHS row {code}: {name}', { code: item.cghs_row.code, name: item.cghs_row.name })}
              </Text>
            ) : null}
            <CghsRowPicker line={item} onChoose={onChoose} />
            {item.count ? <LineCountForm key={item.count.unit} line={item} onCount={onCount} /> : null}
            <ExplainToggle explanation={item.explanation} />
          </View>
        );
      })}
    </Card>
  );
};

const styles = StyleSheet.create({
  statsRow: { flexDirection: 'row', flexWrap: 'wrap', gap: 8, marginBottom: 12 },
  stat: { flexGrow: 1, minWidth: 96, borderWidth: 1, paddingVertical: 10, paddingHorizontal: 8, alignItems: 'center' },
  statLabel: { fontSize: 11, lineHeight: 15, textAlign: 'center' },
  statValue: { fontSize: 18, lineHeight: 24, marginTop: 2 },
  note: { fontSize: 12, lineHeight: 18, marginBottom: 10 },
  notice: { flexDirection: 'row', gap: 8, borderWidth: 1, padding: 10, marginBottom: 10 },
  noticeText: { flex: 1, fontSize: 12, lineHeight: 18 },
  item: { borderWidth: 1, borderLeftWidth: 4, paddingVertical: 10, paddingHorizontal: 12, marginVertical: 4 },
  itemHead: { flexDirection: 'row', alignItems: 'center', gap: 8, marginBottom: 2 },
  itemName: { flex: 1, fontSize: 14, lineHeight: 20 },
  itemLine: { fontSize: 12, lineHeight: 18 },
});
