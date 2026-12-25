import { test, expect } from '@playwright/test';

test('ads are returned for a product category', async ({ request }) => {
  const response = await request.get('/api/data?contextKeys=telescopes');
  expect(response.ok()).toBeTruthy();
  const ads = await response.json();
  expect(ads.length).toBeGreaterThan(0);
  expect(ads[0]).toEqual(expect.objectContaining({ redirectUrl: expect.any(String), text: expect.any(String) }));
});
