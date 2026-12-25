import { test, expect } from '@playwright/test';
import { PRODUCT } from '../../lib/boutique';

test.describe('productcatalogservice via the frontend', () => {
  test('product metadata is returned as JSON', async ({ request }) => {
    const response = await request.get(`/product-meta/${PRODUCT}`);
    expect(response.ok()).toBeTruthy();
    const product = await response.json();
    expect(product.id).toBe(PRODUCT);
    expect(product.name).toBeTruthy();
  });

  test('product page renders a price', async ({ request }) => {
    const response = await request.get(`/product/${PRODUCT}`);
    expect(response.ok()).toBeTruthy();
    expect(await response.text()).toContain('product-price');
  });
});
