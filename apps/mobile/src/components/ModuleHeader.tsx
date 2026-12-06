import React from 'react';
import { StyleSheet, Text, View } from 'react-native';
import { useTheme, font, textStyleFor } from '../theme';
import type { IconModule } from '../icons/glyphs';
import { Badge } from './Badge';
import type { BadgeVariant } from './ui/tones';
import { Icon } from './ui/Icon';

const ACCENT = {
  billnyay: 'moduleBillnyay',
  daavisetu: 'moduleDaavisetu',
  bimanyay: 'moduleBimanyay',
  schemesetu: 'moduleSchemesetu',
  dawacheck: 'moduleDawacheck',
} as const;

/**
 * Top of a module screen, as on the web: the module's icon in its accent colour, the title in the
 * display face, the statutory badge and the one-line description.
 */
export function ModuleHeader({
  module,
  title,
  badge,
  variant,
  description,
}: {
  module: Exclude<IconModule, 'kadi'>;
  title: string;
  badge: string;
  variant: BadgeVariant;
  description: string;
}) {
  const { colors, spacing } = useTheme();
  return (
    <View style={{ marginBottom: spacing.md }}>
      <View style={styles.row}>
        <View style={[styles.tile, { backgroundColor: colors[ACCENT[module]] }]}>
          <Icon name={{ module }} size={22} color={colors.paletteWhite} />
        </View>
        <View style={styles.text}>
          <Text
            accessibilityRole="header"
            style={[textStyleFor({ ...font('display', '800'), fontSize: 24, lineHeight: 30 }, title, '800'), { color: colors.textPrimary }]}
          >
            {title}
          </Text>
          <View style={styles.badge}>
            <Badge label={badge} variant={variant} />
          </View>
        </View>
      </View>
      <Text style={[font('sans', '400'), styles.desc, { color: colors.textSecondary, marginTop: spacing.sm }]}>{description}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  row: { flexDirection: 'row', alignItems: 'center', gap: 12 },
  tile: { width: 46, height: 46, borderRadius: 14, alignItems: 'center', justifyContent: 'center' },
  text: { flex: 1 },
  badge: { flexDirection: 'row', marginTop: 4 },
  desc: { fontSize: 14, lineHeight: 22 },
});
