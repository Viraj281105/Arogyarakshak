import React, { useState } from 'react';
import { View, Text, StyleSheet } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { useTheme, textStyles, font, textStyleFor } from '../theme';
import { Language } from '../translations';
import { Pressable } from '../motion';
import { segmentSwatch } from './ui/tones';
import { Icon } from './ui/Icon';
import { BottomSheet } from './ui/Overlays';
import { Wordmark } from './Brand';
import { tr, useTranslation } from '../translations/tr';

export interface HeaderProps {
  title?: string;
  currentLanguage: Language;
  onLanguageChange: (lang: Language) => void;
  /** Shown only while signed in. */
  onSignOut?: () => void;
  signOutLabel?: string;
}

const LANGUAGES: Language[] = ['en', 'hi', 'mr'];
// Each language in its own script, so a person can find theirs whatever is selected.
const LANGUAGE_NAMES: Record<Language, string> = { en: 'English', hi: 'हिंदी', mr: 'मराठी' };

/**
 * App header, as on the web: emblem and wordmark on the left, round 44 px icon buttons on the right
 * (language, theme, sign out). The language button opens a sheet with the EN/HI/MR choice.
 */
export const Header: React.FC<HeaderProps> = ({
  title = 'ArogyaRakshak',
  currentLanguage,
  onLanguageChange,
  onSignOut,
  signOutLabel = tr('Sign out'),
}) => {
  useTranslation();
  const { colors, spacing, radii, isDark, toggleTheme } = useTheme();
  const insets = useSafeAreaInsets();
  const [languageOpen, setLanguageOpen] = useState(false);

  const round = {
    minHeight: spacing.minTouchTarget,
    minWidth: spacing.minTouchTarget,
    borderRadius: spacing.minTouchTarget / 2,
    backgroundColor: colors.bgSurfaceElevated,
    borderColor: colors.borderSubtle,
  };

  return (
    <View
      style={[
        styles.container,
        {
          backgroundColor: colors.bgSurface,
          borderBottomColor: colors.borderSubtle,
          paddingTop: insets.top + spacing.sm,
          paddingBottom: spacing.sm,
          paddingLeft: Math.max(insets.left, spacing.md),
          paddingRight: Math.max(insets.right, spacing.md),
        },
      ]}
    >
      <View style={styles.brand}>
        <Wordmark size={38} subline={false} />
        {/* The brand name is the page's header landmark; it is also read from the wordmark. */}
        <Text accessibilityRole="header" style={styles.hiddenTitle} {...{ 'aria-hidden': true }}>
          <Text style={textStyleFor(textStyles.brand, title, '600')}>{title}</Text>
        </Text>
      </View>

      <View style={styles.controls}>
        <Pressable
          onPress={() => setLanguageOpen(true)}
          accessibilityRole="button"
          accessibilityLabel={tr('Switch to {language}', { language: LANGUAGE_NAMES[currentLanguage] })}
          style={[styles.round, round, styles.languageButton]}
        >
          <Icon name={{ image: 'language' }} size={18} color={colors.textPrimary} />
          <Text style={[font('sans', '700'), styles.languageCode, { color: colors.textPrimary }]}>
            {currentLanguage.toUpperCase()}
          </Text>
        </Pressable>

        <Pressable
          onPress={toggleTheme}
          accessibilityRole="button"
          accessibilityLabel={isDark ? tr('Switch to light mode') : tr('Switch to dark mode')}
          style={[styles.round, round, { marginLeft: spacing.xs }]}
        >
          <Icon name={{ image: isDark ? 'sun' : 'moon' }} size={20} color={colors.textPrimary} />
        </Pressable>

        {onSignOut && (
          <Pressable
            onPress={onSignOut}
            accessibilityRole="button"
            accessibilityLabel={signOutLabel}
            style={[styles.round, round, { marginLeft: spacing.xs }]}
          >
            <Icon name={{ image: 'signout' }} size={20} color={colors.textPrimary} />
          </Pressable>
        )}
      </View>

      <BottomSheet open={languageOpen} onClose={() => setLanguageOpen(false)} title={tr('Language')} closeLabel={tr('Close')}>
        <View accessibilityRole="radiogroup" style={{ paddingBottom: spacing.sm }}>
          {LANGUAGES.map((lang) => {
            const active = currentLanguage === lang;
            const seg = segmentSwatch(colors, active);
            return (
              <Pressable
                key={lang}
                onPress={() => {
                  onLanguageChange(lang);
                  setLanguageOpen(false);
                }}
                accessibilityRole="radio"
                accessibilityState={{ selected: active, checked: active }}
                aria-checked={active}
                accessibilityLabel={tr('Switch to {language}', { language: LANGUAGE_NAMES[lang] })}
                style={[
                  styles.languageRow,
                  {
                    minHeight: spacing.minTouchTarget + 8,
                    borderRadius: radii.lg,
                    backgroundColor: active ? seg.bg ?? undefined : 'transparent',
                    borderColor: colors.borderSubtle,
                    marginBottom: spacing.xs,
                  },
                ]}
              >
                <Text style={[font('sans', active ? '700' : '500'), { fontSize: 16, color: seg.fg }]}>
                  {LANGUAGE_NAMES[lang]}
                </Text>
                <Text style={[font('sans', '600'), { fontSize: 12, letterSpacing: 0.6, color: seg.fg }]}>
                  {lang.toUpperCase()}
                </Text>
              </Pressable>
            );
          })}
        </View>
      </BottomSheet>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    borderBottomWidth: StyleSheet.hairlineWidth,
    width: '100%',
  },
  brand: {
    flexShrink: 1,
    marginRight: 8,
  },
  hiddenTitle: {
    position: 'absolute',
    width: 1,
    height: 1,
    opacity: 0,
  },
  controls: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  round: {
    alignItems: 'center',
    justifyContent: 'center',
    borderWidth: 1,
  },
  languageButton: {
    flexDirection: 'row',
    paddingHorizontal: 10,
    gap: 4,
  },
  languageCode: {
    fontSize: 12,
    letterSpacing: 0.4,
  },
  languageRow: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingHorizontal: 16,
    borderWidth: 1,
  },
});
