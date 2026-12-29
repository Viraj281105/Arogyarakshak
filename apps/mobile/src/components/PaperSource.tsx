import React from 'react';
import { View } from 'react-native';
import type { PaperReading } from '../hooks/usePaper';
import { useTheme } from '../theme';
import { tr, useTranslation } from '../translations/tr';
import { Button } from './Button';
import { Notice } from './Notice';
import { Small } from './Words';

interface Props {
  paper: PaperReading<unknown>;
  /** What is shown while the paper is read. */
  reading: string;
  /** What happens to the paper. */
  promise: string;
  disabled?: boolean;
}

/** The two ways to hand a paper over, and how the reading goes. */
export const PaperSource: React.FC<Props> = ({ paper: { phase, choose, photograph, retry }, reading, promise, disabled = false }) => {
  useTranslation();
  const { spacing } = useTheme();
  const off = disabled || phase.name === 'reading';
  return (
    <View style={{ gap: spacing.sm }}>
      <Small>{promise}</Small>
      <Button title={tr('Choose a file (PDF, photo or text)')} variant="secondary" disabled={off} onPress={choose} />
      <Button title={tr('Photograph one page')} variant="secondary" disabled={off} onPress={photograph} />
      <View accessibilityLiveRegion="polite">
        {phase.name === 'reading' && (
          <Notice tone="info">
            {phase.wait ? tr('The reader is busy with another paper. Trying again in {seconds} seconds (attempt {attempt} of {attempts}).', { ...phase.wait }) : reading}
          </Notice>
        )}
        {phase.name === 'error' && <Notice tone="danger">{tr(phase.error.message, phase.error.vars)}</Notice>}
      </View>
      {phase.name === 'error' && phase.canRetry && <Button title={tr('Try again')} disabled={disabled} onPress={retry} />}
    </View>
  );
};
