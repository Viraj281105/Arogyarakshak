import React, { useRef, useState } from 'react';
import { View, Text, TextInput, StyleSheet } from 'react-native';
import { useTheme } from '../../theme';
import { Card, Button } from '../../components';
import { tr } from '../../translations/tr';
import { useLanguage } from '../../hooks/useLanguage';
import { api, ApiError } from '../../api';
import type { DeductionResult } from '../../api/types';
import { MAX_BILL_LINES, caseBillText, outcomeText, parseAmount, readBill } from '../../services/deductions';

const money = (n: number) => `₹${n.toLocaleString('en-IN', { maximumFractionDigits: 2 })}`;

interface Props {
  caseId: string | null;
  /** The refused amount already typed into the form, offered as the amount deducted. Always editable. */
  deniedAmount: string;
}

/**
 * Part payment: which lines of the person's own bill add up to what the insurer did not pay (the web app has the
 * same panel). It shows arithmetic and asks the person to get the insurer's list; it never says the insurer was
 * wrong.
 */
export const DeductionMatch: React.FC<Props> = ({ caseId, deniedAmount }) => {
  const { colors, spacing, typography } = useTheme();
  useLanguage();
  const [typed, setTyped] = useState<string | null>(null);
  const [bill, setBill] = useState('');
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState('');
  const [answer, setAnswer] = useState<{ amountText: string; data: DeductionResult } | null>(null);
  // An answer to a question the person has since changed is dropped.
  const asked = useRef(0);

  // Until the person types here, the field follows the form's refused amount.
  const amountText = typed ?? deniedAmount;
  const amount = parseAmount(amountText);
  const badAmount = amountText.trim() !== '' && amount === null;
  const { lines, unread, total, tooMany } = readBill(bill);
  const ready = amount !== null && amount > 0 && lines.length > 0 && !tooMany && !busy;
  // The form's refused amount can change under this panel: never show lines found for another amount.
  const result = answer && answer.amountText === amountText ? answer.data : null;

  const changed = () => {
    asked.current += 1;
    setAnswer(null);
    setProblem('');
    setBusy(false);
  };

  const loadCaseBill = async () => {
    if (!caseId) return;
    changed();
    const mine = asked.current;
    setBusy(true);
    try {
      const text = await caseBillText(caseId);
      if (mine !== asked.current) return;
      if (text === null) setProblem(tr('No bill lines were found in your case. Add your itemised bill to the case, or type the lines below.'));
      else setBill(text);
    } catch {
      if (mine === asked.current) setProblem(tr('Could not get the bill lines from your case. You can type them below instead.'));
    } finally {
      if (mine === asked.current) setBusy(false);
    }
  };

  const match = async () => {
    if (!ready || amount === null) return;
    changed();
    const mine = asked.current;
    setBusy(true);
    try {
      const data = await api.bimanyay.matchDeduction({ deducted_amount: amount, lines });
      if (mine === asked.current) setAnswer({ amountText, data });
    } catch (e) {
      if (mine !== asked.current) return;
      setProblem(
        (e as ApiError).statusCode === 401
          ? tr('Please sign in again to check your bill.')
          : tr('Could not check your bill. Please try again.'),
      );
    } finally {
      if (mine === asked.current) setBusy(false);
    }
  };

  const outcome = result ? outcomeText(result) : null;
  const flagged = result?.possible_consumable_lines ?? [];

  const label = [styles.label, { fontSize: typography.sizes.sm, fontWeight: typography.weights.semibold, color: colors.textPrimary }];
  const fine = [{ fontSize: typography.sizes.sm, color: colors.textMuted, marginTop: spacing.xs }];
  const item = [{ fontSize: typography.sizes.sm, color: colors.textPrimary, marginTop: spacing.xs }];
  const input = [styles.input, { color: colors.textPrimary, borderColor: colors.borderSubtle }];
  const lineItem = (index: number, description: string | undefined) => (
    <Text key={index} style={item}>{`• ${description}: ${money(lines[index]?.amount ?? 0)}`}</Text>
  );

  return (
    <Card style={{ marginBottom: spacing.md }}>
      <Text style={{ fontSize: typography.sizes.lg, fontWeight: typography.weights.semibold, color: colors.textPrimary }} accessibilityRole="header">
        {tr('Paid only part of your bill?')}
      </Text>
      <Text style={[fine, { marginBottom: spacing.sm }]}>
        {tr('Enter what the insurer did not pay and your itemised bill. We show which lines add up to that amount, so you know what to ask about.')}
      </Text>

      <Text style={label}>{tr('Amount the insurer did not pay (₹)')}</Text>
      <TextInput
        style={[input, badAmount && { borderColor: colors.statusDanger }]}
        value={amountText}
        onChangeText={(v) => {
          setTyped(v);
          changed();
        }}
        keyboardType="decimal-pad"
        accessibilityLabel={tr('Amount the insurer did not pay (₹)')}
      />
      {badAmount && (
        <Text style={[fine, { color: colors.statusDanger, marginBottom: spacing.sm }]} accessibilityLiveRegion="polite">
          {tr('Write the amount as a number, for example 1500.')}
        </Text>
      )}

      <Text style={label}>{tr('Your bill, one item a line, with the amount at the end')}</Text>
      <TextInput
        style={[input, styles.bill]}
        value={bill}
        onChangeText={(v) => {
          setBill(v);
          changed();
        }}
        multiline
        autoCorrect={false}
        placeholder={tr('Room rent 3 days 9000')}
        placeholderTextColor={colors.textMuted}
        accessibilityLabel={tr('Your bill, one item a line, with the amount at the end')}
      />
      <View accessibilityLiveRegion="polite" style={{ marginBottom: spacing.sm }}>
        {lines.length > 0 && <Text style={fine}>{tr('Read {count} lines, total {total}.', { count: lines.length, total: money(total) })}</Text>}
        {unread.length > 0 && <Text style={fine}>{tr('Not read (no amount or no name): line {lines}.', { lines: unread.join(', ') })}</Text>}
        {tooMany && <Text style={fine}>{tr('At most {max} lines can be checked.', { max: MAX_BILL_LINES })}</Text>}
      </View>

      <Button title={tr('Find the lines')} variant="secondary" onPress={() => void match()} disabled={!ready} />
      {caseId && (
        <Button title={tr('Use the bill in my case')} variant="ghost" onPress={() => void loadCaseBill()} disabled={busy} style={{ marginTop: spacing.sm }} />
      )}

      <View accessibilityLiveRegion="polite">
        {busy && <Text style={fine}>{tr('Checking your bill…')}</Text>}
        {problem !== '' && (
          <Text style={[fine, { color: colors.statusWarning }]} accessibilityRole="alert">
            {problem}
          </Text>
        )}
        {result && outcome && (
          <View style={{ marginTop: spacing.sm }}>
            <Text style={{ fontSize: typography.sizes.md, color: colors.textPrimary }}>{tr(outcome.key, outcome.vars)}</Text>
            {(result.matches ?? []).map((m) => (
              <View key={m.line_indexes.join('-')} style={{ marginTop: spacing.sm }}>
                {m.line_indexes.map((index, i) => lineItem(index, m.descriptions[i]))}
              </View>
            ))}
            {result.searched_sets_up_to < 4 && <Text style={fine}>{tr('This bill has many lines, so only single lines and pairs were checked.')}</Text>}
            {flagged.length > 0 && (
              <View style={{ marginTop: spacing.sm }}>
                <Text style={fine}>{tr('Lines often not paid as consumables, {total} in all:', { total: money(result.possible_consumable_total ?? 0) })}</Text>
                {flagged.map((index) => lineItem(index, lines[index]?.description))}
                <Text style={fine}>
                  {tr("This marking uses a short word list of this project, not the insurer's or IRDAI's list. Check your own policy's list of items it does not pay for.")}
                </Text>
              </View>
            )}
            <Text style={[fine, { marginTop: spacing.sm }]}>
              {tr('This is arithmetic on the amounts you entered, not a finding about the insurer. Ask the insurer, in writing, for the lines it deducted and the policy clause for each.')}
            </Text>
          </View>
        )}
      </View>
    </Card>
  );
};

const styles = StyleSheet.create({
  label: { marginBottom: 4 },
  input: { borderWidth: 1, borderRadius: 8, padding: 10, marginBottom: 8, minHeight: 44 },
  bill: { minHeight: 160, textAlignVertical: 'top' },
});
