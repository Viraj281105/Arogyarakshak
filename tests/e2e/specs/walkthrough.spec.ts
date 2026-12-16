import { expect, test, type Page } from '@playwright/test';
import { resolve } from 'node:path';
import { STATE_FILE } from '../account';

// A guided walk through the whole product with one throwaway case: upload, every module, the claim
// pack, then deletion. Each step is its own test so a failure names the step.
test.describe.configure({ mode: 'serial' });
test.use({ storageState: STATE_FILE });

const doc = (name: string) => resolve('fixtures/generated', name);
let page: Page;
const externalHosts = new Set<string>();

test.beforeAll(async ({ browser }) => {
  const ctx = await browser.newContext({ storageState: STATE_FILE });
  page = await ctx.newPage();
  page.on('request', (r) => {
    const u = new URL(r.url());
    if (!['localhost', '127.0.0.1'].includes(u.hostname) && u.protocol.startsWith('http')) externalHosts.add(u.hostname);
  });
});
test.afterAll(async () => { await page.context().close(); });

test('1. a denial letter is uploaded with consent and a case opens', async () => {
  await page.goto('/app');
  await expect(page.getByRole('button', { name: 'Read this document' })).toBeDisabled();
  await page.locator('input[type=file]').first().setInputFiles(doc('stroke_denial.pdf'));
  await page.getByRole('checkbox', { name: /I consent/ }).check();
  await page.getByRole('button', { name: 'Read this document' }).click();
  await page.waitForURL(/\/app\/case/, { timeout: 90_000 });
  await expect(page.getByRole('heading', { name: 'Case overview' })).toBeVisible();
  await expect(page.getByRole('heading', { name: 'Documents kept' })).toBeVisible();
});

test('2. a discharge summary is added to the same case', async () => {
  await page.goto('/app/case');
  await page.locator('input[type=file]').first().setInputFiles(doc('stroke_discharge.pdf'));
  // choosing the file uploads it; the header control has no separate submit button
  await expect(page.getByText('PDF processed in memory; the file itself was not kept.')).toHaveCount(2, { timeout: 90_000 });
});

test('3. DaaviSetu checks readiness and fills the pre-authorisation form', async () => {
  await page.goto('/app/case/daavisetu');
  await page.getByRole('button', { name: 'Check documentation readiness' }).click();
  await expect(page.locator('main')).toContainText(/\d of \d commonly requested documents were found/, { timeout: 60_000 });
  await page.getByPlaceholder("Enter the patient's full name").fill('Test Patient');
  await page.getByPlaceholder('Enter the policy number').fill('POL-TEST-0001');
  const blanks = page.getByPlaceholder('Leave blank to use the uploaded document');
  await blanks.nth(0).fill('Test Hospital, Pune');
  await blanks.nth(1).fill('Thrombolysis and ICU care');
  await blanks.nth(2).fill('Ischaemic stroke');
  await page.getByPlaceholder('Leave blank to use the bill total').fill('250000');
  await page.getByRole('button', { name: 'Fill the pre-authorisation form' }).click();
  await expect(page.getByText('Your pre-authorisation form')).toBeVisible({ timeout: 60_000 });
  await expect(page.locator('main')).toContainText('Test Hospital, Pune');
  await expect(page.locator('main')).toContainText('₹2,50,000');
  await expect(page.getByRole('button', { name: 'Download pre-authorisation PDF' })).toBeVisible();
});

test('4. BimaNyay analyses the denial and drafts appeals', async () => {
  await page.goto('/app/case/bimanyay');
  await page.locator('#bm-policy').fill('POL-TEST-0001');
  await page.locator('#bm-insurer').fill('Test Insurer');
  await page.locator('#bm-tenure').fill('3');
  await page.locator('#bm-claimed').fill('250000');
  await page.locator('#bm-denied').fill('250000');
  await page.locator('#bm-reason').fill('Treatment denied as not medically necessary');
  await page.locator('#bm-diagnosis').fill('Ischaemic stroke');
  await page.locator('#bm-category').selectOption('NOT_MEDICALLY_NECESSARY');
  await page.getByRole('button', { name: 'Check the denial and draft appeals' }).click();
  await expect(page.getByText('Checking the denial against IRDAI rules')).toBeHidden({ timeout: 120_000 });
  await expect(page.locator('main')).toContainText('Tier 1: Insurer GRO Appeal');
  await expect(page.locator('main')).toContainText('Ask the insurer in writing');
});

test('4b. the deductions panel can take the bill from the case', async () => {
  await page.goto('/app/case/bimanyay');
  const panel = page.getByRole('region', { name: 'Paid only part of your bill?' });
  const audited = page.waitForResponse((r) => r.url().endsWith('/audit') && r.request().method() === 'POST');
  await panel.getByRole('button', { name: 'Use the bill in my case' }).click();
  const answer = await audited;
  expect(answer.status()).toBe(200);
  const { audit_items: items } = await answer.json();
  if (items.length === 0) await expect(panel).toContainText('No bill lines were found in your case.');
  else await expect(panel.getByLabel('Your bill, one item a line, with the amount at the end')).toHaveValue(new RegExp(String(items[0].charged)));
});

test('5. SchemeSetu and DawaCheck work inside the case', async () => {
  await page.goto('/app/case/schemesetu');
  await expect(page.getByRole('spinbutton', { name: /Annual Family Income/ })).toBeVisible();
  await page.goto('/app/case/dawacheck');
  await expect(page.getByRole('textbox', { name: /Medicine name and strength/ })).toBeVisible();
});

test('6. the Reports page offers the claim pack as a download', async () => {
  await page.goto('/app/case/reports');
  await expect(page.getByRole('heading', { name: 'Claim Pack', exact: true })).toBeVisible();
  const [download] = await Promise.all([
    page.waitForEvent('download', { timeout: 60_000 }),
    page.getByRole('button', { name: /Download Claim Pack/ }).click(),
  ]);
  expect(download.suggestedFilename()).toMatch(/\.zip$/i);
});

test('7. deleting the case removes it (zero retention)', async () => {
  await page.goto('/app/case');
  await page.getByRole('button', { name: 'Delete this case' }).first().click();
  await page.getByRole('button', { name: 'Delete the case' }).click();
  await page.waitForURL(/\/app$/, { timeout: 30_000 });
  await expect(page.getByRole('heading', { name: 'My cases' })).toBeVisible();
});

test('8. the whole walk contacted no host outside this machine', async () => {
  expect([...externalHosts]).toEqual([]);
});
