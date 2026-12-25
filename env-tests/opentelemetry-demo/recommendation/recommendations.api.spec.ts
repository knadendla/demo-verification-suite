import { test, expect } from '@playwright/test';
import { firstProductId } from '../../lib/otel';

test('recommendations exclude the product being viewed', async ({ request }) => {
  const productId = await firstProductId(request);
  const response = await request.get(`/api/recommendations?productIds=${productId}&sessionId=env-test&currencyCode=USD`);
  expect(response.ok()).toBeTruthy();
  const products = await response.json();
  expect(products.length).toBeGreaterThan(0);
  expect(products.map((p: { id: string }) => p.id)).not.toContain(productId);
});
