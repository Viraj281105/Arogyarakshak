import React, { useState } from 'react';
import { Pressable, Text, TextInput, View } from 'react-native';
import { useTheme, font } from '../../theme';
import { ApiError } from '../../api';
import {
  ACCREDITATIONS, OTHER_PLACE, OTHER_PLACE_TIER_II, WARDS, findCities, hospitalChanges, hospitalForm, nothingSaid,
  type AuditHospital, type HospitalForm,
} from '../../shared/api-client';
import { hospitalAnswerText } from '../../services/hospitalAnswers';
import { tr, useTranslation } from '../../translations/tr';

export type SaveHospital = (changes: ReturnType<typeof hospitalChanges>) => Promise<void>;

const MOST_CITIES_SHOWN = 8;

/** Whose CGHS rates the bill was compared with, what was only assumed, and the three questions that settle it. */
export const HospitalDetails: React.FC<{ hospital: AuditHospital; onSave: SaveHospital }> = ({ hospital, onSave }) => {
  useTranslation();
  const { colors, typography, radii } = useTheme();
  const [open, setOpen] = useState(false);
  const [form, setForm] = useState<HospitalForm>(() => hospitalForm(hospital));
  const [typed, setTyped] = useState('');
  const [state, setState] = useState<'idle' | 'saving' | 'saved'>('idle');
  const [error, setError] = useState<string | null>(null);

  const set = (field: keyof HospitalForm, value: string) => {
    if (state === 'saving') return;
    setForm((f) => ({ ...f, [field]: value }));
    setState('idle');
  };
  const submit = async () => {
    if (state === 'saving') return;
    setState('saving');
    setError(null);
    try {
      await onSave(hospitalChanges(hospital, form));
      setState('saved');
    } catch (err) {
      setState('idle');
      setError((err as ApiError).detail || (err as ApiError).message);
    }
  };

  const text = { fontSize: typography.sizes.xs, lineHeight: 18 };
  const line = (words: string) => (
    <Text key={words} style={[font('sans', '400'), text, { color: colors.textSecondary }]}>{words}</Text>
  );
  const option = (field: keyof HospitalForm, value: string) => {
    const selected = form[field] === value;
    return (
      <Pressable
        key={value || 'unknown'}
        onPress={() => set(field, value)}
        accessibilityRole="radio"
        accessibilityState={{ checked: selected, disabled: state === 'saving' }}
        style={{
          minHeight: 48, justifyContent: 'center', padding: 10, marginTop: 6, borderRadius: radii.md,
          borderWidth: selected ? 2 : 1, borderColor: selected ? colors.textLink : colors.borderSubtle,
        }}
      >
        <Text style={[font('sans', selected ? '700' : '500'), text, { color: colors.textPrimary }]}>
          {value ? hospitalAnswerText(value) : tr("I don't know")}
        </Text>
      </Pressable>
    );
  };
  const question = (label: string, hint: string, answers: React.ReactNode) => (
    <View style={{ marginTop: 12 }}>
      <Text style={[font('sans', '600'), text, { color: colors.textPrimary }]}>{label}</Text>
      {line(hint)}
      {answers}
    </View>
  );

  const found = findCities(typed);
  const places = [OTHER_PLACE, OTHER_PLACE_TIER_II];
  const shown = found.slice(0, MOST_CITIES_SHOWN);
  // The chosen city stays visible when the search shows others.
  if (form.city && !places.includes(form.city) && !shown.includes(form.city)) shown.unshift(form.city);

  return (
    <View style={{ marginTop: 10, padding: 12, borderRadius: radii.md, borderWidth: 1, borderColor: colors.borderSubtle }}>
      <Text accessibilityRole="header" style={[font('sans', '700'), text, { color: colors.textPrimary }]}>{tr('Which CGHS rates were used')}</Text>
      {line(
        hospital.city
          ? tr('{city}: rates for Tier {tier} cities', { city: hospitalAnswerText(hospital.city), tier: hospital.tier ?? 'I' })
          : tr('City not given: rates for the biggest cities (Tier I) are assumed.'),
      )}
      {line(hospital.accreditation ? hospitalAnswerText(hospital.accreditation) : tr('Accreditation not given: an NABH-accredited hospital is assumed.'))}
      {line(hospital.ward ? hospitalAnswerText(hospital.ward) : tr('Ward not given: a semi-private ward is assumed.'))}
      {hospital.ward === 'PRIVATE' && line(tr('For a private ward, 5% is added to operations and other treatment packages, but not to tests or ICU.'))}
      {hospital.ward === 'GENERAL' &&
        line(tr('CGHS pays 5% less for a general ward, but not for day care or minor procedures. The list does not say which those are, so nothing was taken off.'))}
      <Pressable
        onPress={() => setOpen((v) => !v)}
        accessibilityRole="button"
        accessibilityState={{ expanded: open }}
        style={{ minHeight: 48, justifyContent: 'center' }}
      >
        <Text style={[font('sans', '600'), text, { color: colors.textLink }]}>
          {nothingSaid(hospital) ? tr('Answer three questions to use the right rates') : tr('Change these answers')}
        </Text>
      </Pressable>
      {open && (
        <View>
          {question(tr('Where is the hospital?'), tr('A suburb, or a town joined to a listed city, counts as that city.'), (
            <>
              <TextInput
                value={typed}
                onChangeText={setTyped}
                autoCorrect={false}
                accessibilityLabel={tr('Type the name of the city')}
                placeholder={tr('Type the name of the city')}
                placeholderTextColor={colors.textSecondary}
                style={{
                  minHeight: 48, marginTop: 6, paddingHorizontal: 12, borderRadius: radii.md, borderWidth: 1,
                  borderColor: colors.textSecondary, color: colors.textPrimary, fontSize: 16,
                }}
              />
              {typed.trim() !== '' && found.length === 0
                ? line(tr('No listed city has this name. If the hospital is not in or joined to a listed city, choose another place below.'))
                : null}
              <View accessibilityRole="radiogroup" accessibilityLabel={tr('Where is the hospital?')}>
                {[...shown, ...places, ''].map((v) => option('city', v))}
              </View>
            </>
          ))}
          {question(
            tr('What type of hospital is it?'),
            tr("Look for the NABH mark on the hospital's papers, or ask. Choose super-speciality only if the hospital confirms that CGHS lists it as one."),
            <View accessibilityRole="radiogroup" accessibilityLabel={tr('What type of hospital is it?')}>
              {[...ACCREDITATIONS, ''].map((v) => option('accreditation', v))}
            </View>,
          )}
          {question(
            tr('Which ward was it?'),
            tr('The ward the patient stayed in, as written on the bill.'),
            <View accessibilityRole="radiogroup" accessibilityLabel={tr('Which ward was it?')}>
              {[...WARDS, ''].map((v) => option('ward', v))}
            </View>,
          )}
          <Pressable
            onPress={submit}
            accessibilityRole="button"
            accessibilityState={{ busy: state === 'saving' }}
            style={{ minHeight: 48, justifyContent: 'center', alignItems: 'center', marginTop: 12, borderRadius: radii.md, borderWidth: 1, borderColor: colors.textLink }}
          >
            <Text style={[font('sans', '600'), text, { color: colors.textLink }]}>{tr('Save and compare again')}</Text>
          </Pressable>
        </View>
      )}
      <Text accessibilityLiveRegion="polite" style={[font('sans', '500'), text, { color: error ? colors.statusDanger : colors.textSecondary }]}>
        {state === 'saving'
          ? tr('Saving…')
          : error
            ? tr('Could not save the hospital details: {error}', { error })
            : state === 'saved'
              ? tr('Saved. The bill is compared again.')
              : ''}
      </Text>
    </View>
  );
};
