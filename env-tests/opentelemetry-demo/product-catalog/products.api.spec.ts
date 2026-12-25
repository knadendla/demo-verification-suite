import { test, expect } from '@playwright/test';

test.describe('product-catalog via /api/products', () => {
  test('lists products with id, name and price', async ({ request }) => {
    const response = await request.get('/api/products?currencyCode=USD');
    expect(response.ok()).toBeTruthy();
    const products = await response.json();
    expect(products.length).toBeGreaterThan(0);
    for (const product of products) {
      expect(product).toEqual(expect.objectContaining({ id: expect.any(String), name: expect.any(String), priceUsd: expect.any(Object) }));
    }
  });

  test('returns one product by id', async ({ request }) => {
    const [first] = await (await request.get('/api/products')).json();
    const response = await request.get(`/api/products/${first.id}?currencyCode=USD`);
    expect(response.ok()).toBeTruthy();
    expect((await response.json()).id).toBe(first.id);
  });

  test('prices convert to another currency', async ({ request }) => {
    const [first] = await (await request.get('/api/products?currencyCode=EUR')).json();
    expect(first.priceUsd.currencyCode).toBe('EUR');
  });
});
