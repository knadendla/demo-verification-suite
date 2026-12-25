import { test, expect } from '@playwright/test';
import { ADDRESS, addToCart, firstProductId } from '../../lib/otel';
import { uniqueId } from '../../lib/wait';

test('an order can be placed for a cart', async ({ request }) => {
  const userId = uniqueId('env-test');
  const productId = await firstProductId(request);
  await addToCart(request, userId, productId, 1);

  const response = await request.post('/api/checkout?currencyCode=USD', {
    data: {
      userId,
      email: 'someone@example.com',
      address: ADDRESS,
      userCurrency: 'USD',
      creditCard: {
        creditCardNumber: '4432-8015-6152-0454',
        creditCardCvv: 672,
        creditCardExpirationYear: 2035,
        creditCardExpirationMonth: 1,
      },
    },
  });
  expect(response.status(), await response.text()).toBe(200);
  const order = await response.json();
  expect(order.orderId).toBeTruthy();
  expect(order.items).toEqual(expect.arrayContaining([expect.objectContaining({ item: expect.objectContaining({ productId }) })]));
});
