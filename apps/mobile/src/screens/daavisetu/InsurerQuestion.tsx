import React, { useState } from 'react';
import { AccessibilityInfo, Share, StyleSheet, Text, TextInput, View } from 'react-native';
import { api, type ApiError, type InsurerQuestionReply } from '../../api';
import { Button, Notice, TickRow } from '../../components';
import { useTheme, font } from '../../theme';
import { msg, tr, useTranslation } from '../../translations/tr';

type Topic = InsurerQuestionReply['topics'][number];
const TOPIC_LABEL: Record<Topic, string> = {
  policy: msg('Patient or policy details'),
  hospital: msg('The hospital'),
  diagnosis: msg('What the illness is'),
  why_treatment: msg('Why this treatment is needed'),
  history: msg('Past illness or treatment'),
  reports: msg('Test reports'),
  cost: msg('The cost'),
};
const TOPICS = Object.keys(TOPIC_LABEL) as Topic[];

/** What answers one topic, as sentences. */
function lines(a: InsurerQuestionReply['answers'][number]): string[] {
  return [
    ...a.details.map((d) => tr('Confirmed by you: {value}', { value: d.value })),
    ...(a.missing.length > 0 ? [tr('Some details are not confirmed yet. Fill them in the draft.')] : []),
    ...a.documents.map((d) =>
      d.found
        ? tr('{document}: your uploads mention this. Check that you have it, and attach it.', { document: d.label })
        : tr('{document}: not seen in your uploads. Ask the hospital for it.', { document: d.label }),
    ),
    ...(a.hospital_must_add ? [tr('The hospital must add a break-up of the cost.')] : []),
    ...(a.doctor_must_answer ? [tr('Only the treating doctor can answer this. Ask for a signed note.')] : []),
  ];
}

/** Lists what answers the insurer's question and drafts a reply for the hospital desk. Sends nothing. */
export const InsurerQuestion: React.FC<{ caseId: string }> = ({ caseId }) => {
  useTranslation();
  const { colors, spacing } = useTheme();
  const [question, setQuestion] = useState('');
  const [topics, setTopics] = useState<Topic[]>([]);
  const [reply, setReply] = useState<InsurerQuestionReply | null>(null);
  const [draft, setDraft] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const small = [font('sans', '400'), { fontSize: 13, lineHeight: 19, color: colors.textSecondary }];
  const strong = [font('sans', '600'), { fontSize: 14, lineHeight: 20, color: colors.textPrimary }];
  const input = [styles.input, { color: colors.textPrimary, borderColor: colors.borderSubtle }];

  const ask = async () => {
    setBusy(true);
    setError(null);
    try {
      const answer = await api.daavisetu.answerInsurer(caseId, { question: question.trim(), ...(topics.length > 0 ? { topics } : {}) });
      setReply(answer);
      setTopics(answer.topics);
      setDraft(answer.draft);
      AccessibilityInfo.announceForAccessibility(tr('The draft is ready below.'));
    } catch (e) {
      setError((e as ApiError).detail || tr('Something went wrong'));
    } finally {
      setBusy(false);
    }
  };

  return (
    <View style={{ gap: spacing.xs }}>
      <Text style={strong}>{tr('What did the insurer or TPA ask?')}</Text>
      <TextInput
        style={[input, styles.tall]}
        multiline
        maxLength={2000}
        accessibilityLabel={tr('What did the insurer or TPA ask?')}
        accessibilityHint={tr('Type it in their words. It is not saved, and nothing is sent.')}
        value={question}
        onChangeText={(text) => {
          setQuestion(text);
          // Topics that came from the old wording must not answer a new question.
          if (reply) {
            setReply(null);
            setTopics([]);
          }
        }}
      />
      <Text style={small}>{tr('Type it in their words. It is not saved, and nothing is sent.')}</Text>
      <Text style={strong}>{tr('What is it about? Leave empty to let the app suggest it.')}</Text>
      {TOPICS.map((topic) => (
        <TickRow key={topic} label={tr(TOPIC_LABEL[topic])} checked={topics.includes(topic)} disabled={busy} onChange={(on) => setTopics((now) => (on ? [...now, topic] : now.filter((x) => x !== topic)))} />
      ))}
      <Button title={busy ? tr('Drafting…') : tr('Draft a reply')} disabled={busy || (!question.trim() && topics.length === 0)} onPress={() => void ask()} />
      {error && <Notice tone="danger">{tr('Could not draft the reply: {error}', { error })}</Notice>}
      {reply && (
        <View style={{ gap: spacing.xs, marginTop: spacing.sm }}>
          {reply.answers.length === 0 && <Text style={small}>{tr('The app could not tell what this is about. Pick a topic above, or write the answer in the draft yourself.')}</Text>}
          {reply.answers.map((a) => (
            <View key={a.topic}>
              <Text style={strong}>{tr(TOPIC_LABEL[a.topic])}</Text>
              {lines(a).map((line) => <Text key={line} style={small}>{`• ${line}`}</Text>)}
            </View>
          ))}
          <Text style={strong}>{tr("Draft for the hospital's insurance desk (in English)")}</Text>
          <TextInput style={[input, styles.draft]} multiline accessibilityLabel={tr("Draft for the hospital's insurance desk (in English)")} value={draft} onChangeText={setDraft} />
          <Text style={small}>{tr('Read it, complete it, and give it to the hospital desk. They send it to the insurer.')}</Text>
          <Button title={tr('Share the draft')} variant="secondary" onPress={() => void Share.share({ message: draft })} />
        </View>
      )}
    </View>
  );
};

const styles = StyleSheet.create({
  input: { borderWidth: 1, borderRadius: 8, padding: 10, fontSize: 14, minHeight: 44, textAlignVertical: 'top' },
  tall: { minHeight: 80 },
  draft: { minHeight: 260 },
});
