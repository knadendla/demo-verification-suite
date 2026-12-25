import { defineConfig, devices } from '@playwright/test';

const baseURL = process.env.APP_URL;
if (!baseURL) {
  throw new Error('Set APP_URL to the environment under test, e.g. APP_URL=http://localhost:8080');
}

const outputRoot = process.env.RESULTS_DIR ?? 'results';

export default defineConfig({
  testDir: '.',
  testIgnore: ['**/node_modules/**', 'lib/**'],
  timeout: 60_000,
  expect: { timeout: 15_000 },
  retries: process.env.CI ? 1 : 0,
  workers: process.env.CI ? 2 : undefined,
  outputDir: `${outputRoot}/artifacts`,
  reporter: [
    ['list'],
    ['html', { outputFolder: `${outputRoot}/html`, open: 'never' }],
    ['junit', { outputFile: `${outputRoot}/junit.xml` }],
    ['json', { outputFile: `${outputRoot}/results.json` }],
  ],
  use: {
    baseURL,
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
    extraHTTPHeaders: { 'User-Agent': 'env-tests/playwright' },
  },
  projects: [
    { name: 'api', testMatch: /.*\.api\.spec\.ts/ },
    { name: 'ui', testMatch: /.*\.ui\.spec\.ts/, use: { ...devices['Desktop Chrome'] } },
  ],
});
