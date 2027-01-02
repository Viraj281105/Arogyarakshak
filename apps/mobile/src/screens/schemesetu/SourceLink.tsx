import React from 'react';
import { Alert, Linking, Pressable, Text } from 'react-native';
import { sourceName, type Source } from '../../services/household';
import { useTheme, font } from '../../theme';
import { tr, useTranslation } from '../../translations/tr';

/** Opens the official page in the phone's browser; shows its address when no browser opens. */
export const SourceLink: React.FC<{ source: Source }> = ({ source }) => {
  useTranslation();
  const { colors } = useTheme();
  const name = sourceName(source, tr);
  return (
    <Pressable
      onPress={() => void Linking.openURL(source.url).catch(() => Alert.alert(name, source.url))}
      accessibilityRole="link"
      style={{ minHeight: 44, justifyContent: 'center' }}
    >
      <Text style={[font('sans', '600'), { fontSize: 13, lineHeight: 19, color: colors.textLink }]}>{name}{source.page_warning ? ` (${tr('May be out of date')})` : ''}</Text>
    </Pressable>
  );
};
