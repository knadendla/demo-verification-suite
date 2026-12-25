import { test, expect } from '@playwright/test';
import { uniqueId } from '../../lib/wait';

test.describe('carts service API (via /proxy/carts)', () => {
  test('returns an empty cart for a new customer', async ({ request }) => {
    const customerId = uniqueId('env-test');
    const response = await request.get(`/proxy/carts/${customerId}`);
    expect(response.ok()).toBeTruthy();
    const cart = await response.json();
    expect(cart.customerId).toBe(customerId);
    expect(cart.items ?? []).toHaveLength(0);
  });

  test('cart items list is readable', async ({ request }) => {
    const response = await request.get(`/proxy/carts/${uniqueId('env-test')}/items`);
    expect(response.ok()).toBeTruthy();
    expect(Array.isArray(await response.json())).toBeTruthy();
  });
});
