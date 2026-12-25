---
title: "FEAT-05: Order request validation"
labels: demo,feat
---

**Use case:** Feature development  
**Technology:** Java / Spring Boot (orders)  
**Baseline SHA:** {{BASELINE_SHA}}  
**Story branch:** `demo/feat-05`  
**Environment:** local Docker Compose

## Requirement

Validate order requests in the orders service. Reject:

- missing or empty `items`
- an item with `quantity` less than 1
- missing required shipping address fields

Each rejection returns HTTP 400 with field-level errors. Nothing is saved and no `OrderCreated` event is published.

## Current behavior (verified on the baseline)

| Request to `POST /orders` | Result today |
|---|---|
| Complete address, `items: []` | **HTTP 200, order saved** |
| Complete address, `items` missing | **HTTP 500** |
| Item with `quantity: 0` | **HTTP 200, order saved** |
| Address missing `lastName` | **HTTP 500** (database not-null constraint) |

## Where the code is

| Item | File |
|---|---|
| Endpoint | `src/orders/src/main/java/com/amazon/sample/orders/web/OrderController.java` (`order(@RequestBody Order)`, no `@Valid`) |
| Payloads | `web/payload/Order.java`, `OrderItem.java`, `ShippingAddress.java` (no constraints) |
| Save and event | `services/OrderService.create()`, then `OrdersEventHandler.postCreatedEvent` |

- `spring-boot-starter-validation` is already a dependency. The only existing `@NotEmpty`/`@Validated` use is on config properties (for example `config/DatabaseProperties.java`).
- Orders has no `@ControllerAdvice` and no controller tests.

## Acceptance criteria

1. A valid order still returns 200, is saved and publishes the event. The existing checkout e2e (`checkout.cy.js`) passes.
2. All four invalid cases above return 400 with a JSON body listing the failing fields. None of them saves an order or publishes an event.
3. Add `@WebMvcTest` controller tests in orders, following `src/cart/src/test/java/com/amazon/sample/carts/web/CartsControllerTests.java`.
4. Update `src/orders/openapi.yml` with the 400 response.
5. Out of scope: checkout's own request validation (`src/checkout/src/checkout/models/CheckoutRequest.ts`). Mention it in the PR as a follow-up.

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

- [`src/orders/src/main/java/com/amazon/sample/orders/web/OrderController.java`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/orders/src/main/java/com/amazon/sample/orders/web/OrderController.java): reject invalid requests
- [`src/orders/src/main/java/com/amazon/sample/orders/web/payload/`](https://github.com/knadendla/retail-store-sample-app/tree/demo-baseline-v1/src/orders/src/main/java/com/amazon/sample/orders/web/payload): request payload to validate
- [`src/orders/src/main/java/com/amazon/sample/orders/services/OrderService.java`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/orders/src/main/java/com/amazon/sample/orders/services/OrderService.java): service rules
- [`src/orders/src/test/`](https://github.com/knadendla/retail-store-sample-app/tree/demo-baseline-v1/src/orders/src/test): tests for each rejection

## Environment tests

The pull request's Torque environment runs the Playwright UI and API tests in
[`devin-ai-demos/env-tests/retail-store-sample-app`](https://github.com/knadendla/devin-ai-demos/tree/main/env-tests/retail-store-sample-app)
for the components this story changes (orders): `_smoke`, `orders`, `ui`. The PR is ready to
merge only when they pass. To run them yourself against a running stack:

```bash
git clone https://github.com/knadendla/devin-ai-demos && cd devin-ai-demos/env-tests
npm ci && npx playwright install chromium
./run.sh --repo retail-store-sample-app --url http://localhost:8888 --components orders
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
  && ./run.sh --repo retail-store-sample-app --url http://localhost:8888 --components orders)
```

Baseline: all suites pass; e2e 14 passed, 6 pending (search specs). Paste the results, including the env-tests summary table, into the PR. In the PR description, explain which existing patterns you followed and why.
