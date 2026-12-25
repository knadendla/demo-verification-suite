import { test, expect } from '@playwright/test';
import { ADDRESS, firstProductId } from '../../lib/otel';

test('shipping quote is returned in the requested currency', async ({ request }) => {
  const productId = await firstProductId(request);
  const params = new URLSearchParams({
    itemList: JSON.stringify([{ productId, quantity: 2 }]),
    currencyCode: 'EUR',
    address: JSON.stringify(ADDRESS),
  });
  const response = await request.get(`/api/shipping?${params}`);
  expect(response.ok(), await response.text()).toBeTruthy();
  const cost = await response.json();
  expect(cost.currencyCode).toBe('EUR');
  expect(Number(cost.units ?? 0) + Number(cost.nanos ?? 0)).toBeGreaterThan(0);
});
