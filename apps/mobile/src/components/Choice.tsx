import React, { useState } from 'react';
import { StyleSheet, Text, View } from 'react-native';
import { Pressable } from '../motion';
import { useTheme, font } from '../theme';
import { tr, useTranslation } from '../translations/tr';
import { Icon } from './ui/Icon';
import { BottomSheet } from './ui/Overlays';
import { Strong } from './Words';

interface Props {
  label: string;
  value: string;
  options: readonly { value: string; label: string }[];
  onChange: (value: string) => void;
  disabled?: boolean;
}

/** One answer out of a list too long for buttons: the phone's form of a drop-down. "Choose…" takes the answer back. */
export const Choice: React.FC<Props> = ({ label, value, options, onChange, disabled = false }) => {
  useTranslation();
  const { colors } = useTheme();
  const [open, setOpen] = useState(false);
  const none = { value: '', label: tr('Choose…') };
  const shown = options.find((o) => o.value === value) ?? none;

  return (
    <View style={styles.field}>
      <Strong>{label}</Strong>
      <Pressable
        onPress={() => setOpen(true)}
        disabled={disabled}
        accessibilityRole="button"
        accessibilityLabel={`${label}: ${shown.label}`}
        accessibilityState={{ disabled, expanded: open }}
        style={[styles.box, { borderColor: colors.borderMedium }]}
      >
        <Text style={[font('sans', '400'), styles.text, { color: value ? colors.textPrimary : colors.textSecondary }]}>{shown.label}</Text>
        <Icon name={{ image: 'chevron' }} size={16} color={colors.textSecondary} />
      </Pressable>
      <BottomSheet open={open} onClose={() => setOpen(false)} title={label} closeLabel={tr('Close')}>
        {[none, ...options].map((o) => (
          <Pressable
            key={o.value || 'none'}
            onPress={() => {
              setOpen(false);
              if (o.value !== value) onChange(o.value);
            }}
            accessibilityRole="radio"
            accessibilityState={{ checked: o.value === value }}
            style={[styles.option, { borderColor: colors.borderSubtle }]}
          >
            <Text style={[font('sans', o.value === value ? '700' : '400'), styles.text, { color: colors.textPrimary }]}>{o.label}</Text>
            {o.value === value ? <Icon name={{ image: 'check' }} size={16} color={colors.textPrimary} /> : null}
          </Pressable>
        ))}
      </BottomSheet>
    </View>
  );
};

const styles = StyleSheet.create({
  field: { gap: 4, marginBottom: 10 },
  box: { flexDirection: 'row', alignItems: 'center', gap: 8, borderWidth: 1, borderRadius: 8, paddingHorizontal: 10, minHeight: 44 },
  option: { flexDirection: 'row', alignItems: 'center', gap: 8, minHeight: 48, paddingVertical: 8, borderBottomWidth: 1 },
  text: { flex: 1, fontSize: 15, lineHeight: 21 },
});
