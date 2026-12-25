import { test, expect } from '@playwright/test';

test.describe('online boutique storefront', () => {
  test('home page shows hot products', async ({ page }) => {
    await page.goto('/');
    await expect(page.locator('.hot-product-card').first()).toBeVisible();
  });

  test('product page shows price and recommendations', async ({ page }) => {
    await page.goto('/');
    await page.locator('.hot-product-card a').first().click();
    await expect(page).toHaveURL(/\/product\//);
    await expect(page.locator('.product-price')).toContainText(/\d/);
    await expect(page.locator('.recommendations')).toBeVisible();
  });

  test('product can be bought end to end', async ({ page }) => {
    await page.goto('/product/OLJCESPC7Z');
    await page.getByRole('button', { name: 'Add To Cart' }).click();
    await expect(page).toHaveURL(/\/cart$/);
    await expect(page.locator('.cart-summary-item-row').first()).toBeVisible();

    await page.locator('.cart-checkout-form button[type="submit"]').click();
    await expect(page.locator('.order-complete-section')).toContainText('Your order is complete');
  });

  test('currency can be switched', async ({ page }) => {
    await page.goto('/');
    await page.locator('select[name="currency_code"]').selectOption('EUR');
    await expect(page.locator('select[name="currency_code"]')).toHaveValue('EUR');
    await expect(page.locator('.hot-product-card-price').first()).toContainText('€');
  });
});
