import { test, expect } from '@playwright/test';
import { PRODUCT, addToCart } from '../../lib/boutique';

test.describe('cartservice via the frontend', () => {
  test('added items appear in the cart', async ({ request }) => {
    await addToCart(request, PRODUCT, 2);
    const cart = await (await request.get('/cart')).text();
    expect(cart).toContain(`/product/${PRODUCT}`);
  });

  test('cart can be emptied', async ({ request }) => {
    await addToCart(request);
    const response = await request.post('/cart/empty');
    expect(response.ok()).toBeTruthy();
    expect(await (await request.get('/cart')).text()).toContain('empty-cart-section');
  });
});
