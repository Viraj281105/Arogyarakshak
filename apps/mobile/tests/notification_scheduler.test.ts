import { describe, it } from 'node:test';
import assert from 'node:assert';
import {
  REMINDER_CHANNEL,
  ensureReminderPermission,
  remindersAreOn,
  turnOffDeadlineReminders,
  turnOnDeadlineReminders,
  type NotificationsModule,
} from '../src/services/notificationScheduler';
import type { GrievanceTimelineEvent } from '../src/api/types';
import type { ScheduledIndex } from '../src/services/slaReminders';

const now = new Date(2026, 11, 14, 8, 0, 0);
const ev = (tier: string, deadline_date: string, status = 'ACTIVE'): GrievanceTimelineEvent => ({
  tier,
  // Health and insurer detail that must never reach a notification.
  title: 'Star Health diabetes claim CLM-77',
  deadline_date,
  status,
  instructions: 'Dr Rao, diabetes, Rs 1,20,000',
});

function fake(opts: { granted?: boolean; canAskAgain?: boolean; grantsOnAsk?: boolean } = {}) {
  const calls = { scheduled: [] as any[], cancelled: [] as string[], asked: 0, channel: null as any, handler: null as any };
  let n = 0;
  const m: NotificationsModule = {
    getPermissionsAsync: async () => ({ granted: !!opts.granted, canAskAgain: opts.canAskAgain ?? true }),
    requestPermissionsAsync: async () => {
      calls.asked += 1;
      return { granted: opts.grantsOnAsk ?? true };
    },
    scheduleNotificationAsync: async (req) => {
      calls.scheduled.push(req);
      return `n${++n}`;
    },
    cancelScheduledNotificationAsync: async (id) => {
      calls.cancelled.push(id);
    },
    setNotificationChannelAsync: async (id, channel) => {
      calls.channel = { id, ...channel };
    },
    setNotificationHandler: (h) => {
      calls.handler = h;
    },
    SchedulableTriggerInputTypes: { DATE: 'date' },
    AndroidImportance: { DEFAULT: 3 },
    AndroidNotificationVisibility: { PRIVATE: 0 },
  };
  return { m, calls };
}

function store() {
  let index: ScheduledIndex = {};
  return { readIndex: async () => index, writeIndex: async (i: ScheduledIndex) => { index = i; }, get: () => index };
}

describe('deadline reminders on the phone', () => {
  it('asks for permission, schedules two reminders per open window, and remembers them', async () => {
    const { m, calls } = fake({ granted: false });
    const s = store();
    const out = await turnOnDeadlineReminders([ev('LEVEL_1_GRO', '2026-12-29'), ev('LEVEL_2_BIMA_BHAROSA', '2027-01-13', 'PENDING')], { notifications: m, ...s, now });
    assert.deepStrictEqual(out, { status: 'on', count: 4 });
    assert.strictEqual(calls.asked, 1);
    assert.strictEqual(calls.scheduled.length, 4);
    assert.strictEqual(Object.keys(s.get()).length, 4);
    assert.ok(calls.scheduled.every((c) => c.trigger.type === 'date' && c.trigger.channelId === REMINDER_CHANNEL));
  });

  it('puts no health, insurer, claim or amount detail in any notification', async () => {
    const { m, calls } = fake({ granted: true });
    await turnOnDeadlineReminders([ev('LEVEL_1_GRO', '2026-12-29')], { notifications: m, ...store(), now });
    const text = JSON.stringify(calls.scheduled);
    for (const secret of ['Star Health', 'diabetes', 'CLM-77', 'Rao', '1,20,000']) assert.ok(!text.includes(secret), secret);
  });

  it('marks the channel private so a locked phone can hide the content, and shows a banner when the app is open', async () => {
    const { m, calls } = fake({ granted: true });
    await turnOnDeadlineReminders([ev('LEVEL_1_GRO', '2026-12-29')], { notifications: m, ...store(), now });
    assert.deepStrictEqual(calls.channel, { id: REMINDER_CHANNEL, name: 'Deadline reminders', importance: 3, lockscreenVisibility: 0 });
    const shown = await calls.handler.handleNotification();
    assert.strictEqual(shown.shouldShowBanner, true);
    assert.strictEqual(shown.shouldPlaySound, false);
  });

  it('schedules nothing when permission is refused, and does not ask again once refused for good', async () => {
    const refused = fake({ granted: false, grantsOnAsk: false });
    assert.deepStrictEqual(await turnOnDeadlineReminders([ev('LEVEL_1_GRO', '2026-12-29')], { notifications: refused.m, ...store(), now }), { status: 'denied' });
    assert.strictEqual(refused.calls.scheduled.length, 0);
    const final = fake({ granted: false, canAskAgain: false });
    assert.strictEqual(await ensureReminderPermission(final.m), false);
    assert.strictEqual(final.calls.asked, 0);
  });

  it('running it twice does not duplicate, and a moved deadline replaces the old reminders', async () => {
    const { m, calls } = fake({ granted: true });
    const s = store();
    await turnOnDeadlineReminders([ev('LEVEL_1_GRO', '2026-12-29')], { notifications: m, ...s, now });
    await turnOnDeadlineReminders([ev('LEVEL_1_GRO', '2026-12-29')], { notifications: m, ...s, now });
    assert.strictEqual(calls.scheduled.length, 2);
    await turnOnDeadlineReminders([ev('LEVEL_1_GRO', '2027-01-05')], { notifications: m, ...s, now });
    assert.strictEqual(calls.cancelled.length, 2);
    assert.strictEqual(calls.scheduled.length, 4);
  });

  it('reports "none" when every deadline has passed, and turning off cancels everything and forgets it', async () => {
    const { m, calls } = fake({ granted: true });
    const s = store();
    assert.deepStrictEqual(await turnOnDeadlineReminders([ev('LEVEL_1_GRO', '2026-12-01', 'OVERDUE')], { notifications: m, ...s, now }), { status: 'none' });
    await turnOnDeadlineReminders([ev('LEVEL_1_GRO', '2026-12-29')], { notifications: m, ...s, now });
    assert.strictEqual(await remindersAreOn(s), true);
    await turnOffDeadlineReminders({ notifications: m, ...s });
    assert.strictEqual(calls.cancelled.length, 2);
    assert.strictEqual(await remindersAreOn(s), false);
  });

  it('says "unavailable" instead of throwing when the notification module fails', async () => {
    const { m } = fake({ granted: true });
    m.scheduleNotificationAsync = async () => { throw new Error('boom'); };
    assert.deepStrictEqual(await turnOnDeadlineReminders([ev('LEVEL_1_GRO', '2026-12-29')], { notifications: m, ...store(), now }), { status: 'unavailable' });
  });
});
