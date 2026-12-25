---
title: "FEAT-06: Feature flag: product tag badges"
labels: demo,feat
---

**Use case:** Feature development  
**Technology:** Java / Spring Boot WebFlux + Thymeleaf (ui)  
**Baseline SHA:** {{BASELINE_SHA}}  
**Story branch:** `demo/feat-06`  
**Environment:** local Docker Compose

## Requirement

Behind a new feature flag, show each product's tags as small badges on product cards (home and catalog pages) and on the product detail page.

- Property `retail.ui.product-tags.enabled`, environment variable `RETAIL_UI_PRODUCT_TAGS_ENABLED`, default `false`.
- With the flag off, the UI must look exactly as it does today.

## Current behavior (verified on the baseline)

- The UI's product model (`src/ui/.../services/catalog/model/Product.java`) already has `List<ProductTag> tags`. Tags aren't shown on cards.
- Cards come from `templates/fragments/product_card.html`, used by `home.html`, `catalog.html` and `detail.html`.
- The header already shows the cart item count, so that is not a candidate for this flag.

## Pattern to follow

There is an existing simple boolean flag, search:

- `src/ui/src/main/java/com/amazon/sample/ui/web/CatalogController.java` reads `@Value("${retail.ui.search.enabled:false}")` and adds `searchEnabled` to the model.
- `templates/catalog.html` checks `th:if="${searchEnabled}"`.
- For a flag that must reach several pages, `web/util/CommonAttributesControllerAdvice.java` shows how to add global model attributes.

Document the flag in the `src/ui/README.md` table and in `src/main/resources/META-INF/additional-spring-configuration-metadata.json`.

## Acceptance criteria

1. Flag off (default): pages render as on the baseline. All existing e2e specs pass unchanged.
2. Flag on (set `RETAIL_UI_PRODUCT_TAGS_ENABLED=true` in Compose): tag badges appear on home, catalog and detail pages.
3. Tests cover both states, either in UI tests or with a Cypress spec run against a stack with the flag on.
4. Turning the flag on or off needs only a restart, not a rebuild.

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

- [`src/ui/src/main/resources/application.yml`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/ui/src/main/resources/application.yml): the new feature flag
- [`src/ui/src/main/java/com/amazon/sample/ui/config/`](https://github.com/knadendla/retail-store-sample-app/tree/demo-baseline-v1/src/ui/src/main/java/com/amazon/sample/ui/config): flag property binding
- [`src/ui/src/main/resources/templates/fragments/product_card.html`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/ui/src/main/resources/templates/fragments/product_card.html): badges on product cards (home and catalog)
- [`src/ui/src/main/resources/templates/detail.html`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/ui/src/main/resources/templates/detail.html): badges on the product detail page
- [`src/ui/src/main/java/com/amazon/sample/ui/web/CatalogController.java`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/ui/src/main/java/com/amazon/sample/ui/web/CatalogController.java): expose the flag to the templates
- [`src/ui/chart/values.yaml`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/ui/chart/values.yaml): flag in Helm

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
