import { test, expect } from '@playwright/test';

test.describe('catalog service API (via /proxy/catalog)', () => {
  test('lists products with id, name and price', async ({ request }) => {
    const response = await request.get('/proxy/catalog/products');
    expect(response.ok()).toBeTruthy();
    const products = await response.json();
    expect(Array.isArray(products)).toBeTruthy();
    expect(products.length).toBeGreaterThan(0);
    for (const product of products) {
      expect(product).toEqual(expect.objectContaining({ id: expect.any(String), name: expect.any(String), price: expect.any(Number) }));
    }
  });

  test('returns a single product by id', async ({ request }) => {
    const [first] = await (await request.get('/proxy/catalog/products')).json();
    const response = await request.get(`/proxy/catalog/products/${first.id}`);
    expect(response.ok()).toBeTruthy();
    expect((await response.json()).id).toBe(first.id);
  });

  test('reports catalog size and tags', async ({ request }) => {
    const size = await (await request.get('/proxy/catalog/size')).json();
    expect(size.size).toBeGreaterThan(0);
    const tags = await request.get('/proxy/catalog/tags');
    expect(tags.ok()).toBeTruthy();
    expect(Array.isArray(await tags.json())).toBeTruthy();
  });

  test('unknown product is not a server error', async ({ request }) => {
    const response = await request.get('/proxy/catalog/products/does-not-exist');
    expect(response.status()).toBeLessThan(500);
    expect(response.ok()).toBeFalsy();
  });
});
