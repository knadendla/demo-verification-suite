import { test, expect } from '@playwright/test';
import { addToCart } from '../../lib/boutique';

test('cart shows a shipping cost', async ({ request }) => {
  await addToCart(request);
  const cart = await (await request.get('/cart')).text();
  const match = cart.match(/Shipping<\/div>\s*<div[^>]*>\s*([^<]+)</);
  expect(match, 'shipping row in cart').not.toBeNull();
  expect(match![1]).toMatch(/\d/);
});
