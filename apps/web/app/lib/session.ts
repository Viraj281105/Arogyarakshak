// Account session state for the web client (ADR-026). The session itself is an httpOnly
// cookie (`__Host-arogya_session`) the page cannot read; this module only remembers what the
// API last said about it (GET /auth/me) so the header, the case desk and the settings page agree.
// Nothing here is written to storage: a reload asks the API again.
import { accountPaths, isAuthPath, type AccountUser } from "../shared/api-client/accounts";
import { API_BASE } from "./apiBase";
import { clearDemoSecrets } from "./demoSession";

/**
 * - unknown: not asked yet; checking: GET /auth/me in flight
 * - signed-in / signed-out: the API answered
 * - expired: we were signed in and a request came back 401 (idle or absolute timeout, sign-out
 *   in another tab, password changed elsewhere)
 * - unreachable: no answer (API down, or a credentialed request was refused by CORS because the
 *   API's CORS_ORIGINS does not list this site; nobody can sign in then)
 */
export type AccountStatus = "unknown" | "checking" | "signed-in" | "signed-out" | "expired" | "unreachable";

export interface AccountState {
  status: AccountStatus;
  user: AccountUser | null;
}

let state: AccountState = { status: "unknown", user: null };
const listeners = new Set<() => void>();

function setState(next: AccountState): void {
  // The demo operator key and one-time credentials belong to whoever was signed in.
  if (next.status === "signed-out" || next.status === "expired") clearDemoSecrets();
  state = next;
  listeners.forEach((l) => l());
}

export function getAccountState(): AccountState {
  return state;
}

const SERVER_STATE: AccountState = { status: "unknown", user: null };
export function getServerAccountState(): AccountState {
  return SERVER_STATE;
}

export function subscribeAccount(listener: () => void): () => void {
  listeners.add(listener);
  return () => listeners.delete(listener);
}

let inflight: Promise<AccountState> | null = null;

const ACCOUNT_RETRIES = 3;
const wait = (ms: number) => new Promise<void>((resolve) => setTimeout(resolve, ms));

/** Delay before retry `attempt` (0-based): the server's Retry-After (seconds, capped), else 2 s, 4 s, 8 s. */
function retryDelay(res: Response, attempt: number): number {
  const seconds = Number(res.headers.get("Retry-After"));
  return Number.isFinite(seconds) && seconds > 0 ? Math.min(seconds, 30) * 1000 : 2000 * 2 ** attempt;
}

/**
 * Asks the API who is signed in. Concurrent callers share one request.
 *
 * A rate limit (429) or a passing server error (5xx) says nothing about the session: a signed-in
 * workspace stays signed in (the request that hit the limit shows its own error), and a first
 * check retries a few times before reporting the server unreachable. Previously every non-401
 * answer meant "The server cannot be reached", which a busy walkthrough triggered by hitting the
 * API's per-client request limit.
 */
export function refreshAccount(
  fetchImpl: typeof fetch = fetch,
  sleep: (ms: number) => Promise<void> = wait,
): Promise<AccountState> {
  if (inflight) return inflight;
  const before = state.status;
  if (before === "unknown") setState({ status: "checking", user: null });
  inflight = (async () => {
    try {
      for (let attempt = 0; ; attempt += 1) {
        const res = await fetchImpl(`${API_BASE}${accountPaths.me}`, {
          credentials: "include",
          headers: { Accept: "application/json" },
        });
        if (res.ok) {
          setState({ status: "signed-in", user: (await res.json()) as AccountUser });
          break;
        }
        if (res.status === 401) {
          setState({ status: before === "signed-in" ? "expired" : "signed-out", user: null });
          break;
        }
        const transient = res.status === 429 || res.status >= 500;
        if (transient && before === "signed-in") break;
        if (transient && attempt < ACCOUNT_RETRIES) {
          await sleep(retryDelay(res, attempt));
          continue;
        }
        setState({ status: "unreachable", user: null });
        break;
      }
    } catch {
      setState({ status: "unreachable", user: null });
    } finally {
      inflight = null;
    }
    return state;
  })();
  return inflight;
}

/** Starts the first check if nobody has asked yet (header and pages call this on mount). */
export function ensureAccountChecked(): void {
  if (state.status === "unknown") void refreshAccount();
}

export function markSignedIn(user: AccountUser): void {
  setState({ status: "signed-in", user });
}

export function markSignedOut(): void {
  setState({ status: "signed-out", user: null });
}

/**
 * Called for every 401 from a non-account route. While signed in that means the session ended
 * (expired, revoked, signed out elsewhere); otherwise the state may simply be stale, so ask again.
 */
export function noteUnauthorized(path: string): void {
  if (isAuthPath(path)) return;
  if (state.status === "signed-in") setState({ status: "expired", user: null });
  else if (state.status !== "checking") void refreshAccount();
}

/**
 * Credentials mode for API requests. The cookie must travel ("include") whenever a session may
 * exist. When the API said there is none, or could not be reached, requests go without it
 * ("same-origin"), so the few public requests still get an answer from an API whose
 * CORS_ORIGINS is a wildcard (which refuses every credentialed cross-origin request).
 */
export function requestCredentials(): RequestCredentials {
  return state.status === "signed-out" || state.status === "unreachable" ? "same-origin" : "include";
}

/** Test hook: back to the initial state. */
export function resetAccountStateForTests(): void {
  state = { status: "unknown", user: null };
  inflight = null;
  listeners.clear();
}
