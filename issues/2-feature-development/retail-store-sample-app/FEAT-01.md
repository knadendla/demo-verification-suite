---
title: "FEAT-01: Cart quantity limit"
labels: demo,feat
---

**Use case:** Feature development  
**Technology:** Java / Spring Boot (cart, ui)  
**Baseline SHA:** {{BASELINE_SHA}}  
**Story branch:** `demo/feat-01`  
**Environment:** local Docker Compose

## Requirement

Customers may hold up to 10 units of the same product in a cart. Reject any add or update that would bring a product's total above 10. Return a clear validation error from the cart API and show it to the shopper in the UI. Preserve existing valid cart and checkout behavior.

## Current behavior (verified on the baseline)

- The only limit is client-side JavaScript in `src/ui/src/main/resources/templates/detail.html` (`updateQuantity()` keeps the +/- widget between 1 and 10). The server enforces nothing: `POST /carts/{id}/items` with quantity 20 on an existing line returned 201, and the line now holds 21.
- **Existing defect you will hit:** with the DynamoDB provider (used by Docker Compose), adding a *new* item stores quantity 1 whatever was requested. `DynamoDBCartService.add` builds `new DynamoItemEntity(..., 1, unitPrice)`. Verified: adding quantity 3 stored 1. Fix it as part of this story, because the limit can't be enforced correctly without it.
- `InMemoryCartService.add` appends a new row on every add instead of merging quantities. The limit must hold for both providers.

## Where the code is

| Layer | File |
|---|---|
| UI controller | `src/ui/src/main/java/com/amazon/sample/ui/web/CartController.java` (`POST /cart` → `add`) |
| UI form payload | `src/ui/src/main/java/com/amazon/sample/ui/web/payload/CartChangeRequest.java` |
| UI cart client | `src/ui/src/main/java/com/amazon/sample/ui/services/carts/KiotaCartsService.java` (`addItem`) |
| Cart REST API | `src/cart/src/main/java/com/amazon/sample/carts/web/CartsController.java` (`POST` and `PATCH /carts/{customerId}/items`) |
| Cart services | `src/cart/src/main/java/com/amazon/sample/carts/services/` (`DynamoDBCartService`, `InMemoryCartService`) |
| API spec | `src/cart/openapi.yml` |

- Cart has no `@ControllerAdvice` today. `spring-boot-starter-validation` is already a dependency but unused.
- The UI has no cart error display. The closest existing pattern is `CheckoutController` (`@Valid` + `BindingResult`, with messages rendered via `th:errors` in `checkout-shipping.html`).
- The UI has no "change quantity" action; shoppers can only add and remove. Updates happen through the cart API's `PATCH`.

## Acceptance criteria

1. Adding 10 units of a product succeeds and the cart shows 10. Adding 1 more of the same product is rejected and the cart is unchanged.
2. Repeated additions that would exceed 10 in total (for example 6 + 5) are rejected.
3. `PATCH /carts/{id}/items` with quantity 11 is rejected; a valid quantity succeeds.
4. The cart API returns HTTP 400 with a JSON error body naming the limit. The UI shows a readable message, not the generic error page.
5. Adding quantity N of a new item stores N with both the DynamoDB and in-memory providers.
6. Tests: cart controller tests (follow `src/cart/src/test/.../web/CartsControllerTests.java`), service tests for both providers (follow `services/AbstractServiceTests.java`), and a Cypress case in `src/e2e/cypress/e2e/cart.cy.js`. Existing shopping and checkout tests pass.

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

- [`src/cart/src/main/java/com/amazon/sample/carts/web/CartsController.java`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/cart/src/main/java/com/amazon/sample/carts/web/CartsController.java): reject adds and updates above 10 units
- [`src/cart/src/main/java/com/amazon/sample/carts/services/CartService.java`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/cart/src/main/java/com/amazon/sample/carts/services/CartService.java): where the limit rule belongs
- [`src/cart/src/main/java/com/amazon/sample/carts/services/InMemoryCartService.java`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/cart/src/main/java/com/amazon/sample/carts/services/InMemoryCartService.java): in-memory backend
- [`src/cart/src/main/java/com/amazon/sample/carts/services/DynamoDBCartService.java`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/cart/src/main/java/com/amazon/sample/carts/services/DynamoDBCartService.java): DynamoDB backend
- [`src/cart/src/test/java/com/amazon/sample/carts/web/CartsControllerTests.java`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/cart/src/test/java/com/amazon/sample/carts/web/CartsControllerTests.java): tests for the limit
- [`src/ui/src/main/java/com/amazon/sample/ui/web/CartController.java`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/ui/src/main/java/com/amazon/sample/ui/web/CartController.java): surface the API error to the shopper
- [`src/ui/src/main/java/com/amazon/sample/ui/services/carts/KiotaCartsService.java`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/ui/src/main/java/com/amazon/sample/ui/services/carts/KiotaCartsService.java): UI client call that receives the error
- [`src/ui/src/main/resources/templates/cart.html`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/ui/src/main/resources/templates/cart.html): show the validation message
- [`src/ui/src/main/resources/templates/detail.html`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/ui/src/main/resources/templates/detail.html): add-to-cart form on the product page

## Environment tests

The pull request's Torque environment runs the Playwright UI and API tests in
[`devin-ai-demos/env-tests/retail-store-sample-app`](https://github.com/knadendla/devin-ai-demos/tree/main/env-tests/retail-store-sample-app)
for the components this story changes (cart,ui): `_smoke`, `cart`, `ui`. The PR is ready to
merge only when they pass. To run them yourself against a running stack:

```bash
git clone https://github.com/knadendla/devin-ai-demos && cd devin-ai-demos/env-tests
npm ci && npx playwright install chromium
./run.sh --repo retail-store-sample-app --url http://localhost:8888 --components cart,ui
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
  && ./run.sh --repo retail-store-sample-app --url http://localhost:8888 --components cart,ui)
```

Baseline: all suites pass; e2e 14 passed, 6 pending (search specs). Paste the results, including the env-tests summary table, into the PR. In the PR description, explain which existing patterns you followed and why.
