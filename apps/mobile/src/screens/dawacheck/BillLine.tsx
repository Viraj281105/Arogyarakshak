import React from 'react';
import { StyleSheet, View } from 'react-native';
import { Button, Choice, Field, Quote, Small, Strong, TickRow } from '../../components';
import { asksPackSize, CONTENT_UNITS, isBlank, lineProblem, PHOTO_RIGHT, PRODUCTS, settled, UNIT_LABEL, UNITS, type DraftLine, type PhotoField } from '../../services/medicineBill';
import { useTheme } from '../../theme';
import { tr, useTranslation } from '../../translations/tr';

interface Props {
  line: DraftLine;
  number: number;
  disabled: boolean;
  onChange: (change: Partial<DraftLine>) => void;
  onRemove: () => void;
}

/** One medicine of the bill. Every field can be corrected, including those filled in from a document. */
export const BillLine: React.FC<Props> = ({ line, number, disabled, onChange, onRemove }) => {
  useTranslation();
  const { colors } = useTheme();
  const problem = isBlank(line) ? null : lineProblem(line);
  const units = (all: readonly DraftLine['quantityUnit'][]) => all.map((u) => ({ value: u, label: tr(UNIT_LABEL[u as keyof typeof UNIT_LABEL]) }));
  const field = (key: 'name' | 'strength' | 'quantity' | 'packSize' | 'amount', label: string, maxLength: number, example?: string) => (
    <Field
      label={label}
      value={line[key]}
      maxLength={maxLength}
      placeholder={example}
      editable={!disabled}
      autoCorrect={false}
      keyboardType={key === 'name' || key === 'strength' ? 'default' : 'decimal-pad'}
      onChangeText={(text) => onChange({ [key]: text })}
    />
  );

  // Read from a photo: the words stand under the value, and each value gets its own tick (ADR-078).
  const fromPhoto = (key: PhotoField, label: string) => {
    const read = line.photo?.[key];
    if (!read) return null;
    const shown = (value: string) => (key === 'amount' ? `₹${value}` : value);
    return (
      <View style={styles.photo}>
        <Small>{tr('Read from your photo')}</Small>
        {read.words ? <Quote>{read.words}</Quote> : null}
        {key === 'amount' && <Small>{tr('The pack prints the highest price allowed (MRP). If you paid another amount, write that amount instead.')}</Small>}
        {read.choices.length > 0 ? (
          <>
            <Small tone="plain">{tr('The photo gives more than one. Which one is right?')}</Small>
            {read.choices.map((value) => (
              <Button key={value} title={shown(value)} size="sm" variant="secondary" disabled={disabled} accessibilityLabel={`${label}: ${shown(value)}`} onPress={() => onChange({ [key]: value })} />
            ))}
          </>
        ) : (
          <TickRow label={`${tr(PHOTO_RIGHT[key])}: ${shown(line[key])}`} checked={read.right} disabled={disabled} onChange={(right) => onChange(settled(line, key, right))} />
        )}
      </View>
    );
  };

  return (
    <View style={[styles.line, { borderColor: colors.borderMedium }]}>
      <Strong header>{tr('Medicine {number}', { number })}</Strong>
      {field('name', tr('Name on the bill'), 200)}
      {fromPhoto('name', tr('Name on the bill'))}
      {field('strength', tr('Strength on the pack'), 120, '500 mg')}
      {fromPhoto('strength', tr('Strength on the pack'))}
      <Choice label={tr('Kind of medicine')} value={line.product} options={PRODUCTS.map((p) => ({ value: p.value, label: tr(p.label) }))} disabled={disabled} onChange={(product) => onChange({ product })} />
      {field('quantity', tr('Quantity bought'), 10, '10')}
      <Choice label={tr('Quantity is in')} value={line.quantityUnit} options={units(UNITS)} disabled={disabled} onChange={(unit) => onChange({ quantityUnit: unit as DraftLine['quantityUnit'] })} />
      {asksPackSize(line.quantityUnit) && (
        <>
          {field('packSize', tr('One {unit} holds', { unit: tr(UNIT_LABEL[line.quantityUnit as keyof typeof UNIT_LABEL]) }), 10, '10')}
          <Choice label={tr('Contents are in')} value={line.packUnit} options={units(CONTENT_UNITS)} disabled={disabled} onChange={(unit) => onChange({ packUnit: unit as DraftLine['packUnit'] })} />
        </>
      )}
      {field('amount', tr('Amount paid for this line (₹)'), 11)}
      {fromPhoto('amount', tr('Amount paid for this line (₹)'))}
      {problem && (
        <View accessibilityLiveRegion="polite">
          <Small tone="warning">{tr(problem)}</Small>
        </View>
      )}
      <Button title={tr('Remove')} size="sm" variant="secondary" disabled={disabled} accessibilityLabel={tr('Remove medicine {number}', { number })} onPress={onRemove} />
    </View>
  );
};

const styles = StyleSheet.create({
  line: { borderWidth: 1, borderRadius: 10, padding: 12, marginBottom: 12, gap: 4 },
  photo: { gap: 4, marginBottom: 8 },
});
