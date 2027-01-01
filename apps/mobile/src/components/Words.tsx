import React from 'react';
import { StyleSheet, Text, TextInput, View, type TextInputProps } from 'react-native';
import { useTheme, font } from '../theme';
import { tr } from '../translations/tr';

type Tone = 'plain' | 'quiet' | 'warning' | 'danger';
interface Props {
  children: React.ReactNode;
  tone?: Tone;
}

function useTone(tone: Tone) {
  const { colors } = useTheme();
  return { plain: colors.textPrimary, quiet: colors.textSecondary, warning: colors.statusWarning, danger: colors.statusDanger }[tone];
}

/** Running text of a card. */
export function Small({ children, tone = 'quiet' }: Props) {
  return <Text style={[font('sans', '400'), styles.small, { color: useTone(tone) }]}>{children}</Text>;
}

/** A name, a question or a value that must stand out. */
export function Strong({ children, tone = 'plain', header = false }: Props & { header?: boolean }) {
  return (
    <Text accessibilityRole={header ? 'header' : undefined} style={[font('sans', '600'), styles.strong, { color: useTone(tone) }]}>
      {children}
    </Text>
  );
}

/** One line of a list, with its dot. */
export const Dot = ({ children, tone = 'quiet' }: Props) => (
  <View style={styles.row}>
    <Small tone={tone}>{'•'}</Small>
    <View style={styles.fill}>
      <Small tone={tone}>{children}</Small>
    </View>
  </View>
);

/** Words copied from a paper, with a line beside them. */
export function Quote({ children }: { children: string }) {
  const { colors } = useTheme();
  return (
    <View style={[styles.quote, { borderColor: colors.borderMedium }]}>
      <Small tone="plain">{children}</Small>
    </View>
  );
}

/** A labelled box to type in. The label is also what a screen reader says. */
/** A label that says its value was confirmed for this case before (ADR-084). */
export const fromCase = (label: string, same: boolean): string => (same ? `${label} (${tr('from your case')})` : label);

export function Field({ label, hint, ...input }: { label: string; hint?: string } & TextInputProps) {
  const { colors } = useTheme();
  return (
    <View style={styles.field}>
      <Strong>{label}</Strong>
      {hint ? <Small>{hint}</Small> : null}
      <TextInput
        accessibilityLabel={label}
        accessibilityHint={hint}
        placeholderTextColor={colors.textMuted}
        {...input}
        style={[font('sans', '400'), styles.input, { color: colors.textPrimary, borderColor: colors.borderMedium }, input.multiline && styles.tall]}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  small: { fontSize: 13, lineHeight: 20 },
  strong: { fontSize: 14, lineHeight: 21 },
  row: { flexDirection: 'row', gap: 8 },
  fill: { flex: 1 },
  quote: { borderLeftWidth: 3, paddingLeft: 10, marginVertical: 4 },
  field: { gap: 4, marginBottom: 10 },
  input: { borderWidth: 1, borderRadius: 8, paddingHorizontal: 10, paddingVertical: 8, fontSize: 15, minHeight: 44 },
  tall: { minHeight: 88, textAlignVertical: 'top' },
});
