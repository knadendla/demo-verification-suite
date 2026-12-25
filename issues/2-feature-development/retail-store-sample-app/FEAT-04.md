---
title: "FEAT-04: Configurable cart line limit"
labels: demo,feat
---

**Use case:** Feature development  
**Technology:** Java / Spring Boot (cart)  
**Baseline SHA:** {{BASELINE_SHA}}  
**Story branch:** `demo/feat-04`  
**Environment:** local Docker Compose

## Requirement

Introduce a configurable business limit on the number of *distinct products* in one cart.

- Property `retail.cart.limits.max-distinct-items`, environment variable `RETAIL_CART_LIMITS_MAX_DISTINCT_ITEMS`, default 20.
- Adding a new product when the cart already holds the maximum number of distinct products is rejected with HTTP 400. Adding more units of a product already in the cart is not affected by this limit.
- An invalid setting (0, negative or non-numeric) must stop the service at startup with a clear message.

This story is independent of FEAT-01 (per-product quantity) and must not depend on it.

## Current behavior (verified on the baseline)

The cart service has no business or feature properties. Its only configuration is persistence: `retail.cart.persistence.*` in `src/cart/src/main/resources/application.yml`.

## Where the code is

| Item | File |
|---|---|
| Properties pattern to follow | `src/cart/src/main/java/com/amazon/sample/carts/config/DynamoDBProperties.java` (`@ConfigurationProperties`) |
| IDE metadata | `src/cart/src/main/resources/META-INF/additional-spring-configuration-metadata.json` |
| Docs | the environment-variable table in `src/cart/README.md` |
| Add flow | `web/CartsController.java` (`POST /carts/{customerId}/items`) and `services/` |
| Compose config | `src/app/docker-compose.yml` (cart service environment) |

## Acceptance criteria

1. With the default, the 21st distinct product is rejected and the first 20 are accepted.
2. Overriding the setting in Docker Compose (for example to 3) changes the limit without a rebuild.
3. A setting of 0, -1 or `abc` stops startup with a message naming the property. Use `@Validated` with a bean-validation constraint.
4. Adding units of a product already in the cart still works at the limit.
5. Tests cover the default, an override and invalid values. The property is listed in the README table and in the metadata JSON.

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

- [`src/cart/src/main/java/com/amazon/sample/carts/services/CartService.java`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/cart/src/main/java/com/amazon/sample/carts/services/CartService.java): where the distinct-product limit belongs
- [`src/cart/src/main/java/com/amazon/sample/carts/services/InMemoryCartService.java`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/cart/src/main/java/com/amazon/sample/carts/services/InMemoryCartService.java): in-memory backend
- [`src/cart/src/main/java/com/amazon/sample/carts/services/DynamoDBCartService.java`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/cart/src/main/java/com/amazon/sample/carts/services/DynamoDBCartService.java): DynamoDB backend
- [`src/cart/src/main/java/com/amazon/sample/carts/web/CartsController.java`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/cart/src/main/java/com/amazon/sample/carts/web/CartsController.java): return the validation error
- [`src/cart/src/main/resources/application.yml`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/cart/src/main/resources/application.yml): the configurable limit property
- [`src/cart/chart/values.yaml`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/cart/chart/values.yaml): expose the setting in Helm
- [`src/cart/chart/templates/configmap.yaml`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/cart/chart/templates/configmap.yaml): pass it to the container

## Environment tests

The pull request's Torque environment runs the Playwright UI and API tests in
[`devin-ai-demos/env-tests/retail-store-sample-app`](https://github.com/knadendla/devin-ai-demos/tree/main/env-tests/retail-store-sample-app)
for the components this story changes (cart): `_smoke`, `cart`, `ui`. The PR is ready to
merge only when they pass. To run them yourself against a running stack:

```bash
git clone https://github.com/knadendla/devin-ai-demos && cd devin-ai-demos/env-tests
npm ci && npx playwright install chromium
./run.sh --repo retail-store-sample-app --url http://localhost:8888 --components cart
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
  && ./run.sh --repo retail-store-sample-app --url http://localhost:8888 --components cart)
```

Baseline: all suites pass; e2e 14 passed, 6 pending (search specs). Paste the results, including the env-tests summary table, into the PR. In the PR description, explain which existing patterns you followed and why.
