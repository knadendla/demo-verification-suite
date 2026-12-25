---
title: "MOD-06: Docker build"
labels: demo,mod
---

**Use case:** Modernization  
**Technology:** Docker  
**Baseline SHA:** {{BASELINE_SHA}}  
**Story branch:** `demo/mod-06`  
**Environment:** local Docker Compose

## Requirement

Improve one service’s Docker build using a multi-stage build where useful. Record baseline image size.

## Acceptance criteria

Build succeeds, runtime behavior matches, and image size is reported.

## Code to change

Start from these files in `retail-store-sample-app` (paths from the repository root):

- [`src/cart/Dockerfile`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/cart/Dockerfile): candidate for the multi-stage build
- [`src/catalog/Dockerfile`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/catalog/Dockerfile): candidate for the multi-stage build
- [`src/checkout/Dockerfile`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/checkout/Dockerfile): candidate for the multi-stage build
- [`src/orders/Dockerfile`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/orders/Dockerfile): candidate for the multi-stage build
- [`src/ui/Dockerfile`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/ui/Dockerfile): candidate for the multi-stage build

## Environment tests

The pull request's Torque environment runs the Playwright UI and API tests in
[`devin-ai-demos/env-tests/retail-store-sample-app`](https://github.com/knadendla/devin-ai-demos/tree/main/env-tests/retail-store-sample-app)
for the components this story changes (all): `all folders`. The PR is ready to
merge only when they pass. To run them yourself against a running stack:

```bash
git clone https://github.com/knadendla/devin-ai-demos && cd devin-ai-demos/env-tests
npm ci && npx playwright install chromium
./run.sh --repo retail-store-sample-app --url http://localhost:8888 --components all
```

## Instructions

Start from the recorded baseline SHA. Create a separate story branch and implement only this requirement. Preserve existing integrations. Run applicable unit, integration and end-to-end tests. Open a PR against demo-baseline-v1 and leave it unmerged. Never modify main or the baseline. Report test evidence and any limitations. Deploy only to the approved test environment.

Regression commands (run from the repository root, with the stack up for e2e):

```bash
yarn nx run-many -t test --projects=tag:service
yarn nx run-many -t test:integration --projects=tag:service
docker compose --project-directory src/app up --build --detach --wait
bash src/e2e/scripts/run-docker.sh --network app_default 'http://ui:8080'
# Environment tests (devin-ai-demos/env-tests), with the stack up:
[ -d ../devin-ai-demos ] || git clone https://github.com/knadendla/devin-ai-demos ../devin-ai-demos
(cd ../devin-ai-demos/env-tests && npm ci && npx playwright install chromium \
  && ./run.sh --repo retail-store-sample-app --url http://localhost:8888 --components all)
```

Baseline: all suites pass; e2e 14 passed, 6 pending (search specs). Paste the results, including the env-tests summary table, into the PR.
