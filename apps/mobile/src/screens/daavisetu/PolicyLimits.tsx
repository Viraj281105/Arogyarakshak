import React, { useRef, useState } from 'react';
import { AccessibilityInfo, StyleSheet, View } from 'react-native';
import { Button, Card, CardTitle, Field, fromCase, Notice, PaperSource, Small, Strong, TickRow } from '../../components';
import { useClaimFacts } from '../../hooks/useClaimFacts';
import { useLanguage } from '../../hooks/useLanguage';
import { usePaper } from '../../hooks/usePaper';
import { FIELD_LABEL, PAPER_PROBLEMS, readPaper, shownValue, type PaperRead } from '../../services/casePaper';
import {
  checkCoverage, findingText, knownPlan, NOTHING_PLANNED, notOnPaper, OUTCOME, PLAN_ANSWERS, PLAN_FIELDS, PLAN_QUESTIONS, policyRows, readPlan, severalValues, TOPIC, wordsOf,
  type CoverageCheck, type PolicyRow, type TypedPlan,
} from '../../services/coverage';
import type { ClaimFact } from '../../shared/api-client';
import { useTheme } from '../../theme';
import { tr } from '../../translations/tr';
import { Choice } from '../bimanyay/RejectionQuestions';
import { PaperNotes, PaperWords } from '../tracking/PaperReader';

/** Reads the policy schedule, asks for the plan, and says what the policy may not pay (plan item P5, ADR-083). Nothing is saved. */
export const PolicyLimits: React.FC<{ caseId: string; cost: string }> = ({ caseId, cost }) => {
  useLanguage();
  const { spacing } = useTheme();
  const { saved } = useClaimFacts(caseId);
  const [open, setOpen] = useState(false);
  const paper = usePaper<PaperRead>(
    (file, options) => readPaper(caseId, 'policy_schedule', file, options),
    PAPER_PROBLEMS,
    () => AccessibilityInfo.announceForAccessibility(tr('What we read. Check it against your paper')),
  );
  return (
    <Card style={{ marginBottom: spacing.md, gap: spacing.xs }}>
      <CardTitle>{tr('Limits in your policy')}</CardTitle>
      <Small>{tr('Before you are admitted: compare the sum insured, room limit, co-payment and waiting periods of your policy with your plan. Each warning shows the words of your policy.')}</Small>
      {!open ? (
        <Button title={tr('Check my policy')} variant="secondary" onPress={() => setOpen(true)} />
      ) : (
        <PaperSource paper={paper} reading={tr('Reading your paper. A long file or a photo can take a minute.')} promise={tr('We do not keep your policy. It is read and then discarded.')} />
      )}
      {paper.phase.name === 'done' && (
        <>
          <Strong header>{tr('What we read. Check it against your paper')}</Strong>
          <PolicyCheck read={paper.phase.answer} cost={cost} facts={saved} />
        </>
      )}
    </Card>
  );
};

const PolicyCheck: React.FC<{ read: PaperRead; cost: string; facts: readonly ClaimFact[] }> = ({ read, cost, facts }) => {
  const { language } = useLanguage();
  const { colors, spacing } = useTheme();
  const rows = policyRows(read);
  const [ticked, setTicked] = useState<readonly string[]>([]);
  // What the person types here wins over what the case holds, also when they empty a field.
  const [entered, setEntered] = useState<Partial<TypedPlan>>({ estimated_cost: cost });
  const known = knownPlan(facts);
  const typed: TypedPlan = { ...NOTHING_PLANNED, ...known, ...entered };
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [check, setCheck] = useState<CoverageCheck | null>(null);
  // An answer about ticks or a plan that changed meanwhile is not shown.
  const asked = useRef(0);
  if (!read.reading) return <Notice>{tr('We could not read this file. Try the PDF you were sent, or a clearer photo in good light.')}</Notice>;

  const show = (value: string, kind: 'text' | 'date' | 'amount' | 'years') => shownValue(value, kind, `${language}-IN`);
  const { plan, wrong } = readPlan(typed);
  const changed = () => {
    asked.current += 1;
    setCheck(null);
    setBusy(false);
    setError(null);
  };
  const tick = (id: string, on: boolean) => {
    setTicked((now) => (on ? [...now, id] : now.filter((x) => x !== id)));
    changed();
  };
  const enter = (key: keyof TypedPlan, value: string) => {
    setEntered((now) => ({ ...now, [key]: value }));
    changed();
  };
  const compare = async () => {
    const mine = ++asked.current;
    setBusy(true);
    setError(null);
    try {
      const answer = await checkCoverage({ policy: rows.filter((r) => ticked.includes(r.id)).map((r) => r.words), plan });
      if (asked.current !== mine) return;
      setCheck(answer);
      AccessibilityInfo.announceForAccessibility(tr('What your policy says about this stay'));
    } catch (e) {
      if (asked.current === mine) setError((e as Error).message);
    } finally {
      if (asked.current === mine) setBusy(false);
    }
  };

  const item = (row: PolicyRow) => {
    const label = row.kind === 'treatment' ? row.label : tr(row.label);
    return (
      <View key={row.id} style={[styles.box, { borderColor: colors.borderSubtle, gap: spacing.xs }]}>
        <Small>{label}</Small>
        <Strong>{row.kind === 'treatment' ? row.words.value : show(row.words.value, row.kind)}</Strong>
        <PaperWords quote={row.words.quote} value={row.words.value} page={row.words.page} />
        <TickRow
          label={row.kind === 'treatment' ? tr('This limit is for my treatment') : tr('This is what my paper says')}
          about={label}
          checked={ticked.includes(row.id)}
          disabled={false}
          onChange={(on) => tick(row.id, on)}
        />
      </View>
    );
  };
  const treatments = rows.filter((r) => r.kind === 'treatment');
  const missing = notOnPaper(read);
  return (
    <>
      <PaperNotes read={read} show={show} />
      {severalValues(read).map((f) => (
        <Small key={f.name} tone="warning">
          {`${tr(FIELD_LABEL[f.name])}: ${tr('The paper gives more than one: {values}', { values: (f.fact.candidates ?? []).map((v) => show(v, f.kind)).join(' / ') })}. ${tr('Ask the insurer which one counts. We do not use it here.')}`}
        </Small>
      ))}
      {missing.length > 0 && <Small>{tr('Not found on this paper: {names}. That does not mean that it is missing; look yourself.', { names: missing.map((f) => tr(FIELD_LABEL[f.name])).join(', ') })}</Small>}
      {rows.length === 0 ? (
        <Notice>{tr('We found no limits on this paper. Try the policy schedule, or read the limits in your policy yourself.')}</Notice>
      ) : (
        <>
          <Small>{tr('Tick what is right. Only ticked values are compared.')}</Small>
          {rows.filter((r) => r.kind !== 'treatment').map(item)}
          {treatments.length > 0 && <Strong header>{tr('Limits for single treatments')}</Strong>}
          {treatments.map(item)}

          <Strong header>{tr('Your planned stay')}</Strong>
          <Small>{tr('Fill in what you know. An empty box means that you do not know it yet. Nothing here is saved.')}</Small>
          {PLAN_FIELDS.map(({ key, type, label }) => (
            <View key={key}>
              <Field
                label={fromCase(tr(label), typed[key] === known[key])}
                value={typed[key]}
                onChangeText={(value) => enter(key, value)}
                {...(type === 'date' ? { placeholder: '2027-01-31', maxLength: 10 } : { keyboardType: 'decimal-pad' })}
              />
              {wrong.includes(key) && <Small tone="danger">{type === 'date' ? tr('Write the date as YYYY-MM-DD, for example 2027-01-31.') : tr('Type a number, for example 5000.')}</Small>}
            </View>
          ))}
          {PLAN_QUESTIONS.map(({ key, label }) => (
            <View key={key}>
              <Strong>{fromCase(tr(label), typed[key] === known[key])}</Strong>
              <Choice options={PLAN_ANSWERS.map(([value, name]) => [value, tr(name)])} value={typed[key]} onPick={(value) => enter(key, value)} />
            </View>
          ))}
          <Button title={busy ? tr('Comparing…') : tr('Compare with my policy')} loading={busy} disabled={busy || ticked.length === 0 || wrong.length > 0} onPress={() => void compare()} />
          {ticked.length === 0 && <Small>{tr('Tick at least one value first.')}</Small>}
          {error && <Notice tone="danger">{tr(error)}</Notice>}
          {check && <Findings check={check} day={(iso) => show(iso, 'date')} />}
        </>
      )}
    </>
  );
};

const TONE = { warning: 'warning', check: 'info', fits: 'success' } as const;

const Findings: React.FC<{ check: CoverageCheck; day: (iso: string) => string }> = ({ check, day }) => {
  useLanguage();
  const { colors, spacing } = useTheme();
  return (
    <>
      <Strong header>{tr('What your policy says about this stay')}</Strong>
      {(['warning', 'check', 'fits'] as const).map((outcome) => {
        const findings = check.findings.filter((f) => f.outcome === outcome);
        if (findings.length === 0) return null;
        return (
          <View key={outcome} style={{ gap: spacing.xs }}>
            <Notice tone={TONE[outcome]}>{`${tr(OUTCOME[outcome])}: ${findings.length}`}</Notice>
            {findings.map((finding, i) => (
              <View key={i} style={[styles.box, { borderColor: colors.borderSubtle }]}>
                <Strong>{tr(TOPIC[finding.topic])}</Strong>
                {findingText(tr, finding, day).map((line) => <Small key={line} tone="plain">{line}</Small>)}
                <Small>{tr('What your policy says')}</Small>
                {wordsOf(finding).map((words, j) => <PaperWords key={j} quote={words.quote} page={words.page} />)}
              </View>
            ))}
          </View>
        );
      })}
      {check.not_checked.length > 0 && (
        <Small tone="warning">{tr('Not compared, because no value was ticked for it: {names}. Look for these in your policy yourself.', { names: check.not_checked.map((t) => tr(TOPIC[t])).join(', ') })}</Small>
      )}
      <Small>{tr('This compares your ticked values with your plan. It is not a promise that the insurer will pay. The policy wording can hold more limits than the schedule; ask the insurer in writing before you are admitted.')}</Small>
    </>
  );
};

const styles = StyleSheet.create({
  box: { borderWidth: 1, borderRadius: 10, padding: 12, marginBottom: 8 },
});
