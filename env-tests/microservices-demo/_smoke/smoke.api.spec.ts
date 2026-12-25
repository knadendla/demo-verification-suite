import { test, expect } from '@playwright/test';
import { waitForOk } from '../../lib/wait';

test.describe('online boutique smoke', () => {
  test('frontend health check', async ({ request }) => {
    await waitForOk(request, '/_healthz');
    const response = await request.get('/_healthz');
    expect(response.ok()).toBeTruthy();
    expect(await response.text()).toBe('ok');
  });

  test('home page responds', async ({ request }) => {
    expect((await request.get('/')).status()).toBe(200);
  });
});
