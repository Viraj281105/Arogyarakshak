import React from 'react';
import { StyleSheet, Text, View } from 'react-native';
import { useTheme, font, textStyleFor } from '../theme';
import { Icon } from './ui/Icon';

/** Card heading in the web's headline face (script-aware: Devanagari keeps a real weight). */
export function CardTitle({ children, align }: { children: string; align?: 'left' | 'center' }) {
  const { colors } = useTheme();
  return (
    <Text
      accessibilityRole="header"
      style={[
        textStyleFor({ ...font('headline', '700'), fontSize: 16, lineHeight: 22 }, children, '700'),
        { color: colors.textPrimary, textAlign: align, marginBottom: 4 },
      ]}
    >
      {children}
    </Text>
  );
}

type Tone = 'warning' | 'danger' | 'info' | 'success';

/**
 * A boxed message with an icon, in the evidence palette (tone is also in the icon, never colour
 * alone). Replaces bare coloured text that began with an emoji.
 */
export function Notice({ tone = 'warning', children, bold = false }: { tone?: Tone; children: React.ReactNode; bold?: boolean }) {
  const { colors, radii } = useTheme();
  const swatch = {
    warning: { fg: colors.evidenceProvisionalFg, bg: colors.evidenceProvisionalBg, border: colors.evidenceProvisionalBorder, icon: 'warning' as const },
    danger: { fg: colors.evidenceInsufficientEvidenceFg, bg: colors.evidenceInsufficientEvidenceBg, border: colors.evidenceInsufficientEvidenceBorder, icon: 'error' as const },
    info: { fg: colors.evidenceAiGeneratedFg, bg: colors.evidenceAiGeneratedBg, border: colors.evidenceAiGeneratedBorder, icon: 'info' as const },
    success: { fg: colors.evidenceVerifiedFg, bg: colors.evidenceVerifiedBg, border: colors.evidenceVerifiedBorder, icon: 'success' as const },
  }[tone];
  return (
    <View
      accessibilityRole={tone === 'danger' ? 'alert' : undefined}
      style={[styles.box, { backgroundColor: swatch.bg, borderColor: swatch.border, borderRadius: radii.md }]}
    >
      <Icon name={{ image: swatch.icon }} size={16} color={swatch.fg} style={styles.icon} />
      <Text style={[font('sans', bold ? '700' : '500'), styles.text, { color: swatch.fg }]}>{children}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  box: { flexDirection: 'row', gap: 8, borderWidth: 1, padding: 10, marginVertical: 4 },
  icon: { marginTop: 2 },
  text: { flex: 1, fontSize: 13, lineHeight: 19 },
});
