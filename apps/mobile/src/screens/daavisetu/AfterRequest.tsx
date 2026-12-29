import React, { useState } from 'react';
import { Text } from 'react-native';
import { Button, Card, CardTitle } from '../../components';
import { useTheme, font } from '../../theme';
import { msg, tr, useTranslation } from '../../translations/tr';
import { Choice } from '../bimanyay/RejectionQuestions';
import { InsurerQuestion } from './InsurerQuestion';
import { RequestRefused } from './RequestRefused';

const ANSWERED: ['question' | 'refused', string][] = [['question', msg('They asked a question')], ['refused', msg('They refused the request')]];

/** What to do when the insurer or TPA answered the request with a question or a refusal. */
export const AfterRequest: React.FC<{ caseId: string; onHandedOver: () => void }> = ({ caseId, onHandedOver }) => {
  useTranslation();
  const { colors, spacing } = useTheme();
  const [open, setOpen] = useState<string | null>(null);
  return (
    <Card style={{ marginBottom: spacing.md }}>
      <CardTitle>{tr('After the request was sent')}</CardTitle>
      <Text style={[font('sans', '400'), { fontSize: 13, lineHeight: 19, color: colors.textSecondary, marginBottom: spacing.sm }]}>
        {tr('The insurer or TPA may ask a question or refuse. Get a draft reply, or take the refusal to BimaNyay.')}
      </Text>
      {open === null ? (
        <Button title={tr('They answered the request')} variant="secondary" onPress={() => setOpen('question')} />
      ) : (
        <>
          <Choice options={ANSWERED.map(([value, label]) => [value, tr(label)])} value={open} onPick={setOpen} />
          {open === 'question' ? <InsurerQuestion caseId={caseId} /> : <RequestRefused caseId={caseId} onHandedOver={onHandedOver} />}
        </>
      )}
    </Card>
  );
};
