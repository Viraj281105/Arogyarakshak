import React, { useState } from 'react';
import { CardTitle, Notice } from '../components/Notice';
import { humanizeEnum } from '../services/labels';
import { View, Text, StyleSheet, ScrollView, TextInput, Alert } from 'react-native';
import { useNavigation, useRoute, RouteProp } from '@react-navigation/native';
import { NativeStackNavigationProp } from '@react-navigation/native-stack';
import { RootStackParamList, BottomTabParamList } from '../navigation/types';
import { useTheme } from '../theme';
import { ModuleHeader } from '../components/ModuleHeader';
import { useLanguage } from '../hooks/useLanguage';
import { Card, Button, Badge, ResolutionReviewCard, ReadinessCard, ProcessingStatusCard } from '../components';
import { api, DaaviSetuClaimResponse, ApiError } from '../api';
import { downloadCaseFile } from '../api/download';
import { useOfflineQueue } from '../hooks/useOfflineQueue';
import { useNetworkStatus } from '../hooks/useNetworkStatus';
import { useCaseProcessing } from '../hooks/useCaseProcessing';
import { useActiveCaseId } from '../hooks/useActiveCase';
import { clearActiveCase, resolveCaseId } from '../services/activeCase';
import { tr } from '../translations/tr';
import { useClaimFacts } from '../hooks/useClaimFacts';
import { factValue, type ClaimFactInput } from '../shared/api-client';

type NavigationProp = NativeStackNavigationProp<RootStackParamList>;
type DaaviSetuRouteProp = RouteProp<BottomTabParamList, 'DaaviSetu'>;

export const DaaviSetuScreen: React.FC = () => {
  const navigation = useNavigation<NavigationProp>();
  const route = useRoute<DaaviSetuRouteProp>();
  const { colors, spacing, typography } = useTheme();
  const { t } = useLanguage();
  const { enqueueAction } = useOfflineQueue();
  const { isOnline } = useNetworkStatus();
  const m = t.modules.daavisetu;

  // Form state
  // Empty by default: pre-filled values were submitted verbatim by users who did not
  // edit them, producing determinations about a fabricated person.
  const [patientName, setPatientName] = useState('');
  const [policyId, setPolicyId] = useState('');
  const [hospitalName, setHospitalName] = useState('');
  const [treatmentPlan, setTreatmentPlan] = useState('');

  // Case & Result state
  // The scan that brought the patient here, else the case scanned in another tab (a
  // bill scanned in BillNyay reaches pre-auth readiness without a second scan).
  const activeCaseId = useActiveCaseId();
  const [deletedCaseId, setDeletedCaseId] = useState<string | null>(null);
  const resolvedCaseId = resolveCaseId(route.params?.caseId, activeCaseId);
  const caseId = resolvedCaseId && resolvedCaseId !== deletedCaseId ? resolvedCaseId : null;
  // The scan hands over a case whose OCR/extraction is still running server-side;
  // case-derived cards wait for it instead of reading a half-built case.
  const proc = useCaseProcessing(caseId);
  const processing = !proc.ready;
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<DaaviSetuClaimResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [offlineQueued, setOfflineQueued] = useState(false);

  // What the person confirmed for this case before (ADR-041); the patient's name is never among it.
  const { saveState, keep } = useClaimFacts(caseId, (facts, replace) => {
    setPolicyId((typed) => (replace || !typed ? factValue(facts, 'policy_number') ?? '' : typed));
    setHospitalName((typed) => (replace || !typed ? factValue(facts, 'hospital_name') ?? '' : typed));
    if (replace) {
      setPatientName('');
      setTreatmentPlan('');
      setResult(null);
    }
  });

  const handleGenerate = async () => {
    const typed: ClaimFactInput[] = [
      { key: 'policy_number', value: policyId.trim(), source: 'typed' },
      { key: 'hospital_name', value: hospitalName.trim(), source: 'typed' },
    ];
    void keep(typed.filter((f) => f.value));
    setLoading(true);
    setError(null);
    setOfflineQueued(false);

    let activeCaseId: string | null = caseId;
    const claimData = {
      policy_number: policyId,
      patient_name: patientName,
      hospital_name: hospitalName,
      treatment_plan: treatmentPlan,
    };

    try {
      if (!activeCaseId) {
        // A case is only ever created from the scan flow, where consent is captured.
        // Creating one here would grant consent the patient never gave.
        throw new Error(t.scanner.scanFirst);
      }

      // Generate pre-auth package with comprehensive form details
      const claimRes = await api.daavisetu.submitClaim(activeCaseId, claimData);
      setResult(claimRes);
    } catch (err) {
      const apiErr = err as ApiError;
      let queuedId: string | null = null;
      if (activeCaseId) {
        queuedId = await enqueueAction('SUBMIT_PREAUTH', {
          caseId: activeCaseId,
          claimData,
        });
        setOfflineQueued(!!queuedId);
      }
      if (activeCaseId && !queuedId) {
        setError(tr('Could not save this for offline retry — please try again when back online.'));
      } else {
        setError(
          !isOnline
            ? tr('Device is offline. Pre-authorization request queued; will sync automatically when reconnected.')
            : `${apiErr.message || tr('Failed to generate pre-auth package.')}${queuedId ? tr(' (Queued for offline retry)') : ''}`
        );
      }
    } finally {
      setLoading(false);
    }
  };

  const download = async (path: string, filename: string) => {
    if (!caseId) return;
    try {
      await downloadCaseFile(`/api/v1/daavisetu/cases/${encodeURIComponent(caseId)}${path}`, filename);
    } catch (e) {
      setError(e instanceof Error ? e.message : tr('The file could not be downloaded.'));
    }
  };

  const handleDownloadPdf = () => download('/claim/pdf', 'preauthorisation.pdf');

  // The full claim package ZIP (#81): pre-auth PDF + redacted case-summary excerpt + a
  // manifest disclosing what is and is not included.
  const handleDownloadPackage = () => download('/claim/package', 'claim-package.zip');

  // SEC-03: same pattern as BillNyayScreen's handleDeleteCase — the server also
  // purges a case automatically once its retention deadline passes, but this lets
  // the patient ask for real erasure (DELETE /cases/{id}, P1-10) right now.
  const handleDeleteCase = () => {
    if (!caseId) return;
    Alert.alert(
      t.common.deleteCaseConfirmTitle,
      t.common.deleteCaseConfirmBody,
      [
        { text: t.common.cancel, style: 'cancel' },
        {
          text: t.common.delete,
          style: 'destructive',
          onPress: async () => {
            try {
              await api.kadi.deleteCase(caseId);
              setDeletedCaseId(caseId);
              clearActiveCase(caseId);
              setResult(null);
              setError(null);
            } catch (err) {
              const apiErr = err as ApiError;
              setError(apiErr.message || tr('Failed to delete this case.'));
            }
          },
        },
      ]
    );
  };

  return (
    <ScrollView
      style={[styles.container, { backgroundColor: colors.bgBase }]}
      contentContainerStyle={[styles.content, { padding: spacing.md }]}
    >
      <ModuleHeader module="daavisetu" title={m.title} badge={m.statutory} variant="brand" description={m.desc} />

      <ProcessingStatusCard proc={proc} />

      {/* Input Form */}
      <Card style={{ marginBottom: spacing.md }}>
        <Text style={[styles.cardTitle, { color: colors.textPrimary, marginBottom: spacing.sm }]}>
          {m.cardTitle}
        </Text>

        <TextInput
          style={[styles.input, { color: colors.textPrimary, borderColor: colors.borderSubtle }]}
          placeholder={m.patientName}
          placeholderTextColor={colors.textMuted}
          value={patientName}
          onChangeText={setPatientName}
        />
        <TextInput
          style={[styles.input, { color: colors.textPrimary, borderColor: colors.borderSubtle }]}
          placeholder={m.policyId}
          placeholderTextColor={colors.textMuted}
          value={policyId}
          onChangeText={setPolicyId}
        />
        <TextInput
          style={[styles.input, { color: colors.textPrimary, borderColor: colors.borderSubtle }]}
          placeholder={m.hospitalName}
          placeholderTextColor={colors.textMuted}
          value={hospitalName}
          onChangeText={setHospitalName}
        />
        <TextInput
          style={[styles.input, { color: colors.textPrimary, borderColor: colors.borderSubtle }]}
          placeholder={m.treatmentPlan}
          placeholderTextColor={colors.textMuted}
          value={treatmentPlan}
          onChangeText={setTreatmentPlan}
        />

        {saveState && (
          <Text style={{ color: colors.textSecondary, fontSize: typography.sizes.sm, marginTop: spacing.xs }} accessibilityLiveRegion="polite">
            {saveState === 'saved'
              ? tr('These details are saved with your case.')
              : tr('These details could not be saved with your case. You may have to type them again next time.')}
          </Text>
        )}
        {error && <Text style={{ color: colors.statusDanger, fontSize: 13, marginBottom: 8 }}>{error}</Text>}

        <View style={{ gap: spacing.xs, marginTop: spacing.xs }}>
          <Button
            title={loading ? m.generating : m.generateBtn}
            onPress={handleGenerate}
            variant="primary"
            disabled={loading}
          />

          <Button
            title={tr('Scan Admission / Policy Slip')}
            onPress={() => navigation.navigate('CameraScan', { documentType: 'general', returnTo: 'DaaviSetu' })}
            variant="outline"
          />
        </View>
      </Card>

      {/* Result */}
      {result && (
        <Card>
          <View style={[styles.row, { marginBottom: spacing.sm }]}>
            <CardTitle>{m.generatedTitle}</CardTitle>
            <Badge label={result.claim_id} variant="info" />
          </View>

          <View style={styles.fieldRow}>
            <Text style={[styles.fieldLabel, { color: colors.textSecondary }]}>{m.patient}</Text>
            <Text style={[styles.fieldValue, { color: colors.textPrimary }]}>{result.form_data.patient_name}</Text>
          </View>
          <View style={styles.fieldRow}>
            <Text style={[styles.fieldLabel, { color: colors.textSecondary }]}>{m.policy}</Text>
            <Text style={[styles.fieldValue, { color: colors.textPrimary }]}>{result.form_data.policy_number}</Text>
          </View>
          <View style={styles.fieldRow}>
            <Text style={[styles.fieldLabel, { color: colors.textSecondary }]}>{m.hospital}</Text>
            <Text style={[styles.fieldValue, { color: colors.textPrimary }]}>{result.form_data.hospital_name}</Text>
          </View>
          <View style={styles.fieldRow}>
            <Text style={[styles.fieldLabel, { color: colors.textSecondary }]}>{m.diagnosis}</Text>
            <Text style={[styles.fieldValue, { color: colors.textPrimary }]}>{result.form_data.diagnosis}</Text>
          </View>
          <View style={styles.fieldRow}>
            <Text style={[styles.fieldLabel, { color: colors.textSecondary }]}>{m.treatment}</Text>
            <Text style={[styles.fieldValue, { color: colors.textPrimary }]}>{result.form_data.treatment_plan}</Text>
          </View>
          <View style={styles.fieldRow}>
            <Text style={[styles.fieldLabel, { color: colors.textSecondary }]}>{m.cost}</Text>
            <Text style={[styles.fieldValue, { color: colors.textPrimary }]}>₹{result.form_data.estimated_cost.toLocaleString('en-IN')}</Text>
          </View>

          <View style={[styles.statusBar, { borderColor: colors.statusSuccess }]}>
            <Text style={{ color: colors.statusSuccess, fontSize: 13 }}>
              {m.status} {result.status === 'ready_for_review' ? m.readyForReview : humanizeEnum(result.status)}
            </Text>
          </View>

          {caseId && (
            <View style={{ marginTop: spacing.sm, gap: spacing.xs }}>
              <Button
                title={m.downloadPdf}
                onPress={handleDownloadPdf}
                variant="outline"
              />
              <Button
                title={m.downloadPackage}
                onPress={handleDownloadPackage}
                variant="outline"
              />
            </View>
          )}
        </Card>
      )}

      {caseId && (
        <View style={{ alignItems: 'flex-end', marginBottom: spacing.md }}>
          <Button
            title={t.common.deleteCaseBtn}
            onPress={handleDeleteCase}
            variant="outline"
            size="sm"
          />
        </View>
      )}

      <ResolutionReviewCard caseId={proc.ready ? caseId : null} refreshToken={proc.ready} />
      <ReadinessCard caseId={caseId} processing={processing} />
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
  fieldRow: { flexDirection: 'row', paddingVertical: 4 },
  fieldLabel: { fontSize: 13, width: 80 },
  fieldValue: { fontSize: 13, fontWeight: '600', flex: 1 },
  statusBar: { borderLeftWidth: 3, paddingLeft: 10, paddingVertical: 8, marginTop: 12 },
});
