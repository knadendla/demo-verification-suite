---
title: "MOD-01: Catalog to Rust"
labels: demo,mod
---

**Use case:** Modernization  
**Technology:** Go -> Rust (catalog)  
**Baseline SHA:** {{BASELINE_SHA}}  
**Story branch:** `demo/mod-01`  
**Environment:** local Docker Compose

## Requirement

Port the Go Catalog service to Rust. Preserve API contracts, database behavior and health endpoints.

## Acceptance criteria

Compare responses with the Go baseline using shared contract tests. Run Rust, integration and shopping tests.

## Code to change

Start from these files in `retail-store-sample-app` (paths from the repository root):

- [`src/catalog/`](https://github.com/knadendla/retail-store-sample-app/tree/demo-baseline-v1/src/catalog): the Go service to port
- [`src/catalog/openapi.yml`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/catalog/openapi.yml): the contract to preserve
- [`src/catalog/Dockerfile`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/catalog/Dockerfile): build for the Rust binary
- [`src/catalog/project.json`](https://github.com/knadendla/retail-store-sample-app/blob/demo-baseline-v1/src/catalog/project.json): Nx build, test and lint targets
- [`src/catalog/chart/`](https://github.com/knadendla/retail-store-sample-app/tree/demo-baseline-v1/src/catalog/chart): health probes must keep working

## Environment tests

The pull request's Torque environment runs the Playwright UI and API tests in
[`devin-ai-demos/env-tests/retail-store-sample-app`](https://github.com/knadendla/devin-ai-demos/tree/main/env-tests/retail-store-sample-app)
for the components this story changes (catalog): `_smoke`, `catalog`, `ui`. The PR is ready to
merge only when they pass. To run them yourself against a running stack:

```bash
git clone https://github.com/knadendla/devin-ai-demos && cd devin-ai-demos/env-tests
npm ci && npx playwright install chromium
./run.sh --repo retail-store-sample-app --url http://localhost:8888 --components catalog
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
  && ./run.sh --repo retail-store-sample-app --url http://localhost:8888 --components catalog)
```

Baseline: all suites pass; e2e 14 passed, 6 pending (search specs). Paste the results, including the env-tests summary table, into the PR.
