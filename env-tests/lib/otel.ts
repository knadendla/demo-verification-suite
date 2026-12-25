import { APIRequestContext, expect } from '@playwright/test';

export const ADDRESS = {
  streetAddress: '1600 Amphitheatre Parkway',
  city: 'Mountain View',
  state: 'CA',
  country: 'United States',
  zipCode: '94043',
};

export async function firstProductId(request: APIRequestContext): Promise<string> {
  const response = await request.get('/api/products?currencyCode=USD');
  expect(response.ok()).toBeTruthy();
  const products = await response.json();
  expect(products.length).toBeGreaterThan(0);
  return products[0].id;
}

export async function addToCart(request: APIRequestContext, userId: string, productId: string, quantity = 1) {
  const response = await request.post('/api/cart', { data: { userId, item: { productId, quantity } } });
  expect(response.ok()).toBeTruthy();
  return response.json();
}
