// Delivers the reminder plan from slaReminders.ts as LOCAL notifications (week plan task 5.1).
//
// Local only: nothing is sent to a server or a push service, and the person is asked for permission
// at the moment they ask for reminders, not at start-up. The notification text is the generic
// wording planned in slaReminders.ts (the window's name and a date). It never carries a diagnosis,
// an insurer, a claim number or an amount, and the Android channel marks it private so that a
// locked phone can hide even that.
//
// expo-notifications is loaded lazily and through a narrow interface, so this file is importable in
// the Node test environment and the logic is tested with a fake module. What a fake cannot show,
// that a reminder really arrives on a phone, is checked by hand: docs/development/mobile-sla-reminders.md.

import type { GrievanceTimelineEvent } from '../api/types';
import { tr } from '../translations/tr';
import { readSecure, writeSecure } from './secureValue';
import {
  clearSlaReminders,
  planSlaReminders,
  syncSlaReminders,
  type NotificationScheduler,
  type PlannedReminder,
  type ScheduledIndex,
} from './slaReminders';

/** The part of expo-notifications this file uses. */
export interface NotificationsModule {
  getPermissionsAsync(): Promise<{ granted: boolean; canAskAgain?: boolean }>;
  requestPermissionsAsync(): Promise<{ granted: boolean }>;
  scheduleNotificationAsync(request: {
    content: { title: string; body: string };
    trigger: { type: string; date: Date; channelId?: string };
  }): Promise<string>;
  cancelScheduledNotificationAsync(id: string): Promise<void>;
  setNotificationChannelAsync?(
    id: string,
    channel: { name: string; importance: number; lockscreenVisibility?: number },
  ): Promise<unknown>;
  setNotificationHandler(handler: {
    handleNotification: () => Promise<{
      shouldShowBanner: boolean;
      shouldShowList: boolean;
      shouldPlaySound: boolean;
      shouldSetBadge: boolean;
    }>;
  } | null): void;
  SchedulableTriggerInputTypes: { DATE: string };
  AndroidImportance: { DEFAULT: number };
  AndroidNotificationVisibility: { PRIVATE: number };
}

export const REMINDER_CHANNEL = 'deadlines';
const INDEX_KEY = 'arogya.sla.reminders.v1';

/**
 * Production: the real module, loaded only when needed.
 *
 * Only the parts for local reminders. The package's index also loads its push-token code, which this app
 * never uses and which can contact Expo's servers. These paths are inside the package, so
 * tests/notification_parts.test.ts checks them against the installed version.
 */
export function loadNotifications(): NotificationsModule {
  return {
    ...require('expo-notifications/build/NotificationPermissions'),
    ...require('expo-notifications/build/scheduleNotificationAsync'),
    ...require('expo-notifications/build/cancelScheduledNotificationAsync'),
    ...require('expo-notifications/build/setNotificationChannelAsync'),
    ...require('expo-notifications/build/NotificationsHandler'),
    ...require('expo-notifications/build/Notifications.types'),
    ...require('expo-notifications/build/NotificationChannelManager.types'),
  } as NotificationsModule;
}

export function createExpoScheduler(n: NotificationsModule): NotificationScheduler {
  return {
    schedule: (r: PlannedReminder) =>
      n.scheduleNotificationAsync({
        content: { title: r.title, body: r.body },
        trigger: { type: n.SchedulableTriggerInputTypes.DATE, date: r.fireAt, channelId: REMINDER_CHANNEL },
      }),
    cancel: (platformId: string) => n.cancelScheduledNotificationAsync(platformId),
  };
}

export type ReminderOutcome =
  | { status: 'on'; count: number }
  | { status: 'none' } // permission given, but no deadline is still ahead
  | { status: 'denied' }
  | { status: 'unavailable' }; // no notification support here (web preview, or the module failed)

export interface ReminderDeps {
  notifications?: NotificationsModule;
  readIndex?: () => Promise<ScheduledIndex>;
  writeIndex?: (index: ScheduledIndex) => Promise<void>;
  now?: Date;
}

async function defaultRead(): Promise<ScheduledIndex> {
  const raw = await readSecure(INDEX_KEY);
  if (!raw) return {};
  try {
    const parsed = JSON.parse(raw) as unknown;
    return parsed && typeof parsed === 'object' ? (parsed as ScheduledIndex) : {};
  } catch {
    return {};
  }
}

async function defaultWrite(index: ScheduledIndex): Promise<void> {
  await writeSecure(INDEX_KEY, Object.keys(index).length ? JSON.stringify(index) : null);
}

function resolve(deps: ReminderDeps) {
  return {
    n: deps.notifications ?? loadNotifications(),
    read: deps.readIndex ?? defaultRead,
    write: deps.writeIndex ?? defaultWrite,
  };
}

/** Ask for permission only if it has not been decided; never ask again once the person refused for good. */
export async function ensureReminderPermission(n: NotificationsModule): Promise<boolean> {
  const current = await n.getPermissionsAsync();
  if (current.granted) return true;
  if (current.canAskAgain === false) return false;
  return (await n.requestPermissionsAsync()).granted;
}

/**
 * The person asked for reminders: get permission, set up the Android channel, and make the scheduled
 * notifications match the deadlines still ahead. Safe to run again (it replaces, never duplicates).
 */
export async function turnOnDeadlineReminders(events: GrievanceTimelineEvent[], deps: ReminderDeps = {}): Promise<ReminderOutcome> {
  let r;
  try {
    r = resolve(deps);
  } catch {
    return { status: 'unavailable' };
  }
  try {
    if (!(await ensureReminderPermission(r.n))) return { status: 'denied' };
    await r.n.setNotificationChannelAsync?.(REMINDER_CHANNEL, {
      name: tr('Deadline reminders'),
      importance: r.n.AndroidImportance.DEFAULT,
      lockscreenVisibility: r.n.AndroidNotificationVisibility.PRIVATE,
    });
    r.n.setNotificationHandler({
      handleNotification: async () => ({ shouldShowBanner: true, shouldShowList: true, shouldPlaySound: false, shouldSetBadge: false }),
    });
    const plan = planSlaReminders(events, deps.now ?? new Date());
    const next = await syncSlaReminders(createExpoScheduler(r.n), plan, await r.read());
    await r.write(next);
    return plan.length ? { status: 'on', count: plan.length } : { status: 'none' };
  } catch {
    return { status: 'unavailable' };
  }
}

/** Remove every scheduled reminder (the person turned them off, or deleted the case). */
export async function turnOffDeadlineReminders(deps: ReminderDeps = {}): Promise<void> {
  let r;
  try {
    r = resolve(deps);
  } catch {
    return;
  }
  try {
    await clearSlaReminders(createExpoScheduler(r.n), await r.read());
  } finally {
    await r.write({});
  }
}

/** Whether any reminder is currently scheduled by this app. */
export async function remindersAreOn(deps: ReminderDeps = {}): Promise<boolean> {
  return Object.keys(await (deps.readIndex ?? defaultRead)()).length > 0;
}
