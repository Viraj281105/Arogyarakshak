// One throwaway account per run, random credentials, deleted (with its cases) at the end.
export const ACCOUNT_FILE = '.auth/account.json';
export const STATE_FILE = '.auth/state.json';
export const API = 'http://localhost:47101/api/v1/kadi/auth';
export const ORIGIN = 'http://localhost:47100';
// The installed Google Chrome by default. PW_CHANNEL= (empty) uses Playwright's own Chromium, e.g. in a container.
export const CHANNEL = (process.env.PW_CHANNEL ?? 'chrome') || undefined;
