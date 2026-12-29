import React from 'react';
import { Pressable, Text, View } from 'react-native';
import { useTheme, font } from '../theme';
import { Icon } from './ui/Icon';

/** One thing to tick, with its words beside it. `about` is read out when the words alone do not say what they mean. */
export const TickRow: React.FC<{ label: string; about?: string; checked: boolean; disabled: boolean; onChange: (checked: boolean) => void }> = ({ label, about, checked, disabled, onChange }) => {
  const { colors } = useTheme();
  return (
    <Pressable
      onPress={() => onChange(!checked)}
      disabled={disabled}
      accessibilityRole="checkbox"
      accessibilityState={{ checked, disabled }}
      accessibilityLabel={about ? `${label}: ${about}` : label}
      style={{ flexDirection: 'row', alignItems: 'center', gap: 10, minHeight: 44 }}
    >
      <View style={{ width: 22, height: 22, borderWidth: 2, borderRadius: 4, borderColor: colors.textSecondary, alignItems: 'center', justifyContent: 'center' }}>
        {checked ? <Icon name={{ image: 'check' }} size={14} color={colors.textPrimary} /> : null}
      </View>
      <Text style={[font('sans', '700'), { flex: 1, fontSize: 14, lineHeight: 20, color: colors.textPrimary }]}>{label}</Text>
    </Pressable>
  );
};
