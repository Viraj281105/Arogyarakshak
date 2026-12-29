/**
 * Requests that wait on the phone for a connection. One queue for the whole app: each screen used to hold its own copy
 * and overwrite the others. A cashless sheet never leaves it without a word: it is sent, or it stays marked `stopped`
 * until the person has read why (ADR-069).
 */
export interface QueuedAction {
  id: string;
  type: string;
  payload: any;
  timestamp: number;
  retryCount: number;
  /** SEC-14: the server answered 401 or 403. Kept, and tried again when a screen opens anew, not on every heartbeat. */
  needsReauth?: boolean;
  /** Not sent any more. `refused`: the server will not take it as it is. `gave_up`: it failed too often. */
  stopped?: 'refused' | 'gave_up';
}

export const CASHLESS_SHEET = 'SUBMIT_PREAUTH';
const MAX_TRIES = 3;
/** The screens ask for a replay at every connection check; one request is not sent more often than this. */
const PAUSE_MS = 20_000;

export interface QueueParts {
  read: () => Promise<string | null>;
  /** False when the phone could not store it. */
  write: (value: string) => Promise<boolean>;
  send: (action: QueuedAction) => Promise<unknown>;
  now?: () => number;
}

const isAction = (value: any): value is QueuedAction => typeof value?.id === 'string' && typeof value.type === 'string';

/** Too Many Requests and Request Timeout pass; every other 4xx gets the same answer next time. */
const willNeverPass = (status: number) => status >= 400 && status < 500 && status !== 408 && status !== 429;

/** Whether a request that failed like this may wait for a better moment. A refused one would be refused again. */
export const mayWait = (status: number | undefined) => !status || status === 401 || !willNeverPass(status);

/** The cashless sheets that were not made yet: waiting, or stopped. */
export const sheetsOf = (items: readonly QueuedAction[]) => items.filter((i) => i.type === CASHLESS_SHEET);

export function createOfflineQueue({ read, write, send, now = Date.now }: QueueParts) {
  let items: QueuedAction[] = [];
  let loaded: Promise<void> | null = null;
  let busy = false;
  const lastTry = new Map<string, number>();
  const listeners = new Set<() => void>();
  const sentListeners = new Set<(action: QueuedAction, response: unknown) => void>();

  const save = async (next: QueuedAction[]): Promise<boolean> => {
    items = next;
    listeners.forEach((l) => l());
    return write(JSON.stringify(next)).catch(() => false);
  };

  const load = () =>
    (loaded ??= read().then(
      (stored) => {
        const parsed: unknown = JSON.parse(stored || '[]');
        items = Array.isArray(parsed) ? parsed.filter(isAction) : [];
        listeners.forEach((l) => l());
      },
    ).catch(() => {}));

  const without = (id: string) => items.filter((i) => i.id !== id);
  const change = (id: string, patch: Partial<QueuedAction>) => save(items.map((i) => (i.id === id ? { ...i, ...patch } : i)));

  /** After a failure: wait, stop, or (for the other kinds of request) drop. */
  const afterFailure = (action: QueuedAction, status: number) => {
    if (status === 401 || status === 403) return change(action.id, { needsReauth: true });
    const isSheet = action.type === CASHLESS_SHEET;
    if (isSheet && willNeverPass(status)) return change(action.id, { stopped: 'refused' });
    const tries = (action.retryCount || 0) + 1;
    if (tries < MAX_TRIES) return change(action.id, { retryCount: tries });
    return isSheet ? change(action.id, { retryCount: tries, stopped: 'gave_up' }) : save(without(action.id));
  };

  return {
    items: () => items,
    load,
    subscribe(listener: () => void) {
      listeners.add(listener);
      return () => void listeners.delete(listener);
    },
    onSent(listener: (action: QueuedAction, response: unknown) => void) {
      sentListeners.add(listener);
      return () => void sentListeners.delete(listener);
    },

    /** The id, or null when the phone could not store it: then nothing waits, and the person must be told. */
    async add(type: string, payload: unknown): Promise<string | null> {
      await load();
      const at = now();
      const id = `act_${at}_${Math.random().toString(36).slice(2, 7)}`;
      lastTry.set(id, at);
      if (await save([...items, { id, type, payload, timestamp: at, retryCount: 0 }])) return id;
      await save(without(id));
      return null;
    },

    async remove(id: string) {
      await load();
      await save(without(id));
    },

    /** Forgets the case's older sheets: a newer one was sent, or the case is deleted. */
    async dropSheets(caseId: string) {
      await load();
      const kept = items.filter((i) => i.type !== CASHLESS_SHEET || i.payload?.caseId !== caseId);
      if (kept.length < items.length) await save(kept);
    },

    /** Sends what waits, one after the other. `fromStart` also tries those the server gave no right to before. */
    async replay(fromStart: boolean) {
      await load();
      if (busy) return;
      busy = true;
      try {
        for (const { id } of [...items]) {
          const action = items.find((i) => i.id === id);
          if (!action || action.stopped || (action.needsReauth && !fromStart)) continue;
          if (now() - (lastTry.get(id) ?? -PAUSE_MS) < PAUSE_MS) continue;
          lastTry.set(id, now());
          try {
            const response = await send(action);
            await save(without(id));
            sentListeners.forEach((l) => l(action, response));
          } catch (error) {
            await afterFailure(action, (error as { statusCode?: number } | null)?.statusCode ?? 0);
          }
        }
      } finally {
        busy = false;
      }
    },
  };
}
