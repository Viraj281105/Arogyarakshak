import { defineConfig, devices } from '@playwright/test';
import { CHANNEL } from './account';

// Runs against the already-running local stack (scripts/stack.ps1 up). Uses the installed
// Chrome, so no browser is downloaded. One worker: the API rate-limits per client address.
export default defineConfig({
  testDir: './specs',
  globalSetup: './global-setup.ts',
  globalTeardown: './global-teardown.ts',
  workers: 1,
  timeout: 120_000,
  expect: { timeout: 30_000 },
  reporter: [['list'], ['html', { open: 'never' }]],
  use: { baseURL: 'http://localhost:47100', channel: CHANNEL, screenshot: 'only-on-failure', trace: 'retain-on-failure' },
  projects: [
    { name: 'desktop', use: { viewport: { width: 1366, height: 800 } } },
    // Same web app on a phone-sized touch screen: layout only, not the native mobile app.
    { name: 'phone', use: { ...devices['Pixel 7'], channel: CHANNEL }, testMatch: /public\.spec\.ts/ },
  ],
});
