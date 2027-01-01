import React, { useState } from 'react';
import { StyleSheet, Text, TextInput, View } from 'react-native';
import { api, type ApiError } from '../../api';
import { Button, fromCase, Notice } from '../../components';
import { useClaimFacts } from '../../hooks/useClaimFacts';
import { refusalBody, type RefusalForm } from '../../services/cashlessRefusal';
import { refusalFromFacts } from '../../shared/api-client';
import { useTheme, font } from '../../theme';
import { msg, tr, useTranslation } from '../../translations/tr';
import { Choice } from '../bimanyay/RejectionQuestions';

const WHOLE: [RefusalForm['whole'], string][] = [['unknown', msg('Not sure')], ['yes', msg('Yes')], ['no', msg('No')]];

/** Carries the confirmed details of a refused request to BimaNyay, and opens it. */
export const RequestRefused: React.FC<{ caseId: string; onHandedOver: () => void }> = ({ caseId, onHandedOver }) => {
  useTranslation();
  const { colors, spacing } = useTheme();
  // A letter confirmed for this case is not typed again. What the person types here wins, also when they empty a field.
  const known = refusalFromFacts(useClaimFacts(caseId).saved);
  const [typed, setForm] = useState<Partial<RefusalForm>>({});
  const form: RefusalForm = { insurer: '', reason: '', date: '', whole: 'unknown', ...known, ...typed };
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const small = [font('sans', '400'), { fontSize: 13, lineHeight: 19, color: colors.textSecondary }];
  const strong = [font('sans', '600'), { fontSize: 14, lineHeight: 20, color: colors.textPrimary }];
  const set = (patch: Partial<RefusalForm>) => setForm((now) => ({ ...now, ...patch }));

  const open = async () => {
    const body = refusalBody(form);
    if (!body) {
      setError(tr('Write dates as year-month-day, for example 2026-11-04.'));
      return;
    }
    setBusy(true);
    setError(null);
    try {
      await api.daavisetu.requestRefused(caseId, body);
      onHandedOver();
    } catch (e) {
      setError(tr('Could not open BimaNyay with this case: {error}', { error: (e as ApiError).detail || tr('Something went wrong') }));
    } finally {
      setBusy(false);
    }
  };

  const text = (field: 'insurer' | 'date' | 'reason', label: string, more: React.ComponentProps<typeof TextInput>) => (
    <>
      <Text style={strong}>{fromCase(label, form[field] === known[field])}</Text>
      <TextInput
        style={[styles.input, { color: colors.textPrimary, borderColor: colors.borderSubtle }]}
        accessibilityLabel={label}
        placeholderTextColor={colors.textMuted}
        value={form[field]}
        onChangeText={(value) => set({ [field]: value })}
        {...more}
      />
    </>
  );

  return (
    <View style={{ gap: spacing.xs }}>
      <Text style={small}>{tr('Type only what the refusal says. Leave the rest empty; BimaNyay asks for what is missing.')}</Text>
      {text('insurer', tr('Insurance company'), { maxLength: 300 })}
      {text('date', tr('Date of the refusal'), { placeholder: tr('Year-month-day, for example 2026-11-04'), keyboardType: 'numbers-and-punctuation' })}
      {text('reason', tr('Reason they gave, in their words'), { multiline: true, maxLength: 4000 })}
      <Text style={strong}>{tr('Did they refuse the whole amount?')}</Text>
      <Choice options={WHOLE.map(([value, label]) => [value, tr(label)])} value={form.whole} onPick={(whole) => set({ whole: whole as RefusalForm['whole'] })} />
      <Button title={busy ? tr('Opening BimaNyay…') : tr('Check this refusal in BimaNyay')} disabled={busy} onPress={() => void open()} />
      <Text style={small}>{tr('The details you confirmed on the sheet go with it, so you do not type them again.')}</Text>
      {error && <Notice tone="danger">{error}</Notice>}
    </View>
  );
};

const styles = StyleSheet.create({
  input: { borderWidth: 1, borderRadius: 8, padding: 10, fontSize: 14, minHeight: 44, textAlignVertical: 'top' },
});
