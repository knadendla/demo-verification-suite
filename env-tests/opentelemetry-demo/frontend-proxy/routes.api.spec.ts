import { test, expect } from '@playwright/test';

test.describe('frontend-proxy routes', () => {
  for (const path of ['/jaeger/ui/', '/grafana/', '/feature/', '/loadgen/']) {
    test(`${path} is served`, async ({ request }) => {
      const response = await request.get(path);
      expect(response.status(), `${path} status`).toBeLessThan(400);
    });
  }

  test('traces from the shop reach Jaeger', async ({ request }) => {
    await expect
      .poll(
        async () => {
          // Jaeger v2 serves its query API under the UI base path.
          const response = await request.get('/jaeger/ui/api/v3/services');
          if (!response.ok()) return [];
          return ((await response.json()).services ?? []) as string[];
        },
        { timeout: 240_000, intervals: [10_000] },
      )
      .toEqual(expect.arrayContaining(['frontend', 'checkout']));
  });
});
