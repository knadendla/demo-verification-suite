import { test, expect } from '@playwright/test';

test.describe('orders service API (via /proxy/orders)', () => {
  test('lists orders as JSON', async ({ request }) => {
    const response = await request.get('/proxy/orders');
    expect(response.ok()).toBeTruthy();
    expect(Array.isArray(await response.json())).toBeTruthy();
  });
});
