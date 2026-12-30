import React, { useEffect, useRef, useState } from 'react';
import { View } from 'react-native';
import { Choice, Dot, Notice, PaperSource, Strong } from '../../components';
import { usePaper } from '../../hooks/usePaper';
import { PAPER_PROBLEMS } from '../../services/casePaper';
import { PHOTO_KINDS, PHOTO_PROBLEMS, photoMessages, type PhotoKind, type PhotoMedicine, type PhotoMessage, type PhotoRead } from '../../services/medicineBill';
import { sendPaper } from '../../services/paper';
import { useTheme } from '../../theme';
import { tr, useTranslation } from '../../translations/tr';

const PROBLEMS = { ...PAPER_PROBLEMS, ...PHOTO_PROBLEMS };

/**
 * A photo of one strip or of a printed prescription becomes lines of the bill check (plan item M4, ADR-078). The photo is read and
 * discarded. `onRead` takes the medicines and says how many it had room for; nothing is compared until each value is ticked.
 */
export const PhotoReader: React.FC<{ disabled: boolean; onRead: (medicines: readonly PhotoMedicine[]) => number }> = ({ disabled, onRead }) => {
  useTranslation();
  const { spacing } = useTheme();
  const [kind, setKind] = useState<PhotoKind>('pack');
  const [messages, setMessages] = useState<PhotoMessage[]>([]);
  // The reading takes seconds and lines may be typed meanwhile: hand over to the form as it is then, not as it was at the start.
  const handOver = useRef(onRead);
  useEffect(() => {
    handOver.current = onRead;
  }, [onRead]);

  const paper = usePaper(
    async (photo, options) => ({ kind, read: await sendPaper<PhotoRead>('/api/v1/dawacheck/medicines/read', photo, { kind }, PROBLEMS, options) }),
    PROBLEMS,
    (answer) => setMessages(photoMessages(answer.read, answer.kind, handOver.current(answer.read.medicines ?? []))),
  );

  return (
    <View style={{ gap: spacing.sm }}>
      <Strong header>{tr('Read from a photo')}</Strong>
      <Choice
        label={tr('What does the photo show?')}
        value={kind}
        options={PHOTO_KINDS.map((k) => ({ value: k.value, label: tr(k.label) }))}
        disabled={disabled || paper.phase.name === 'reading'}
        onChange={(value) => setKind((value || 'pack') as PhotoKind)}
      />
      <PaperSource
        paper={paper}
        reading={tr('Reading your photo. This can take a minute.')}
        promise={tr('Photograph one strip, box or bottle on the side with the ingredients and the price, or a printed prescription. Handwriting is not read. We do not keep your photo.')}
        disabled={disabled}
      />
      <View accessibilityLiveRegion="polite" style={{ gap: spacing.sm }}>
        {paper.phase.name === 'done' &&
          messages.map((m) => (
            <View key={m.text}>
              <Notice tone={m.warning ? 'warning' : 'info'}>{tr(m.text, m.vars)}</Notice>
              {m.lines?.map((line, i) => <Dot key={i} tone="plain">{line}</Dot>)}
            </View>
          ))}
      </View>
    </View>
  );
};
