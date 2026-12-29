import React from 'react';
import { View } from 'react-native';
import { Button, Notice } from '../../components';
import type { QueuedAction } from '../../services/offlineQueue';
import { tr, useTranslation } from '../../translations/tr';

interface Props {
  sheets: readonly QueuedAction[];
  caseId: string | null;
  /** Puts the values of the sheet back into the empty boxes, and forgets the sheet. */
  onUse: (sheet: QueuedAction) => void;
  onRemove: (sheet: QueuedAction) => void;
}

function about({ stopped, needsReauth }: QueuedAction): string {
  if (stopped === 'refused') return tr('A cashless sheet that waited on this phone was not made. Every value now needs your yes. Check each box below and make the sheet again.');
  if (stopped || needsReauth) return tr('A cashless sheet that waited on this phone could not be sent. Check each box below and make the sheet again.');
  return tr('A cashless sheet waits on this phone. It is sent when the connection is back.');
}

/** Sheets that were not made yet. One that was refused stays here until the person has read it: it is never dropped silently. */
export const WaitingSheets: React.FC<Props> = ({ sheets, caseId, onUse, onRemove }) => {
  useTranslation();
  return (
    <>
      {sheets.map((sheet) => {
        const failed = !!sheet.stopped || !!sheet.needsReauth;
        const isOpenCase = sheet.payload?.caseId === caseId;
        return (
          <View key={sheet.id} style={{ marginBottom: 12, gap: 4 }}>
            <Notice tone={failed ? 'danger' : 'info'}>
              {failed && !isOpenCase
                ? tr('A cashless sheet that waited on this phone was not made. It belongs to another case: {caseId}.', { caseId: String(sheet.payload?.caseId ?? '') })
                : about(sheet)}
            </Notice>
            {failed && isOpenCase && <Button title={tr('Put back what I entered then')} size="sm" variant="secondary" onPress={() => onUse(sheet)} />}
            <Button title={failed ? tr('Remove this message') : tr('Do not send it')} size="sm" variant="outline" onPress={() => onRemove(sheet)} />
          </View>
        );
      })}
    </>
  );
};
