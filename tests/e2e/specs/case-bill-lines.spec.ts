import { expect, test, type Page } from '@playwright/test';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { STATE_FILE } from '../account';

// "Use the bill in my case": a case that holds an itemised bill must fill the deductions panel with that
// bill's lines and amounts. The truth is the generator's manifest (scripts/synthetic_docs.py).
test.describe.configure({ mode: 'serial' });

const doc = (name: string) => resolve('fixtures/generated', name);
type Truth = { case: string; kind: string; truth: { items: { name: string; qty: number; amount: number }[] } };
let page: Page;

/** The textarea's expected value: the bill's lines in order, with the quantity the bill's own column states. */
function billText(): string {
  const manifest = JSON.parse(readFileSync(doc('manifest.json'), 'utf-8')) as { documents: Truth[] };
  const bill = manifest.documents.find((d) => d.case === 'stroke' && d.kind === 'bill')!;
  return bill.truth.items.map((i) => `${i.name} (Qty ${i.qty}): ${i.amount}`).join('\n');
}

async function takeBillFromCase() {
  await page.goto('/app/case/bimanyay');
  const panel = page.getByRole('region', { name: 'Paid only part of your bill?' });
  const audited = page.waitForResponse((r) => r.url().endsWith('/audit') && r.request().method() === 'POST');
  await panel.getByRole('button', { name: 'Use the bill in my case' }).click();
  expect((await audited).status()).toBe(200);
  return panel;
}

test.beforeAll(async ({ browser }) => {
  page = await (await browser.newContext({ storageState: STATE_FILE })).newPage();
});
test.afterAll(async () => { await page.context().close(); });

test('an uploaded itemised bill fills the textarea line for line, and matching works on it', async () => {
  await page.goto('/app');
  await page.locator('input[type=file]').first().setInputFiles(doc('stroke_bill.pdf'));
  await page.getByRole('checkbox', { name: /I consent/ }).check();
  await page.getByRole('button', { name: 'Read this document' }).click();
  await page.waitForURL(/\/app\/case/, { timeout: 90_000 });
  await expect(page.getByText('PDF processed in memory; the file itself was not kept.')).toHaveCount(1, { timeout: 90_000 });

  const panel = await takeBillFromCase();
  await expect(panel.getByLabel('Your bill, one item a line, with the amount at the end')).toHaveValue(billText());
  await expect(panel).toContainText('Read 7 lines, total ₹60,300.');

  // CT scan 4,800 + infusion pump 2,700; no other lines of this bill add up to 7,500.
  await panel.getByLabel('Amount the insurer did not pay (₹)').fill('7500');
  await panel.getByRole('button', { name: 'Find the lines' }).click();
  await expect(panel).toContainText('One set of lines on your bill adds up to the amount deducted.');
  const matched = panel.getByRole('list').first().getByRole('listitem');
  await expect(matched).toHaveText(['CT Scan Brain Without Contrast (Qty 1): ₹4,800', 'Infusion Pump (Qty 6): ₹2,700']);
});

test('adding the denial letter and discharge summary to the case adds no lines to the bill', async () => {
  for (const [i, name] of ['stroke_denial.pdf', 'stroke_discharge.pdf'].entries()) {
    await page.goto('/app/case');
    await page.locator('input[type=file]').first().setInputFiles(doc(name));
    await expect(page.getByText('PDF processed in memory; the file itself was not kept.')).toHaveCount(i + 2, { timeout: 90_000 });
  }
  const panel = await takeBillFromCase();
  await expect(panel.getByLabel('Your bill, one item a line, with the amount at the end')).toHaveValue(billText());
});
