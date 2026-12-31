import React, { useEffect, useRef, useState } from 'react';
import { CardTitle, Notice } from '../components/Notice';
import { humanizeEnum } from '../services/labels';
import { AccessibilityInfo, View, Text, StyleSheet, ScrollView, Alert } from 'react-native';
import { useNavigation, useRoute, RouteProp, type CompositeNavigationProp } from '@react-navigation/native';
import type { BottomTabNavigationProp } from '@react-navigation/bottom-tabs';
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
import { useCashlessSheet } from '../hooks/useCashlessSheet';
import { clearActiveCase, resolveCaseId } from '../services/activeCase';
import { saveClaimFacts } from '../services/claimFacts';
import { CASHLESS_SHEET, mayWait, sheetsOf, type QueuedAction } from '../services/offlineQueue';
import { FAILED_BECAUSE, SHEET_FIELDS, claimBody, enteredFrom, fieldState, refusedFields, sheetCounts, type RefusedFields, type SheetField } from '../services/sheetFields';
import { tr } from '../translations/tr';
import type { ClaimFactInput } from '../shared/api-client';
import { AfterRequest } from './daavisetu/AfterRequest';
import { PolicyLimits } from './daavisetu/PolicyLimits';
import { SheetBox } from './daavisetu/SheetBox';
import { WaitingSheets } from './daavisetu/WaitingSheets';

type NavigationProp = CompositeNavigationProp<BottomTabNavigationProp<BottomTabParamList, 'DaaviSetu'>, NativeStackNavigationProp<RootStackParamList>>;
type DaaviSetuRouteProp = RouteProp<BottomTabParamList, 'DaaviSetu'>;

export const DaaviSetuScreen: React.FC = () => {
  const navigation = useNavigation<NavigationProp>();
  const route = useRoute<DaaviSetuRouteProp>();
  const { colors, spacing, typography } = useTheme();
  const { t } = useLanguage();
  const { isOnline } = useNetworkStatus();
  const m = t.modules.daavisetu;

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
  const sheet = useCashlessSheet(caseId, proc.ready);
  const { entered, left, proposalsFor } = sheet;
  const [loading, setLoading] = useState(false);
  // With its case, so a sheet of the case before is never shown for this one.
  const [made, setMade] = useState<{ caseId: string; response: DaaviSetuClaimResponse } | null>(null);
  const result = made && made.caseId === caseId ? made.response : null;
  const [error, setError] = useState<string | null>(null);
  const [refused, setRefused] = useState<RefusedFields | null>(null);
  const [saveFailed, setSaveFailed] = useState(false);

  const showMade = (forCase: string, response: DaaviSetuClaimResponse) => {
    setMade({ caseId: forCase, response });
    setError(null);
    AccessibilityInfo.announceForAccessibility(m.generatedTitle);
  };
  // A sheet that waited for the connection was made while this screen is open.
  const { queue, enqueueAction, dequeueAction, dropSheets } = useOfflineQueue((action, response) => {
    if (action.type === CASHLESS_SHEET && action.payload?.caseId === caseId && response) showMade(action.payload.caseId, response as DaaviSetuClaimResponse);
  });

  // The case open now, for answers that arrive after the person opened another one.
  const openCase = useRef(caseId);
  useEffect(() => {
    openCase.current = caseId;
    setError(null);
    setRefused(null);
    setSaveFailed(false);
  }, [caseId]);

  const counts = sheetCounts(entered, left, proposalsFor);
  const allDone = counts.waiting + counts.missing === 0;
  const label: Record<SheetField, string> = {
    patient_name: m.patientName,
    policy_number: m.policyId,
    hospital_name: m.hospitalName,
    treatment_plan: m.treatmentPlan,
    diagnosis: tr('Diagnosis'),
    estimated_cost: tr('Estimated cost (₹)'),
  };
  const names = (fields: SheetField[]) => fields.map((f) => label[f]).join(', ');

  const keep = async (facts: ClaimFactInput[]) => {
    if (!caseId || facts.length === 0) return;
    const failed = await saveClaimFacts(caseId, facts).then(() => false, () => true);
    if (openCase.current === caseId) setSaveFailed(failed);
  };

  const handleGenerate = async () => {
    if (!caseId) {
      // A case is only ever created from the scan flow, where consent is captured.
      // Creating one here would grant consent the patient never gave.
      setError(t.scanner.scanFirst);
      return;
    }
    const typed: ClaimFactInput[] = [
      { key: 'policy_number', value: entered.policy_number.trim(), source: 'typed' },
      { key: 'hospital_name', value: entered.hospital_name.trim(), source: 'typed' },
      { key: 'diagnosis', value: entered.diagnosis.trim(), source: 'typed' },
    ];
    void keep(typed.filter((f) => f.value));
    setLoading(true);
    setError(null);
    setRefused(null);
    const claimData = claimBody(entered, left);

    try {
      // This sheet takes the place of one that still waits, whose older values must not be sent after it.
      await dropSheets(caseId);
      const response = await api.daavisetu.submitClaim(caseId, claimData);
      showMade(caseId, response);
    } catch (err) {
      const apiErr = err as ApiError;
      if (!mayWait(apiErr.statusCode)) {
        // The server will not take this sheet as it is: say which boxes, and never queue it.
        if (openCase.current !== caseId) return;
        const fields = refusedFields(apiErr);
        setRefused(fields);
        setError(fields ? null : apiErr.detail || tr('Failed to generate pre-auth package.'));
        sheet.reload();
        return;
      }
      const queuedId = await enqueueAction('SUBMIT_PREAUTH', { caseId, claimData });
      if (openCase.current !== caseId) return;
      if (!queuedId) {
        setError(tr('Could not save this for offline retry — please try again when back online.'));
      } else {
        setError(
          !isOnline || !apiErr.statusCode
            ? tr('Device is offline. Pre-authorization request queued; will sync automatically when reconnected.')
            : `${apiErr.message || tr('Failed to generate pre-auth package.')}${tr(' (Queued for offline retry)')}`
        );
      }
    } finally {
      setLoading(false);
    }
  };

  /** The values of a sheet that waited go back into the empty boxes, where the person can check them. */
  const putBack = (waited: QueuedAction) => {
    sheet.putBack(enteredFrom(waited.payload?.claimData));
    void dequeueAction(waited.id);
  };

  /** BimaNyay reads the details from the case, so it is told that they are new. */
  const openBimaNyay = () => {
    if (caseId) navigation.navigate('BimaNyay', { caseId, handedOver: Date.now() });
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
              sheet.clear();
              void dropSheets(caseId);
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

      <WaitingSheets sheets={sheetsOf(queue)} caseId={caseId} onUse={putBack} onRemove={(waited) => void dequeueAction(waited.id)} />

      {/* Input Form */}
      <Card style={{ marginBottom: spacing.md }}>
        <CardTitle>{m.cardTitle}</CardTitle>
        <Text style={{ color: colors.textSecondary, fontSize: typography.sizes.sm, lineHeight: 20, marginBottom: spacing.md }}>
          {tr('Type each value, or say yes to what we found in your case. Nothing goes on the form without your yes. The hospital can fill in the diagnosis, the treatment and the cost.')}
        </Text>

        {SHEET_FIELDS.map((field) => (
          <SheetBox
            key={field}
            field={field}
            label={label[field]}
            value={entered[field]}
            state={fieldState(field, entered, left, proposalsFor(field))}
            proposals={proposalsFor(field)}
            onChange={(value) => sheet.enter(field, value)}
            onLeave={(on) => sheet.leave(field, on)}
          />
        ))}

        <Text style={{ color: colors.textSecondary, fontSize: typography.sizes.sm, marginBottom: spacing.xs }} accessibilityLiveRegion="polite">
          {tr('{filled} filled · {waiting} waiting for your yes · {missing} missing · {hospital} left for the hospital', {
            filled: counts.filled, waiting: counts.waiting, missing: counts.missing, hospital: counts.left_for_hospital,
          })}
        </Text>
        {sheet.failed && <Notice>{tr('Could not load what your case already says. You can type every value.')}</Notice>}
        {saveFailed && <Notice>{tr('These details could not be saved with your case. You may have to type them again next time.')}</Notice>}
        {refused && (
          <Notice tone="danger">
            {[
              tr('The sheet was not made.'),
              ...(refused.unconfirmed.length > 0 ? [tr('Found in your case but not confirmed by you: {fields}. Say yes or type each one.', { fields: names(refused.unconfirmed) })] : []),
              ...(refused.missing.length > 0 ? [tr('Missing: {fields}. Type each one. The hospital can tell you the diagnosis, the treatment and the cost.', { fields: names(refused.missing) })] : []),
              ...refused.failed.map(({ field, reason }) => tr(FAILED_BECAUSE[reason] ?? FAILED_BECAUSE.not_found, { field: label[field] })),
            ].join('\n')}
          </Notice>
        )}
        {error && <Notice tone="danger">{error}</Notice>}

        <View style={{ gap: spacing.xs, marginTop: spacing.xs }}>
          <Button
            title={loading ? m.generating : m.generateBtn}
            onPress={handleGenerate}
            variant="primary"
            disabled={loading || !allDone}
          />
          {!allDone && (
            <Text style={{ color: colors.textSecondary, fontSize: typography.sizes.sm }}>
              {tr('Say yes, type a value, or leave it for the hospital. Then the form can be made.')}
            </Text>
          )}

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

          {[
            [m.patient, result.form_data.patient_name],
            [m.policy, result.form_data.policy_number],
            [m.hospital, result.form_data.hospital_name],
            [m.diagnosis, result.form_data.diagnosis],
            [m.treatment, result.form_data.treatment_plan],
            [m.cost, result.form_data.estimated_cost ? `₹${result.form_data.estimated_cost.toLocaleString('en-IN')}` : ''],
          ].map(([name, value]) => (
            <View key={name} style={styles.fieldRow}>
              <Text style={[styles.fieldLabel, { color: colors.textSecondary }]}>{name}</Text>
              <Text style={[styles.fieldValue, { color: colors.textPrimary }]}>{value || tr('Left for the hospital')}</Text>
            </View>
          ))}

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

      {caseId && <PolicyLimits key={`limits-${caseId}`} caseId={caseId} cost={entered.estimated_cost} />}
      {caseId && <AfterRequest key={caseId} caseId={caseId} onHandedOver={openBimaNyay} />}
      <ResolutionReviewCard caseId={proc.ready ? caseId : null} refreshToken={proc.ready} />
      <ReadinessCard caseId={caseId} processing={processing} />
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: { flex: 1 },
  content: { paddingBottom: 40 },
  row: { flexDirection: 'row', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between' },
  fieldRow: { flexDirection: 'row', paddingVertical: 4 },
  fieldLabel: { fontSize: 13, width: 80 },
  fieldValue: { fontSize: 13, fontWeight: '600', flex: 1 },
  statusBar: { borderLeftWidth: 3, paddingLeft: 10, paddingVertical: 8, marginTop: 12 },
});
