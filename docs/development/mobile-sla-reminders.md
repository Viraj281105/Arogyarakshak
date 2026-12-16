# Mobile SLA reminders (status: delivery written and unit-tested; NOT yet checked on a phone)

`apps/mobile/src/services/slaReminders.ts` turns the BimaNyay timeline (`/api/v1/bimanyay/timeline`)
into local reminders for the two short statutory windows (insurer GRO, Bima Bharosa): one
3 days before and one on the deadline day, 09:00 local. The one-year Ombudsman limit is excluded.

- `planSlaReminders(events, now)` — pure; drops past times, closed tiers and malformed dates.
- `syncSlaReminders(scheduler, plan, current)` — idempotent; cancels reminders that are no longer
  planned (e.g. the dispute moved to the next tier). `clearSlaReminders` removes everything and
  must be called when a case is deleted.
- Wording states the date only; it never predicts an outcome or gives legal advice.

## Delivery (2026-12-14, week plan 5.1)
`apps/mobile/src/services/notificationScheduler.ts` implements `NotificationScheduler` with
`expo-notifications` (`~58.1.11`, MIT, from the npm registry, Expo's own repository; installed in the Docker
volume, never on the host; added 5 packages). Local notifications only: nothing goes to a server or push service.

- The person taps **Remind me before each deadline** on the BimaNyay timeline; the phone's own permission prompt
  appears then, not at start-up. A refusal is respected and explained; "Turn reminders off" cancels everything.
- Text is the planner's generic wording (window name and date). No diagnosis, insurer, claim number or amount
  (tested). The Android channel `deadlines` is private on the lock screen.
- Ids of scheduled reminders are kept in the device's secure store; running it again replaces, never duplicates.
  Deleting a case turns all reminders off.
- `app.json`: `expo-notifications` plugin with the default channel, and the `POST_NOTIFICATIONS` permission. No
  exact-alarm permission: a 09:00 reminder may arrive a few minutes late.

## Not done: check on a real phone (task 5.8)
The fake-module tests cannot show that a reminder arrives. Build a test APK for the home network, set a dispute
whose deadline is a few days ahead with **synthetic** documents only, tap the button, and confirm: the permission
prompt appears; a reminder arrives at 09:00 with no health detail on the lock screen; turning reminders off stops it.
Record the result here. Local reminders are also lost if the phone is restarted on some Android makers' battery
savers; that is unchecked.

## Expo SDK (resolved 2026-10-15)
`apps/mobile` stays on Expo SDK 52. A dependabot "bump postcss" commit had changed `expo` to
`~57.0.25`; that was reverted and postcss is kept current with an `overrides` entry.
