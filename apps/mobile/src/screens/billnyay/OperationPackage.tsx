import React, { useState } from 'react';
import { Pressable, Text, View } from 'react-native';
import { useTheme, font } from '../../theme';
import { packageResult, packageValues } from '../../shared/api-client';
import type { PackagePlace, PackageResult, PackageView } from '../../shared/api-client';
import { msg, tr, useTranslation } from '../../translations/tr';

const inr = (n: number) => `₹${n.toLocaleString('en-IN')}`;

export const RESULTS: Record<PackageResult, string> = {
  above: msg('This operation and the lines that price counts in come to {billed}. The CGHS rate is {reference}, which is {difference} less. Ask the hospital what its price for this operation includes.'),
  within: msg('This operation and the lines that price counts in come to {billed}. The CGHS rate is {reference}, so this is not above it.'),
  longer_stay: msg('Not compared with the CGHS rate: the stay was {stayed} days, and the rate covers up to {days}. Later days may be billed on top.'),
  count_missing: msg('Not compared with the CGHS rate yet: add below how many the operation line covers, for example one eye or both.'),
  lines_unclear: msg('Not compared with the CGHS rate: the bill may list some charges twice.'),
};
export const PLACE_LABELS: Record<PackagePlace, string> = {
  included: msg('Counted in the CGHS price'),
  may_be_included: msg('May be counted in it, such as tests for this operation'),
  separate: msg('Billed on top, also under CGHS'),
  not_covered: msg('Personal items CGHS does not pay for'),
  not_stated: msg('Not named in the CGHS document'),
};
export const NOTES = {
  title: msg('The operation and what was billed with it'),
  about: msg('The CGHS rate for an operation is one price for the whole stay. This fits only if you were admitted for this operation. It does not bind a private hospital, which may have its own package.'),
  days: msg('The rate covers a stay of up to {days} days.'),
  several: msg('There is more than one operation. We used the highest rate and 75% of each other one. CGHS may pay less.'),
  named: msg('Left out of the price by the CGHS name of this operation'),
  namedIn: msg('Included in the price by the CGHS name of this operation'),
};
/** The other explanations are the words of the CGHS document, shown as it prints them. */
const isOurs = (clause: string): boolean => clause === NOTES.named || clause === NOTES.namedIn;

const Group: React.FC<{ group: PackageView['groups'][number] }> = ({ group }) => {
  useTranslation();
  const { colors } = useTheme();
  const [open, setOpen] = useState(false);
  const text = { fontSize: 12, lineHeight: 18 };
  return (
    <View>
      <Pressable
        onPress={() => setOpen((v) => !v)}
        accessibilityRole="button"
        accessibilityState={{ expanded: open }}
        style={{ minHeight: 44, justifyContent: 'center' }}
      >
        <Text style={[font('sans', '600'), text, { color: colors.textLink }]}>{tr(PLACE_LABELS[group.place])}: {inr(group.amount)}</Text>
      </Pressable>
      {open && group.lines.map((line, n) => (
        <Text key={line.line_id ?? n} style={[font('sans', '400'), text, { color: colors.textSecondary }]}>
          {line.item_name}: {inr(line.charged)}{line.clause ? ` · ${isOurs(line.clause) ? tr(line.clause) : line.clause}` : ''}
        </Text>
      ))}
    </View>
  );
};

/** An operation, the lines the CGHS document counts in its price, and what they come to together. */
export const OperationPackage: React.FC<{ views?: PackageView[] }> = ({ views }) => {
  useTranslation();
  const { colors, radii } = useTheme();
  if (!views?.length) return null;
  const small = [font('sans', '400'), { fontSize: 12, lineHeight: 18, color: colors.textSecondary }];
  const row = [font('sans', '500'), { fontSize: 13, lineHeight: 20, color: colors.textPrimary }];
  return (
    <View style={{ marginBottom: 10, gap: 6 }}>
      <Text accessibilityRole="header" style={[font('sans', '700'), { fontSize: 14, lineHeight: 20, color: colors.textPrimary }]}>{tr(NOTES.title)}</Text>
      <Text style={small}>{tr(NOTES.about)}</Text>
      {views.map((view, i) => {
        const result = packageResult(view);
        const values = packageValues(view, inr);
        const compared = result === 'above' || result === 'within';
        return (
          <View
            key={view.document ?? i}
            style={{ borderWidth: 1, borderLeftWidth: 4, borderColor: colors.borderSubtle, borderLeftColor: colors.statusInfo, borderRadius: radii.md, padding: 10 }}
          >
            {view.operations.map((o, n) => <Text key={o.line_id ?? n} style={row}>{o.item_name}: {inr(o.charged)}</Text>)}
            <Text style={row}>{tr(RESULTS[result], values)}</Text>
            {compared ? <Text style={small}>{tr(NOTES.days, values)}{view.operations.length > 1 ? ` ${tr(NOTES.several)}` : ''}</Text> : null}
            {view.groups.map((group) => <Group key={group.place} group={group} />)}
            {view.document ? <Text style={small}>{view.document}</Text> : null}
          </View>
        );
      })}
    </View>
  );
};
