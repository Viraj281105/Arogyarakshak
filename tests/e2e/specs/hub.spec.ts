import { expect, test } from '@playwright/test';

test('every link on the local hub answers', async ({ page, request }) => {
  await page.goto('http://localhost:47103/');
  const links = await page.locator('main a').evaluateAll((a) => a.map((x) => (x as HTMLAnchorElement).href));
  expect(links.length).toBeGreaterThan(15);
  for (const link of links) expect.soft((await request.get(link)).status(), link).toBe(200);
});
