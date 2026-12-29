import React from 'react';
import { Text, View } from 'react-native';
import { Badge, Card, Notice } from '../../components';
import { CardTitle } from '../../components/Notice';
import { sourceKey, type SchemeAnswer } from '../../services/household';
import { BECAUSE, NEWER_THAN_APP, OUTCOME, SCHEME, STEP, WARNING, wordFor } from '../../services/schemeWords';
import { useTheme, font } from '../../theme';
import { tr, useTranslation } from '../../translations/tr';
import { SourceLink } from './SourceLink';

/** One card for each scheme: the answer, why, and for an open one the single step that can decide it. */
export const SchemeAnswers: React.FC<{ schemes: SchemeAnswer[] }> = ({ schemes }) => {
  useTranslation();
  const { colors, spacing } = useTheme();
  const text = [font('sans', '400'), { fontSize: 14, lineHeight: 21, color: colors.textPrimary }];
  return (
    <>
      {schemes.map((s) => {
        const name = wordFor(SCHEME, s.key);
        const outcome = wordFor(OUTCOME, s.outcome);
        return (
          <Card key={s.key} style={{ marginBottom: spacing.sm }}>
            <CardTitle>{name ? tr(name) : s.scheme_name}</CardTitle>
            <View style={{ flexDirection: 'row', marginBottom: spacing.xs }}>
              <Badge label={tr(outcome?.label ?? NEWER_THAN_APP)} variant={outcome?.badge ?? 'info'} />
            </View>
            <Text style={text}>{tr(wordFor(BECAUSE, s.because) ?? NEWER_THAN_APP)}</Text>
            {s.warning && <Notice>{tr(wordFor(WARNING, s.warning) ?? NEWER_THAN_APP)}</Notice>}
            {s.step && (
              <View style={{ marginTop: spacing.sm }}>
                <Text style={text}>
                  <Text style={font('sans', '700')}>{tr('Do this next:')}</Text> {tr(wordFor(STEP, s.step) ?? NEWER_THAN_APP)}
                </Text>
                {s.step_link && <SourceLink source={s.step_link} />}
              </View>
            )}
            <Text style={[font('sans', '400'), { fontSize: 13, lineHeight: 19, color: colors.textSecondary, marginTop: spacing.sm }]}>{tr('Source:')}</Text>
            {s.sources.map((source) => <SourceLink key={sourceKey(source)} source={source} />)}
          </Card>
        );
      })}
    </>
  );
};
