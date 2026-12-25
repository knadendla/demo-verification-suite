import { APIRequestContext, expect } from '@playwright/test';

export const PRODUCT = 'OLJCESPC7Z';

export const ORDER_FORM = {
  email: 'someone@example.com',
  street_address: '1600 Amphitheatre Parkway',
  zip_code: '94043',
  city: 'Mountain View',
  state: 'CA',
  country: 'United States',
  credit_card_number: '4432801561520454',
  credit_card_expiration_month: '1',
  credit_card_expiration_year: '2035',
  credit_card_cvv: '672',
};

/** Adds a product with the frontend's form post; the request context keeps the session cookie. */
export async function addToCart(request: APIRequestContext, productId = PRODUCT, quantity = 1) {
  const response = await request.post('/cart', { form: { product_id: productId, quantity: String(quantity) } });
  expect(response.ok()).toBeTruthy();
}

export async function placeOrder(request: APIRequestContext): Promise<string> {
  const response = await request.post('/cart/checkout', { form: ORDER_FORM });
  expect(response.ok()).toBeTruthy();
  return response.text();
}
