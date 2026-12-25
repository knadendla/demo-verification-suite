import { test, expect, Page } from '@playwright/test';

const byField = (page: Page, field: string) => page.locator(`[data-cy="${field}"]`);

test.describe('astronomy shop storefront', () => {
  test('home page lists products', async ({ page }) => {
    await page.goto('/');
    await expect(byField(page, 'product-list')).toBeVisible();
    await expect(byField(page, 'product-card').first()).toBeVisible();
  });

  test('product detail shows name, price and recommendations', async ({ page }) => {
    await page.goto('/');
    await byField(page, 'product-card').first().click();
    await expect(byField(page, 'product-detail')).toBeVisible();
    await expect(byField(page, 'product-name')).not.toBeEmpty();
    await expect(byField(page, 'product-price').first()).toContainText(/\d/);
    await expect(byField(page, 'recommendation-list')).toBeVisible();
  });

  test('two products can be ordered', async ({ page }) => {
    for (const pick of ['first', 'last'] as const) {
      await page.goto('/');
      await byField(page, 'product-card')[pick]().click();
      const added = page.waitForResponse(r => r.url().includes('/api/cart') && r.request().method() === 'POST');
      await byField(page, 'product-add-to-cart').click();
      await added;
      await expect(page).toHaveURL(/\/cart$/);
    }
    await expect(byField(page, 'cart-item-count')).toContainText('2');

    const placed = page.waitForResponse(r => r.url().includes('/api/checkout'));
    await byField(page, 'checkout-place-order').click();
    expect((await placed).ok()).toBeTruthy();
    await expect(page).toHaveURL(/\/checkout/);
    await expect(page.getByRole('heading', { name: 'Your order is complete!' })).toBeVisible();
    await expect(page.getByText(/^Quantity: \d+$/)).toHaveCount(2);
  });
});
