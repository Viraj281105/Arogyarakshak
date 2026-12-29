import React, { useState } from 'react';
import { AccessibilityInfo, StyleSheet, View } from 'react-native';
import { Button, Dot, Notice, PaperSource, Quote, Small, Strong, TickRow } from '../../components';
import { usePaper } from '../../hooks/usePaper';
import {
  CHECK_BY_HAND, clauseFieldValue, findPolicyClause, IN_MY_POLICY, insurersClause, POLICY_PROBLEMS, resultSentence, type PolicyClause, type PolicyClauseAnswer,
} from '../../services/policyClause';
import { useTheme } from '../../theme';
import { tr, useTranslation } from '../../translations/tr';

interface Props {
  /** The clause field of the form. */
  clause: string;
  /** The insurer's reason, as the person confirmed or typed it. */
  reason: string;
  /** True when the form's values are saved with a case. */
  savedWithCase: boolean;
  onUse: (clauseField: string) => void;
}

/** The insurer's words beside the policy's own (plan item I5, ADR-066). Optional; it fills nothing by itself. */
export const PolicyClauseCheck: React.FC<Props> = ({ clause, reason, savedWithCase, onUse }) => {
  useTranslation();
  const { colors, spacing } = useTheme();
  const reference = insurersClause(clause);
  const paper = usePaper<{ answer: PolicyClauseAnswer; reference: string }>(
    async (file, options) => ({ answer: await findPolicyClause(file, reference, options), reference }),
    POLICY_PROBLEMS,
    () => AccessibilityInfo.announceForAccessibility(tr('What we found in your policy')),
  );
  // An answer about a clause that the person has changed since is not shown.
  const done = paper.phase.name === 'done' && paper.phase.answer.reference === reference ? paper.phase.answer.answer : null;

  return (
    <View style={[styles.box, { borderColor: colors.borderMedium, gap: spacing.xs }]}>
      <Strong header>{tr('Check this clause in your own policy (optional)')}</Strong>
      <Small>{tr('The letter names {clause}. Upload your policy wording to read that clause beside what the insurer says.', { clause: reference })}</Small>
      <PaperSource paper={paper} reading={tr('Reading your policy. A long file or a photo can take a minute.')} promise={tr('We do not keep your policy. It is read and then discarded.')} disabled={!reference} />
      {done && (
        <>
          <Strong header>{tr('What we found in your policy')}</Strong>
          <Answer answer={done} reference={reference} reason={reason} used={clause} savedWithCase={savedWithCase} onUse={onUse} />
        </>
      )}
    </View>
  );
};

type AnswerProps = { answer: PolicyClauseAnswer; reference: string; reason: string; used: string; savedWithCase: boolean; onUse: (value: string) => void };

const ByHand: React.FC = () => {
  useTranslation();
  return (
    <View>
      <Strong>{tr('What to check by hand:')}</Strong>
      {CHECK_BY_HAND.map((item) => <Dot key={item}>{tr(item)}</Dot>)}
    </View>
  );
};

const Answer: React.FC<AnswerProps> = ({ answer, reference, reason, used, savedWithCase, onUse }) => {
  useTranslation();
  const { result } = answer;
  if (!result) {
    return (
      <>
        <Notice>{tr('We could not read this file. Try the PDF that the insurer sent you, or a clearer photo.')}</Notice>
        <ByHand />
      </>
    );
  }
  const clauses = result.clauses ?? [];
  const pages = result.mentioned_on ?? [];
  return (
    <>
      <Notice tone={result.status === 'found' ? 'success' : 'warning'}>{tr(resultSentence(result))}</Notice>
      {answer.note === 'partial' && (
        <Small tone="warning">{tr('We could read {read} of {total} pages. The clause may also stand on a page we did not read.', { read: answer.pages_read ?? 0, total: answer.pages_total ?? 0 })}</Small>
      )}
      {answer.note === 'low_quality' && <Small tone="warning">{tr('The photo was hard to read, so some words may be wrong. Compare each word with your own copy.')}</Small>}
      {result.title_not_compared && <Small>{tr('We could not compare the name of the clause in the letter with your policy. Compare it yourself.')}</Small>}
      {pages.length > 0 && <Small tone="plain">{tr('Pages of the file to read yourself: {pages}', { pages: pages.join(', ') })}</Small>}
      {result.status === 'not_found' && <ByHand />}
      {clauses.length > 0 && (
        <>
          <Strong>{tr('What the insurer says')}</Strong>
          <Small tone="plain">{reference}</Small>
          {reason.trim() ? <Quote>{reason}</Quote> : null}
          <Strong>{tr('What your policy says')}</Strong>
          {clauses.map((clause, i) => (
            <FoundClause key={i} clause={clause} reference={reference} used={used} savedWithCase={savedWithCase} onUse={onUse} />
          ))}
          {(result.more ?? 0) > 0 && <Small>{tr('Further places that are not shown: {count}', { count: result.more ?? 0 })}</Small>}
        </>
      )}
    </>
  );
};

type FoundClauseProps = { clause: PolicyClause; reference: string; used: string; savedWithCase: boolean; onUse: (value: string) => void };

const FoundClause: React.FC<FoundClauseProps> = ({ clause, reference, used, savedWithCase, onUse }) => {
  useTranslation();
  const { colors, spacing } = useTheme();
  const [checked, setChecked] = useState(false);
  const page = clause.passages[0].page ?? null;
  const value = clauseFieldValue(reference, clause, page === null ? tr(IN_MY_POLICY.noPage) : tr(IN_MY_POLICY.page, { page }));
  return (
    <View style={[styles.box, { borderColor: colors.borderSubtle, gap: spacing.xs }]}>
      <Strong>{clause.heading}</Strong>
      {clause.under ? <Small>{tr('It stands under: {heading}', { heading: clause.under })}</Small> : null}
      {clause.passages.map((passage, i) => (
        <View key={i}>
          <Quote>{passage.text}</Quote>
          {passage.page != null && <Small>{tr('Page {page} of the file', { page: passage.page })}</Small>}
        </View>
      ))}
      {clause.end_unsure && <Small tone="warning">{tr('We are not sure where this clause ends. Read on in your policy.')}</Small>}
      {clause.cut_short && <Small tone="warning">{tr('This clause is long, so only its first part is shown.')}</Small>}
      {value && (
        <>
          <Small>{tr('This would go into the clause field, and into your letter to the insurer:')}</Small>
          <Quote>{value}</Quote>
          <TickRow label={tr('I compared these words with my policy, and this is the clause the insurer means.')} about={clause.heading} checked={checked} disabled={false} onChange={setChecked} />
          {savedWithCase && <Small>{tr('If you use them, these words are saved with your case like the rest of the form. The policy itself is not.')}</Small>}
          <Button title={tr('Use this clause text')} variant="secondary" disabled={!checked || used === value} onPress={() => onUse(value)} />
          <View accessibilityLiveRegion="polite">{used === value ? <Small>{tr('Added to the clause field of the form.')}</Small> : null}</View>
        </>
      )}
    </View>
  );
};

const styles = StyleSheet.create({
  box: { borderWidth: 1, borderRadius: 10, padding: 12, marginBottom: 10 },
});
