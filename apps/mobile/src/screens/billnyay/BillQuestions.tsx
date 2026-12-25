import React from 'react';
import { Text, View } from 'react-native';
import { useTheme, font } from '../../theme';
import { findingValues, uncheckedParts, BillChecks } from '../../shared/api-client';
import { msg, tr, useTranslation } from '../../translations/tr';

const inr = (n: number) => `₹${n.toLocaleString('en-IN')}`;

const QUESTIONS: Record<string, string> = {
  repeated_line: msg('“{item}” is on the bill {count} times at {each} each, {total} in all. Ask if each one was done, and on which date.'),
  total_differs: msg('The lines add up to {total}, but the bill says {stated}, a difference of {difference}. First check that we read every line, then ask what the difference is for.'),
  more_days_than_stay: msg('{billed} days are billed, but {admission} to {discharge} is at most {possible} days. Ask which days these are.'),
  beside_package: msg('“{package}” is billed as a package, and these lines are billed as well. The CGHS list counts such items as part of a package. It does not bind other hospitals, so ask what this package includes.'),
};
const UNCHECKED = {
  total: msg('We could not check whether the lines add up to the total.'),
  days: msg('We could not check the number of days, because the dates of the stay could not be read.'),
};

/** Questions that need no rate list: a repeated line, the total, the days, care billed beside a package. */
export const BillQuestions: React.FC<{ checks?: BillChecks }> = ({ checks }) => {
  useTranslation();
  const { colors, radii } = useTheme();
  if (!checks) return null;
  const findings = checks.findings ?? [];
  const unchecked = uncheckedParts(checks);
  const small = [font('sans', '400'), { fontSize: 12, lineHeight: 18, color: colors.textSecondary }];
  return (
    <View style={{ marginBottom: 10, gap: 6 }}>
      <Text accessibilityRole="header" style={[font('sans', '700'), { fontSize: 14, lineHeight: 20, color: colors.textPrimary }]}>
        {tr('Questions to ask the hospital')}
      </Text>
      {findings.length > 0 ? (
        <Text style={small}>{tr('These are questions, not proof of a mistake. No prices are compared here.')}</Text>
      ) : unchecked.length === 0 ? (
        <Text style={small}>{tr('We looked for repeated lines, a wrong total and extra days, and found nothing to ask about.')}</Text>
      ) : null}
      {findings.map((finding, i) => (
        <View
          key={i}
          style={{ borderWidth: 1, borderLeftWidth: 4, borderColor: colors.borderSubtle, borderLeftColor: colors.statusInfo, borderRadius: radii.md, padding: 10 }}
        >
          <Text style={[font('sans', '500'), { fontSize: 13, lineHeight: 20, color: colors.textPrimary }]}>{tr(QUESTIONS[finding.kind], findingValues(finding, inr))}</Text>
          {finding.kind !== 'repeated_line' && finding.lines?.map((line, n) => (
            <Text key={line.line_id ?? n} style={small}>{line.item_name}: {inr(line.charged)}</Text>
          ))}
          {finding.document ? <Text style={small}>{finding.document}</Text> : null}
        </View>
      ))}
      {unchecked.map((part) => <Text key={part} style={small}>{tr(UNCHECKED[part])}</Text>)}
    </View>
  );
};
