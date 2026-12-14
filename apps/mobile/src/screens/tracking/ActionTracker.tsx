import React, { useCallback, useEffect, useState } from 'react';
import { View, Text, TextInput, Alert, StyleSheet } from 'react-native';
import { useTheme } from '../../theme';
import { Card, Button, Badge } from '../../components';
import { tr, msg } from '../../translations/tr';
import { useLanguage } from '../../hooks/useLanguage';
import type { ActionModule, ActionStatus, CaseAction, ContactMethod } from '../../shared/api-client/accounts';
import {
  ASKS_AMOUNT_CORRECTED,
  CONTACT_LABEL,
  EVENT_LABEL,
  NEEDS_DATE,
  NEXT_HINT,
  STATUS_LABEL,
  buildEvent,
  createAction,
  deleteAction,
  listActions,
  recordActionEvent,
  type EventProblem,
} from '../../services/actions';

const PROBLEM: Record<EventProblem, string> = {
  DAY_REQUIRED: msg('Say which day this happened.'),
  DAY_INVALID: msg('Write the day as year-month-day, for example 2026-11-04.'),
  AMOUNT_INVALID: msg('Write the amount as a number, for example 1500.'),
};

/**
 * What the person chose to do and what they say happened since, for one module of the open case. It is their own
 * record: the app sends nothing to any institution and does not verify what is written here.
 */
export const ActionTracker: React.FC<{ caseId: string; module: ActionModule }> = ({ caseId, module }) => {
  const { colors, spacing, typography } = useTheme();
  useLanguage();
  const [actions, setActions] = useState<CaseAction[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [title, setTitle] = useState('');
  const [busy, setBusy] = useState(false);

  const reload = useCallback(async () => {
    try {
      setActions(await listActions(caseId));
      setError(null);
    } catch (e) {
      setError((e as { message?: string })?.message || tr('Your progress could not be loaded'));
    }
  }, [caseId]);

  useEffect(() => {
    void reload();
  }, [reload]);

  const shown = actions?.filter((a) => a.module === module) ?? null;

  const add = async () => {
    if (!title.trim()) return;
    setBusy(true);
    try {
      await createAction(caseId, { module, kind: 'other', title: title.trim() });
      setTitle('');
      await reload();
    } catch (e) {
      setError((e as { message?: string })?.message || tr('Could not save this. Please try again.'));
    } finally {
      setBusy(false);
    }
  };

  return (
    <Card style={{ marginVertical: spacing.sm }}>
      <Text accessibilityRole="header" style={{ color: colors.textPrimary, fontWeight: '700', fontSize: typography.sizes.md }}>
        {tr('Your progress')}
      </Text>
      <Text style={{ color: colors.textSecondary, fontSize: typography.sizes.xs, marginTop: spacing.xs }}>
        {tr('These are your own notes of what you did and what you heard back. ArogyaRakshak sends nothing and does not verify them.')}
      </Text>
      {error && (
        <View accessibilityRole="alert" style={{ marginTop: spacing.sm }}>
          <Text style={{ color: colors.statusDanger, fontSize: typography.sizes.sm }}>{error}</Text>
          <Button title={tr('Try again')} onPress={() => void reload()} variant="secondary" size="sm" />
        </View>
      )}
      {!error && shown === null && <Text style={{ color: colors.textSecondary, marginTop: spacing.sm }}>{tr('Loading your progress…')}</Text>}
      {shown?.length === 0 && (
        <Text style={{ color: colors.textSecondary, marginTop: spacing.sm }}>{tr('Nothing tracked yet. Add your own step below.')}</Text>
      )}
      {shown?.map((a) => (
        <ActionCard key={a.id} caseId={caseId} action={a} onChanged={reload} />
      ))}
      {shown && (
        <View style={{ marginTop: spacing.md }}>
          <Text style={{ color: colors.textPrimary, fontSize: typography.sizes.sm, fontWeight: '600' }}>{tr('Add your own step')}</Text>
          <TextInput
            accessibilityLabel={tr('Add your own step')}
            value={title}
            onChangeText={setTitle}
            maxLength={200}
            style={[styles.input, { color: colors.textPrimary, borderColor: colors.borderSubtle }]}
          />
          <Button title={busy ? tr('Adding…') : tr('Add')} onPress={() => void add()} variant="secondary" size="sm" disabled={busy || !title.trim()} />
        </View>
      )}
    </Card>
  );
};

const ActionCard: React.FC<{ caseId: string; action: CaseAction; onChanged: () => Promise<void> }> = ({ caseId, action, onChanged }) => {
  const { colors, spacing, typography } = useTheme();
  useLanguage();
  const [next, setNext] = useState<ActionStatus | ''>('');
  const [day, setDay] = useState('');
  const [note, setNote] = useState('');
  const [institution, setInstitution] = useState('');
  const [method, setMethod] = useState<ContactMethod | ''>('');
  const [amount, setAmount] = useState('');
  const [showTimeline, setShowTimeline] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const needsDay = next !== '' && NEEDS_DATE.has(next);
  const asksContact = next === 'sent';
  const asksAmount = next !== '' && ASKS_AMOUNT_CORRECTED.has(next);

  const save = async () => {
    if (!next) return;
    const built = buildEvent(next, { day, note, institution, method, amount });
    if ('problem' in built) {
      setError(tr(PROBLEM[built.problem]));
      return;
    }
    setBusy(true);
    setError(null);
    try {
      await recordActionEvent(caseId, action.id, built.body);
      setNext('');
      setDay('');
      setNote('');
      setAmount('');
      await onChanged();
    } catch (e) {
      setError((e as { message?: string })?.message || tr('Could not save this. Please try again.'));
    } finally {
      setBusy(false);
    }
  };

  const remove = () =>
    Alert.alert(tr('Remove this step?'), tr('The step and its timeline are erased. Your documents and results stay.'), [
      { text: tr('Cancel'), style: 'cancel' },
      {
        text: tr('Remove this step'),
        style: 'destructive',
        onPress: async () => {
          try {
            await deleteAction(caseId, action.id);
            await onChanged();
          } catch (e) {
            setError((e as { message?: string })?.message || tr('Could not save this. Please try again.'));
          }
        },
      },
    ]);

  const label = (text: string, nativeID: string) => (
    <Text nativeID={nativeID} style={{ color: colors.textPrimary, fontSize: typography.sizes.sm, marginTop: spacing.sm }}>
      {text}
    </Text>
  );
  const field = (id: string, text: string, value: string, set: (v: string) => void, extra: object = {}) => (
    <>
      {label(text, id)}
      <TextInput
        accessibilityLabel={text}
        value={value}
        onChangeText={set}
        style={[styles.input, { color: colors.textPrimary, borderColor: colors.borderSubtle }]}
        {...extra}
      />
    </>
  );

  return (
    <View style={[styles.card, { borderColor: colors.borderSubtle, marginTop: spacing.md }]}>
      <View style={styles.row}>
        <Text style={{ color: colors.textPrimary, fontWeight: '600', flex: 1 }}>{action.title}</Text>
        <Badge label={tr(STATUS_LABEL[action.status])} variant={action.status === 'resolved' ? 'success' : 'info'} />
      </View>
      {action.institution && (
        <Text style={{ color: colors.textSecondary, fontSize: typography.sizes.xs }}>
          {action.contact_method
            ? tr('Contacted: {institution} ({method})', { institution: action.institution, method: tr(CONTACT_LABEL[action.contact_method]) })
            : tr('Contact: {institution}', { institution: action.institution })}
        </Text>
      )}
      {action.amount_corrected !== null && action.amount_corrected !== undefined && (
        <Text style={{ color: colors.textSecondary, fontSize: typography.sizes.xs }}>
          {tr('Amount you recorded as corrected or refunded: ₹{amount}', { amount: action.amount_corrected.toLocaleString('en-IN') })}
        </Text>
      )}
      <Text style={{ color: colors.textPrimary, fontSize: typography.sizes.sm, marginTop: spacing.xs }}>
        {tr('Next:')} {tr(NEXT_HINT[action.status])}
      </Text>

      <Button
        title={showTimeline ? tr('Hide the timeline') : tr('Timeline ({count} entries)', { count: action.events.length })}
        onPress={() => setShowTimeline((v) => !v)}
        variant="secondary"
        size="sm"
        accessibilityState={{ expanded: showTimeline }}
      />
      {showTimeline &&
        action.events.map((event, i) => (
          <View key={`${event.recorded_at}-${i}`} style={{ marginTop: spacing.xs }}>
            <Text style={{ color: colors.textPrimary, fontWeight: '600', fontSize: typography.sizes.sm }}>{tr(STATUS_LABEL[event.status])}</Text>
            <Text style={{ color: colors.textSecondary, fontSize: typography.sizes.xs }}>
              {event.occurred_on
                ? tr('Happened on {date}, as you recorded it', { date: event.occurred_on })
                : tr('Recorded by you on {date}', { date: event.recorded_at.slice(0, 10) })}
            </Text>
            {event.note ? <Text style={{ color: colors.textSecondary, fontSize: typography.sizes.xs }}>{event.note}</Text> : null}
          </View>
        ))}

      {action.allowed_next.length > 0 && (
        <View style={{ marginTop: spacing.sm }}>
          <Text accessibilityRole="header" style={{ color: colors.textPrimary, fontSize: typography.sizes.sm, fontWeight: '600' }}>
            {tr('What happened?')}
          </Text>
          {action.allowed_next.map((s) => (
            <Button
              key={s}
              title={tr(EVENT_LABEL[s])}
              onPress={() => {
                setNext(s === next ? '' : s);
                setError(null);
              }}
              variant={s === next ? 'primary' : 'secondary'}
              size="sm"
              accessibilityState={{ selected: s === next }}
              style={{ marginTop: spacing.xs }}
            />
          ))}
          {next !== '' && (
            <View>
              {field(
                `${action.id}-day`,
                needsDay ? tr('Day it happened (required)') : tr('Day it happened (optional)'),
                day,
                setDay,
                { placeholder: tr('Year-month-day, for example 2026-11-04'), autoCapitalize: 'none', keyboardType: 'numbers-and-punctuation' },
              )}
              {asksContact && (
                <>
                  {field(`${action.id}-inst`, tr('Who you contacted (optional)'), institution, setInstitution, { maxLength: 200 })}
                  {label(tr('How (optional)'), `${action.id}-how`)}
                  <View style={styles.wrap}>
                    {(Object.keys(CONTACT_LABEL) as ContactMethod[]).map((m) => (
                      <Button
                        key={m}
                        title={tr(CONTACT_LABEL[m])}
                        onPress={() => setMethod(method === m ? '' : m)}
                        variant={method === m ? 'primary' : 'secondary'}
                        size="sm"
                        accessibilityState={{ selected: method === m }}
                        style={{ marginRight: spacing.xs, marginTop: spacing.xs }}
                      />
                    ))}
                  </View>
                </>
              )}
              {asksAmount &&
                field(`${action.id}-amount`, tr('Amount corrected or refunded in rupees (only if it happened)'), amount, setAmount, {
                  keyboardType: 'decimal-pad',
                })}
              {field(`${action.id}-note`, tr('Notes (optional). Leave out names, phone and ID numbers.'), note, setNote, {
                multiline: true,
                maxLength: 1000,
              })}
              <Button title={busy ? tr('Saving…') : tr('Save to your timeline')} onPress={() => void save()} disabled={busy} size="sm" style={{ marginTop: spacing.sm }} />
            </View>
          )}
        </View>
      )}
      {error && (
        <View accessibilityRole="alert" accessibilityLiveRegion="polite">
          <Text style={{ color: colors.statusDanger, fontSize: typography.sizes.sm, marginTop: spacing.xs }}>{error}</Text>
        </View>
      )}
      <Button title={tr('Remove this step')} onPress={remove} variant="secondary" size="sm" style={{ marginTop: spacing.sm }} />
    </View>
  );
};

const styles = StyleSheet.create({
  card: { borderWidth: 1, borderRadius: 8, padding: 10 },
  row: { flexDirection: 'row', alignItems: 'center', gap: 8 },
  wrap: { flexDirection: 'row', flexWrap: 'wrap' },
  input: { borderWidth: 1, borderRadius: 8, paddingHorizontal: 10, paddingVertical: 8, marginTop: 4 },
});
