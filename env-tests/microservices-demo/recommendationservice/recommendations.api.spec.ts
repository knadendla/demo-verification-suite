import { test, expect } from '@playwright/test';
import { PRODUCT } from '../../lib/boutique';

test('product page recommends other products', async ({ request }) => {
  const html = await (await request.get(`/product/${PRODUCT}`)).text();
  const section = html.slice(html.indexOf('class="recommendations"'));
  expect(section.length).toBeGreaterThan(0);
  const linked = [...section.matchAll(/\/product\/([A-Z0-9]{10})/g)].map(m => m[1]);
  expect(linked.length).toBeGreaterThan(0);
  expect(linked).not.toContain(PRODUCT);
});
