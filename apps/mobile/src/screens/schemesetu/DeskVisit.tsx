import React, { useState } from 'react';
import { Text, View } from 'react-native';
import { Button, Card } from '../../components';
import { CardTitle } from '../../components/Notice';
import type { HouseholdCheckResult } from '../../services/household';
import { ASK, CARRY, IN_WRITING, NEWER_THAN_APP, PLACE, SCHEME, wordFor } from '../../services/schemeWords';
import { useTheme, font } from '../../theme';
import { tr, useTranslation } from '../../translations/tr';
import { SourceLink } from './SourceLink';

/** What to carry, what to ask, and what to do when refused. Only papers and places an official source names. */
export const DeskVisit: React.FC<{ check: HouseholdCheckResult }> = ({ check }) => {
  useTranslation();
  const { colors, spacing } = useTheme();
  const [refused, setRefused] = useState(false);
  const { ask_in_writing, rules_to_show, where_to_go } = check.if_refused;
  const text = [font('sans', '400'), { fontSize: 14, lineHeight: 21, color: colors.textPrimary, marginBottom: spacing.xs }];
  const strong = [font('sans', '700'), { fontSize: 14, lineHeight: 21, color: colors.textPrimary }];
  const small = [font('sans', '400'), { fontSize: 13, lineHeight: 19, color: colors.textSecondary, marginBottom: spacing.sm }];
  const say = (words: Readonly<Record<string, string>>, key: string) => tr(wordFor(words, key) ?? NEWER_THAN_APP);

  return (
    <>
      <Card style={{ marginBottom: spacing.sm }}>
        <CardTitle>{tr('What to carry')}</CardTitle>
        {check.carry.map((item) => {
          const words = wordFor(CARRY, item.key);
          return (
            <View key={item.key}>
              <Text style={strong}>{tr(words?.what ?? NEWER_THAN_APP)}</Text>
              {words && <Text style={small}>{tr(words.why)}</Text>}
              <SourceLink source={item.source} />
            </View>
          );
        })}
        <Text style={small}>{tr('This list has only papers that an official source we have read names, so it is not complete. Ask the desk what else it needs before you travel, if you can.')}</Text>
        <CardTitle>{tr('Ask at the desk')}</CardTitle>
        {check.ask_at_desk.map((key, i) => <Text key={key} style={text}>{i + 1}. {say(ASK, key)}</Text>)}
      </Card>

      <Card style={{ marginBottom: spacing.sm }}>
        <Button title={tr('If the desk says no')} variant="outline" accessibilityState={{ expanded: refused }} onPress={() => setRefused(!refused)} />
        {refused && (
          <View style={{ marginTop: spacing.sm }}>
            <Text style={strong}>{tr('Ask them to write down:')}</Text>
            {ask_in_writing.map((key) => <Text key={key} style={text}>• {say(IN_WRITING, key)}</Text>)}
            {rules_to_show.length > 0 && <Text style={strong}>{tr('Show them the official source that covers you:')}</Text>}
            {rules_to_show.map((r) => (
              <View key={r.scheme}>
                <Text style={text}>• {say(SCHEME, r.scheme)}</Text>
                <SourceLink source={r.source} />
              </View>
            ))}
            <Text style={strong}>{tr('Then:')}</Text>
            {where_to_go.map((p) => (
              <View key={p.key}>
                <Text style={text}>• {say(PLACE, p.key)}</Text>
                {p.link && <SourceLink source={p.link} />}
              </View>
            ))}
            <Text style={small}>{tr('The official sources we read give no time limit for a complaint, so ask the desk.')}</Text>
          </View>
        )}
      </Card>
    </>
  );
};
