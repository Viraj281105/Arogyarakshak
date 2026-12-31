import React from 'react';
import { Alert, Linking, Platform, Text, View } from 'react-native';
import { Button, Card } from '../../components';
import { CardTitle, Notice } from '../../components/Notice';
import { JAN_AUSHADHI, janAushadhiText } from '../../services/janAushadhi';
import { useTheme } from '../../theme';
import { tr, useTranslation } from '../../translations/tr';

const open = (url: string) => void Linking.openURL(url).catch(() => Alert.alert(url));

/** Where to look for a cheaper generic. Nothing the person typed is sent with these links. */
export const JanAushadhi: React.FC<{ medicine?: string }> = ({ medicine }) => {
  useTranslation();
  const { colors, spacing } = useTheme();
  const text = janAushadhiText(tr, medicine);
  const line = { color: colors.textPrimary, fontSize: 13, lineHeight: 20 };
  return (
    <Card style={{ marginBottom: spacing.md }}>
      <CardTitle>{text.title}</CardTitle>
      <View style={{ gap: 8, marginTop: 8 }}>
        <Text style={line}>{text.what}</Text>
        <Text style={line}>{text.how}</Text>
        <Notice>{text.limits}</Notice>
        <Button title={tr('Open Jan Aushadhi Sugam')} variant="secondary" size="sm" onPress={() => open(Platform.OS === 'ios' ? JAN_AUSHADHI.iphone : JAN_AUSHADHI.android)} />
        <Button title={tr('Call 1800-180-8080 (toll-free)')} variant="secondary" size="sm" onPress={() => open(JAN_AUSHADHI.phone)} />
        <Button title={tr("The government's reply")} variant="secondary" size="sm" onPress={() => open(JAN_AUSHADHI.release)} />
      </View>
    </Card>
  );
};
