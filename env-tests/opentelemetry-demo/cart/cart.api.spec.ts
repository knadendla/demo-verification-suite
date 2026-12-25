import { test, expect } from '@playwright/test';
import { addToCart, firstProductId } from '../../lib/otel';
import { uniqueId } from '../../lib/wait';

test('cart keeps items added for a session', async ({ request }) => {
  const userId = uniqueId('env-test');
  const productId = await firstProductId(request);
  await addToCart(request, userId, productId, 2);

  const response = await request.get(`/api/cart?sessionId=${userId}&currencyCode=USD`);
  expect(response.ok()).toBeTruthy();
  const cart = await response.json();
  expect(cart.items).toEqual(expect.arrayContaining([expect.objectContaining({ productId, quantity: 2 })]));
});
