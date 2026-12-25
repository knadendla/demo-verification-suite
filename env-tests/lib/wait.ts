import { APIRequestContext, expect } from '@playwright/test';

/** Polls a URL until it answers with a non-5xx status, for services that are still warming up. */
export async function waitForOk(request: APIRequestContext, path: string, timeoutMs = 120_000): Promise<void> {
  await expect
    .poll(
      async () => {
        try {
          const response = await request.get(path, { timeout: 10_000 });
          return response.status();
        } catch {
          return 0;
        }
      },
      { timeout: timeoutMs, intervals: [2_000, 5_000, 10_000] },
    )
    .toBeLessThan(500);
}

export function uniqueId(prefix: string): string {
  return `${prefix}-${Date.now()}-${Math.floor(Math.random() * 1e6)}`;
}
