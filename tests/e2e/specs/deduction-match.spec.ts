import { expect, test } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';
import { STATE_FILE } from '../account';

test.use({ storageState: STATE_FILE });

// Part payment (roadmap 4.4): the person types what was not paid and their bill; the real API does the arithmetic.

const BILL = 'Room rent 3 days 9000\nGloves x 10  450\nNursing charges 1,800\nMRI scan: Rs. 6,500\nPharmacy 1200';

test('the lines that add up to the deduction are shown, with no finding about the insurer', async ({ page }) => {
  await page.goto('/app/case/bimanyay');
  const panel = page.getByRole('region', { name: 'Paid only part of your bill?' });
  await panel.getByLabel('Amount the insurer did not pay (₹)').fill('2,250');
  await panel.getByLabel('Your bill, one item a line, with the amount at the end').fill(BILL);
  await expect(panel).toContainText('Read 5 lines, total ₹18,950.');
  await panel.getByRole('button', { name: 'Find the lines' }).click();
  await expect(panel).toContainText('One set of lines on your bill adds up to the amount deducted.');
  await expect(panel.getByRole('listitem').filter({ hasText: 'Nursing charges' })).toContainText('₹1,800');
  await expect(panel).toContainText('Lines often not paid as consumables, ₹450 in all:');
  await expect(panel).toContainText('not a finding about the insurer');
  const scan = await new AxeBuilder({ page }).include('section[aria-labelledby="bm-deduction-title"]').analyze();
  expect(scan.violations.map((v) => v.id)).toEqual([]);
});

test('no match is said plainly, and a line without an amount is named', async ({ page }) => {
  await page.goto('/app/case/bimanyay');
  const panel = page.getByRole('region', { name: 'Paid only part of your bill?' });
  await panel.getByLabel('Amount the insurer did not pay (₹)').fill('123');
  await panel.getByLabel('Your bill, one item a line, with the amount at the end').fill('Total as below\nRoom rent 9000');
  await expect(panel).toContainText('Not read (no amount or no name): line 1.');
  await panel.getByRole('button', { name: 'Find the lines' }).click();
  await expect(panel).toContainText('No lines add up to this amount.');
});

test('the panel starts from the refused amount already in the form, and fits a phone', async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 812 });
  await page.goto('/app/case/bimanyay');
  await page.locator('#bm-denied').fill('4500');
  await expect(page.locator('#bm-deducted')).toHaveValue('4500');
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  expect(overflow).toBeLessThanOrEqual(0);
});

test('an answer does not stay on screen after the amount it was for changes', async ({ page }) => {
  await page.goto('/app/case/bimanyay');
  const panel = page.getByRole('region', { name: 'Paid only part of your bill?' });
  await page.locator('#bm-denied').fill('2250');
  await panel.getByLabel('Your bill, one item a line, with the amount at the end').fill(BILL);
  await panel.getByRole('button', { name: 'Find the lines' }).click();
  await expect(panel).toContainText('One set of lines on your bill adds up to the amount deducted.');
  await page.locator('#bm-denied').fill('123');
  await expect(panel.getByLabel('Amount the insurer did not pay (₹)')).toHaveValue('123');
  await expect(panel).not.toContainText('adds up to the amount deducted');
});

test('a reply that arrives after the bill was edited is not shown', async ({ page }) => {
  await page.goto('/app/case/bimanyay');
  const panel = page.getByRole('region', { name: 'Paid only part of your bill?' });
  let release = () => {};
  const held = new Promise<void>((done) => { release = done; });
  await page.route('**/deductions/match', async (route) => { await held; await route.continue(); });
  await panel.getByLabel('Amount the insurer did not pay (₹)').fill('2250');
  const box = panel.getByLabel('Your bill, one item a line, with the amount at the end');
  await box.fill(BILL);
  await panel.getByRole('button', { name: 'Find the lines' }).click();
  await box.fill('Room rent 9000');
  const answered = page.waitForResponse('**/deductions/match');
  release();
  await answered;
  await page.waitForTimeout(500);
  await expect(panel).not.toContainText('adds up to the amount deducted');
});
