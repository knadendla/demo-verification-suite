import { test, expect } from '@playwright/test';

test('supported currencies include USD and EUR', async ({ request }) => {
  const response = await request.get('/api/currency');
  expect(response.ok()).toBeTruthy();
  expect(await response.json()).toEqual(expect.arrayContaining(['USD', 'EUR']));
});
