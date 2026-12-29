import { useEffect, useRef, useSyncExternalStore } from 'react';
import { getStored, setStored } from './useOfflineStorage';
import { useNetworkStatus } from './useNetworkStatus';
import { api } from '../api';
import { hydrateCaseAccessTokens } from '../api/caseAuth';
import { CASHLESS_SHEET, createOfflineQueue, type QueuedAction } from '../services/offlineQueue';

const QUEUE_STORAGE_KEY = 'offline_action_queue';

async function send({ type, payload }: QueuedAction): Promise<unknown> {
  switch (type) {
    case 'BENCHMARK_MEDICINE':
      return api.dawacheck.benchmark(payload);
    case CASHLESS_SHEET:
      return payload?.caseId ? api.daavisetu.submitClaim(payload.caseId, payload.claimData) : undefined;
    case 'ANALYZE_DENIAL':
      return api.bimanyay.analyze(payload.data, payload.language);
    // Also CHECK_SCHEME from an older version of the app: it held an income, and no screen shows its answer now, so it is dropped unsent.
    default:
      return undefined;
  }
}

/** One queue for every screen. SEC-14: the case keys are loaded before the queue, so no replay runs without them. */
const queue = createOfflineQueue({
  read: () => hydrateCaseAccessTokens().catch(() => {}).then(() => getStored(QUEUE_STORAGE_KEY)),
  write: (value) => setStored(QUEUE_STORAGE_KEY, value),
  send,
});

/** `onSent` runs when a request that waited has been answered while this screen is open. */
export function useOfflineQueue(onSent?: (action: QueuedAction, response: unknown) => void) {
  const { isOnline, lastChecked } = useNetworkStatus();
  const items = useSyncExternalStore(queue.subscribe, queue.items, queue.items);
  const opening = useRef(true);
  const latest = useRef(onSent);
  useEffect(() => {
    latest.current = onSent;
  });
  useEffect(() => queue.onSent((action, response) => latest.current?.(action, response)), []);

  useEffect(() => {
    void queue.load();
  }, []);

  // At every check that found the server, never before the first one.
  useEffect(() => {
    if (!isOnline || lastChecked === null) return;
    void queue.replay(opening.current);
    opening.current = false;
  }, [isOnline, lastChecked]);

  return { queue: items, enqueueAction: queue.add, dequeueAction: queue.remove, dropSheets: queue.dropSheets };
}
