import { test, expect } from '@playwright/test';
import { uniqueId } from '../../lib/wait';

test.describe('checkout service API (via /proxy/checkout)', () => {
  test('answers for a customer without a checkout', async ({ request }) => {
    const response = await request.get(`/proxy/checkout/${uniqueId('env-test')}`);
    expect(response.status()).toBeLessThan(500);
  });
});
