import { test, expect } from '@playwright/test';
import { waitForOk } from '../../lib/wait';

test.describe('retail store smoke', () => {
  test('store home page responds', async ({ request }) => {
    await waitForOk(request, '/');
    const response = await request.get('/');
    expect(response.status()).toBe(200);
  });

  test('ui reaches the catalog service', async ({ request }) => {
    await waitForOk(request, '/proxy/catalog/size');
    const response = await request.get('/proxy/catalog/size');
    expect(response.ok()).toBeTruthy();
    expect((await response.json()).size).toBeGreaterThan(0);
  });
});
