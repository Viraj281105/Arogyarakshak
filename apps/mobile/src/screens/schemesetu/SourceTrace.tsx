import React, { useState } from 'react';
import { Text, View } from 'react-native';
import { Button, Notice } from '../../components';
import { sourceKey, type Source } from '../../services/household';
import { NEWER_THAN_APP, PAGE_WARNING, wordFor } from '../../services/schemeWords';
import { pageWarnings, sourceSays } from '../../shared/api-client';
import { useTheme, font } from '../../theme';
import { tr, useTranslation } from '../../translations/tr';
import { SourceLink } from './SourceLink';

/** Says in full when a page behind the answer changed, went away, or was not looked at for long. Never folded away. */
export const PageWarnings: React.FC<{ pages: Parameters<typeof pageWarnings>[0] }> = ({ pages }) => {
  useTranslation();
  return <>{pageWarnings(pages).map(({ warning, on }) => <Notice key={warning}>{tr(wordFor(PAGE_WARNING, warning) ?? NEWER_THAN_APP, { date: on })}</Notice>)}</>;
};

/** From the answer to its official source: what the page says in plain words, where it stands, and when we last looked (ADR-085). */
export const SourceTrace: React.FC<{ sources: Source[] }> = ({ sources }) => {
  const lang = useTranslation();
  const { colors, spacing } = useTheme();
  const [open, setOpen] = useState(false);
  const small = [font('sans', '400'), { fontSize: 13, lineHeight: 19, color: colors.textSecondary }];
  return (
    <View style={{ marginTop: spacing.sm }}>
      <Button title={tr('Where this answer comes from')} variant="outline" accessibilityState={{ expanded: open }} onPress={() => setOpen(!open)} />
      {open && sources.map((source) => {
        const says = sourceSays(source, lang);
        return (
          <View key={sourceKey(source)} style={{ marginTop: spacing.sm }}>
            {says && <Text style={[font('sans', '400'), { fontSize: 14, lineHeight: 21, color: colors.textPrimary }]}>{says}</Text>}
            <SourceLink source={source} />
            {source.last_looked_on && <Text style={small}>{tr('We last looked at this page on {date}.', { date: source.last_looked_on })}</Text>}
          </View>
        );
      })}
      {open && <Text style={[small, { marginTop: spacing.sm }]}>{tr('This is our summary in plain words, not a quotation. The official page decides.')}</Text>}
    </View>
  );
};
