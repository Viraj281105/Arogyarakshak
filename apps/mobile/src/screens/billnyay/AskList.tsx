import React, { useState } from 'react';
import { Pressable, Text, View } from 'react-native';
import { useTheme, font } from '../../theme';
import { Button } from '../../components';
import { Icon } from '../../components/ui/Icon';
import type { BillNyayAuditResponse } from '../../api';
import { describePoint, isTicked, tickedIds, uncheckedParts, PointKind, Ticks } from '../../shared/api-client';
import { msg, tr, useTranslation } from '../../translations/tr';
import { RESULTS } from './OperationPackage';

const inr = (n: number) => `₹${n.toLocaleString('en-IN')}`;

export const QUESTIONS: Record<PointKind, string> = {
  overcharged: msg('The bill says {charged} and the CGHS rate is {reference}. Ask why the price is higher and what it includes.'),
  bundled: msg('CGHS counts this in another charge. Ask why it is billed separately.'),
  not_benchmarked: msg('Ask what this covers, how many were given, and the price of each.'),
  package: RESULTS.above,
  repeated_line: msg('“{item}” is on the bill {count} times at {each} each, {total} in all. Ask if each one was done, and on which date.'),
  total_differs: msg('The lines add up to {total}, but the bill says {stated}, a difference of {difference}. First check that we read every line, then ask what the difference is for.'),
  more_days_than_stay: msg('{billed} days are billed, but {admission} to {discharge} is at most {possible} days. Ask which days these are.'),
  beside_package: msg('“{package}” is billed as a package, and these lines are billed as well. The CGHS list counts such items as part of a package. It does not bind other hospitals, so ask what this package includes.'),
};
/** What the amount of a point is. It is never what the person would get back. */
const AMOUNTS: Partial<Record<PointKind, string>> = {
  overcharged: msg('{amount} above the CGHS rate'),
  bundled: msg('{amount} billed separately'),
  package: msg('{amount} above the CGHS package rate'),
  repeated_line: msg('{amount} billed again'),
  total_differs: msg('{amount} difference'),
  more_days_than_stay: msg('{amount} for these lines'),
  beside_package: msg('{amount} billed separately'),
};
const UNCHECKED = {
  total: msg('We could not check whether the lines add up to the total.'),
  days: msg('We could not check the number of days, because the dates of the stay could not be read.'),
};
const SHOWN_FIRST = 5;

/** The points the person puts in the letter to the hospital, and what writes it. */
export interface LetterChoice {
  ticks: Ticks;
  onTick: (id: string, ticked: boolean) => void;
  onWrite: () => void;
  writing: boolean;
}

export const TickRow: React.FC<{ label: string; about?: string; checked: boolean; disabled: boolean; onChange: (checked: boolean) => void }> = ({ label, about, checked, disabled, onChange }) => {
  const { colors } = useTheme();
  return (
    <Pressable
      onPress={() => onChange(!checked)}
      disabled={disabled}
      accessibilityRole="checkbox"
      accessibilityState={{ checked, disabled }}
      accessibilityLabel={about ? `${label}: ${about}` : label}
      style={{ flexDirection: 'row', alignItems: 'center', gap: 10, minHeight: 44 }}
    >
      <View style={{ width: 22, height: 22, borderWidth: 2, borderRadius: 4, borderColor: colors.textSecondary, alignItems: 'center', justifyContent: 'center' }}>
        {checked ? <Icon name={{ image: 'check' }} size={14} color={colors.textPrimary} /> : null}
      </View>
      <Text style={[font('sans', '700'), { flex: 1, fontSize: 14, lineHeight: 20, color: colors.textPrimary }]}>{label}</Text>
    </Pressable>
  );
};

export const LetterBar: React.FC<{ audit: BillNyayAuditResponse; letter: LetterChoice }> = ({ audit, letter }) => {
  useTranslation();
  const { colors } = useTheme();
  const count = tickedIds(audit.questions, letter.ticks).length;
  if (!audit.questions?.length) return null;
  return (
    <View style={{ gap: 6, marginVertical: 8 }}>
      <Button title={tr('Write the letter to the hospital ({count})', { count })} onPress={letter.onWrite} variant="primary" disabled={letter.writing || count === 0} />
      <Text style={[font('sans', '400'), { fontSize: 12, lineHeight: 18, color: colors.textSecondary }]}>
        {count > 0 ? tr('It asks only about the points you ticked. No AI is used to write it.') : tr('Tick at least one point to write the letter.')}
      </Text>
    </View>
  );
};

/** What is worth asking the hospital, biggest amount first, each with one plain question. */
export const AskList: React.FC<{ audit: BillNyayAuditResponse; letter: LetterChoice }> = ({ audit, letter }) => {
  useTranslation();
  const { colors } = useTheme();
  const [all, setAll] = useState(false);
  const asked = (audit.questions ?? []).filter((q) => q.suggested);
  const most = Math.max(1, ...asked.map((q) => q.amount));
  const small = [font('sans', '400'), { fontSize: 12, lineHeight: 18, color: colors.textSecondary }];
  const strong = [font('sans', '700'), { fontSize: 13, lineHeight: 19, color: colors.textPrimary }];
  return (
    <View style={{ marginBottom: 14, gap: 8 }}>
      <Text accessibilityRole="header" style={[font('sans', '700'), { fontSize: 16, lineHeight: 23, color: colors.textPrimary }]}>{tr('Worth asking the hospital')}</Text>
      <Text style={small}>
        {asked.length > 0
          ? tr('Biggest amount first. These are questions, not proof of a mistake. CGHS rates do not cap what a private hospital may charge.')
          : tr('We found nothing that stands out to ask about. You can still tick a line below to ask what it covers.')}
      </Text>
      {(all ? asked : asked.slice(0, SHOWN_FIRST)).map((q, i) => {
        const { kind, title, values, lines, document } = describePoint(q, audit, inr);
        return (
          <View key={q.id} style={{ gap: 4, paddingBottom: 6 }}>
            <TickRow label={title || tr('The total on the bill')} checked={isTicked(q, letter.ticks)} disabled={letter.writing} onChange={(on) => letter.onTick(q.id, on)} />
            <Text style={strong}>{i === 0 ? `${tr('Biggest')}: ` : ''}{tr(AMOUNTS[kind] ?? '', values)}</Text>
            <View style={{ height: 8, backgroundColor: colors.bgSurfaceElevated }}>
              <View style={{ height: 8, minWidth: 3, width: `${(q.amount / most) * 100}%`, borderTopRightRadius: 4, borderBottomRightRadius: 4, backgroundColor: colors.statusInfo }} />
            </View>
            <Text style={[font('sans', '400'), { fontSize: 13, lineHeight: 20, color: colors.textPrimary }]}>{tr(QUESTIONS[kind], values)}</Text>
            {lines.map((line, n) => (
              <Text key={line.line_id ?? n} style={small}>{line.item_name}: {inr(line.charged)}</Text>
            ))}
            {document ? <Text style={small}>{document}</Text> : null}
          </View>
        );
      })}
      {asked.length > SHOWN_FIRST ? (
        <Pressable onPress={() => setAll((v) => !v)} accessibilityRole="button" accessibilityState={{ expanded: all }} style={{ minHeight: 44, justifyContent: 'center' }}>
          <Text style={[font('sans', '600'), { fontSize: 13, lineHeight: 20, color: colors.textLink }]}>{all ? tr('Show fewer') : tr('Show all {count} points', { count: asked.length })}</Text>
        </Pressable>
      ) : null}
      {uncheckedParts(audit.bill_checks).map((part) => <Text key={part} style={small}>{tr(UNCHECKED[part])}</Text>)}
      <LetterBar audit={audit} letter={letter} />
    </View>
  );
};
