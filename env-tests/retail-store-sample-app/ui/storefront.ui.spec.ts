import { test, expect } from '@playwright/test';

const QUIET_QUILL = 'd27cf49f-b689-4a75-a249-d373e0330bb5';

test.describe('retail store storefront', () => {
  test('home page links to the catalog', async ({ page }) => {
    await page.goto('/');
    await expect(page.locator('#menu-catalog')).toBeVisible();
    await page.locator('#menu-catalog').click();
    await expect(page).toHaveURL(/\/catalog/);
  });

  test('catalog lists products', async ({ page }) => {
    await page.goto('/catalog');
    const cards = page.locator('.product-card');
    await expect(cards.first()).toBeVisible();
    expect(await cards.count()).toBeGreaterThan(0);
  });

  test('product can be added to the cart', async ({ page }) => {
    await page.goto(`/catalog/${QUIET_QUILL}`);
    await page.locator('#add-to-cart').click();
    await expect(page).toHaveURL(/\/cart/);
    await expect(page.locator('.cart-item')).toHaveCount(1);
    await expect(page.locator('.cart-item .item-name').first()).toContainText('The Quiet Quill');
    await expect(page.locator('.cart-subtotal')).toContainText('$150');
  });

  test('order can be placed through checkout', async ({ page }) => {
    await page.goto(`/catalog/${QUIET_QUILL}`);
    await page.locator('#add-to-cart').click();
    await page.locator('#checkout').click();
    await expect(page).toHaveURL(/\/checkout/);

    // Address, shipping and payment steps are pre-filled; submit each one.
    for (let step = 0; step < 3; step++) {
      await page.locator('#checkout-submit').click();
    }

    await expect(page.locator('#order-subtotal')).toContainText('$150');
    await expect(page.locator('#order-shipping')).toContainText('$10');
    await expect(page.locator('#order-tax')).toContainText('$5');
    await expect(page.locator('#order-total')).toContainText('$165');
  });
});
