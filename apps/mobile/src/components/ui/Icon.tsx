import React from 'react';
import { Image, ImageSourcePropType, StyleSheet, Text, TextStyle } from 'react-native';
import { ACTION_GLYPHS, EVIDENCE_GLYPHS, MODULE_GLYPHS, type ActionIcon, type IconModule } from '../../icons/glyphs';
import { ICON_IMAGES, type IconImageKey } from '../../icons/images';
import { useTheme } from '../../theme';
import type { EvidenceState } from './evidence';

export type IconName =
  | { action: ActionIcon }
  | { module: IconModule }
  | { evidence: EvidenceState }
  | { image: IconImageKey }
  | { glyph: string };

function glyphFor(name: IconName): string {
  if ('action' in name) return ACTION_GLYPHS[name.action];
  if ('module' in name) return MODULE_GLYPHS[name.module];
  if ('evidence' in name) return EVIDENCE_GLYPHS[name.evidence];
  if ('image' in name) return '';
  return name.glyph;
}

/** The line-icon image for a named icon, or null for a bare glyph. Same icons as the web. */
export function iconImageFor(name: IconName): ImageSourcePropType | null {
  if ('image' in name) return ICON_IMAGES[name.image];
  const key = 'action' in name ? name.action : 'module' in name ? name.module : 'evidence' in name ? name.evidence : null;
  return key !== null && key in ICON_IMAGES ? ICON_IMAGES[key as IconImageKey] : null;
}

/**
 * Decorative icon from the shared map. Named icons draw the web app's line icons (small PNGs, tinted
 * with `color`; see scripts/build-visual-assets.ts), a bare `glyph` stays text. Always hidden from
 * assistive tech: the surrounding text or the control's accessibilityLabel carries the meaning.
 * Scales with OS text size, capped like the tab icons.
 */
export function Icon({
  name,
  size = 16,
  color,
  style,
}: {
  name: IconName;
  size?: number;
  color?: string;
  style?: TextStyle;
}) {
  const { colors } = useTheme();
  const source = iconImageFor(name);
  if (source) {
    return (
      <Image
        accessible={false}
        importantForAccessibility="no-hide-descendants"
        accessibilityElementsHidden
        aria-hidden
        source={source}
        resizeMode="contain"
        fadeDuration={0}
        style={[{ width: size, height: size, tintColor: color ?? colors.textPrimary }, style as object]}
      />
    );
  }
  return (
    <Text
      accessible={false}
      importantForAccessibility="no-hide-descendants"
      accessibilityElementsHidden
      aria-hidden
      maxFontSizeMultiplier={1.4}
      style={[styles.glyph, { fontSize: size, lineHeight: Math.round(size * 1.25), color }, style]}
    >
      {glyphFor(name)}
    </Text>
  );
}

const styles = StyleSheet.create({
  glyph: { textAlign: 'center', includeFontPadding: false },
});
