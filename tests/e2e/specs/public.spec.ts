import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';

const PAGES = ['/', '/help', '/login', '/register'];

/** Pages merged into the home page and /help (ADR-052): the old address, and what must be in view. */
const MOVED: [string, RegExp, string][] = [
  ['/how-it-works', /\/#story$/, '#story'],
  ['/platform/billnyay', /\/#paper-billnyay$/, '#paper-billnyay[aria-selected="true"]'],
  ['/security', /\/help#privacy$/, '#privacy'],
  ['/about', /\/help#about$/, '#about'],
];

for (const path of PAGES) {
  test(`${path} renders with no broken assets, errors or sideways scroll`, async ({ page }) => {
    const problems: string[] = [];
    page.on('pageerror', (error) => problems.push(`script: ${error.message}`));
    page.on('response', (r) => {
      // Signed out, /auth/me answers 401 by design.
      if (r.status() >= 400 && !r.url().endsWith('/auth/me')) problems.push(`${r.status()} ${r.url()}`);
    });
    await page.goto(path);
    await expect(page.locator('h1').first()).toBeVisible();
    await page.waitForTimeout(1000);
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
    expect(overflow, 'page is wider than the screen').toBeLessThanOrEqual(1);
    expect(problems).toEqual([]);
  });

  test(`${path} has no serious accessibility violations`, async ({ page }) => {
    await page.emulateMedia({ reducedMotion: 'reduce' });
    await page.goto(path);
    await page.waitForTimeout(1500);
    const { violations } = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa']).analyze();
    const serious = violations.filter((v) => v.impact === 'serious' || v.impact === 'critical');
    expect(serious.map((v) => `${v.id}: ${v.nodes.length} node(s), e.g. ${v.nodes[0].target}`)).toEqual([]);
  });
}

for (const [path, address, target] of MOVED) {
  test(`${path} still leads to its content`, async ({ page }) => {
    await page.goto(path);
    await expect(page).toHaveURL(address);
    await expect(page.locator(target)).toBeInViewport();
  });
}

test('a link to the limits of one check opens its row', async ({ page }) => {
  await page.goto('/help#limits-billnyay');
  await expect(page.locator('#limits-billnyay')).toBeVisible();
});

test('signed-out visitors cannot open the workspace', async ({ page }) => {
  await page.goto('/app');
  await expect(page).toHaveURL(/\/login/);
});

for (const language of ['हिंदी', 'मराठी']) {
  test(`the interface switches to ${language}`, async ({ page }) => {
    await page.goto('/login');
    const heading = page.locator('h1').first();
    await expect(heading).toHaveText('Sign in');
    const choice = page.getByRole('button', { name: language, exact: true }).filter({ visible: true });
    // On a phone the language buttons live inside the menu.
    if ((await choice.count()) === 0) await page.getByRole('button', { name: /menu/i }).first().click();
    await choice.first().click();
    await expect(heading).toHaveText(/[ऀ-ॿ]/);
  });
}
