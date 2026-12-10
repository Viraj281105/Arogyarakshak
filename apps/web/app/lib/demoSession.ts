/**
 * Demo-mode state that must outlive one page of the app (demo mode only).
 *
 * Two demo-day failures came from keeping this in component state:
 * - A rate-limited (HTTP 429) status request left the status unknown, which hid the DEMO MODE
 *   banner and the operator controls; every page change asked again and spent more of the limit.
 * - The one-time reviewer credentials and the operator key vanished as soon as the page changed.
 *
 * Everything here lives in this tab's JavaScript memory only: never web storage or cookies, so a
 * reload or a new tab forgets it. The status is asked for once per tab (demo mode does not change
 * while a server runs) and retried on rate limits, lost connections and server errors.
 */

import type { DemoCredentials, DemoStatus } from "./demo";

const MAX_RETRIES = 6;
const BASE_DELAY_MS = 2_000;
const MAX_DELAY_MS = 30_000;

/** Milliseconds to wait before retry number `attempt` (0-based), or null to give up. */
export function demoStatusRetryDelay(status: number, attempt: number): number | null {
  const retryable = status === 429 || status === 0 || status >= 500;
  if (!retryable || attempt >= MAX_RETRIES) return null;
  return Math.min(BASE_DELAY_MS * 2 ** attempt, MAX_DELAY_MS);
}

const statusOf = (err: unknown): number => {
  const s = (err as { status?: unknown } | null)?.status;
  return typeof s === "number" ? s : 0;
};

const wait = (ms: number) => new Promise<void>((resolve) => setTimeout(resolve, ms));

let statusCache: DemoStatus | null = null;
let statusInFlight: Promise<DemoStatus> | null = null;

/**
 * The server's demo status, fetched at most once per tab. Concurrent callers share one request;
 * a failure that will not recover (for example 401) rejects and is not cached.
 */
export function loadDemoStatusOnce(
  fetcher: () => Promise<DemoStatus>,
  sleep: (ms: number) => Promise<void> = wait,
): Promise<DemoStatus> {
  if (statusCache) return Promise.resolve(statusCache);
  if (statusInFlight) return statusInFlight;
  statusInFlight = (async () => {
    for (let attempt = 0; ; attempt += 1) {
      try {
        const status = await fetcher();
        statusCache = status;
        return status;
      } catch (err) {
        const delay = demoStatusRetryDelay(statusOf(err), attempt);
        if (delay === null) throw err;
        await sleep(delay);
      }
    }
  })().finally(() => {
    statusInFlight = null;
  });
  return statusInFlight;
}

let credentials: DemoCredentials | null = null;
let operatorKey = "";

export const getDemoCredentials = (): DemoCredentials | null => credentials;
export const setDemoCredentials = (c: DemoCredentials | null): void => {
  credentials = c;
};
export const getDemoKey = (): string => operatorKey;
export const setDemoKey = (k: string): void => {
  operatorKey = k;
};

/** Forget the operator key and credentials (on sign-out); the server's demo status stays. */
export function clearDemoSecrets(): void {
  credentials = null;
  operatorKey = "";
}

/** Test hook: forget everything, as a reload would. */
export function _resetDemoSessionForTests(): void {
  statusCache = null;
  statusInFlight = null;
  credentials = null;
  operatorKey = "";
}
