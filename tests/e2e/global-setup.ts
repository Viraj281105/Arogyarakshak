import { chromium, expect } from '@playwright/test';
import { randomBytes } from 'node:crypto';
import { mkdirSync, writeFileSync } from 'node:fs';
import { ACCOUNT_FILE, API, CHANNEL, ORIGIN, STATE_FILE } from './account';

export default async function setup() {
  const account = { email: `e2e-${randomBytes(6).toString('hex')}@example.test`, password: randomBytes(18).toString('base64url') };
  mkdirSync('.auth', { recursive: true });
  writeFileSync(ACCOUNT_FILE, JSON.stringify(account));
  const browser = await chromium.launch({ channel: CHANNEL });
  const page = await browser.newPage();
  const registered = await page.request.post(`${API}/register`, { data: account, headers: { origin: ORIGIN } });
  expect(registered.status()).toBe(202);
  await page.goto(`${ORIGIN}/login`);
  await page.getByRole('textbox', { name: 'Email address' }).fill(account.email);
  await page.getByRole('textbox', { name: 'Password' }).fill(account.password);
  await page.getByRole('button', { name: 'Sign in', exact: true }).click();
  await page.waitForURL(`${ORIGIN}/app`);
  await page.context().storageState({ path: STATE_FILE });
  await browser.close();
}
