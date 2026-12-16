import { expect, test, type Page, type Route } from '@playwright/test';
import { ORIGIN, STATE_FILE } from '../account';

test.use({ storageState: STATE_FILE });

// What the person sees when the letter reader is busy, or could not read their photo. The reader's answers are
// faked here: a busy server and a bad photo cannot be produced on demand. The rest of the app is real.

const READ = '**/api/v1/bimanyay/denial-letter/read';
const PHOTO = { name: 'letter.jpg', mimeType: 'image/jpeg', buffer: Buffer.from('not-a-real-photo') };

const cors = {
  'access-control-allow-origin': ORIGIN,
  'access-control-allow-credentials': 'true',
  'access-control-expose-headers': 'Retry-After',
};
const busy = (route: Route) =>
  route.fulfill({ status: 503, headers: { ...cors, 'retry-after': '2' }, json: { detail: 'busy' } });

const notFound = { state: 'not_found', value: null, quote: null, candidates: [], source: 'rules' };
const FIELDS = ['insurer_name', 'policy_number', 'claim_number', 'letter_date', 'claimed_amount', 'paid_amount', 'denied_amount', 'stated_reason', 'clause_cited'];
const reading = (status: 'read' | 'partly_read' | 'unreadable', note: string | null) => (route: Route) =>
  route.fulfill({
    status: 200,
    headers: cors,
    json: {
      status, note, message: null, requires_confirmation: true, notice: '',
      facts: Object.fromEntries(FIELDS.map((f) => [f, notFound])),
      category_suggestion: { state: 'none', value: null, candidates: [] },
    },
  });

/** Answers the reader's requests in order (the last repeats); returns how many it got. */
async function answer(page: Page, ...answers: Array<(route: Route) => Promise<void>>) {
  const seen = { calls: 0 };
  await page.route(READ, (route) => answers[Math.min(seen.calls++, answers.length - 1)](route));
  return seen;
}

async function upload(page: Page) {
  await page.goto('/app/case/bimanyay');
  await page.locator('#bm-letter-file').setInputFiles(PHOTO);
  await page.getByRole('button', { name: 'Read my letter' }).click();
}

test('a busy reader is retried by itself and the person is told', async ({ page }) => {
  const seen = await answer(page, busy, busy, reading('read', null));
  await upload(page);
  await expect(page.locator('main')).toContainText('Trying again in 2 seconds (attempt 2 of 3)');
  await expect(page.locator('main')).toContainText('(attempt 3 of 3)');
  await expect(page.locator('main')).toContainText('We read 0 of 9 facts from your letter.');
  expect(seen.calls).toBe(3);
});

test('a reader that stays busy ends in the busy message with Try again', async ({ page }) => {
  const seen = await answer(page, busy);
  await upload(page);
  await expect(page.locator('main')).toContainText('The letter reader is busy. Please try again in a moment.');
  await expect(page.getByRole('button', { name: 'Try again' })).toBeVisible();
  expect(seen.calls).toBe(3);
});

const UNREADABLE: Array<[string | null, string]> = [
  [null, 'A clearer photo or a text PDF usually helps.'],
  ['script_tried', 'even after trying Hindi and Marathi as well'],
  ['script_not_enabled', 'this reader is not set up for those languages here yet'],
];
for (const [note, sentence] of UNREADABLE) {
  test(`an unreadable photo (${note ?? 'no cause'}) says why`, async ({ page }) => {
    await answer(page, reading('unreadable', note));
    await upload(page);
    await expect(page.locator('main')).toContainText(sentence);
  });
}

test('a dim photo is called hard to read, not partly read', async ({ page }) => {
  await answer(page, reading('partly_read', 'low_quality'));
  await upload(page);
  await expect(page.locator('main')).toContainText('This photo was hard to read');
  await expect(page.locator('main')).not.toContainText('We could only read part of this document');
});

test('unread pages are still called partly read', async ({ page }) => {
  await answer(page, reading('partly_read', 'partial'));
  await upload(page);
  await expect(page.locator('main')).toContainText('We could only read part of this document');
});
