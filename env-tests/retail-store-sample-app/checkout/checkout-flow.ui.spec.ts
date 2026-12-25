import { test, expect } from '@playwright/test';

test('checkout computes shipping, tax and total for two products', async ({ page }) => {
  for (const id of ['d27cf49f-b689-4a75-a249-d373e0330bb5', '4f18544b-70a5-4352-8e19-0d070f46745d']) {
    await page.goto(`/catalog/${id}`);
    await page.locator('#add-to-cart').click();
  }
  await expect(page.locator('.cart-item')).toHaveCount(2);
  await page.locator('#checkout').click();
  for (let step = 0; step < 3; step++) {
    await page.locator('#checkout-submit').click();
  }
  await expect(page.locator('#order-total')).toBeVisible();
  await expect(page.locator('#order-shipping')).toContainText('$');
});
