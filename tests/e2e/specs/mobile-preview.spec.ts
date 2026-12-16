import { expect, test, devices } from '@playwright/test';
import { readFileSync } from 'node:fs';
import { ACCOUNT_FILE, CHANNEL } from '../account';

// The mobile app's web build. It does not exercise the camera, secure storage or a device.
test.use({ ...devices['Pixel 7'], channel: CHANNEL });

test('the mobile preview signs in and opens every module tab', async ({ page }) => {
  const account = JSON.parse(readFileSync(ACCOUNT_FILE, 'utf-8'));
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  await page.goto('http://localhost:47102/');
  await page.locator('input').nth(0).fill(account.email);
  await page.locator('input').nth(1).fill(account.password);
  await page.getByRole('button', { name: 'Sign in' }).last().click();
  for (const name of ['BillNyay', 'DaaviSetu', 'BimaNyay', 'SchemeSetu', 'DawaCheck']) {
    const tab = page.locator('[role=tab], a[href]').filter({ hasText: name }).first();
    await tab.click();
    await expect(tab, `${name} tab is selected`).toHaveAttribute('aria-selected', 'true');
  }
  expect(errors).toEqual([]);
});
