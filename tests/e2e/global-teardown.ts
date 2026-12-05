import { request } from '@playwright/test';
import { readFileSync, rmSync } from 'node:fs';
import { ACCOUNT_FILE, API, ORIGIN } from './account';

export default async function teardown() {
  const account = JSON.parse(readFileSync(ACCOUNT_FILE, 'utf-8'));
  const api = await request.newContext({ extraHTTPHeaders: { origin: ORIGIN } });
  await api.post(`${API}/login`, { data: account });
  const deleted = await api.delete(`${API}/me`, { data: { password: account.password } });
  if (!deleted.ok()) console.warn(`throwaway account not deleted: ${deleted.status()}`);
  await api.dispose();
  rmSync('.auth', { recursive: true, force: true });
}
