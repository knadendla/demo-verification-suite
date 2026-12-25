import { test, expect } from '@playwright/test';
import { addToCart, placeOrder } from '../../lib/boutique';

test('an order is placed (checkout, payment, shipping and email services)', async ({ request }) => {
  await addToCart(request);
  const page = await placeOrder(request);
  expect(page).toContain('order-complete-section');
  expect(page).toContain('Your order is complete');
});
