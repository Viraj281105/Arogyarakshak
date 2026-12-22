import React, { useState } from 'react';
import { Pressable, Text, TextInput, View } from 'react-native';
import { useTheme, font } from '../../theme';
import { ApiError, BillNyayAuditItem } from '../../api';
import { readCount } from '../../shared/api-client';
import { msg, tr, useTranslation } from '../../translations/tr';

/** One whole question per unit, because the word order and gender differ between the languages. */
export const COUNT_QUESTIONS: Record<string, string> = {
  day: msg('How many days does this line cover?'),
  visit: msg('How many visits does this line cover?'),
  session: msg('How many sessions does this line cover?'),
  shift: msg('How many shifts does this line cover?'),
  bottle: msg('How many bottles does this line cover?'),
  hour: msg('How many hours does this line cover?'),
  unit: msg('How many units does this line cover?'),
  eye: msg('How many eyes does this line cover?'),
  tooth: msg('How many teeth does this line cover?'),
  quadrant: msg('How many quadrants does this line cover?'),
  arch: msg('How many arches does this line cover?'),
  site: msg('How many sites does this line cover?'),
  fraction: msg('How many fractions does this line cover?'),
};

export type SaveCount = (lineId: string, count: number | null) => Promise<void>;

/** Asks how many visits, days or eyes a line covers when its rate needs that and the bill does not say. */
export const LineCountForm: React.FC<{ line: BillNyayAuditItem; onCount: SaveCount }> = ({ line, onCount }) => {
  useTranslation();
  const { colors, typography, radii } = useTheme();
  const answer = line.count?.answer ?? null;
  const [value, setValue] = useState(answer === null ? '' : String(answer));
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  if (!line.count || !line.line_id) return null;
  const { unit, most } = line.count;
  const question = tr(COUNT_QUESTIONS[unit] ?? COUNT_QUESTIONS.unit);

  const save = async (count: number | null) => {
    if (saving) return;
    setSaving(true);
    setError(null);
    try {
      await onCount(line.line_id!, count);
      setValue(count === null ? '' : String(count));
    } catch (err) {
      setError(tr('Could not save the number: {error}', { error: (err as ApiError).detail || (err as ApiError).message }));
    } finally {
      setSaving(false);
    }
  };

  const submit = () => {
    const count = readCount(value, most);
    if (count === null) setError(tr('Enter a whole number from 1 to {most}.', { most }));
    else save(count);
  };

  const text = { fontSize: typography.sizes.xs, lineHeight: 18 };
  const button = (label: string, onPress: () => void) => (
    <Pressable
      onPress={onPress}
      accessibilityRole="button"
      accessibilityState={{ busy: saving }}
      style={{ minHeight: 48, justifyContent: 'center', paddingHorizontal: 12, borderRadius: radii.md, borderWidth: 1, borderColor: colors.borderSubtle }}
    >
      <Text style={[font('sans', '600'), text, { color: colors.textLink }]}>{label}</Text>
    </Pressable>
  );

  return (
    <View style={{ marginTop: 6 }}>
      <Text style={[font('sans', '600'), text, { color: colors.textPrimary }]}>{question}</Text>
      <Text style={[font('sans', '400'), text, { color: colors.textSecondary }]}>
        {answer === null
          ? tr('Use the dates and details on your bill. If you are not sure, leave it and ask the hospital.')
          : tr('You gave this number. It is not stated on the bill.')}
      </Text>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8, marginTop: 6 }}>
        <TextInput
          value={value}
          onChangeText={setValue}
          onSubmitEditing={submit}
          keyboardType="number-pad"
          maxLength={4}
          accessibilityLabel={question}
          style={{
            minHeight: 48, minWidth: 80, paddingHorizontal: 12, borderRadius: radii.md, borderWidth: 1,
            borderColor: error ? colors.statusDanger : colors.textSecondary, color: colors.textPrimary, fontSize: 16,
          }}
        />
        {button(tr('Save the number'), submit)}
        {answer !== null ? button(tr('Remove the number'), () => save(null)) : null}
      </View>
      <Text accessibilityLiveRegion="polite" style={[font('sans', '500'), text, { color: error ? colors.statusDanger : colors.textSecondary }]}>
        {saving ? tr('Saving the number…') : error ?? ''}
      </Text>
    </View>
  );
};
