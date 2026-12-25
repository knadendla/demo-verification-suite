---
title: "FEAT-03: Cart shipping and total"
labels: demo,feat
---

**Use case:** Feature development  
**Technology:** Java / Spring Boot WebFlux + Thymeleaf (ui)  
**Baseline SHA:** {{BASELINE_SHA}}  
**Story branch:** `demo/feat-03`  
**Environment:** local Docker Compose

## Requirement

The cart page already shows a subtotal. Add the shipping cost and an order total (subtotal plus shipping, before tax) beneath it, so shoppers see what they will pay before checkout. Tax stays at checkout.

## Current behavior (verified on the baseline)

- `src/ui/src/main/resources/templates/cart.html` shows only `${fullCart.subtotal}` (class `cart-subtotal`) and the text "Shipping and taxes calculated at checkout".
- The model `src/ui/src/main/java/com/amazon/sample/ui/services/carts/model/Cart.java` already calculates `getShipping()` (a flat 10 when the cart has items, 0 when empty) and `getTotalPrice()` (subtotal plus shipping). The page doesn't display either value.
- All amounts are integers in whole dollars.

## Acceptance criteria

1. With several items, the page shows the subtotal (sum of line totals), shipping ($10) and total (subtotal + $10). All values come from the `Cart` model; there's no client-side arithmetic.
2. An empty cart shows no shipping or total line, and keeps the existing empty-cart behavior.
3. The wording makes clear that tax is calculated at checkout.
4. The existing e2e assertion in `src/e2e/cypress/e2e/cart.cy.js` (subtotal `$150`) still passes. Add assertions for shipping and total through new methods on the page object `src/e2e/cypress/pages/Cart.js`.
5. A UI test covers the rendered values. There are no `CartController` tests yet; add one that follows the existing Spring test setup in `src/ui/src/test/`.

## Working in this codebase

You are joining an existing, working product. Before writing code:

1. Read `DEVELOPER_GUIDE.md` and the README of each service you touch. Each README has the service's environment-variable table.
2. Trace the existing flow named below end to end, and follow the patterns already in the code. Don't introduce new frameworks or styles.
3. If you change a service API, update its `openapi.yml`. The UI's clients are generated from these specs with Kiota (`src/ui/kiota-lock.json`), under `src/ui/src/main/java/com/amazon/sample/ui/client/`.
4. Put tests next to the existing ones, in the same style.
5. Formatting is enforced by the lefthook pre-commit hook: prettier (Java, JS, TS, YAML, Markdown), checkstyle (`./mvnw checkstyle:checkstyle`) and gofmt.
6. Deploy your branch with Docker Compose and try the change in the browser at http://localhost:8888 before opening the PR.

## Code to change

Start from these files in `retail-store-sample-app` (paths from the repository root):

- [`src/ui/src/main/resources/templates/cart.html`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/ui/src/main/resources/templates/cart.html): show shipping and total under the subtotal
- [`src/ui/src/main/java/com/amazon/sample/ui/web/CartController.java`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/ui/src/main/java/com/amazon/sample/ui/web/CartController.java): compute or fetch shipping for the cart page
- [`src/ui/src/main/java/com/amazon/sample/ui/web/payload/Cart.java`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/ui/src/main/java/com/amazon/sample/ui/web/payload/Cart.java): cart view model
- [`src/checkout/src/checkout/shipping/MockShippingService.ts`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/checkout/src/checkout/shipping/MockShippingService.ts): where shipping costs are defined today (reference)

## Environment tests

The pull request's Torque environment runs the Playwright UI and API tests in
[`devin-ai-demos/env-tests/retail-store-sample-app`](https://github.com/knadendla/devin-ai-demos/tree/main/env-tests/retail-store-sample-app)
for the components this story changes (ui): `_smoke`, `ui`. The PR is ready to
merge only when they pass. To run them yourself against a running stack:

```bash
git clone https://github.com/knadendla/devin-ai-demos && cd devin-ai-demos/env-tests
npm ci && npx playwright install chromium
./run.sh --repo retail-store-sample-app --url http://localhost:8888 --components ui
```

## Instructions

Start from the recorded baseline SHA. Create a separate story branch and implement only this requirement. Preserve existing integrations. Run applicable unit, integration and end-to-end tests. Open a PR against the baseline branch and leave it unmerged. Never modify main or the baseline. Report test evidence and any limitations. Deploy only to the approved test environment.

Regression commands (run from the repository root, with the stack up for e2e):

```bash
yarn nx run-many -t lint --projects=tag:service
yarn nx run-many -t test --projects=tag:service
yarn nx run-many -t test:integration --projects=tag:service
docker compose --project-directory src/app up --build --detach --wait
bash src/e2e/scripts/run-docker.sh --network app_default 'http://ui:8080'
# Environment tests (devin-ai-demos/env-tests), with the stack up:
[ -d ../devin-ai-demos ] || git clone https://github.com/knadendla/devin-ai-demos ../devin-ai-demos
(cd ../devin-ai-demos/env-tests && npm ci && npx playwright install chromium \
  && ./run.sh --repo retail-store-sample-app --url http://localhost:8888 --components ui)
```

Baseline: all suites pass; e2e 14 passed, 6 pending (search specs). Paste the results, including the env-tests summary table, into the PR. In the PR description, explain which existing patterns you followed and why.
