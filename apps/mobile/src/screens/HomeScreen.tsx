import React from 'react';
import { View, Text, StyleSheet, ScrollView } from 'react-native';
import { useNavigation } from '@react-navigation/native';
import { NativeStackNavigationProp } from '@react-navigation/native-stack';
import { RootStackParamList } from '../navigation/types';
import { useTheme, font, textStyleFor } from '../theme';
import { useLanguage } from '../hooks/useLanguage';
import { Card, Badge } from '../components';
import { Wordmark } from '../components/Brand';
import { Icon } from '../components/ui/Icon';
import { Pressable } from '../motion';
import { tr, useTranslation } from '../translations/tr';
import type { IconModule } from '../icons/glyphs';

type NavigationProp = NativeStackNavigationProp<RootStackParamList>;

type ModuleKey = 'billnyay' | 'daavisetu' | 'bimanyay' | 'schemesetu' | 'dawacheck';

/** Same five modules, order and accent colours as the web workspace. */
const MODULES: {
  key: ModuleKey;
  badge: () => string;
  variant: 'info' | 'brand' | 'danger' | 'success' | 'warning';
  accent: 'moduleBillnyay' | 'moduleDaavisetu' | 'moduleBimanyay' | 'moduleSchemesetu' | 'moduleDawacheck';
}[] = [
  { key: 'billnyay', badge: () => 'CGHS 2025', variant: 'info', accent: 'moduleBillnyay' },
  { key: 'daavisetu', badge: () => tr('Pre-Auth'), variant: 'brand', accent: 'moduleDaavisetu' },
  { key: 'bimanyay', badge: () => 'IRDAI 2024', variant: 'danger', accent: 'moduleBimanyay' },
  { key: 'schemesetu', badge: () => 'PMJAY / MJPJAY', variant: 'success', accent: 'moduleSchemesetu' },
  { key: 'dawacheck', badge: () => tr('NPPA Ceiling'), variant: 'warning', accent: 'moduleDawacheck' },
];

export const HomeScreen: React.FC = () => {
  useTranslation();
  const navigation = useNavigation<NavigationProp>();
  const { colors, spacing, radii } = useTheme();
  const { t } = useLanguage();

  const openScanner = () => navigation.navigate('CameraScan', { documentType: 'general' });

  return (
    <ScrollView
      style={[styles.container, { backgroundColor: colors.bgBase }]}
      contentContainerStyle={[styles.content, { padding: spacing.md }]}
    >
      {/* Hero: the web's dark forest panel with the promise and one clear action */}
      <View style={[styles.hero, { backgroundColor: colors.paletteDeepForest, borderRadius: radii.xl, marginBottom: spacing.md }]}>
        <View style={[styles.leafA, { backgroundColor: colors.paletteSecondaryForest }]} />
        <View style={[styles.leafB, { backgroundColor: colors.paletteSecondaryForest }]} />
        <Wordmark size={34} ink={colors.paletteWarmIvory} sub={colors.paletteMutedSage} />
        <Text
          accessibilityRole="header"
          style={[
            textStyleFor({ ...font('display', '800'), fontSize: 26, lineHeight: 33 }, t.home.promise, '800'),
            { color: colors.paletteWarmIvory, marginTop: spacing.md },
          ]}
        >
          {t.home.promise}
        </Text>
        <Text style={[font('sans', '400'), styles.heroBody, { color: colors.palettePaleSage }]}>{t.tagline}</Text>

        <Pressable
          onPress={openScanner}
          accessibilityRole="button"
          accessibilityLabel={t.scanner.capture}
          style={[
            styles.cta,
            { backgroundColor: colors.paletteWarmIvory, minHeight: spacing.minTouchTarget + 6, marginTop: spacing.md },
          ]}
        >
          <Icon name={{ image: 'scan' }} size={20} color={colors.paletteDeepForest} />
          <Text style={[font('sans', '700'), styles.ctaText, { color: colors.paletteDeepForest }]}>{t.scanner.capture}</Text>
        </Pressable>
        <Text style={[font('sans', '500'), styles.heroNote, { color: colors.paletteMutedSage }]}>{t.home.scanDescription}</Text>
      </View>

      {/* Zero-retention promise */}
      <Card style={{ marginBottom: spacing.md, flexDirection: 'row', alignItems: 'center', gap: spacing.sm }}>
        <View style={[styles.iconTile, { backgroundColor: colors.evidenceVerifiedBg, borderColor: colors.evidenceVerifiedBorder }]}>
          <Icon name={{ image: 'lock' }} size={18} color={colors.evidenceVerifiedFg} />
        </View>
        <View style={{ flex: 1 }}>
          <Badge label={t.byodBadge} variant="success" />
          <Text style={[font('sans', '400'), styles.small, { color: colors.textSecondary, marginTop: 4 }]}>{t.byodDescription}</Text>
        </View>
      </Card>

      {/* How a case moves, from the document to the follow-up */}
      <Card style={{ marginBottom: spacing.lg }}>
        <Text accessibilityRole="header" style={[textStyleFor({ ...font('headline', '700'), fontSize: 16, lineHeight: 22 }, t.home.journeyTitle, '700'), { color: colors.textPrimary, marginBottom: spacing.sm }]}>
          {t.home.journeyTitle}
        </Text>
        {t.home.journey.map((step, i) => (
          <View key={step} style={styles.stepRow}>
            <View style={styles.stepRail}>
              <View style={[styles.stepDot, { backgroundColor: colors.paletteDeepForest }]}>
                <Text style={[font('sans', '700'), styles.stepNumber, { color: colors.paletteWarmIvory }]}>{i + 1}</Text>
              </View>
              {i < t.home.journey.length - 1 ? <View style={[styles.stepLine, { backgroundColor: colors.borderMedium }]} /> : null}
            </View>
            <Text style={[font('sans', '500'), styles.stepText, { color: colors.textPrimary }]}>{step}</Text>
          </View>
        ))}
        <Text style={[font('sans', '400'), styles.small, { color: colors.textMuted, marginTop: spacing.xs }]}>{t.home.journeyNote}</Text>
      </Card>

      <Text
        accessibilityRole="header"
        style={[textStyleFor({ ...font('headline', '700'), fontSize: 18, lineHeight: 24 }, t.home.modulesTitle, '700'), { color: colors.textPrimary, marginBottom: spacing.sm }]}
      >
        {t.home.modulesTitle}
      </Text>

      {MODULES.map((m, index) => {
        const info = t.modules[m.key];
        const accent = colors[m.accent];
        return (
          <Card
            key={m.key}
            revealDelay={index * 40}
            onPress={() => (navigation as any).navigate('MainTabs', { screen: screenFor(m.key) })}
            accessibilityLabel={info.title}
            style={styles.moduleCard}
          >
            <View style={styles.moduleHeader}>
              <View style={[styles.moduleIcon, { backgroundColor: accent }]}>
                <Icon name={{ module: m.key as IconModule }} size={20} color={colors.paletteWhite} />
              </View>
              <View style={{ flex: 1 }}>
                <Text style={[textStyleFor({ ...font('headline', '700'), fontSize: 16, lineHeight: 22 }, info.title, '700'), { color: colors.textPrimary }]}>
                  {info.title}
                </Text>
                <View style={{ flexDirection: 'row', marginTop: 2 }}>
                  <Badge label={m.badge()} variant={m.variant} />
                </View>
              </View>
              <Icon name={{ image: 'chevron' }} size={18} color={colors.textMuted} />
            </View>
            <Text style={[font('sans', '400'), styles.moduleDesc, { color: colors.textSecondary }]}>{info.desc}</Text>
          </Card>
        );
      })}
    </ScrollView>
  );
};

function screenFor(key: ModuleKey): string {
  return { billnyay: 'BillNyay', daavisetu: 'DaaviSetu', bimanyay: 'BimaNyay', schemesetu: 'SchemeSetu', dawacheck: 'DawaCheck' }[key];
}

const styles = StyleSheet.create({
  container: { flex: 1 },
  content: { paddingBottom: 40 },
  hero: { padding: 20, overflow: 'hidden' },
  leafA: { position: 'absolute', right: -40, top: -30, width: 150, height: 150, borderRadius: 75, opacity: 0.5 },
  leafB: { position: 'absolute', right: 30, bottom: -60, width: 120, height: 120, borderRadius: 60, opacity: 0.35 },
  heroBody: { fontSize: 14, lineHeight: 21, marginTop: 8 },
  heroNote: { fontSize: 12, lineHeight: 18, marginTop: 10 },
  cta: { flexDirection: 'row', alignItems: 'center', justifyContent: 'center', gap: 8, borderRadius: 999, paddingHorizontal: 20 },
  ctaText: { fontSize: 16 },
  small: { fontSize: 12, lineHeight: 18 },
  iconTile: { width: 40, height: 40, borderRadius: 12, borderWidth: 1, alignItems: 'center', justifyContent: 'center' },
  stepRow: { flexDirection: 'row', gap: 12 },
  stepRail: { alignItems: 'center', width: 24 },
  stepDot: { width: 24, height: 24, borderRadius: 12, alignItems: 'center', justifyContent: 'center' },
  stepNumber: { fontSize: 12 },
  stepLine: { width: 2, flex: 1, minHeight: 14, marginVertical: 2 },
  stepText: { flex: 1, fontSize: 14, lineHeight: 21, paddingBottom: 10, paddingTop: 1 },
  moduleCard: { marginVertical: 5 },
  moduleHeader: { flexDirection: 'row', alignItems: 'center', gap: 12, marginBottom: 8 },
  moduleIcon: { width: 40, height: 40, borderRadius: 12, alignItems: 'center', justifyContent: 'center' },
  moduleDesc: { fontSize: 14, lineHeight: 21 },
});
