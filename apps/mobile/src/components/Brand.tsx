import React from 'react';
import { Image, StyleSheet, Text, View } from 'react-native';
import { EMBLEM_IMAGES } from '../icons/images';
import { useTheme, font } from '../theme';

/**
 * The web app's emblem (shield, leaves, figure, cross) as a small pre-rendered PNG, one per theme.
 * Decorative: the wordmark beside it, or the caller's label, carries the name.
 */
export function Emblem({ size = 36 }: { size?: number }) {
  const { isDark } = useTheme();
  return (
    <Image
      accessible={false}
      importantForAccessibility="no-hide-descendants"
      accessibilityElementsHidden
      aria-hidden
      source={isDark ? EMBLEM_IMAGES.dark : EMBLEM_IMAGES.light}
      fadeDuration={0}
      resizeMode="contain"
      style={{ width: size, height: size }}
    />
  );
}

// The product name is not translated (the Devanagari line beside it is the transliteration).
const NAME_FIRST = 'Arogya';
const NAME_SECOND = 'Rakshak';

/**
 * Emblem + "Arogya" (800) "Rakshak" (600) + the Devanagari line, as on the web header. `ink`/`sub`
 * let a dark panel draw it in light text.
 */
export function Wordmark({
  size = 36,
  ink,
  sub,
  subline = true,
}: {
  size?: number;
  /** Text colours; default to the theme's. Pass light ones for use on the dark forest panels. */
  ink?: string;
  sub?: string;
  subline?: boolean;
}) {
  const { colors } = useTheme();
  ink = ink ?? colors.textPrimary;
  sub = sub ?? colors.textMuted;
  return (
    <View
      accessible
      accessibilityRole="header"
      accessibilityLabel="ArogyaRakshak"
      style={[styles.row, { gap: Math.round(size * 0.3) }]}
    >
      <Emblem size={size} />
      <View style={styles.text}>
        <Text numberOfLines={1} style={[font('display', '800'), { fontSize: Math.round(size * 0.5), lineHeight: Math.round(size * 0.58), letterSpacing: -0.4, color: ink }]}>
          {NAME_FIRST}<Text style={font('display', '600')}>{NAME_SECOND}</Text>
        </Text>
        {subline ? (
          <Text numberOfLines={1} style={{ fontSize: Math.max(11, Math.round(size * 0.3)), lineHeight: Math.round(size * 0.42), color: sub }}>
            आरोग्यरक्षक
          </Text>
        ) : null}
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  row: { flexDirection: 'row', alignItems: 'center', flexShrink: 1 },
  text: { flexShrink: 1 },
});
