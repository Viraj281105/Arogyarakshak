import React, { useState } from 'react';

// Statutory SLA tier states (bimanyay.tracker) in plain language.
const SLA_STATUS_LABEL: Record<string, string> = {
  ACTIVE: msg('Current step'),
  OVERDUE: msg('Deadline passed'),
  COMPLETED: msg('Done'),
  PENDING: msg('Later step'),
};
import { View, Text, StyleSheet, ScrollView, TextInput, Alert, Share, Linking } from 'react-native';
import { useRoute, RouteProp } from '@react-navigation/native';
import { BottomTabParamList } from '../navigation/types';
import { useTheme } from '../theme';
import { ModuleHeader } from '../components/ModuleHeader';
import { useLanguage } from '../hooks/useLanguage';
import { Card, Button, Badge, ClinicalReviewCard, ProcessingStatusCard, ExplainToggle } from '../components';
import { api, BimaNyayAnalysisRequest, BimaNyayAnalysisResponse, DisputeOutcome, BimaNyayTimelineResponse, ApiError } from '../api';
import { getCaseAccessToken } from '../api/caseAuth';
import { useOfflineQueue } from '../hooks/useOfflineQueue';
import { useNetworkStatus } from '../hooks/useNetworkStatus';
import { useCaseProcessing } from '../hooks/useCaseProcessing';
import { useActiveCaseId } from '../hooks/useActiveCase';
import { resolveCaseId } from '../services/activeCase';
import { tr, msg } from '../translations/tr';
import { LetterReader, localToday } from './bimanyay/LetterReader';
import { ActionTracker } from './tracking/ActionTracker';
import { NextStep } from './bimanyay/NextStep';
import { NextQuestion } from './bimanyay/NextQuestion';
import { DisputePath } from './bimanyay/DisputePath';
import { DeductionMatch } from './bimanyay/DeductionMatch';
import { PolicyClauseCheck } from './bimanyay/PolicyClauseCheck';
import type { ConfirmedLetter } from '../services/confirmFacts';
import { useClaimFacts } from '../hooks/useClaimFacts';
import { ClaimDetailsCard } from './tracking/ClaimDetailsCard';
import { PaperReader } from './tracking/PaperReader';
import {
  afterAnswer, afterSkip, answerChanges, answerForm, answersFromFacts, appealFacts, clearedFacts, factsFromForm, fillAnswers, formFromFacts, HIDDEN_MARK, letterFacts, NO_ANSWERS, NOTHING_ASKED, outdatedByLetter, outdatedFacts, policyFromAnswers, rejectionFields, rupees, sentDay,
  type Asked, type AppealFacts, type AskedFacts, type ClaimFact, type ClaimFactInput, type QuestionKey, type RejectionAnswers,
} from '../shared/api-client';
import { rejectionTypeNames } from '../services/rejectionWords';
import { Choice, RejectionQuestions } from './bimanyay/RejectionQuestions';
import { remindersAreOn, turnOffDeadlineReminders, turnOnDeadlineReminders } from '../services/notificationScheduler';

/** IRDAI's official complaint portal. Nothing from the case is sent with the link. */
const BIMA_BHAROSA_URL = 'https://bimabharosa.irdai.gov.in/';

const OUTCOME: Record<DisputeOutcome, { label: string; variant: 'success' | 'warning' }> = {
  GROUNDS_FOUND: { label: msg('Grounds to contest found'), variant: 'success' },
  NEEDS_MORE_INFORMATION: { label: msg('More information needed'), variant: 'warning' },
  NO_GROUNDS_FOUND: { label: msg('Not covered by these rules'), variant: 'warning' },
};

const ANSWERS = [
  ['unknown', msg('Not sure')],
  ['yes', msg('Yes')],
  ['no', msg('No')],
] as const;
type Answer = (typeof ANSWERS)[number][0];
const AMOUNT_NOT_A_NUMBER = msg('Write the amounts in rupees as numbers only, for example 120000.');
/** "unknown" is sent as null: the rules then ask for the fact instead of assuming it. */
const answer = (value: Answer) => (value === 'yes' ? true : value === 'no' ? false : null);

export const BimaNyayScreen: React.FC = () => {
  const route = useRoute<RouteProp<BottomTabParamList, 'BimaNyay'>>();
  const { colors, spacing, typography } = useTheme();
  const { t, language } = useLanguage();
  const { enqueueAction } = useOfflineQueue();
  const { isOnline } = useNetworkStatus();
  const m = t.modules.bimanyay;
  // ADR-011: a scanned denial letter arrives with its case; analyses are then linked to it.
  const activeCaseId = useActiveCaseId();
  const caseId = resolveCaseId(route.params?.caseId, activeCaseId);
  const proc = useCaseProcessing(caseId);
  const processing = !proc.ready;

  // Form state
  // Empty by default: pre-filled values were submitted verbatim by users who did not
  // edit them, producing determinations about a fabricated person.
  const [policyNumber, setPolicyNumber] = useState('');
  const [insurerName, setInsurerName] = useState('');
  const [policyAge, setPolicyAge] = useState('');
  const [claimedAmount, setClaimedAmount] = useState('');
  const [deniedAmount, setDeniedAmount] = useState('');
  const [denialCategory, setDenialCategory] = useState('');
  const [denialReason, setDenialReason] = useState('');
  const [diagnosis, setDiagnosis] = useState('');
  const [fraudAlleged, setFraudAlleged] = useState<Answer>('unknown');
  const [clauseCited, setClauseCited] = useState<Answer>('unknown');
  // What the insurer paid and the clause it names, as the letter says them (ADR-059). Both optional.
  const [paidAmount, setPaidAmount] = useState('');
  const [clauseText, setClauseText] = useState('');
  // The answers only some types of rejection need (ADR-045); those of another type are not sent.
  const [rejection, setRejection] = useState<RejectionAnswers>(NO_ANSWERS);
  // Date on the insurer's rejection letter (YYYY-MM-DD, optional): the Ombudsman's one year runs from it.
  const [replyDate, setReplyDate] = useState('');
  // The insurer's claim number (not the policy number) and the day the step-1 complaint was or will be sent
  // (YYYY-MM-DD). Both are asked, never filled in: with no start date the deadlines are not calculated.
  const [claimNumber, setClaimNumber] = useState('');
  const [startDate, setStartDate] = useState('');
  // What the person confirmed for this case before (ADR-041). What they typed here first wins, unless another
  // case was open on this screen: then none of its values may stay.
  const [filledFromCase, setFilledFromCase] = useState(false);
  const fillForm = (facts: ClaimFact[], replace: boolean, isNew: boolean) => {
    const form = formFromFacts(facts);
    if (isNew && !replace && Object.keys(form).length === 0) return; // what changed is not in this form
    const put = (set: React.Dispatch<React.SetStateAction<string>>, value: string | undefined) =>
      set((typed) => (replace || !typed || (isNew && value) ? value ?? '' : typed));
    put(setPolicyNumber, form.policyNumber);
    put(setInsurerName, form.insurerName);
    put(setPolicyAge, form.policyAgeYears);
    put(setClaimedAmount, form.claimedAmount);
    put(setDeniedAmount, form.deniedAmount);
    put(setDenialCategory, form.denialCategory);
    put(setDenialReason, form.denialReason);
    put(setDiagnosis, form.diagnosis);
    put(setClaimNumber, form.claimNumber);
    put(setReplyDate, form.replyDate);
    put(setPaidAmount, form.paidAmount);
    put(setClauseText, form.clauseText);
    put(setStartDate, form.complaintDate);
    setClauseCited((now) => (replace || now === 'unknown' ? (form.clauseCited ? 'yes' : 'unknown') : now));
    setRejection((now) => (replace || Object.values(now).every((v) => v === 'unknown') ? answersFromFacts(facts) : now));
    setFilledFromCase(Object.keys(form).length > 0);
    if (replace) setFraudAlleged('unknown');
    // A result from before the new facts is about other facts.
    if (replace || isNew) {
      setResult(null);
      setTimeline(null);
      setAnalysedFacts(null);
      setAsked(NOTHING_ASKED);
      setCheckAgainError(null);
    }
  };
  const { saved, setSaved, saveState, keep } = useClaimFacts(caseId, fillForm, route.params?.handedOver);
  /** What the next step after a complaint was told goes into the form too, so the next check does not take it back. */
  const keepFromDispute = (facts: ClaimFactInput[]) => {
    void keep(facts);
    for (const { key, value } of facts) {
      if (key === 'complaint_sent_on') setStartDate(value);
      if (key === 'repayment_claim_sent') setRejection((now) => ({ ...now, repaymentSent: value.toLowerCase() }));
    }
  };
  /** What was just ticked on a paper replaces what the form had, or the next check would save the old value again. */
  const paperKept = (now: ClaimFact[], ticked: ClaimFactInput[]) => {
    setSaved(now);
    const kept = now.filter((fact) => ticked.some((t) => t.key === fact.key));
    fillForm(kept, false, true);
  };

  // Result state
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<BimaNyayAnalysisResponse | null>(null);
  const [timeline, setTimeline] = useState<BimaNyayTimelineResponse | null>(null);
  // The facts the first analysis was sent with: the follow-up letter starts from them.
  const [analysedFacts, setAnalysedFacts] = useState<BimaNyayAnalysisRequest | null>(null);
  // One question at a time after a check (ADR-060): what was asked since the last full check, why checking again failed,
  // and the question that was answered last.
  const [asked, setAsked] = useState<Asked>(NOTHING_ASKED);
  const [checkAgainError, setCheckAgainError] = useState<string | null>(null);
  const [lastAnswer, setLastAnswer] = useState<QuestionKey | null>(null);
  const [reminderNote, setReminderNote] = useState<string | null>(null);
  const [remindersOn, setRemindersOn] = useState(false);
  React.useEffect(() => {
    remindersAreOn().then(setRemindersOn, () => setRemindersOn(false));
  }, []);

  /** Local reminders only: asked for by the person, with the phone's own permission prompt. */
  const toggleReminders = async () => {
    if (remindersOn) {
      await turnOffDeadlineReminders();
      setRemindersOn(false);
      setReminderNote(tr('Reminders are off.'));
      return;
    }
    const outcome = await turnOnDeadlineReminders(timeline?.timeline_events ?? []);
    setRemindersOn(outcome.status === 'on');
    setReminderNote(
      outcome.status === 'on'
        ? tr('Reminders are on: {count} set.', { count: outcome.count })
        : outcome.status === 'none'
          ? tr('There is no upcoming deadline to remind you about.')
          : outcome.status === 'denied'
            ? tr("Notifications are turned off for this app. Turn them on in your phone's settings to get reminders.")
            : tr('Reminders could not be set on this device.'),
    );
  };
  const [error, setError] = useState<string | null>(null);
  const [offlineQueued, setOfflineQueued] = useState(false);
  const [activeTab, setActiveTab] = useState<'gro' | 'bimabharosa' | 'ombudsman'>('gro');

  const typedNow: AskedFacts = { denialCategory, replyDate, policyAgeYears: policyAge, fraudAlleged, clauseCited, rejection };

  /** `now` is the form with an answer just given, which React has not put into the fields yet. */
  const runCheck = async (now: AskedFacts, answered: QuestionKey | null) => {
    const { denialCategory, replyDate, policyAgeYears: policyAge, rejection } = now;
    const fraudAlleged = now.fraudAlleged as Answer;
    const clauseCited = now.clauseCited as Answer;
    const refuse = answered ? setCheckAgainError : setError;
    setLastAnswer(answered);
    setCheckAgainError(null);
    // Checked before anything is sent or queued: the type decides which rule runs, so it is never assumed.
    if (!denialCategory) {
      refuse(tr('Choose the type of rejection'));
      return;
    }
    const empty = [
      [m.policyNumber, policyNumber], [m.insurerName, insurerName], [m.policyAge, policyAge], [m.claimedAmount, claimedAmount],
      [m.deniedAmount, deniedAmount], [m.denialReason, denialReason], [m.diagnosis, diagnosis],
    ].filter(([, typed]) => !typed.trim());
    if (empty.length > 0) {
      refuse(tr('Still empty: {names}', { names: empty.map(([name]) => name).join(', ') }));
      return;
    }
    // An amount that cannot be read is never sent as 0, or as the part before its first comma.
    const amounts = [claimedAmount, deniedAmount, paidAmount].map((typed) => (typed.trim() ? rupees(typed) : 0));
    if (amounts.includes(null)) {
      refuse(tr(AMOUNT_NOT_A_NUMBER));
      return;
    }
    setLoading(true);
    setError(null);
    setOfflineQueued(false);

    const analysisPayload = {
      policy_number: policyNumber,
      insurer_name: insurerName,
      policy_age_years: parseFloat(policyAge) || 0,
      claimed_amount: rupees(claimedAmount) ?? 0,
      denied_or_deducted_amount: rupees(deniedAmount) ?? 0,
      denial_category: denialCategory,
      denial_reason_raw: denialReason,
      diagnosis,
      fraud_alleged: answer(fraudAlleged),
      ...letterFacts({ paidAmount, clauseText, clauseCited }),
      // Optional, printed exactly as given; a blank is not sent (the drafts then show a placeholder).
      claim_number: claimNumber.trim() || undefined,
      insurer_letter_date: replyDate.trim() || undefined,
      ...rejectionFields(denialCategory, rejection),
    };

    const answers = answerChanges(saved, denialCategory, rejection);
    const complaintDate = sentDay(startDate, localToday());
    void keep(
      [...factsFromForm({ policyNumber, insurerName, policyAgeYears: policyAge, claimedAmount, deniedAmount, denialCategory, denialReason, diagnosis, claimNumber, replyDate, paidAmount, clauseText, clauseCited, complaintDate }), ...answers.save],
      [...clearedFacts(saved, { claimNumber, replyDate, paidAmount, clauseText, clauseCited, complaintDate }), ...answers.remove],
    );

    try {
      const analysisResult = await api.bimanyay.analyze(
        analysisPayload,
        language,
        caseId ?? undefined,
        caseId ? getCaseAccessToken(caseId) : undefined
      );
      setResult(analysisResult);
      setAnalysedFacts(analysisPayload);

      // Of the answers to a question, only the letter's date moves a deadline.
      if (answered && answered !== 'insurer_letter_date') return;
      // Also fetch the statutory timeline, but only from a date the person gave.
      if (!startDate.trim()) {
        setTimeline(null);
        return;
      }
      const timelineResult = await api.bimanyay.getTimeline(
        {
        insurer_name: insurerName,
        date_initiated: startDate.trim(),
        claim_number: claimNumber.trim() || undefined,
        current_tier: 'LEVEL_1_GRO',
        insurer_reply_date: replyDate.trim() || null,
        language: language as 'en' | 'hi' | 'mr',
        },
        caseId ?? undefined,
        caseId ? getCaseAccessToken(caseId) : undefined
      );
      setTimeline(timelineResult);
    } catch (err) {
      const apiErr = err as ApiError;
      // A form the server refused (422) would be refused again on every retry: show why, never queue it.
      if (apiErr.statusCode === 422) {
        setOfflineQueued(false);
        refuse(tr('Some details cannot be right (for example, more denied than claimed, or a date not written as YYYY-MM-DD). Check them and try again.'));
        return;
      }
      // The first check may wait for a connection; one answer after it is not worth a queue of its own.
      if (answered) {
        refuse(apiErr.message || tr('Failed to analyze denial.'));
        return;
      }
      const queuedId = await enqueueAction('ANALYZE_DENIAL', {
        data: analysisPayload,
        language,
      });
      if (queuedId) {
        setOfflineQueued(true);
        setError(
          !isOnline
            ? tr('Device is offline. Denial audit queued; will sync automatically when reconnected.')
            : tr('{message} (Queued for offline retry)', { message: apiErr.message || tr('Failed to analyze denial.') })
        );
      } else {
        setOfflineQueued(false);
        setError(tr('Could not save this for offline retry — please try again when back online.'));
      }
    } finally {
      setLoading(false);
    }
  };

  /** The check button: starts the questions afresh. */
  const handleAnalyze = () => {
    setAsked(NOTHING_ASKED);
    void runCheck(typedNow, null);
  };

  /** An answer goes into the form, where it can be seen and changed, and the check runs again with it. */
  const answerQuestion = (key: QuestionKey, value: string) => {
    const now = answerForm(typedNow, key, value);
    setDenialCategory(now.denialCategory);
    setReplyDate(now.replyDate);
    setPolicyAge(now.policyAgeYears);
    setFraudAlleged(now.fraudAlleged as Answer);
    setClauseCited(now.clauseCited as Answer);
    setRejection(now.rejection);
    setAsked(afterAnswer(asked, typedNow, key, value));
    void runCheck(now, key);
  };

  /** The ONLY place a value read from the letter reaches the form, and only a value the person confirmed. */
  const applyLetterValues = (patch: ConfirmedLetter, facts: ClaimFactInput[]) => {
    const outdated = outdatedByLetter({ denialReason, deniedAmount }, patch);
    void keep(facts, outdatedFacts(saved, outdated));
    if (outdated.paid) setPaidAmount('');
    if (outdated.clause) {
      setClauseText('');
      setClauseCited('unknown');
    }
    if (patch.policyNumber !== undefined) setPolicyNumber(patch.policyNumber);
    if (patch.insurerName !== undefined) setInsurerName(patch.insurerName);
    if (patch.claimNumber !== undefined) setClaimNumber(patch.claimNumber);
    if (patch.replyDate !== undefined) setReplyDate(patch.replyDate);
    if (patch.claimedAmount !== undefined) setClaimedAmount(patch.claimedAmount);
    if (patch.deniedAmount !== undefined) setDeniedAmount(patch.deniedAmount);
    if (patch.denialReason !== undefined) setDenialReason(patch.denialReason);
    if (patch.clauseCited !== undefined) setClauseCited(patch.clauseCited);
    if (patch.paidAmount !== undefined) setPaidAmount(patch.paidAmount);
    if (patch.clauseText !== undefined) setClauseText(patch.clauseText);
    if (patch.denialCategory !== undefined) setDenialCategory(patch.denialCategory);
    if (patch.fraudAlleged !== undefined) setFraudAlleged(patch.fraudAlleged);
    setRejection((now) => fillAnswers(now, patch.answers));
  };

  const categoryLabels: Record<string, string> = rejectionTypeNames(m);

  const handleCopy = async () => {
    if (!result) return;
    let text = result.level_1_gro_appeal;
    if (activeTab === 'bimabharosa') text = result.level_2_bimabharosa_text;
    if (activeTab === 'ombudsman') text = result.level_3_ombudsman_grounds;
    try {
      await Share.share({ message: text });
    } catch {
      Alert.alert('Appeal Draft', text);
    }
  };

  return (
    <ScrollView
      style={[styles.container, { backgroundColor: colors.bgBase }]}
      contentContainerStyle={[styles.content, { padding: spacing.md }]}
    >
      <ModuleHeader module="bimanyay" title={m.title} badge={m.statutory} variant="danger" description={m.desc} />

      <ProcessingStatusCard proc={proc} />

      <LetterReader categoryLabels={categoryLabels} onApply={applyLetterValues} />

      {/* Input Form */}
      <Card style={{ marginBottom: spacing.md }}>
        <Text style={[styles.cardTitle, { color: colors.textPrimary, marginBottom: spacing.sm }]}>
          {m.cardTitle}
        </Text>
        {filledFromCase && (
          <Text style={{ color: colors.textSecondary, fontSize: typography.sizes.sm, marginBottom: spacing.sm }}>
            {tr('We filled in the details you confirmed for this case before. Check them, and change anything that is different now.')}
            {denialReason.includes(HIDDEN_MARK) ? ` ${tr('Where you see [REDACTED], a name was hidden when the reason was saved. Type it again if your letter needs it.')}` : ''}
          </Text>
        )}

        <TextInput
          style={[styles.input, { color: colors.textPrimary, borderColor: colors.borderSubtle }]}
          placeholder={m.policyNumber}
          placeholderTextColor={colors.textMuted}
          value={policyNumber}
          onChangeText={setPolicyNumber}
        />
        <TextInput
          style={[styles.input, { color: colors.textPrimary, borderColor: colors.borderSubtle }]}
          placeholder={m.insurerName}
          placeholderTextColor={colors.textMuted}
          value={insurerName}
          onChangeText={setInsurerName}
        />
        <View style={styles.row}>
          <TextInput
            style={[styles.input, styles.halfInput, { color: colors.textPrimary, borderColor: colors.borderSubtle }]}
            placeholder={m.policyAge}
            keyboardType="numeric"
            placeholderTextColor={colors.textMuted}
            value={policyAge}
            onChangeText={setPolicyAge}
          />
          <TextInput
            style={[styles.input, styles.halfInput, { color: colors.textPrimary, borderColor: colors.borderSubtle }]}
            placeholder={m.claimedAmount}
            keyboardType="numeric"
            placeholderTextColor={colors.textMuted}
            value={claimedAmount}
            onChangeText={setClaimedAmount}
          />
        </View>
        <TextInput
          style={[styles.input, { color: colors.textPrimary, borderColor: colors.borderSubtle }]}
          placeholder={m.deniedAmount}
          keyboardType="numeric"
          placeholderTextColor={colors.textMuted}
          value={deniedAmount}
          onChangeText={setDeniedAmount}
        />
        <TextInput
          style={[styles.input, { color: colors.textPrimary, borderColor: colors.borderSubtle }]}
          placeholder={tr('What the insurer paid (₹, optional)')}
          keyboardType="numeric"
          placeholderTextColor={colors.textMuted}
          value={paidAmount}
          onChangeText={setPaidAmount}
          accessibilityHint={tr('Enter 0 if nothing was paid. Leave it empty if you do not know.')}
        />
        <Text style={[styles.cardTitle, { color: colors.textSecondary, fontSize: typography.sizes.sm, marginBottom: spacing.xs }]}>
          {m.denialCategoryLabel}
        </Text>
        <Choice options={Object.entries(categoryLabels)} value={denialCategory} onPick={setDenialCategory} />
        {denialCategory === 'WAITING_PERIOD' && (
          <Text style={{ color: colors.textSecondary, fontSize: typography.sizes.sm, marginBottom: spacing.sm }}>
            {tr('For a waiting period, count the years up to the day of admission, and only years renewed without a break.')}
          </Text>
        )}
        <RejectionQuestions type={denialCategory} answers={rejection} onChange={setRejection} />
        <TextInput
          style={[styles.input, { color: colors.textPrimary, borderColor: colors.borderSubtle }]}
          placeholder={m.denialReason}
          placeholderTextColor={colors.textMuted}
          value={denialReason}
          onChangeText={setDenialReason}
          multiline
        />
        <TextInput
          style={[styles.input, { color: colors.textPrimary, borderColor: colors.borderSubtle }]}
          placeholder={m.diagnosis}
          placeholderTextColor={colors.textMuted}
          value={diagnosis}
          onChangeText={setDiagnosis}
        />
        <TextInput
          style={[styles.input, { color: colors.textPrimary, borderColor: colors.borderSubtle }]}
          placeholder={tr('Claim number (not the policy number)')}
          placeholderTextColor={colors.textMuted}
          value={claimNumber}
          onChangeText={setClaimNumber}
        />
        <TextInput
          style={[styles.input, { color: colors.textPrimary, borderColor: colors.borderSubtle }]}
          placeholder={tr('Date you sent (or will send) the first complaint (YYYY-MM-DD)')}
          placeholderTextColor={colors.textMuted}
          value={startDate}
          onChangeText={setStartDate}
          keyboardType="numbers-and-punctuation"
          accessibilityHint={tr('Your deadlines are counted from this date. Leave it empty and no deadlines are calculated.')}
        />
        <TextInput
          style={[styles.input, { color: colors.textPrimary, borderColor: colors.borderSubtle }]}
          placeholder={tr("Date of the insurer's rejection letter (YYYY-MM-DD)")}
          placeholderTextColor={colors.textMuted}
          value={replyDate}
          onChangeText={setReplyDate}
          keyboardType="numbers-and-punctuation"
          accessibilityHint={tr('The one-year limit for the Insurance Ombudsman counts from this date. If you leave it empty, the deadline shown may be later than your real one. Some rules also apply only from a certain date, so without it we may not be able to say whether you have a ground.')}
        />

        {(
          [
            [tr("Does the insurer's letter allege fraud?"), fraudAlleged, setFraudAlleged],
            [tr('Does the letter point to specific policy terms?'), clauseCited, setClauseCited],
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
        {clauseCited !== 'no' && (
          <TextInput
            style={[styles.input, { color: colors.textPrimary, borderColor: colors.borderSubtle }]}
            placeholder={tr('Clause the letter names (optional)')}
            placeholderTextColor={colors.textMuted}
            value={clauseText}
            onChangeText={setClauseText}
            maxLength={300}
            accessibilityHint={tr('Copy it as the letter writes it, for example Clause 4.2 or Code Excl02. It is printed in the letter to the insurer.')}
          />
        )}

        {clauseCited !== 'no' && clauseText.trim() !== '' && (
          <PolicyClauseCheck key={caseId ?? ''} clause={clauseText} reason={denialReason} savedWithCase={Boolean(caseId)} onUse={setClauseText} />
        )}

        {error && <Text style={{ color: colors.statusDanger, fontSize: 13, marginBottom: 8 }}>{error}</Text>}

        <Button
          title={loading ? m.auditing : m.auditBtn}
          onPress={handleAnalyze}
          variant="primary"
          disabled={loading}
        />
        {saveState && (
          <Text style={{ color: colors.textSecondary, fontSize: typography.sizes.sm, marginTop: spacing.xs }} accessibilityLiveRegion="polite">
            {saveState === 'saved'
              ? tr('These details are saved with your case.')
              : tr('These details could not be saved with your case. You may have to type them again next time.')}
          </Text>
        )}
      </Card>

      <DeductionMatch caseId={caseId} deniedAmount={deniedAmount} knownPolicy={policyFromAnswers(rejectionFields(denialCategory, rejection))} />

      {result && (
        <NextQuestion
          result={result}
          form={typedNow}
          asked={asked}
          busy={loading}
          error={checkAgainError}
          categoryLabels={categoryLabels}
          onAnswer={answerQuestion}
          onSkip={(key) => setAsked(afterSkip(asked, key))}
          onAsked={setAsked}
          onRetry={() => void runCheck(typedNow, lastAnswer)}
        />
      )}

      {/* Results */}
      {result && (
        <Card style={{ marginBottom: spacing.md }}>
          <Badge label={tr(OUTCOME[result.outcome].label)} variant={OUTCOME[result.outcome].variant} />
          <Text style={{ color: colors.textPrimary, fontSize: 13, lineHeight: 20, marginVertical: spacing.xs }}>
            {result.primary_dispute_grounds}
          </Text>
          <Text style={{ color: colors.textSecondary, fontSize: 12, marginBottom: spacing.sm }}>
            {tr('These rules cover only a few situations and have not been reviewed by an insurance lawyer.')}
          </Text>

          {(
            [
              [tr('What would change the answer'), result.information_needed],
              [
                m.violationsTitle,
                result.regulatory_violations.map((v) => `${v.statute_or_circular} · ${v.clause_reference}: ${v.violation_summary}`),
              ],
              [tr('Ask the insurer in writing'), result.questions_for_insurer],
            ] as const
          ).map(([title, items]) =>
            items.length > 0 ? (
              <View key={title} style={{ marginBottom: spacing.sm }}>
                <Text style={{ color: colors.textPrimary, fontWeight: '600', fontSize: 13, marginBottom: 4 }}>{title}</Text>
                {items.map((item) => (
                  <Text key={item} style={{ color: colors.textSecondary, fontSize: 12, marginBottom: 4 }}>
                    • {item}
                  </Text>
                ))}
              </View>
            ) : null
          )}

          {(result.evidence_checklist ?? []).length > 0 && (
            <View style={{ marginBottom: spacing.sm }}>
              <Text style={{ color: colors.textPrimary, fontWeight: '600', fontSize: 13, marginBottom: 4 }}>
                {tr('Documents that may help your appeal')}
              </Text>
              <Text style={{ color: colors.textSecondary, fontSize: 12, marginBottom: 4 }}>
                {tr("These are suggestions, not legal requirements. A doctor's note has to be written and signed by the doctor, in their own words.")}
              </Text>
              {(result.evidence_checklist ?? []).map((item) => (
                <View key={item.what} style={{ marginBottom: 4 }}>
                  <Text style={{ color: colors.textSecondary, fontSize: 12 }}>• {item.what}</Text>
                  <Text style={{ color: colors.textSecondary, fontSize: 12, marginLeft: 10 }}>
                    {tr('Who can give you this: {who}', { who: item.from_whom })}
                  </Text>
                </View>
              ))}
            </View>
          )}

          {/* Appeal Tabs */}
          <View style={[styles.row, { marginBottom: spacing.sm }]}>
            <Button
              title={m.groTab}
              onPress={() => setActiveTab('gro')}
              variant={activeTab === 'gro' ? 'primary' : 'secondary'}
              size="sm"
              style={{ flex: 1 }}
            />
            <Button
              title={m.bharosaTab}
              onPress={() => setActiveTab('bimabharosa')}
              variant={activeTab === 'bimabharosa' ? 'primary' : 'secondary'}
              size="sm"
              style={{ flex: 1, marginHorizontal: 4 }}
            />
            <Button
              title={m.ombudsmanTab}
              onPress={() => setActiveTab('ombudsman')}
              variant={activeTab === 'ombudsman' ? 'primary' : 'secondary'}
              size="sm"
              style={{ flex: 1 }}
            />
          </View>

          <Text style={{ color: colors.textPrimary, fontSize: 13, lineHeight: 20, marginBottom: spacing.sm }}>
            {activeTab === 'gro' && result.level_1_gro_appeal}
            {activeTab === 'bimabharosa' && result.level_2_bimabharosa_text}
            {activeTab === 'ombudsman' && result.level_3_ombudsman_grounds}
          </Text>

          <Button title={m.copyDraft} onPress={handleCopy} variant="secondary" size="sm" />
          {activeTab === 'bimabharosa' && (
            <Button
              title={tr('Open the Bima Bharosa portal')}
              onPress={() => Linking.openURL(BIMA_BHAROSA_URL).catch(() => Alert.alert(m.bharosaTab, BIMA_BHAROSA_URL))}
              variant="secondary"
              size="sm"
              style={{ marginTop: spacing.sm }}
            />
          )}
        </Card>
      )}

      {/* Timeline */}
      <NextStep events={timeline?.timeline_events} />
      {timeline && timeline.timeline_events.length > 0 && (
        <Card>
          <Text style={[styles.cardTitle, { color: colors.textPrimary, marginBottom: spacing.sm }]}>
            {m.timelineTitle}
          </Text>
          {timeline.timeline_events.map((event, idx) => (
            <View key={idx} style={[styles.timelineItem, { borderColor: event.status === 'ACTIVE' ? colors.brandCyan : colors.borderSubtle }]}>
              <View style={[styles.row, { marginBottom: 2 }]}>
                <Text style={{ color: colors.textPrimary, fontWeight: '600', fontSize: 13, flex: 1 }}>{event.title}</Text>
                <Badge label={SLA_STATUS_LABEL[event.status] ? tr(SLA_STATUS_LABEL[event.status]) : event.status} variant={event.status === 'OVERDUE' ? 'danger' : event.status === 'ACTIVE' ? 'info' : 'brand'} />
              </View>
              <Text style={{ color: colors.textSecondary, fontSize: 12 }}>
                {event.instructions} {tr('Deadline: {date}', { date: event.deadline_date })}
              </Text>
              <ExplainToggle explanation={event.explanation} />
            </View>
          ))}
          <Button
            title={remindersOn ? tr('Turn reminders off') : tr('Remind me before each deadline')}
            onPress={toggleReminders}
            variant="secondary"
          />
          <Text style={{ color: colors.textSecondary, fontSize: 12, marginTop: spacing.xs }} accessibilityLiveRegion="polite">
            {reminderNote ?? tr('Reminders stay on this phone. They show a date, never your health details.')}
          </Text>
        </Card>
      )}

      {/* ADR-011: the denial turns on clinical judgment (machine-derived signal only). */}
      {result?.clinical_review?.requires_clinical_interpretation && (
        <Card style={{ marginVertical: spacing.sm }}>
          <View style={{ flexDirection: 'row', gap: spacing.xs, flexWrap: 'wrap' }}>
            <Badge label={tr('Clinical review required')} variant="warning" />
            <Badge label={tr('Machine-derived')} variant="info" />
          </View>
          {result.clinical_review.reasons.map((reason) => (
            <Text key={reason} style={{ color: colors.textPrimary, fontSize: typography.sizes.sm, marginTop: spacing.xs }}>
              • {reason}
            </Text>
          ))}
          <Text style={{ color: colors.textSecondary, fontSize: typography.sizes.xs, marginTop: spacing.xs }}>
            {result.clinical_review.note}
          </Text>
          {!caseId && (
            <Text style={{ color: colors.textSecondary, fontSize: typography.sizes.xs, marginTop: spacing.xs }}>
              {tr('Scan your denial letter to create a case, then request a statement from a named doctor here.')}
            </Text>
          )}
        </Card>
      )}
      {/* Also without a check on this visit: the insurer's reply usually comes days later. */}
      {((result && analysedFacts) || appealFacts(saved)) && (
        <DisputePath
          key={`${caseId ?? ''}:${result ? JSON.stringify(analysedFacts) : ''}`}
          saved={saved}
          checkedNow={result ? (analysedFacts as AppealFacts) : null}
          sentOn={startDate}
          onKeep={keepFromDispute}
          language={language}
        />
      )}
      {caseId && <PaperReader key={`paper-${caseId}`} caseId={caseId} onKept={paperKept} />}
      {caseId && <ClaimDetailsCard caseId={caseId} facts={saved} categoryLabels={categoryLabels} onChange={setSaved} />}
      {caseId && <ActionTracker caseId={caseId} module="bimanyay" />}
      {result && (
        <ClinicalReviewCard
          caseId={caseId}
          sourceModule="bimanyay"
          trigger={result.clinical_review?.requires_clinical_interpretation ? 'DENIAL_CATEGORY' : 'MANUAL'}
          recommendationReason={result.clinical_review?.reasons.join(' ') || null}
          insurerName={insurerName}
          processing={processing}
        />
      )}
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: { flex: 1 },
  content: { paddingBottom: 40 },
  header: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 },
  title: { fontWeight: '700' },
  desc: { lineHeight: 22 },
  cardTitle: { fontWeight: '600', fontSize: 16 },
  input: { borderWidth: 1, borderRadius: 8, padding: 10, fontSize: 14, marginBottom: 8 },
  halfInput: { flex: 1, minWidth: 0, marginRight: 8 },
  row: { flexDirection: 'row', alignItems: 'center', gap: 4 },
  timelineItem: { borderLeftWidth: 3, paddingLeft: 10, paddingVertical: 8, marginBottom: 6 },
});
