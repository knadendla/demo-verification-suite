import { test, expect } from '@playwright/test';
import { waitForOk } from '../../lib/wait';

test.describe('opentelemetry demo smoke', () => {
  test('store home page responds', async ({ request }) => {
    await waitForOk(request, '/', 300_000);
    expect((await request.get('/')).status()).toBe(200);
  });

  test('product catalog answers through the frontend', async ({ request }) => {
    await waitForOk(request, '/api/products', 300_000);
    const products = await (await request.get('/api/products')).json();
    expect(products.length).toBeGreaterThan(0);
  });
});
