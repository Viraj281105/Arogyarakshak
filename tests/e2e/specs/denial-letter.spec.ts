import { expect, test } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';
import { resolve } from 'node:path';
import { STATE_FILE } from '../account';

test.use({ storageState: STATE_FILE });

// Week plan task 3.8: demo letter D (synthetic) from upload to the finished appeal drafts, in the browser.
const LETTER = resolve('../../demo/documents/D_insurance_denial_letter.txt');

test('letter D: upload, check what was read, confirm, and get the appeal drafts', async ({ page }) => {
  await page.goto('/app/case/bimanyay');
  await page.locator('#bm-letter-file').setInputFiles(LETTER);
  await page.getByRole('button', { name: 'Read my letter' }).click();

  // The reader proposes; nothing is in the form yet.
  await expect(page.getByRole('heading', { name: 'Check what we read from your letter' })).toBeVisible();
  await expect(page.locator('#bm-policy')).toHaveValue('');
  await expect(page.locator('#bm-fact-policy_number')).toHaveValue('DEMO-POL-0042');
  await expect(page.locator('#bm-fact-claim_number')).toHaveValue('DEMO-D-7788');
  const apply = page.getByRole('button', { name: 'Use these in my appeal' });
  await expect(apply).toHaveAttribute('aria-disabled', 'true');

  // With several possible sentences the person picks the reason first; the type depends on it. This letter has one.
  await expect(page.locator('input[name="bm-fact-stated_reason"]')).toHaveCount(0);
  // The letter names both a non-disclosure and an exclusion clause: the person picks the type.
  await page.locator('input[name="bm-fact-category"]').first().check();

  // Confirm each proposed value; type what the letter does not say.
  await page.getByRole('checkbox', { name: 'This is correct' }).evaluateAll((boxes) => boxes.forEach((b) => (b as HTMLInputElement).click()));
  await page.locator('#bm-fact-insurer_name').fill('Demo Health Insurer');
  await page.locator('#bm-fact-claimed_amount').fill('180000');
  await page.locator('#bm-fact-denied_amount').fill('180000');
  await expect(apply).toHaveAttribute('aria-disabled', 'false');
  await apply.click();

  // Only confirmed values reached the form.
  await expect(page.locator('#bm-policy')).toHaveValue('DEMO-POL-0042');
  await expect(page.locator('#bm-claim-number')).toHaveValue('DEMO-D-7788');
  await expect(page.locator('#bm-category')).toHaveValue('PED_NON_DISCLOSURE');

  // What is still missing is typed by hand, as always.
  await page.locator('#bm-tenure').fill('6');
  await page.locator('#bm-diagnosis').fill('Cerebral infarction');
  await page.getByRole('button', { name: 'Check the denial and draft appeals' }).click();

  const main = page.locator('main');
  await expect(main).toContainText('Claim No: DEMO-D-7788');
  await expect(main).toContainText('DEMO-POL-0042');
});

// Week plan task 3.7: no automated accessibility finding on the upload and check screens, and the check screen
// can be used from the keyboard alone. (A screen reader has not been tried: see docs/design/denial-letter-confirm.md.)
test('upload and check screens: no axe finding, keyboard only', async ({ page }) => {
  await page.goto('/app/case/bimanyay');
  const wcag = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'];
  expect((await new AxeBuilder({ page }).withTags(wcag).analyze()).violations).toEqual([]);

  await page.locator('#bm-letter-file').setInputFiles(LETTER);
  await page.locator('#bm-letter-file').focus();
  await page.keyboard.press('Tab');
  await page.keyboard.press('Enter'); // "Read my letter"
  const heading = page.getByRole('heading', { name: 'Check what we read from your letter' });
  await expect(heading).toBeFocused();
  expect((await new AxeBuilder({ page }).withTags(wcag).analyze()).violations).toEqual([]);

  // "None of these" moves focus into the text box it reveals.
  const none = page.getByRole('radio', { name: 'None of these, I will type it' }).first();
  if (await none.count()) {
    await none.check();
    await expect(page.locator('.bm-fact-choices input[type="text"], .bm-fact-choices textarea').first()).toBeFocused();
  }
});
