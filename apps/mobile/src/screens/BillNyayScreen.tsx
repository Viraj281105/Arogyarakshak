import React, { useState, useEffect, useRef } from 'react';
import { View, Text, StyleSheet, ScrollView, Alert } from 'react-native';
import { useNavigation, useRoute, RouteProp } from '@react-navigation/native';
import { NativeStackNavigationProp } from '@react-navigation/native-stack';
import { RootStackParamList, BottomTabParamList } from '../navigation/types';
import { useTheme } from '../theme';
import { ModuleHeader } from '../components/ModuleHeader';
import { useLanguage } from '../hooks/useLanguage';
import {
  Card,
  Button,
  Badge,
  ProcessingStatusCard,
  ResolutionReviewCard,
  ClinicalReviewCard,
  SafetyNotice,
} from '../components';
import { api, BillNyayAuditResponse, BillNyayAppealResponse, ApiError, PlausibilityResponse } from '../api';
import { useCaseProcessing } from '../hooks/useCaseProcessing';
import { useActiveCaseId } from '../hooks/useActiveCase';
import { clearActiveCase, resolveCaseId } from '../services/activeCase';
import { removeClaimFact, saveClaimFacts } from '../services/claimFacts';
import { AppealCard } from './billnyay/AppealCard';
import { AuditResultsCard } from './billnyay/AuditResultsCard';
import type { SaveHospital } from './billnyay/HospitalDetails';
import { PlausibilityCard } from './billnyay/PlausibilityCard';
import { tickedIds, Ticks } from '../shared/api-client';
import { tr } from '../translations/tr';

const TO_HOSPITAL = 'hospital_bill_query';

type NavigationProp = NativeStackNavigationProp<RootStackParamList>;
type BillNyayRouteProp = RouteProp<BottomTabParamList, 'BillNyay'>;

export const BillNyayScreen: React.FC = () => {
  const navigation = useNavigation<NavigationProp>();
  const route = useRoute<BillNyayRouteProp>();
  const { colors, spacing, typography } = useTheme();
  const { t, language } = useLanguage();
  const m = t.modules.billnyay;

  const [loading, setLoading] = useState(false);
  const [auditResult, setAuditResult] = useState<BillNyayAuditResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  // The scan that brought the patient here, else the case they are working on in
  // another tab. A case deleted from this screen is dropped immediately.
  const activeCaseId = useActiveCaseId();
  const [deletedCaseId, setDeletedCaseId] = useState<string | null>(null);
  const resolvedCaseId = resolveCaseId(route.params?.caseId, activeCaseId);
  const caseId = resolvedCaseId && resolvedCaseId !== deletedCaseId ? resolvedCaseId : null;

  const [appealLoading, setAppealLoading] = useState(false);
  const [appealResult, setAppealResult] = useState<BillNyayAppealResponse | null>(null);
  const [plausibility, setPlausibility] = useState<PlausibilityResponse | null>(null);

  // ADR-011: bounded plausibility check (machine-derived, never a necessity verdict).
  const handleCheckPlausibility = async () => {
    if (!caseId) return;
    try {
      setPlausibility(await api.billnyay.plausibility(caseId));
    } catch (err) {
      setError((err as ApiError).detail || (err as ApiError).message);
    }
  };
  const [letterOutdated, setLetterOutdated] = useState<'audit' | 'points' | null>(null);
  const [ticks, setTicks] = useState<Ticks>({});
  const scrollRef = useRef<React.ComponentRef<typeof ScrollView>>(null);
  const letterTop = useRef(0);
  // Which letter is shown, and how often the audit changed. A letter to the hospital holds only for the audit it was
  // written from, and an answer about a line can be saved while it is being written.
  const letterState = useRef<{ kind: string | null; audits: number }>({ kind: null, audits: 0 });
  const dropLetter = (why: 'audit' | 'points') => {
    if (letterState.current.kind === null) return;
    letterState.current.kind = null;
    setAppealResult(null);
    setLetterOutdated(why);
  };
  const [appealError, setAppealError] = useState<string | null>(null);

  // Processing lifecycle: `ready` only once the server reports extraction finished.
  const proc = useCaseProcessing(caseId);

  // A fresh scan asks for the audit, but it runs only when extraction has finished —
  // auditing straight after the upload 202 audited an empty case.
  const [pendingAuditFor, setPendingAuditFor] = useState<string | null>(null);
  useEffect(() => {
    if (route.params?.caseId && route.params.scanCompleted) {
      setPendingAuditFor(route.params.caseId);
      setAuditResult(null);
      setPlausibility(null);
      setAppealResult(null);
      letterState.current.kind = null;
      setLetterOutdated(null);
      setTicks({});
    }
  }, [route.params?.caseId, route.params?.scanCompleted]);
  useEffect(() => {
    if (pendingAuditFor && proc.ready && proc.caseId === pendingAuditFor) {
      setPendingAuditFor(null);
      handleRunAudit(pendingAuditFor);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [pendingAuditFor, proc.ready, proc.caseId]);

  const handleRunAudit = async (targetCaseId?: string) => {
    setLoading(true);
    setError(null);
    letterState.current.audits++;
    if (letterState.current.kind === TO_HOSPITAL) dropLetter('audit');
    try {
      let activeId: string | null = targetCaseId || caseId;
      if (!activeId) {
        // A case is only ever created from the scan flow, where consent is captured.
        // Creating one here would grant consent the patient never gave.
        throw new Error(t.scanner.scanFirst);
      }

      // Execute the CGHS line-item audit
      const result = await api.billnyay.audit(activeId);
      setAuditResult(result);
    } catch (err) {
      const apiErr = err as ApiError;
      setError(apiErr.message || tr('Failed to run hospital bill audit.'));
    } finally {
      setLoading(false);
    }
  };

  const showNewAudit = (audit: BillNyayAuditResponse) => {
    setAuditResult(audit);
    letterState.current.audits++;
    dropLetter('audit');
  };
  const handleTick = (id: string, ticked: boolean) => {
    setTicks((prev) => ({ ...prev, [id]: ticked }));
    if (letterState.current.kind === TO_HOSPITAL) dropLetter('points');
  };
  const handleChooseRow = async (lineId: string, code: string | null) => {
    if (caseId) showNewAudit(await api.billnyay.chooseCghsRow(caseId, lineId, code));
  };
  const handleCount = async (lineId: string, count: number | null) => {
    if (caseId) showNewAudit(await api.billnyay.setLineCount(caseId, lineId, count));
  };
  // The answers belong to the case, so other modules can read them. The new audit is fetched even if only some were saved.
  const handleHospital: SaveHospital = async ({ save, remove }) => {
    if (!caseId) return;
    let problem: unknown = null;
    try {
      for (const key of remove) await removeClaimFact(caseId, key);
      if (save.length > 0) await saveClaimFacts(caseId, save);
    } catch (err) {
      problem = err;
    }
    try {
      showNewAudit(await api.billnyay.audit(caseId));
    } catch (err) {
      problem ??= err;
    }
    if (problem) throw problem;
  };

  const handleOpenScanner = () => {
    navigation.navigate('CameraScan', { documentType: 'bill' });
  };

  // SEC-03: the server also purges a case automatically once its retention deadline
  // passes (does not depend on the patient coming back), but this lets them ask for
  // deletion right now — the same real erasure DELETE /cases/{id} already performs
  // (P1-10), just reachable from the UI instead of only via a direct API call.
  const handleDeleteCase = () => {
    if (!caseId) return;
    Alert.alert(
      m.deleteCaseConfirmTitle,
      m.deleteCaseConfirmBody,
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
              setAuditResult(null);
              setError(null);
              letterState.current.kind = null;
              setAppealResult(null);
              setAppealError(null);
            } catch (err) {
              const apiErr = err as ApiError;
              setError(apiErr.message || tr('Failed to delete this case.'));
            }
          },
        },
      ]
    );
  };

  // Runs the 5-agent appeal pipeline (#18) and persists a signed PDF server-side.
  // Does not require a prior audit — the appeal reads the case's document text
  // directly — so the button is available as soon as a case exists.
  const handleDraftAppeal = async (include?: string[]) => {
    if (!caseId) return;
    setAppealLoading(true);
    setLetterOutdated(null);
    setAppealError(null);
    try {
      const { audits } = letterState.current;
      const written = await api.billnyay.appeal(caseId, language, include);
      letterState.current.kind = written.letter_kind ?? 'insurer_denial_appeal';
      setAppealResult(written);
      if (written.letter_kind === TO_HOSPITAL && audits !== letterState.current.audits) dropLetter('audit');
    } catch (err) {
      const apiErr = err as ApiError;
      setAppealError(apiErr.message || tr('Failed to draft the appeal letter.'));
    } finally {
      setAppealLoading(false);
    }
    // The button is far above the letter.
    if (include) requestAnimationFrame(() => scrollRef.current?.scrollTo({ y: letterTop.current, animated: true }));
  };
  // The letter to the hospital with the ticked points only (ADR-054).
  const handleWriteLetter = () => {
    if (auditResult) void handleDraftAppeal(tickedIds(auditResult.questions, ticks));
  };

  return (
    <ScrollView
      ref={scrollRef}
      style={[styles.container, { backgroundColor: colors.bgBase }]}
      contentContainerStyle={[styles.content, { padding: spacing.md }]}
    >
      <ModuleHeader module="billnyay" title={m.title} badge={m.statutory} variant="info" description={m.desc} />

      {caseId && (
        <View style={[styles.activeCaseNotice, { backgroundColor: colors.evidenceAiGeneratedBg, borderColor: colors.evidenceAiGeneratedBorder, borderRadius: 12 }]}>
          <View style={{ flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between' }}>
            <Text style={{ color: colors.evidenceAiGeneratedFg, fontSize: typography.sizes.xs, fontWeight: '600' }}>
              {m.activeCaseReady} ({tr('Case: {id}', { id: `${caseId.slice(0, 8)}...` })})
            </Text>
            <Button
              title={m.deleteCaseBtn}
              onPress={handleDeleteCase}
              variant="outline"
              size="sm"
            />
          </View>
        </View>
      )}

      <ProcessingStatusCard proc={proc} />

      <ResolutionReviewCard caseId={proc.ready ? caseId : null} refreshToken={proc.ready} />

      <Card style={{ marginVertical: spacing.md }}>
        <Text style={[styles.cardTitle, { color: colors.textPrimary, fontSize: typography.sizes.md }]}>
          {m.cardTitle}
        </Text>
        <Text style={[styles.cardBody, { color: colors.textSecondary, fontSize: typography.sizes.sm, marginVertical: spacing.sm }]}>
          {m.cardBody}
        </Text>

        {error && (
          <Text style={{ color: colors.statusDanger, fontSize: typography.sizes.sm, marginBottom: spacing.sm }}>
            {error}
          </Text>
        )}

        <View style={{ gap: spacing.xs, marginTop: spacing.xs }}>
          <Button
            title={m.scanBillBtn}
            onPress={handleOpenScanner}
            variant="outline"
            disabled={loading}
          />

          <Button
            title={loading ? m.auditing : m.cta}
            onPress={() => handleRunAudit()}
            variant="primary"
            disabled={loading || (!!caseId && !proc.ready)}
          />

          {caseId && (
            <Button
              title={appealLoading ? m.drafting : m.draftAppealBtn}
              onPress={() => handleDraftAppeal()}
              variant="outline"
              disabled={appealLoading || !proc.ready}
            />
          )}
        </View>
      </Card>

      {/* Audit Results */}
      {auditResult && <AuditResultsCard auditResult={auditResult} onChoose={handleChooseRow} onCount={handleCount} onHospital={handleHospital} letter={{ ticks, onTick: handleTick, onWrite: handleWriteLetter, writing: appealLoading }} />}
      <View onLayout={(e) => { letterTop.current = e.nativeEvent.layout.y; }} />
      {letterOutdated && (
        <Text accessibilityLiveRegion="polite" style={{ color: colors.statusWarning, fontSize: typography.sizes.sm, marginTop: spacing.sm }}>
          {letterOutdated === 'points'
            ? tr('You changed the points, so the earlier letter is out of date. Write it again.')
            : tr('Your choice changed the comparison, so the earlier letter is out of date. Draft it again.')}
        </Text>
      )}

      {/* Appeal Letter (5-agent pipeline, #18) */}
      {appealError && (
        <Text style={{ color: colors.statusDanger, fontSize: typography.sizes.sm, marginTop: spacing.sm }}>
          {appealError}
        </Text>
      )}

      {appealResult && caseId && <AppealCard appealResult={appealResult} caseId={caseId} onError={setAppealError} />}

      {caseId && <PlausibilityCard plausibility={plausibility} ready={proc.ready} onCheck={handleCheckPlausibility} />}
      {/* Only after extraction: an early check would read a half-built case as "no escalation". */}
      <SafetyNotice caseId={proc.ready ? caseId : null} refreshToken={proc.ready} />
      <ClinicalReviewCard
        caseId={caseId}
        sourceModule="billnyay"
        trigger={plausibility?.clinical_review.required ? 'PLAUSIBILITY_FLAG' : 'MANUAL'}
        recommendationReason={plausibility?.assessment.review_reasons.join(' ') || null}
      />
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: { flex: 1 },
  content: { paddingBottom: 40 },
  header: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 },
  title: { fontWeight: '700' },
  desc: { lineHeight: 22 },
  activeCaseNotice: { borderWidth: 1, borderRadius: 6, paddingHorizontal: 12, paddingVertical: 6, marginTop: 8 },
  cardTitle: { fontWeight: '600' },
  cardBody: { lineHeight: 20 },
});
