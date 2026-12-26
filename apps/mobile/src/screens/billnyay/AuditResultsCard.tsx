import React, { useState } from 'react';
import { Pressable, StyleSheet, Text, View } from 'react-native';
import { useTheme, font, textStyleFor } from '../../theme';
import { useLanguage } from '../../hooks/useLanguage';
import { Card, ExplainToggle } from '../../components';
import { Icon } from '../../components/ui/Icon';
import type { BillNyayAuditItem, BillNyayAuditResponse } from '../../api';
import { groupLines, isTicked, linesToChoose, linesToCount } from '../../shared/api-client';
import { tr, useTranslation } from '../../translations/tr';
import { OperationPackage } from './OperationPackage';
import { AskList, LetterBar, LetterChoice, QUESTIONS, TickRow } from './AskList';
import { CghsRowPicker, SaveChoice } from './CghsRowPicker';
import { HospitalDetails, SaveHospital } from './HospitalDetails';
import { LineCountForm, SaveCount } from './LineCount';
import { KIND_LABELS, MoneyByKind } from './MoneyByKind';

/** The lines of one group. It stays as the person left it. */
const LineGroup: React.FC<{ title: string; startOpen: boolean; children: React.ReactNode[] }> = ({ title, startOpen, children }) => {
  useTranslation();
  const { colors } = useTheme();
  const [open, setOpen] = useState(startOpen);
  if (children.length === 0) return null;
  return (
    <View>
      <Pressable onPress={() => setOpen((v) => !v)} accessibilityRole="button" accessibilityState={{ expanded: open }} style={{ minHeight: 44, justifyContent: 'center' }}>
        <Text style={[font('sans', '700'), { fontSize: 13, lineHeight: 20, color: colors.textPrimary }]}>{open ? '▾' : '▸'} {title}</Text>
      </Pressable>
      {open ? children : null}
    </View>
  );
};

/** What to ask first, CGHS audit totals, the coverage notice and each line with its explanation trail. An
 *  item with no CGHS counterpart is unverified, never "fair". */
export const AuditResultsCard: React.FC<{
  auditResult: BillNyayAuditResponse;
  onChoose: SaveChoice;
  onCount: SaveCount;
  onHospital: SaveHospital;
  letter: LetterChoice;
}> = ({ auditResult, onChoose, onCount, onHospital, letter }) => {
  const { colors, spacing, radii } = useTheme();
  const m = useLanguage().t.modules.billnyay;
  const toChoose = linesToChoose(auditResult.audit_items).length;
  const toCount = linesToCount(auditResult.audit_items).length;

  const groups = groupLines(auditResult.audit_items);
  // Where a line can still be answered it can move between the groups, so none of them starts closed.
  const [canMove] = useState(() => auditResult.audit_items.some((i) => i.count || i.candidates?.length));
  const lineQuestions = new Map((auditResult.questions ?? []).filter((q) => q.about === 'line').map((q) => [auditResult.audit_items[q.index], q]));
  const showLine = (item: BillNyayAuditItem, idx: number) => {
    const ask = lineQuestions.get(item);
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
        {ask && !benchmarked ? (
          <View>
            <Text style={[font('sans', '500'), styles.itemLine, { color: colors.textPrimary }]}>{tr(QUESTIONS.not_benchmarked)}</Text>
            <TickRow label={tr('Put this question in the letter')} about={item.item_name} checked={isTicked(ask, letter.ticks)} disabled={letter.writing} onChange={(on) => letter.onTick(ask.id, on)} />
          </View>
        ) : null}
        <CghsRowPicker line={item} onChoose={onChoose} />
        {item.count ? <LineCountForm key={item.count.unit} line={item} onCount={onCount} /> : null}
        <ExplainToggle explanation={item.explanation} />
      </View>
    );
  };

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

      {auditResult.audit_items.length > 0 && <AskList audit={auditResult} letter={letter} />}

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

      {auditResult.audit_items.length > 0 ? (
        <Text accessibilityRole="header" style={[font('sans', '700'), { fontSize: 14, lineHeight: 20, color: colors.textPrimary }]}>{tr('Every line on the bill')}</Text>
      ) : null}
      <LineGroup title={tr('Above the CGHS rate, or counted in another charge ({count})', { count: groups.above.length })} startOpen>
        {groups.above.map(showLine)}
      </LineGroup>
      <LineGroup title={tr('Compared, and not above the CGHS rate ({count})', { count: groups.within.length })} startOpen={canMove}>
        {groups.within.map(showLine)}
      </LineGroup>
      <LineGroup title={tr('Not compared with a rate ({count})', { count: groups.notCompared.length })} startOpen={canMove || groups.above.length === 0}>
        {groups.notCompared.map(showLine)}
      </LineGroup>
      <LetterBar audit={auditResult} letter={letter} />
      <OperationPackage views={auditResult.packages} />
      <MoneyByKind groups={auditResult.by_kind} />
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
