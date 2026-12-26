import React, { useState } from 'react';
import { Pressable, Text, View } from 'react-native';
import { useTheme, font } from '../../theme';
import { ApiError, BillNyayAuditItem } from '../../api';
import { NONE_FITS } from '../../shared/api-client';
import { msg, tr, useTranslation } from '../../translations/tr';

/** Sentences the server sends as the reason a line was not compared, marked here so they are translated. */
export const CHOICE_REASONS = [
  msg('The CGHS list has rows that may fit this line. Choose the one that matches your bill to compare it.'),
  msg('You said that none of the suggested CGHS rows fits this line, so it was not compared.'),
  msg('Some Hindi or Marathi words on this line are not in our list, so it was not compared.'),
];

export type SaveChoice = (lineId: string, code: string | null) => Promise<void>;

/** The CGHS rows that may fit one bill line. Nothing is compared until the person picks one, and every answer can be changed. */
export const CghsRowPicker: React.FC<{ line: BillNyayAuditItem; onChoose: SaveChoice }> = ({ line, onChoose }) => {
  useTranslation();
  const { colors, typography, radii } = useTheme();
  const [open, setOpen] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const rows = line.candidates ?? [];
  if (rows.length === 0 || !line.line_id) return null;

  const choose = async (code: string | null) => {
    if (saving || code === (line.choice ?? null)) return;
    setSaving(true);
    setError(null);
    try {
      await onChoose(line.line_id!, code);
    } catch (err) {
      setError((err as ApiError).detail || (err as ApiError).message);
    } finally {
      setSaving(false);
    }
  };

  const summary =
    line.choice === NONE_FITS
      ? tr('You said none of these rows fits. Change your answer')
      : line.choice
        ? tr('You chose this row. Change your answer')
        : tr('Choose the CGHS row for this line ({count} may fit)', { count: rows.length });

  const text = { fontSize: typography.sizes.xs, lineHeight: 18 };
  const option = (key: string, label: string, detail: string | null, code: string | null) => {
    const selected = code !== null && line.choice === code;
    return (
      <Pressable
        key={key}
        onPress={() => choose(code)}
        accessibilityRole="button"
        accessibilityState={{ selected, busy: saving }}
        style={{
          minHeight: 48, justifyContent: 'center', padding: 10, marginTop: 6, borderRadius: radii.md,
          borderWidth: selected ? 2 : 1, borderColor: selected ? colors.textLink : colors.borderSubtle,
        }}
      >
        <Text style={[font('sans', selected ? '700' : '500'), text, { color: colors.textPrimary }]}>{label}</Text>
        {detail ? <Text style={[font('sans', '400'), text, { color: colors.textSecondary }]}>{detail}</Text> : null}
      </Pressable>
    );
  };

  return (
    <View style={{ marginTop: 4 }}>
      <Pressable
        onPress={() => setOpen((v) => !v)}
        accessibilityRole="button"
        accessibilityState={{ expanded: open }}
        style={{ minHeight: 44, justifyContent: 'center' }}
      >
        <Text style={[font('sans', '600'), text, { color: colors.textLink }]}>{summary}</Text>
      </Pressable>
      {open && (
        <View>
          <Text style={[font('sans', '400'), text, { color: colors.textSecondary }]}>
            {tr('Pick the row that says the same thing as your bill. If you are not sure, leave it and ask the hospital.')}
          </Text>
          {rows.map((r) => option(r.code, r.name, `${r.code} · ₹${r.rate.toLocaleString('en-IN')} ${r.unit}`, r.code))}
          {option(NONE_FITS, tr('None of these fits'), null, NONE_FITS)}
          {line.choice ? option('remove', tr('Remove my answer'), null, null) : null}
        </View>
      )}
      <Text accessibilityLiveRegion="polite" style={[font('sans', '500'), text, { color: error ? colors.statusDanger : colors.textSecondary }]}>
        {saving ? tr('Saving your choice…') : error ? tr('Could not save your choice: {error}', { error }) : ''}
      </Text>
    </View>
  );
};
