import React, { useState } from 'react';
import { Alert, Linking, Share, StyleSheet, View } from 'react-native';
import { api } from '../../api';
import { Badge, Button, Card, Choice, Dot, Field, Notice, Quote, Small, Strong, TickRow } from '../../components';
import { decided, disputeBody, hearingText, phoneGap, sameAnswers, startForm, type Answer, type DisputeForm, type DisputeGap, type DisputePlan, type Question } from '../../services/dispute';
import { rejectionTypeNames } from '../../services/rejectionWords';
import { STATES } from '../../services/schemeWords';
import { disputeFacts, factValue, followUpBase, type AppealFacts, type ClaimFact, type ClaimFactInput } from '../../shared/api-client';
import { useLanguage } from '../../hooks/useLanguage';
import { useTheme } from '../../theme';
import { msg, tr } from '../../translations/tr';
import { localToday } from './LetterReader';
import { Choice as Buttons, RejectionQuestions } from './RejectionQuestions';

/** IRDAI's official complaint portal. Nothing from the case is sent with the link. */
const BIMA_BHAROSA_URL = 'https://bimabharosa.irdai.gov.in/';

const ANSWERS: [Answer, string][] = [
  ['NOTHING_YET', msg('No answer yet')],
  ['REFUSED', msg('It still refuses the claim')],
  ['PART_PAID', msg('It paid part of the claim')],
  ['ASKED_FOR_PAPERS', msg('It asked for papers')],
  ['PAID', msg('It paid everything')],
];
const YES_NO_UNSURE: [string, string][] = [['unknown', msg('Not sure')], ['yes', msg('Yes')], ['no', msg('No')]];

const GAP: Record<DisputeGap | 'DATE', string> = {
  DATE: msg('Write dates as year-month-day, for example 2026-11-04.'),
  SENT: msg("Enter the date you sent your complaint. The insurer's answer counts as an answer to it."),
  SENT_LATER: msg('The date of your complaint is in the future. Enter it once you have sent the complaint.'),
  ANSWERED: msg("Enter the date you received the insurer's answer."),
  ANSWER_LATER: msg("The date of the insurer's answer is in the future. Check it."),
  ANSWER_TOO_EARLY: msg("The insurer's answer is dated before your complaint. Its first letter is not an answer to your complaint."),
  AMOUNT: msg('Enter the amount as a number, for example 125000.'),
  REASON: msg("Type the insurer's new reason, in the insurer's own words."),
  FIRST_FRAUD: msg("Say whether the insurer's first letter alleged fraud too, so the letter does not call it new when it is not."),
};

type Asked = Exclude<Question, 'complaint_sent_on'>;
const QUESTION: Record<Asked, { field: 'reason' | 'court' | 'repayment' | 'state'; ask: string; options: [string, string][] }> = {
  new_reason: { field: 'reason', ask: msg('Did the insurer give a new reason?'), options: [['same', msg('No, it is the same reason')], ['new', msg('Yes, a new reason')]] },
  repayment_claim_sent: { field: 'repayment', ask: msg('Did you send a claim for repayment?'), options: [['yes', msg('Yes')], ['no', msg('No')]] },
  court_case: { field: 'court', ask: msg('Is the same matter with a court, consumer commission or arbitrator, or was it decided there?'), options: [['yes', msg('Yes')], ['no', msg('No')]] },
  state: { field: 'state', ask: msg('Which state or union territory do you live in?'), options: STATES.map((s): [string, string] => [s, s]) },
};
const LATER = ['repayment_claim_sent', 'court_case', 'state'] as const;

const LETTER: Record<NonNullable<DisputePlan['letters']>[number]['kind'], string> = {
  COMPLAINT: msg('Your complaint to the insurer'),
  BIMA_BHAROSA: msg('Text for the Bima Bharosa portal'),
  INSURER_REPLY: msg('Your letter to the insurer'),
  OMBUDSMAN_STATEMENT: msg('Your statement for the Insurance Ombudsman'),
};

const CONDITION: Record<string, { label: string; variant: 'success' | 'danger' | 'warning' | 'info' }> = {
  met: { label: msg('Met'), variant: 'success' },
  not_met: { label: msg('Not met'), variant: 'danger' },
  unknown: { label: msg('Your answer is missing'), variant: 'warning' },
  note: { label: msg('Please note'), variant: 'info' },
};

const open = (url: string) => void Linking.openURL(url).catch(() => Alert.alert(url));
const share = (message: string) => void Share.share({ message }).catch(() => undefined);

interface Props {
  /** The facts saved with the case, with the values they replaced (ADR-041). */
  saved: ClaimFact[];
  /** The facts checked on this visit, or null when the person came back for the insurer's answer. */
  checkedNow: AppealFacts | null;
  /** The complaint date from the form above, when the person gave one. */
  sentOn: string;
  /** Keeps what was said here and is asked elsewhere too (ADR-084). Called only with facts that are new. */
  onKeep: (facts: ClaimFactInput[]) => void;
  language: string;
}

/** After the first complaint: one next step, its letters and papers, the Ombudsman's conditions and office, and hearing notes (ADR-076). */
export const DisputePath: React.FC<Props> = ({ saved, checkedNow, sentOn, onKeep, language }) => {
  const { t } = useLanguage();
  const { spacing } = useTheme();
  const [opened, setOpened] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [gap, setGap] = useState<DisputeGap | 'DATE' | null>(null);
  const [shown, setShown] = useState<{ plan: DisputePlan; lang: string; answers: DisputeForm } | null>(null);
  const [said, setForm] = useState<DisputeForm | null>(() => {
    const day = sentOn.trim();
    const sent = day > localToday() ? '' : day; // the form above also takes a day still to come
    const start = followUpBase(saved, checkedNow, sent);
    return start && startForm(start.earlier, start.current, sent);
  });
  const form = said && { ...said, state: said.state || factValue(saved, 'home_state') || '' };
  const base = form && followUpBase(saved, checkedNow, form.sentOn);
  if (!form || !base) return null;

  // A changed answer hides the plan, also one that arrives after the change; ticked papers only change what the letters list.
  const plan = shown?.lang === language && sameAnswers(shown.answers, form) ? shown.plan : null;
  const set = <K extends keyof DisputeForm>(key: K, value: DisputeForm[K]) => {
    setForm({ ...form, [key]: value });
    setGap(null);
  };
  const again = decided(form.answer);

  const ask = async (now: DisputeForm) => {
    const from = followUpBase(saved, checkedNow, now.sentOn);
    if (!from) return;
    const missing = phoneGap(from, now, localToday());
    setGap(missing);
    if (missing) return;
    // The plan in view stays, marked as busy, until the one for these answers is here.
    setShown((old) => old && { ...old, answers: now });
    const told = disputeFacts(saved, now, localToday());
    if (told.length > 0) onKeep(told);
    setBusy(true);
    setError(null);
    try {
      const result = await api.bimanyay.dispute(disputeBody(from, now), language);
      setShown({ plan: result, lang: language, answers: now });
    } catch (e) {
      setShown(null);
      setError((e as { message?: string })?.message || tr('Something went wrong'));
    } finally {
      setBusy(false);
    }
  };
  /** An answer to a question goes into the form and asks for the plan again. */
  const reply = (key: (typeof QUESTION)[Asked]['field'], value: string) => {
    const now = { ...form, [key]: value } as DisputeForm;
    setForm(now);
    void ask(now);
  };

  const day = (name: 'sentOn' | 'answerOn' | 'letterDate' | 'wantedBy', label: string) => (
    <Field label={label} hint={tr(GAP.DATE)} value={form[name]} onChangeText={(v) => set(name, v.trim())} keyboardType="numbers-and-punctuation" maxLength={10} />
  );
  const pick = (label: string, options: [string, string][], value: string, onPick: (value: string) => void) => (
    <View style={{ gap: spacing.xs }}>
      <Strong>{label}</Strong>
      <Buttons options={options.map(([id, name]) => [id, tr(name)])} value={value} onPick={onPick} />
    </View>
  );
  const question = (key: Asked) => {
    const { field, ask: label, options } = QUESTION[key];
    return field === 'state' ? (
      <Choice key={key} label={tr(label)} value={form.state} disabled={busy} options={options.map(([value, name]) => ({ value, label: tr(name) }))} onChange={(v) => reply('state', v)} />
    ) : (
      <React.Fragment key={key}>{pick(tr(label), options, form[field], (v) => { if (!busy) reply(field, v); })}</React.Fragment>
    );
  };

  const next = plan?.questions?.[0];
  const given = LATER.filter((key) => key !== next && form[QUESTION[key].field] !== '' && (key !== 'repayment_claim_sent' || base.earlier.denial_category === 'CASHLESS_REFUSED'));
  const papersChanged = plan !== null && plan.papers.some((p) => p.held !== form.held.includes(p.key));

  return (
    <Card style={{ marginBottom: spacing.md, gap: spacing.xs }}>
      <Strong header>{tr('After your complaint: the next step')}</Strong>
      <Small>{tr('Tell us what the insurer answered. You get one next step, the letter for it, the papers to attach, and what the Insurance Ombudsman needs. The day of your complaint, your state and your answer about repayment are kept with your case; the other answers are not.')}</Small>
      {!opened ? (
        <Button title={tr('Show my next step')} variant="secondary" onPress={() => setOpened(true)} />
      ) : (
        <>
          {day('sentOn', tr('Date you sent your complaint to the insurer'))}
          {pick(tr('What did the insurer answer?'), ANSWERS, form.answer, (v) => set('answer', v as Answer))}
          {form.answer !== 'NOTHING_YET' && day('answerOn', tr('Date you received the answer'))}
          {form.answer === 'ASKED_FOR_PAPERS' && (
            <>
              {day('wantedBy', tr('Date by which it wants them (optional)'))}
              <Field label={tr('Papers it asked for, one on each line')} value={form.papers} onChangeText={(v) => set('papers', v)} multiline />
            </>
          )}
          {again && (
            <>
              <Field label={tr('Amount still refused or deducted (₹)')} value={form.denied} onChangeText={(v) => set('denied', v)} keyboardType="numeric" />
              {pick(tr(QUESTION.new_reason.ask), [['', msg('Not sure')], ...QUESTION.new_reason.options], form.reason, (v) => set('reason', v as DisputeForm['reason']))}
              {day('letterDate', tr("Date on the insurer's newest letter (optional)"))}
            </>
          )}
          {again && form.reason === 'new' && (
            <>
              <Field label={tr("The new reason, in the insurer's own words")} value={form.reasonText} onChangeText={(v) => set('reasonText', v)} multiline />
              <Choice label={t.modules.bimanyay.denialCategoryLabel} value={form.category} options={Object.entries(rejectionTypeNames(t.modules.bimanyay)).map(([value, label]) => ({ value, label }))} onChange={(v) => set('category', v || form.category)} />
              {pick(tr('Does the newest letter allege fraud?'), YES_NO_UNSURE, form.fraud, (v) => set('fraud', v))}
              {pick(tr('Does it point to specific policy terms?'), YES_NO_UNSURE, form.clause, (v) => set('clause', v))}
              {base.fromSaved && form.fraud === 'yes' && pick(tr("Did the insurer's first letter allege fraud too?"), YES_NO_UNSURE, form.fraudFirst, (v) => set('fraudFirst', v))}
              <RejectionQuestions type={form.category} answers={form.rejection} onChange={(v) => set('rejection', v)} />
            </>
          )}
          <Button title={busy ? tr('Working it out…') : tr('Show the next step')} loading={busy} disabled={busy} onPress={() => void ask(form)} />
        </>
      )}
      <View accessibilityLiveRegion="polite">
        {gap && <Notice tone="warning">{tr(GAP[gap])}</Notice>}
        {error && <Notice tone="danger">{tr('Could not work out the next step: {error}', { error })}</Notice>}
        {plan && (
          <>
            <Strong header>{tr('Next step: {step}', { step: plan.step.title })}</Strong>
            <Notice tone="info">{plan.step.why}</Notice>
          </>
        )}
      </View>
      {plan && (
        <>
          {plan.step.on && plan.step.on_means ? <Strong>{`${plan.step.on_means}: ${plan.step.on}`}</Strong> : null}
          {plan.new_reason && (
            <>
              <Strong header>{tr('Two reasons, kept apart')}</Strong>
              <Small tone="plain">{tr('First letter: {reason}', { reason: plan.new_reason.first })}</Small>
              <Small tone="plain">{tr('Newest letter: {reason}', { reason: plan.new_reason.now })}</Small>
              {(plan.new_reason.looks_like ?? []).length > 0 && <Small>{tr('The new words read like: {types}. Check the type you chose.', { types: (plan.new_reason.looks_like ?? []).join(', ') })}</Small>}
            </>
          )}
          {next === 'complaint_sent_on' && <Small tone="plain">{tr('Once the complaint is sent, enter its date above and come back here.')}</Small>}
          {next && next !== 'complaint_sent_on' && question(next)}
          {given.map(question)}

          {plan.papers.length > 0 && (
            <>
              <Strong header>{tr('Papers for this step, in this order')}</Strong>
              <Small>{tr('Tick what you have. Only ticked papers are named as enclosed in a letter.')}</Small>
              {plan.papers.map((p) => {
                const held = form.held.includes(p.key);
                return (
                  <View key={p.key}>
                    <TickRow label={p.what} checked={held} disabled={busy} onChange={(on) => set('held', on ? [...form.held, p.key] : form.held.filter((key) => key !== p.key))} />
                    {!held && <Small>{`${tr('Who can give you this: {who}', { who: p.from_whom })}. ${p.how_to_get}`}</Small>}
                  </View>
                );
              })}
              {papersChanged && <Button title={tr('Update the letters with these papers')} variant="secondary" disabled={busy} onPress={() => void ask(form)} />}
            </>
          )}

          {(plan.changes ?? []).length > 0 && <Strong header>{tr('What changed since your first appeal')}</Strong>}
          {(plan.changes ?? []).map((c) => <Dot key={c}>{c}</Dot>)}
          {(plan.no_longer_relied_on ?? []).length > 0 && (
            <>
              <Strong header>{tr('Points from your first appeal that the letter drops')}</Strong>
              <Small>{tr('The facts you now have do not support these, so the letter does not repeat them.')}</Small>
              {(plan.no_longer_relied_on ?? []).map((c) => <Dot key={c}>{c}</Dot>)}
            </>
          )}

          {(plan.letters ?? []).map((letter) => (
            <View key={letter.kind} style={{ gap: spacing.xs }}>
              <Strong header>{tr(LETTER[letter.kind])}</Strong>
              <Quote>{letter.text}</Quote>
              <Button title={tr('Share the letter')} variant="secondary" size="sm" onPress={() => share(letter.text)} />
              {letter.kind === 'BIMA_BHAROSA' && <Button title={tr('Open the Bima Bharosa portal')} variant="secondary" size="sm" onPress={() => open(BIMA_BHAROSA_URL)} />}
            </View>
          ))}
          {(plan.letters ?? []).length > 0 && <Small>{`${tr('Fill in the parts in square brackets yourself.')} ${tr('Drafted by software from what you entered. Review and edit before sending; this is not legal advice.')}`}</Small>}

          <Ombudsman plan={plan} stateGiven={form.state !== ''} />
          {plan.hearing && <Hearing notes={plan.hearing} />}
        </>
      )}
    </Card>
  );
};

/** The Ombudsman's conditions as the rules state them, and the offices for the state the person named. None is chosen for them. */
const Ombudsman: React.FC<{ plan: DisputePlan; stateGiven: boolean }> = ({ plan, stateGiven }) => {
  useLanguage();
  const { colors, spacing } = useTheme();
  const box = [styles.box, { borderColor: colors.borderSubtle, gap: spacing.xs }];
  return (
    <>
      <Strong header>{tr('Can the Insurance Ombudsman take the case?')}</Strong>
      <Small tone="plain">{plan.ombudsman.summary}</Small>
      {plan.ombudsman.conditions.map((c) => (
        <View key={c.key} style={box}>
          <Badge label={tr(CONDITION[c.state].label)} variant={CONDITION[c.state].variant} />
          <Small tone="plain">{c.text}</Small>
          <Small>{tr('Rule {rule}', { rule: c.rule })}</Small>
        </View>
      ))}
      {plan.ombudsman.safer_note ? <Notice tone="warning">{plan.ombudsman.safer_note}</Notice> : null}
      <Small>{plan.ombudsman.source}</Small>
      {stateGiven && (
        <>
          <Strong header>{tr("The Ombudsman's office")}</Strong>
          <Small tone="plain">{plan.office.text}</Small>
          {(plan.office.offices ?? []).map((o) => (
            <View key={o.centre} style={box}>
              <Strong>{o.centre}</Strong>
              {o.part_of_state ? <Small tone="plain">{o.part_of_state}</Small> : null}
              <Small tone="plain">{o.address}</Small>
              <Small tone="plain">{o.phone}</Small>
              <Button title={o.email} variant="secondary" size="sm" onPress={() => open(`mailto:${o.email}`)} />
              {o.area_list_url ? <Button title={tr('Official list of wards and areas')} variant="secondary" size="sm" onPress={() => open(o.area_list_url!)} /> : null}
            </View>
          ))}
          <Small>{tr("Copied from the Council for Insurance Ombudsmen's page on {date}. Offices move, so check the page before you send anything.", { date: plan.office.read_on })}</Small>
          <Button title={tr('Open the official list')} variant="secondary" size="sm" onPress={() => open(plan.office.official_page)} />
        </>
      )}
    </>
  );
};

const Hearing: React.FC<{ notes: NonNullable<DisputePlan['hearing']> }> = ({ notes }) => {
  useLanguage();
  const [opened, setOpened] = useState(false);
  if (!opened) return <Button title={tr('Prepare for the hearing')} variant="secondary" onPress={() => setOpened(true)} />;
  return (
    <>
      <Strong header>{tr('Prepare for the hearing')}</Strong>
      <Small>{notes.about}</Small>
      {notes.sections.map((s) => (
        <View key={s.heading}>
          <Strong header>{s.heading}</Strong>
          {s.lines.map((line) => <Small key={line} tone="plain">{line}</Small>)}
        </View>
      ))}
      <Small>{notes.footer}</Small>
      <Button title={tr('Share my hearing notes')} variant="secondary" onPress={() => share(hearingText(notes))} />
    </>
  );
};

const styles = StyleSheet.create({
  box: { borderWidth: 1, borderRadius: 10, padding: 12, alignItems: 'flex-start' },
});
