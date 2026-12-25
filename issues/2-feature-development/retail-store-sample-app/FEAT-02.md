---
title: "FEAT-02: Product price filter"
labels: demo,feat
---

**Use case:** Feature development  
**Technology:** Go / Gin (catalog), Java (ui)  
**Baseline SHA:** {{BASELINE_SHA}}  
**Story branch:** `demo/feat-02`  
**Environment:** local Docker Compose

## Requirement

Let shoppers filter the product list by price range. Add optional `minPrice` and `maxPrice` query parameters to the catalog API, and price filter inputs to the catalog page.

- Prices are whole US dollars (the `price` field is an integer; there is no currency field). Both bounds are inclusive and both are optional.
- Reject a negative value, a non-integer value, or `minPrice` greater than `maxPrice` with HTTP 400.

## Current behavior (verified on the baseline)

- `GET /catalog/products` supports `tags`, `order` (`price_asc`, `price_desc`, default name), `page` and `size`. There is no price filtering.
- `GET /catalog/size` returns the count used for paging. It must apply the same filter, or pagination breaks.
- Repository errors currently return 404 (`httputil.NewError(ctx, http.StatusNotFound, err)`). Validation errors in this story must return 400.

## Where the code is

| Layer | File |
|---|---|
| Routes | `src/catalog/main.go` |
| Handler | `src/catalog/controller/controller.go` (`GetProducts`, `CatalogSize`, `getQueryInt`) |
| API layer | `src/catalog/api/catalog.go` |
| Query | `src/catalog/repository/repository.go` (`GetProducts`, `CountProducts`; GORM, MySQL or in-memory SQLite) |
| Model | `src/catalog/model/products.go` (`Price int`) |
| Spec | `src/catalog/openapi.yml` (also document the existing `order` values, which are missing) |
| UI client | `src/ui/.../client/catalog/` (Kiota) and `services/catalog/KiotaCatalogService.java` |
| UI page | `src/ui/src/main/resources/templates/catalog.html` and `web/CatalogController.java` |

## Acceptance criteria

1. Products priced exactly `minPrice` or exactly `maxPrice` are included.
2. A range with no matching products returns 200 with an empty list, and the UI shows an empty-state message.
3. A negative or non-integer value, or min greater than max, returns 400 with an error message.
4. `/catalog/size` with the same filter matches the number of filtered products across pages.
5. Filtering combines with tags, sorting and paging. The UI keeps the selected filter while paging and changing tags.
6. Tests: Go tests in `src/catalog/test/controller_test.go` (they run as `catalog:test:integration`), and a Cypress case in `src/e2e/cypress/e2e/catalog.cy.js`.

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

- [`src/catalog/main.go`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/catalog/main.go): route for /catalog/products
- [`src/catalog/controller/controller.go`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/catalog/controller/controller.go): read minPrice and maxPrice
- [`src/catalog/repository/repository.go`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/catalog/repository/repository.go): filter the query
- [`src/catalog/openapi.yml`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/catalog/openapi.yml): document the new parameters
- [`src/catalog/test/`](https://github.com/knadendla/retail-store-sample-app/tree/demo-baseline-v1/src/catalog/test): tests for the filter
- [`src/ui/src/main/java/com/amazon/sample/ui/client/catalog/`](https://github.com/knadendla/retail-store-sample-app/tree/demo-baseline-v1/src/ui/src/main/java/com/amazon/sample/ui/client/catalog): generated catalog client (regenerate from openapi.yml)
- [`src/ui/src/main/java/com/amazon/sample/ui/services/catalog/KiotaCatalogService.java`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/ui/src/main/java/com/amazon/sample/ui/services/catalog/KiotaCatalogService.java): pass the filter through
- [`src/ui/src/main/java/com/amazon/sample/ui/web/CatalogController.java`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/ui/src/main/java/com/amazon/sample/ui/web/CatalogController.java): read the filter inputs
- [`src/ui/src/main/resources/templates/catalog.html`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/ui/src/main/resources/templates/catalog.html): price filter inputs

## Environment tests

The pull request's Torque environment runs the Playwright UI and API tests in
[`devin-ai-demos/env-tests/retail-store-sample-app`](https://github.com/knadendla/devin-ai-demos/tree/main/env-tests/retail-store-sample-app)
for the components this story changes (catalog,ui): `_smoke`, `catalog`, `ui`. The PR is ready to
merge only when they pass. To run them yourself against a running stack:

```bash
git clone https://github.com/knadendla/devin-ai-demos && cd devin-ai-demos/env-tests
npm ci && npx playwright install chromium
./run.sh --repo retail-store-sample-app --url http://localhost:8888 --components catalog,ui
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
  && ./run.sh --repo retail-store-sample-app --url http://localhost:8888 --components catalog,ui)
```

Baseline: all suites pass; e2e 14 passed, 6 pending (search specs). Paste the results, including the env-tests summary table, into the PR. In the PR description, explain which existing patterns you followed and why.
