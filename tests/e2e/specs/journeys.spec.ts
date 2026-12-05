import { expect, test, type Page } from '@playwright/test';
import { resolve } from 'node:path';
import { STATE_FILE } from '../account';

test.use({ storageState: STATE_FILE });

const doc = (name: string) => resolve('fixtures/generated', name);

async function uploadAndAudit(page: Page, file: string) {
  await page.goto('/app');
  await page.locator('input[type=file]').first().setInputFiles(doc(file));
  await page.getByRole('checkbox', { name: /I consent/ }).check();
  await page.getByRole('button', { name: 'Read this document' }).click();
  await page.waitForURL(/\/app\/case/, { timeout: 90_000 });
  await page.getByRole('link', { name: 'BillNyay (Bill Audit)' }).first().click();
  await expect(page).toHaveURL(/billnyay/);
  await expect(page.getByText('The document is still being read')).toBeHidden({ timeout: 90_000 });
  await page.getByRole('button', { name: /Run the CGHS audit/ }).click();
}

test('a bill with one charge per line is audited and overcharges are shown', async ({ page }) => {
  await uploadAndAudit(page, 'appendix_bill_plain.txt');
  const main = page.locator('main');
  await expect(main).toContainText('Laparoscopic Appendectomy');
  await expect(main).toContainText('68,000');
  await expect(main).toContainText('33,000');
});

for (const variant of ['pdf', 'scan', 'photo']) {
  const file = variant === 'pdf' ? 'appendix_bill.pdf' : `appendix_bill_${variant}.jpg`;
  test(`a table-layout bill (${variant}) is read`, async ({ page }) => {
    await uploadAndAudit(page, file);
    await expect(page.locator('main')).toContainText('Laparoscopic Appendectomy', { timeout: 15_000 });
    await expect(page.locator('main')).toContainText('33,000');
  });
}

test('SchemeSetu answers an eligibility question', async ({ page }) => {
  await page.goto('/app/case/schemesetu');
  await page.getByRole('spinbutton', { name: /Annual Family Income/ }).fill('180000');
  await page.getByRole('combobox', { name: /State of residence/ }).selectOption('Maharashtra');
  await page.locator('main form button[type=submit], main button:has-text("Check")').first().click();
  await expect(page.locator('main')).toContainText(/PM-JAY|MJPJAY/);
  await expect(page.locator('main')).toContainText(/provisional/i);
});

test('DawaCheck compares a price per tablet with the ceiling', async ({ page }) => {
  await page.goto('/app/case/dawacheck');
  await page.getByRole('textbox', { name: /Medicine name and strength/ }).fill('Paracetamol 650mg');
  await page.getByRole('spinbutton', { name: /Amount paid/ }).fill('48');
  await page.getByRole('combobox', { name: /What the amount paid is for/ }).selectOption('One tablet / capsule / vial');
  await page.getByRole('button', { name: 'Compare with the ceiling' }).click();
  await expect(page.locator('main')).toContainText('2.05');
});
