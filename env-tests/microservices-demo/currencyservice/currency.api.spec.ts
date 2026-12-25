import { test, expect } from '@playwright/test';

test('prices are shown in the chosen currency', async ({ request }) => {
  const response = await request.post('/setCurrency', { form: { currency_code: 'JPY' } });
  expect(response.ok()).toBeTruthy();
  const home = await (await request.get('/')).text();
  expect(home).toContain('value="JPY" selected="selected"');
  expect(home).toContain('¥');
});
