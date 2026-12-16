import React, { useState } from 'react';
import { View, Text, StyleSheet, ScrollView, TextInput } from 'react-native';
import { useTheme } from '../theme';
import { ModuleHeader } from '../components/ModuleHeader';
import { useLanguage } from '../hooks/useLanguage';
import { Card, Button, Badge } from '../components';
import { api, SchemeResult, ApiError } from '../api';
import { useOfflineQueue } from '../hooks/useOfflineQueue';
import { useNetworkStatus } from '../hooks/useNetworkStatus';
import { msg, tr } from '../translations/tr';

const ANSWERS = [
  ['unknown', msg('Not sure')],
  ['yes', msg('Yes')],
  ['no', msg('No')],
] as const;
type Answer = (typeof ANSWERS)[number][0];

export const SchemeSetuScreen: React.FC = () => {
  const { colors, spacing, typography } = useTheme();
  const { t } = useLanguage();
  const { enqueueAction } = useOfflineQueue();
  const { isOnline } = useNetworkStatus();
  const m = t.modules.schemesetu;

  // Form state
  // Empty by default: pre-filled values were submitted verbatim by users who did not
  // edit them, producing determinations about a fabricated person.
  const [income, setIncome] = useState('');
  const [state, setState] = useState('');
  const [category, setCategory] = useState('General');
  const [medicalNeed, setMedicalNeed] = useState('');
  // "Not sure" is not sent: the rules then leave PM-JAY undecided instead of assuming "no".
  const [senior, setSenior] = useState<Answer>('unknown');
  const [healthWorker, setHealthWorker] = useState<Answer>('unknown');

  // Result state
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState<SchemeResult[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [offlineQueued, setOfflineQueued] = useState(false);

  const handleCheck = async () => {
    setLoading(true);
    setError(null);
    setOfflineQueued(false);

    const payload = {
      income: parseFloat(income) || 0,
      location_state: state,
      category,
      medical_need: medicalNeed,
      ...(senior === 'unknown' ? {} : { has_member_aged_70_or_above: senior === 'yes' }),
      ...(healthWorker === 'unknown' ? {} : { is_asha_or_anganwadi_family: healthWorker === 'yes' }),
    };

    try {
      const data = await api.schemesetu.checkEligibility(payload);
      setResults(data);
    } catch (err) {
      const apiErr = err as ApiError;
      const queuedId = await enqueueAction('CHECK_SCHEME', payload);
      if (queuedId) {
        setOfflineQueued(true);
        setError(
          !isOnline
            ? tr('Device is offline. Eligibility check queued; will sync automatically when reconnected.')
            : tr('{message} (Queued for offline retry)', { message: apiErr.message || tr('Failed to check eligibility.') })
        );
      } else {
        setOfflineQueued(false);
        setError(tr('Could not save this for offline retry — please try again when back online.'));
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <ScrollView
      style={[styles.container, { backgroundColor: colors.bgBase }]}
      contentContainerStyle={[styles.content, { padding: spacing.md }]}
    >
      <ModuleHeader module="schemesetu" title={m.title} badge={m.statutory} variant="success" description={m.desc} />

      {/* Input Form */}
      <Card style={{ marginBottom: spacing.md }}>
        <Text style={[styles.cardTitle, { color: colors.textPrimary, marginBottom: spacing.sm }]}>
          {m.cardTitle}
        </Text>

        <TextInput
          style={[styles.input, { color: colors.textPrimary, borderColor: colors.borderSubtle }]}
          placeholder={m.income}
          keyboardType="numeric"
          placeholderTextColor={colors.textMuted}
          value={income}
          onChangeText={setIncome}
        />
        <TextInput
          style={[styles.input, { color: colors.textPrimary, borderColor: colors.borderSubtle }]}
          placeholder={m.state}
          placeholderTextColor={colors.textMuted}
          value={state}
          onChangeText={setState}
        />
        <TextInput
          style={[styles.input, { color: colors.textPrimary, borderColor: colors.borderSubtle }]}
          placeholder={m.category}
          placeholderTextColor={colors.textMuted}
          value={category}
          onChangeText={setCategory}
        />
        <TextInput
          style={[styles.input, { color: colors.textPrimary, borderColor: colors.borderSubtle }]}
          placeholder={m.medicalNeed}
          placeholderTextColor={colors.textMuted}
          value={medicalNeed}
          onChangeText={setMedicalNeed}
        />

        {(
          [
            [tr('Is anyone in your family aged 70 or above?'), senior, setSenior],
            [tr('Is anyone in your family an ASHA, Anganwadi worker or helper?'), healthWorker, setHealthWorker],
          ] as const
        ).map(([question, value, setValue]) => (
          <View key={question} style={{ marginBottom: spacing.sm }}>
            <Text style={{ color: colors.textSecondary, fontSize: typography.sizes.sm, marginBottom: spacing.xs }}>{question}</Text>
            <View style={[styles.row, { flexWrap: 'wrap' }]}>
              {ANSWERS.map(([option, label]) => (
                <Button
                  key={option}
                  title={tr(label)}
                  onPress={() => setValue(option)}
                  variant={value === option ? 'primary' : 'secondary'}
                  size="sm"
                  style={{ marginRight: spacing.xs }}
                />
              ))}
            </View>
          </View>
        ))}

        {error && <Text style={{ color: colors.statusDanger, fontSize: 13, marginBottom: 8 }}>{error}</Text>}

        <Button
          title={loading ? m.checking : m.checkBtn}
          onPress={handleCheck}
          variant="primary"
          disabled={loading}
        />
      </Card>

      {/* Results */}
      {results && results.map((scheme, idx) => {
        const isEligible = scheme.estimated_eligibility === 'eligible';
        // 'ambiguous' means the engine could not decide — never render it as "Not Eligible".
        const isAmbiguous = scheme.estimated_eligibility === 'ambiguous';
        return (
          <Card key={idx} style={{ marginBottom: spacing.sm }}>
            <View style={[styles.row, { marginBottom: spacing.xs }]}>
              <Text style={{ color: isEligible ? colors.statusSuccess : colors.textSecondary, fontWeight: '700', fontSize: typography.sizes.md, flex: 1 }}>
                {scheme.scheme_name}
              </Text>
              <Badge
                label={isEligible ? m.provisionallyEligible : isAmbiguous ? m.needsVerification : m.notEligible}
                variant={isEligible ? 'success' : isAmbiguous ? 'warning' : 'danger'}
              />
            </View>

            <Text style={{ color: colors.textSecondary, fontSize: 13, lineHeight: 20, marginBottom: spacing.xs }}>
              {scheme.reason}
            </Text>

            {(isEligible || isAmbiguous) && scheme.claim_guide_steps.length > 0 && (
              <View style={{ marginTop: spacing.xs }}>
                <Text style={{ color: colors.textPrimary, fontWeight: '600', fontSize: 13, marginBottom: 4 }}>
                  {isEligible ? m.howToClaim : m.howToVerify}
                </Text>
                {scheme.claim_guide_steps.map((step, sIdx) => (
                  <Text key={sIdx} style={{ color: colors.textSecondary, fontSize: 12, lineHeight: 18, paddingLeft: 8 }}>
                    {sIdx + 1}. {step}
                  </Text>
                ))}
              </View>
            )}

            {scheme.is_provisional && (
              <View style={{ marginTop: spacing.sm, paddingTop: spacing.xs, borderTopWidth: 1, borderColor: colors.borderSubtle }}>
                <Text style={{ color: colors.statusWarning, fontSize: 11, lineHeight: 16 }}>
                  {m.provisionalNotice}
                </Text>
                {scheme.criteria_not_evaluated.length > 0 && (
                  <Text style={{ color: colors.textSecondary, fontSize: 11, lineHeight: 16, marginTop: 4 }}>
                    <Text style={{ fontWeight: '600' }}>{m.criteriaNotEvaluated}: </Text>
                    {scheme.criteria_not_evaluated.join(', ')}
                  </Text>
                )}
                {scheme.criteria_evaluated.length > 0 && (
                  <Text style={{ color: colors.textSecondary, fontSize: 11, lineHeight: 16, marginTop: 2 }}>
                    <Text style={{ fontWeight: '600' }}>{m.criteriaEvaluated}: </Text>
                    {scheme.criteria_evaluated.join(', ')}
                  </Text>
                )}
                {scheme.non_determinative_factors.length > 0 && (
                  <Text style={{ color: colors.textSecondary, fontSize: 11, lineHeight: 16, marginTop: 2 }}>
                    <Text style={{ fontWeight: '600' }}>{m.nonDeterminative}: </Text>
                    {scheme.non_determinative_factors.join(', ')}
                  </Text>
                )}
                {scheme.sources.length > 0 && (
                  <Text style={{ color: colors.textSecondary, fontSize: 11, lineHeight: 16, marginTop: 4 }}>
                    <Text style={{ fontWeight: '600' }}>{m.officialSources}: </Text>
                    {scheme.sources.map((source) => `${source.document} — ${source.publisher}${source.date ? ` (${source.date})` : ''} ${source.url}`).join('; ')}
                  </Text>
                )}
              </View>
            )}
          </Card>
        );
      })}

      {results && results.length === 0 && (
        <Text style={{ color: colors.textSecondary, textAlign: 'center', marginTop: spacing.md }}>
          {m.noMatches}
        </Text>
      )}
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: { flex: 1 },
  content: { paddingBottom: 40 },
  header: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 },
  title: { fontWeight: '700', flex: 1 },
  desc: { lineHeight: 22 },
  cardTitle: { fontWeight: '600', fontSize: 16 },
  input: { borderWidth: 1, borderRadius: 8, padding: 10, fontSize: 14, marginBottom: 8 },
  row: { flexDirection: 'row', alignItems: 'center' },
});
