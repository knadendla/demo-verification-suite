import { test, expect } from '@playwright/test';

test('an order placed in the UI appears in the orders API', async ({ page, request }) => {
  const before = (await (await request.get('/proxy/orders')).json()).length;

  await page.goto('/catalog/d27cf49f-b689-4a75-a249-d373e0330bb5');
  await page.locator('#add-to-cart').click();
  await page.locator('#checkout').click();
  for (let step = 0; step < 3; step++) {
    await page.locator('#checkout-submit').click();
  }
  await expect(page.locator('#order-total')).toBeVisible();

  await expect
    .poll(async () => (await (await request.get('/proxy/orders')).json()).length, { timeout: 30_000 })
    .toBeGreaterThan(before);
});
